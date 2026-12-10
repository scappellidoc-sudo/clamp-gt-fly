"""E6 on a GPU (Colab or Kaggle): is the PyTorch engine on CUDA the same model, and how fast is it?

    python experiments/gpu_check.py --out gpu_e6

1. Small random network, Poisson drawn with NumPy: GPU spikes against the NumPy reference engine.
   On a GPU the order of floating-point additions is not fixed, so a rare spike may move; the
   check is on spike counts per neuron.
2. Full brain (FAFB v783), B0 protocol (Shiu's 20 sugar GRNs, 1000 ms, 30 trials), float32, torch
   generator: MN9 rates against the NumPy engine's results of the T0 sweep (run 48122317598,
   benchmarks/t0_summary.csv), Welch test from summary statistics.
3. Time per trial for batches of 10, 30 and 100 trials at 100 Hz input.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import zlib
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from flystate import data, engine, neurons, readout  # noqa: E402
from flystate.engine_torch import TorchNetwork  # noqa: E402
from test_engine_torch import random_net  # noqa: E402


def small_net_check(dev):
    con, stim, sa = random_net()
    a = engine.Network(con).run_dense(2, 300.0, stim, sa, seed=5)
    b = TorchNetwork(con, device=dev).run(2, 300.0, stim, sa, seed=5, rng="numpy")
    ca, cb = np.bincount(a.idx, minlength=con.n), np.bincount(b.idx, minlength=con.n)
    return dict(spikes_numpy=int(len(a.t)), spikes_gpu=int(len(b.t)),
                identical=bool(len(a.t) == len(b.t) and np.array_equal(np.sort(a.idx), np.sort(b.idx))),
                r_counts=float(np.corrcoef(ca, cb)[0, 1]))


def mn9_ids(con):
    t = neurons.table()
    t = t[t.role == "PER_output_MN9"].sort_values("side")
    return [f"MN9_{s[0].upper()}" for s in t.side], con.index_of(t.root_id.astype(int).tolist(), strict=True)


def full_brain(dev, rates, n_trials, batch):
    con = data.load()
    net = TorchNetwork(con, device=dev)
    stim = con.index_of(neurons.ids("GRN_sugar_Shiu_example"), strict=True)
    labs, ridx = mn9_ids(con)
    rows, times = [], []
    for r in rates:
        t0 = time.time()
        for k in range(0, n_trials, batch):
            m = min(batch, n_trials - k)
            res = net.run(m, 1000.0, [engine.Stimulus(stim, float(r))], seed=zlib.crc32(f"gpu|{r:g}|{k}".encode()))
            df = readout.effector_table(res, ridx, labs, t_on=0.0, p_thresh_hz=20)
            df["trial"] += k
            df["input_hz"] = r
            rows.append(df)
        if dev == "cuda":
            torch.cuda.synchronize()
        times.append(dict(input_hz=r, trials=n_trials, batch=batch, seconds=time.time() - t0))
        print(f"{r:g} Hz: {time.time() - t0:.0f} s", flush=True)
    return pd.concat(rows, ignore_index=True), pd.DataFrame(times), con, net, stim


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=Path("gpu_e6"))
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--batch", type=int, default=30)
    ap.add_argument("--rates", type=float, nargs="*", default=[0, 25, 50, 100, 200])
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    info = dict(device=dev, gpu=torch.cuda.get_device_name(0) if dev == "cuda" else None, torch=torch.__version__)
    print(info, flush=True)

    info["small_net"] = small_net_check(dev)
    print("1. rete piccola:", info["small_net"], flush=True)

    tr, tm, con, net, stim = full_brain(dev, a.rates, a.trials, a.batch)
    tr.to_csv(a.out / "trials_gpu.csv", index=False)
    tm.to_csv(a.out / "timing_gpu.csv", index=False)
    ref = pd.read_csv(ROOT / "benchmarks" / "t0_summary.csv")
    ref = ref[ref.variant == "base"]
    lines = ["| Ingresso | Neurone | NumPy (T0) | GPU | p (Welch) |", "| --- | --- | --- | --- | --- |"]
    for (r, nm), g in tr.groupby(["input_hz", "neuron"]):
        x = g.rate_hz.to_numpy(float)
        q = ref[(ref.input_hz == r) & (ref.neuron == nm)]
        if not len(q):
            continue
        q = q.iloc[0]
        p = stats.ttest_ind_from_stats(q.rate_mean, q.rate_sd, q.n, x.mean(), x.std(ddof=1), len(x), equal_var=False).pvalue \
            if (q.rate_sd + x.std()) > 0 else np.nan
        lines.append(f"| {r:g} Hz | {nm} | {q.rate_mean:.1f} ± {q.rate_sd:.1f} | {x.mean():.1f} ± {x.std(ddof=1):.1f} | {p:.2f} |")
    print("2. cervello intero, MN9:\n" + "\n".join(lines), flush=True)

    speed = []
    for b in (10, 30, 100):
        t0 = time.time()
        net.run(b, 1000.0, [engine.Stimulus(stim, 100.0)], seed=b)
        if dev == "cuda":
            torch.cuda.synchronize()
        speed.append(dict(batch=b, seconds=round(time.time() - t0, 1), s_per_trial=round((time.time() - t0) / b, 2)))
        print(f"3. batch {b}: {speed[-1]}", flush=True)
    info["speed"] = speed
    (a.out / "info.json").write_text(json.dumps(info, indent=2))
    (a.out / "report.md").write_text("\n".join([f"# E6 su {info['gpu'] or dev}", "", "```", json.dumps(info, indent=2), "```", ""] + lines))


if __name__ == "__main__":
    main()
