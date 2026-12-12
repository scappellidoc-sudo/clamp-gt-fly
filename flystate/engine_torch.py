"""The same LIF network as `engine.Network.run_dense`, in PyTorch, to run on a GPU.

Same equations, constants, order of operations within a step, inputs (`Stimulus`, `StateArrays`)
and output (`Result`) as the NumPy engine; see `engine.py` for the model.

How a step maps onto the GPU:
- the state v, g, refractory counters is dense, shape (B, N): every neuron of every trial is
  updated with a few elementwise operations;
- spikes are few, so synaptic input is event-driven: the outgoing synapses of the neurons that
  spiked are gathered from a CSR table (pre-major) and added to their targets after the delay,
  exactly as `run_dense` does on the CPU;
- the only host-device synchronisation per step is reading how many neurons spiked.

Options that exist only for validation:
- rng="numpy" draws the Poisson input with NumPy's generator in the same order as the NumPy
  engine, so the two engines can be compared spike for spike; rng="torch" (default) draws on
  the device and is what a GPU sweep should use;
- dtype=torch.float64 to check that single precision does not change the results.
"""
from __future__ import annotations

import numpy as np
import torch

from .data import Connectome
from .engine import DEFAULTS, Network, Result, StateArrays, Stimulus


def default_device() -> str:
    return "cuda" if torch.cuda.is_available() else "cpu"


class TorchNetwork:
    def __init__(self, con: Connectome, device: str | None = None, dtype=torch.float32, **params):
        self._np = Network(con, **params)  # reuses the CSR tables and the setup of stimuli and state
        self.p, self.con = self._np.p, con
        self.device = torch.device(device or default_device())
        self.dtype = dtype
        dev = self.device
        self._indptr = torch.as_tensor(self._np._indptr, device=dev)
        self._post = torch.as_tensor(self._np._post, device=dev)

    def _t(self, x, dtype=None):
        return torch.as_tensor(np.ascontiguousarray(x), device=self.device, dtype=dtype)

    def run(self, n_trials: int, t_run: float, stimuli: list[Stimulus] = (), state: StateArrays | None = None,
            seed: int = 0, silence: np.ndarray | None = None, rng: str = "torch") -> Result:
        p, n, B, dev, dt_ = self.p, self.con.n, n_trials, self.device, self.dtype
        st = self._np._setup(B, t_run, stimuli, state, silence, sparse=False)
        d, dt = st["d_steps"], p["dt"]
        a, b_, c = (torch.tensor(float(st[k]), dtype=dt_, device=dev) for k in ("a", "b", "c"))
        w_poi = float(st["w_poi"])
        v0, v_rst = float(np.float32(p["v_0"])), float(np.float32(p["v_rst"]))
        w = self._t(st["w"], dt_)
        gain = None if st["gain"] is None else self._t(st["gain"], dt_).reshape(-1)
        v_th = self._t(st["v_th"], dt_)
        nrfc = self._t(st["neuron_rfc"], torch.int32)
        srcs = [(self._t(bb.astype(np.int64) * n + ii, torch.int64), self._t(prob, dt_), prob, on, off, float(w))
                for bb, ii, prob, on, off, w in st["sources"]]
        if rng == "numpy":
            nprng = np.random.default_rng(seed)
        else:
            gen = torch.Generator(device=dev)
            gen.manual_seed(int(seed))

        v = torch.full((B, n), v0, dtype=dt_, device=dev)
        g = torch.zeros((B, n), dtype=dt_, device=dev)
        refr = torch.zeros((B, n), dtype=torch.int32, device=dev)
        vf, gf, rf = v.view(-1), g.view(-1), refr.view(-1)
        acc = torch.zeros(B * n, dtype=torch.float64, device=dev)
        ring: list = [None] * d
        sp_t, sp_f = [], []

        for step in range(st["n_steps"]):
            active = refr <= 0
            v.copy_(torch.where(active, v0 + (v - v0) * a + g * c, v))
            g.copy_(torch.where(active, g * b_, g))
            refr -= 1
            spk = (v > v_th) & active
            open_ = (active & ~spk).view(-1)
            S = torch.nonzero(spk.view(-1)).squeeze(1)
            ns = S.numel()  # the one synchronisation of the step
            slot = step % d
            if ring[slot] is not None:
                T, W = ring[slot]
                # as run_dense: sum the input of each target in float64, then add it once
                acc.index_add_(0, T, W)
                gf += torch.where(open_, acc.to(dt_), torch.zeros((), dtype=dt_, device=dev))
                acc[T] = 0
                ring[slot] = None
            if ns:
                ring[slot] = self._targets(S, w, gain, n)
            for F, prob_t, prob_np, on, off, w_src in srcs:
                if on <= step < off:
                    if rng == "numpy":
                        hit = self._t(nprng.random(len(prob_np)) < prob_np)
                    else:
                        hit = torch.rand(F.numel(), generator=gen, device=dev, dtype=dt_) < prob_t
                    H = F[hit & open_[F]]
                    vf.index_add_(0, H, torch.full((H.numel(),), w_src, dtype=dt_, device=dev))
            if ns:
                vf[S] = v_rst
                gf[S] = 0.0
                rf[S] = nrfc[S % n]
                sp_t.append(torch.full((ns,), (step + 1) * dt, dtype=torch.float32, device=dev))
                sp_f.append(S)

        F = torch.cat(sp_f).cpu().numpy() if sp_f else np.zeros(0, dtype=np.int64)
        tt = torch.cat(sp_t).cpu().numpy() if sp_t else np.zeros(0, dtype=np.float32)
        return Result(tt, (F // n).astype(np.int32), (F % n).astype(np.int32), B, t_run,
                      meta={"backend": "torch", "device": str(dev), "dtype": str(dt_), "rng": rng})

    def _targets(self, S, w, gain, n):
        """Flat targets and float64 weights of the synapses leaving the spikes S (flat b*n+i)."""
        bs, is_ = S // n, S % n
        starts = self._indptr[is_]
        cnt = self._indptr[is_ + 1] - starts
        tot = int(cnt.sum())
        if not tot:
            return None
        e = torch.repeat_interleave(starts - torch.cumsum(cnt, 0) + cnt, cnt, output_size=tot) \
            + torch.arange(tot, device=self.device)
        ww = w[e] if gain is None else w[e] * torch.repeat_interleave(gain[S], cnt, output_size=tot)
        tgt = torch.repeat_interleave(bs, cnt, output_size=tot) * n + self._post[e]
        return tgt, ww.to(torch.float64)

