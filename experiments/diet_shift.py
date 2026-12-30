"""Sugar-rich diet: the published shift in detection threshold against the model's.

Published: May et al. 2019 (doi:10.1016/j.celrep.2019.04.027), Figure S1E, the
fraction of flies that detect L-glucose after 7 days on a control or a 30%
sucrose diet, both fasted for 22 h (benchmarks/literatura/may2019_s1e.csv; the
values are the coordinates of the vector figure).
Model: whole-brain sweeps M2 and M2b, threshold S50 at MN9 = 36.2 Hz, sugar
neurons with the diet's threshold rise dv = 2.6 mV, which was set on the
calcium of Figure 3C and not on this curve.

The concentration at half response is interpolated on log concentration, as for
Arntsen et al. 2026, and converted into a rate ratio with the exponent 0.305.
The interval redraws every published point from its mean and SEM.

    python experiments/diet_shift.py
"""
from pathlib import Path

import numpy as np
import pandas as pd

BENCH = Path(__file__).resolve().parents[1] / "benchmarks"
EXPONENT, HALF_MN9, DV = 0.305, 36.2, 2.6


def crossing(x, y, level):
    """First upward crossing of `level`, linear between points; nan if none."""
    for i in range(len(x) - 1):
        if y[i] < level <= y[i + 1]:
            return x[i] + (level - y[i]) / (y[i + 1] - y[i]) * (x[i + 1] - x[i])
    return np.nan


def published(level=0.5, log=True, n=20000, seed=0):
    d = pd.read_csv(BENCH / "literatura" / "may2019_s1e.csv")
    rng = np.random.default_rng(seed)
    c, draws = {}, {}
    for diet, g in d.groupby("diet"):
        x = np.log(g.l_glucose_mM.values) if log else g.l_glucose_mM.values.astype(float)
        back = np.exp if log else (lambda v: v)
        c[diet] = back(crossing(x, g.fraction.values, level))
        sim = np.clip(rng.normal(g.fraction.values, g["sem"].values, (n, len(g))), 0, 1)
        draws[diet] = np.array([back(crossing(x, s, level)) for s in sim])
    r = draws["control"] / draws["sugar"]
    return c, c["control"] / c["sugar"], np.nanpercentile(r, [2.5, 97.5]), np.isnan(r).mean()


def model():
    """S50 without diet and at dv, at each sweet gain that both sweeps hold or bracket."""
    m2 = pd.read_csv(BENCH / "m2_summary.csv")
    m2 = m2[(m2.part == "v0") & (m2.bgrn == 0)]
    m2b = pd.read_csv(BENCH / "m2b_summary.csv")
    m2b = m2b[m2b.w == 1.0]
    s50 = lambda t: crossing(*(lambda u: (u.sgrn.values.astype(float), u.mn9.values))(t.sort_values("sgrn")), HALF_MN9)
    out = {}
    for g in (0, 1):
        base = s50(m2[m2.g == g])
        dvs = sorted(m2b.dv.unique())
        diet = np.interp(DV, dvs, [s50(m2b[(m2b.g == g) & (m2b.dv == v)]) for v in dvs])
        out[g] = (base, diet, base / diet)
    return out


if __name__ == "__main__":
    for log in (True, False):
        for level in (0.4, 0.5, 0.6):
            c, r, ci, bad = published(level, log)
            print(f"{'log   ' if log else 'linear'} level {level}: control {c['control']:.1f} mM, sugar {c['sugar']:.1f} mM, "
                  f"ratio {r:.2f} [{ci[0]:.2f}, {ci[1]:.2f}]; as a rate ratio {r**EXPONENT:.2f} "
                  f"[{ci[0]**EXPONENT:.2f}, {ci[1]**EXPONENT:.2f}]  (undefined draws {bad:.1%})")
    for g, (b, d, r) in model().items():
        print(f"model, sweet gain {g}: S50 {b:.1f} Hz without diet, {d:.1f} Hz at dv {DV} mV, ratio {r:.2f}, "
              f"in concentration {r**(1/EXPONENT):.2f}")
