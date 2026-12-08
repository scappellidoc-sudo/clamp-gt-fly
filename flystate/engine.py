"""Leaky integrate-and-fire network on the connectome, vectorised over trials.

Same equations and constants as Shiu et al. 2024 (model.py in philshiu/Drosophila_brain_model):

    dv/dt = (v_0 - v + g) / t_mbr      (frozen while refractory)
    dg/dt = -g / tau                   (frozen while refractory)
    spike when v > v_th; then v = v_rst, g = 0
    presynaptic spike -> g_post += w_syn * signed_count after t_dly
    external drive = Poisson events that add w_syn * f_poi to v

Differences from the Brian2 version, all deliberate:
- integration is exact for the linear system (as Brian2 `method='linear'`), and input to a
  refractory neuron is dropped, as Brian2 does for `(unless refractory)` variables;
- many trials run at once as a batch (B, N), so a sweep of conditions x seeds is one call;
- stimuli have an onset and offset (the v0.3 protocol needs 200 ms of state before the stimulus);
- the metabolic state enters through three per-neuron arrays (see `StateArrays`):
  tonic Poisson drive in Hz, a threshold shift in mV and a gain on outgoing synapses.

Units: ms and mV throughout.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from .data import Connectome

DEFAULTS = dict(
    dt=0.1,  # ms, Brian2 default
    v_0=-52.0,
    v_rst=-52.0,
    v_th=-45.0,
    t_mbr=20.0,
    tau=5.0,
    t_rfc=2.2,
    t_dly=1.8,
    w_syn=0.275,
    f_poi=250.0,
)


@dataclass
class Stimulus:
    """Poisson drive on a set of neurons between t_on and t_off (ms).

    rate_hz is a scalar or one value per trial in the batch, so an input sweep
    (0, 10, 25 ... Hz) runs as one batch.
    """

    idx: np.ndarray
    rate_hz: float | np.ndarray
    t_on: float = 0.0
    t_off: float = np.inf
    name: str = "stim"


@dataclass
class StateArrays:
    """How the metabolic state acts on neurons, one row per trial (shape (B, N)) or shared (N,).

    drive_hz    tonic Poisson drive added on top of any stimulus, active for the whole trial
    dv_th       shift of the spike threshold in mV (negative = more excitable)
    out_gain    multiplies every outgoing synapse of a neuron (1 = unchanged)
    """

    drive_hz: np.ndarray | None = None
    dv_th: np.ndarray | None = None
    out_gain: np.ndarray | None = None


@dataclass
class Result:
    t: np.ndarray  # spike time in ms
    trial: np.ndarray  # batch index
    idx: np.ndarray  # neuron index
    n_trials: int
    t_run: float
    meta: dict = field(default_factory=dict)

    def counts(self, idx, t0: float = 0.0, t1: float | None = None) -> np.ndarray:
        """Spike counts per trial for neurons `idx`, shape (B, len(idx)), in window [t0, t1)."""
        t1 = self.t_run if t1 is None else t1
        idx = np.atleast_1d(np.asarray(idx))
        sel = (self.t >= t0) & (self.t < t1) & np.isin(self.idx, idx)
        col = {int(j): k for k, j in enumerate(idx)}
        out = np.zeros((self.n_trials, len(idx)), dtype=np.int64)
        np.add.at(out, (self.trial[sel], [col[int(j)] for j in self.idx[sel]]), 1)
        return out

    def rates(self, idx, t0: float = 0.0, t1: float | None = None) -> np.ndarray:
        t1 = self.t_run if t1 is None else t1
        return self.counts(idx, t0, t1) / ((t1 - t0) / 1000.0)

    def first_spike(self, idx, t0: float = 0.0) -> np.ndarray:
        """Time of the first spike at or after t0 among `idx`, per trial and neuron (nan if none)."""
        idx = np.atleast_1d(np.asarray(idx))
        out = np.full((self.n_trials, len(idx)), np.nan)
        for k, j in enumerate(idx):
            sel = (self.idx == j) & (self.t >= t0)
            for b in np.unique(self.trial[sel]):
                out[b, k] = self.t[sel & (self.trial == b)].min()
        return out


class Network:
    def __init__(self, con: Connectome, **params):
        self.p = {**DEFAULTS, **params}
        self.con = con
        n = con.n
        order = np.argsort(con.pre, kind="stable")
        self._post = con.post[order].astype(np.int64)
        self._w = (con.signed_count[order] * self.p["w_syn"]).astype(np.float32)
        self._pre_sorted = con.pre[order]
        self._indptr = np.zeros(n + 1, dtype=np.int64)
        np.add.at(self._indptr, con.pre.astype(np.int64) + 1, 1)
        self._indptr = np.cumsum(self._indptr)

    def run(
        self,
        n_trials: int,
        t_run: float,
        stimuli: list[Stimulus] = (),
        state: StateArrays | None = None,
        seed: int = 0,
        silence: np.ndarray | None = None,
    ) -> Result:
        p, n, B = self.p, self.con.n, n_trials
        dt = p["dt"]
        n_steps = int(round(t_run / dt))
        d_steps = int(round(p["t_dly"] / dt))
        # Brian2 integrates again once (t - lastspike) >= t_rfc, i.e. after t_rfc/dt - 1 frozen steps
        rfc_steps = int(round(p["t_rfc"] / dt)) - 1
        rng = np.random.default_rng(seed)
        state = state or StateArrays()

        a = np.float32(np.exp(-dt / p["t_mbr"]))
        b_ = np.float32(np.exp(-dt / p["tau"]))
        c = np.float32(p["tau"] / (p["tau"] - p["t_mbr"]) * (np.exp(-dt / p["tau"]) - np.exp(-dt / p["t_mbr"])))
        w_poi = np.float32(p["w_syn"] * p["f_poi"])

        v = np.full((B, n), p["v_0"], dtype=np.float32)
        g = np.zeros((B, n), dtype=np.float32)
        refr = np.zeros((B, n), dtype=np.int32)  # steps of refractoriness left
        ring = np.zeros((d_steps, B, n), dtype=np.float32)

        v_th = np.broadcast_to(np.float32(p["v_th"]) + _as_bn(state.dv_th, B, n, 0.0), (B, n))
        gain = None if state.out_gain is None else np.broadcast_to(_as_bn(state.out_gain, B, n, 1.0), (B, n))
        w = self._w
        if silence is not None and len(silence):
            mask = np.isin(self._pre_sorted, silence) | np.isin(self._post, silence)
            w = np.where(mask, 0, w).astype(np.float32)

        # Poisson sources: a list of (trial idx, neuron idx, prob per step, step_on, step_off)
        sources = []
        neuron_rfc = np.full(n, rfc_steps, dtype=np.int32)
        for s in stimuli:
            rate = np.broadcast_to(np.asarray(s.rate_hz, dtype=float), (B,))
            bb, ii = np.meshgrid(np.arange(B), np.asarray(s.idx), indexing="ij")
            prob = (rate[:, None] * dt / 1000.0) * np.ones_like(bb, dtype=float)
            sources.append((bb.ravel(), ii.ravel(), prob.ravel(), int(round(s.t_on / dt)), _step(s.t_off, dt)))
            neuron_rfc[np.asarray(s.idx)] = -1
        if state.drive_hz is not None:
            drive = _as_bn(state.drive_hz, B, n, 0.0)
            drive = np.broadcast_to(drive, (B, n))
            bb, ii = np.nonzero(drive > 0)
            sources.append((bb, ii, drive[bb, ii] * dt / 1000.0, 0, n_steps))
            neuron_rfc[np.unique(ii)] = -1

        sp_t, sp_b, sp_i = [], [], []
        for step in range(n_steps):
            # 1. integrate neurons that are not refractory
            active = refr <= 0
            u = v - p["v_0"]
            v_new = p["v_0"] + u * a + g * c
            np.copyto(v, v_new, where=active)
            np.copyto(g, g * b_, where=active)
            refr -= 1

            # 2. threshold
            spk = (v > v_th) & active
            bs, is_ = np.nonzero(spk)

            # 3. synapses: deliver what was sent t_dly ago, queue what spiked now
            # Brian2 drops input to an `(unless refractory)` variable while the target is
            # refractory, and a neuron that spiked in this step already counts as refractory.
            open_ = active & ~spk
            slot = step % d_steps
            g += np.where(open_, ring[slot], np.float32(0))
            ring[slot].fill(0)
            if len(is_):
                starts, stops = self._indptr[is_], self._indptr[is_ + 1]
                cnt = stops - starts
                tot = int(cnt.sum())
                if tot:
                    e = np.repeat(starts - np.cumsum(cnt) + cnt, cnt) + np.arange(tot)
                    tb = np.repeat(bs, cnt)
                    ww = w[e] if gain is None else w[e] * np.repeat(gain[bs, is_], cnt)
                    ring[slot] += np.bincount(tb * n + self._post[e], weights=ww, minlength=B * n).reshape(B, n).astype(np.float32)
            for bb, ii, prob, on, off in sources:
                if on <= step < off:
                    hit = (rng.random(len(prob)) < prob) & open_[bb, ii]
                    if hit.any():
                        v[bb[hit], ii[hit]] += w_poi

            # 4. reset
            if len(is_):
                v[bs, is_] = p["v_rst"]
                g[bs, is_] = 0.0
                refr[bs, is_] = neuron_rfc[is_]
                sp_t.append(np.full(len(is_), (step + 1) * dt, dtype=np.float32))
                sp_b.append(bs.astype(np.int32))
                sp_i.append(is_.astype(np.int32))

        cat = lambda xs, dt_: np.concatenate(xs) if xs else np.zeros(0, dtype=dt_)
        return Result(cat(sp_t, np.float32), cat(sp_b, np.int32), cat(sp_i, np.int32), B, t_run)


def _as_bn(x, B, n, default):
    if x is None:
        return np.float32(default)
    x = np.asarray(x, dtype=np.float32)
    if x.shape == (n,):
        return x[None, :]
    if x.shape == (B, n):
        return x
    raise ValueError(f"state array must have shape ({n},) or ({B}, {n}), got {x.shape}")


def _step(t, dt):
    return np.iinfo(np.int64).max if np.isinf(t) else int(round(t / dt))
