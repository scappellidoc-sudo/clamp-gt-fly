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


def group_delta_by_neuron(cells: pd.DataFrame, ref: str, test: str,
                          min_delta_hz: float = 0.5, min_t: float = 4.1) -> pd.DataFrame:
    """Open a group effect neuron by neuron: `cells_*.csv` of two variants, one row per neuron.

    A group mean is the average over neurons of one role, so a role whose members move in
    opposite directions can read as no effect at all; populations that release the same peptide
    have been found to do exactly that (Endres et al. 2026, preprint
    doi:10.64898/2026.09.08.750118). Columns: the two mean rates, their difference, the Welch t
    over trials, and `direction` in {up, down, flat} with the same cut-offs the sweeps use
    elsewhere (|t| > 4.1 and at least 0.5 Hz).
    """
    keys = ["group", "root_id", "cell_type", "side"]
    g = cells[cells.variant.isin([ref, test])].groupby(keys + ["variant"]).rate_hz.agg(["mean", "std", "size"])
    w = g.unstack("variant")
    out = pd.DataFrame(index=w.index)
    out["rate_ref_hz"], out["rate_test_hz"] = w[("mean", ref)], w[("mean", test)]
    out["delta_hz"] = out.rate_test_hz - out.rate_ref_hz
    se = np.sqrt(w[("std", ref)] ** 2 / w[("size", ref)] + w[("std", test)] ** 2 / w[("size", test)])
    # a neuron with no trial-to-trial variance is not undecided: it is either unmoved or
    # moved beyond any noise, so se = 0 gives t = 0 or +-inf rather than nan
    out["t"] = np.where(se > 0, out.delta_hz / se.where(se > 0, 1.0),
                        np.sign(out.delta_hz) * np.inf)
    out["n_ref"], out["n_test"] = w[("size", ref)], w[("size", test)]
    moved = (out.t.abs() > min_t) & (out.delta_hz.abs() >= min_delta_hz)
    out["direction"] = np.where(~moved.fillna(False), "flat", np.where(out.delta_hz > 0, "up", "down"))
    return out.reset_index().sort_values(["group", "delta_hz"])


def mixed_direction_groups(per_neuron: pd.DataFrame) -> pd.DataFrame:
    """Per group: how many neurons went up, down or nowhere, and the group mean they average to.

    `mixed` marks a role with movement in both directions — the case where the group mean must
    not be reported on its own.
    """
    g = per_neuron.groupby("group")
    out = pd.DataFrame({
        "n_neurons": g.size(),
        "n_up": g.direction.apply(lambda s: int((s == "up").sum())),
        "n_down": g.direction.apply(lambda s: int((s == "down").sum())),
        "n_flat": g.direction.apply(lambda s: int((s == "flat").sum())),
        "mean_delta_hz": g.delta_hz.mean(),
        "max_up_hz": g.delta_hz.max(),
        "max_down_hz": g.delta_hz.min(),
    })
    out["mixed"] = (out.n_up > 0) & (out.n_down > 0)
    return out.reset_index()
