"""Effector readouts used by the protocol: rate, peak rate, latency, P(response)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .engine import Result


def effector_table(res: Result, idx, labels, t_on: float, t_end: float | None = None,
                   bin_ms: float = 50.0, p_thresh_hz: float = 20.0) -> pd.DataFrame:
    """One row per trial and effector neuron, read in the window [t_on, t_end).

    rate_hz     mean rate in the window
    peak_hz     highest rate in bins of `bin_ms`
    latency_ms  first spike after stimulus onset (nan if none)
    responded   rate_hz >= p_thresh_hz (protocol default 20 Hz)
    """
    t_end = res.t_run if t_end is None else t_end
    idx = np.atleast_1d(np.asarray(idx))
    rate = res.rates(idx, t_on, t_end)
    edges = np.arange(t_on, t_end + 1e-9, bin_ms)
    peak = np.max([res.rates(idx, a, b) for a, b in zip(edges[:-1], edges[1:])], axis=0)
    lat = res.first_spike(idx, t_on) - t_on
    rows = []
    for b in range(res.n_trials):
        for k, lab in enumerate(labels):
            rows.append(dict(trial=b, neuron=lab, rate_hz=rate[b, k], peak_hz=peak[b, k],
                             latency_ms=lat[b, k], responded=bool(rate[b, k] >= p_thresh_hz)))
    return pd.DataFrame(rows)


def summarise(df: pd.DataFrame, by: list[str]) -> pd.DataFrame:
    """Median and interquartile range, as the protocol asks (not mean only)."""
    g = df.groupby(by)
    q = lambda p: (lambda s: s.quantile(p))
    out = g.agg(
        n=("rate_hz", "size"),
        rate_median=("rate_hz", "median"),
        rate_q25=("rate_hz", q(0.25)),
        rate_q75=("rate_hz", q(0.75)),
        rate_mean=("rate_hz", "mean"),
        rate_sd=("rate_hz", "std"),
        peak_median=("peak_hz", "median"),
        latency_median_ms=("latency_ms", "median"),
        p_response=("responded", "mean"),
    )
    return out.reset_index()
