# Experiment 6 · M2b: separate knobs, chronic state, H-energy

Written before the data, 13/12/2026, after the comparison with the literature (notebook, L1). Approved by Simone in the
order "first M2b, then the app".

## What changes compared with M2
1. **Two fast knobs on the sugar GRNs** (output gain), instead of one.
   - Dopamine (hunger; Inagaki 2014): g_DA = clip(−ln(DILP)/ln 4, 0, 1). It rises only when DILP < 1.
   - Insulin on the InR receptor of the GRNs (Arntsen 2026): g_InR = −½ · clip(ln(DILP)/ln 4, 0, 1.5). It acts only when
     DILP > 1, with half the slope of M2 (M2 was too steep compared with the data, L1), and a minimum of −0.75.
   - **Hunger prevails** (Arntsen 2026: InR matters only in fed flies): effective g_InR = g_InR · (1 − g_DA).
   - Total gain: (1 + g_DA)(1 + effective g_InR). These values are already covered by the M2 table (g from −0.9 to 1):
     **no new simulation**.
2. **Chronic state** (sugar diet, OGT; May 2019): threshold of the sugar GRNs raised by dv mV, set before the
   stimulus. It changes *how much the GRN fires* for the same sugar, not how much its output weighs. Days → dv to be
   calibrated on the figures of May 2019 (no effect at 1 day, progressive decline up to 7-10 days). Simulation: dv = 1, 2, 3,
   4 mV × g = −0.5, 0, 1 × full curve (96 jobs).
3. **H-energy** (trehalose + glucose below threshold): synaptic weights of the whole network × 0.9 and × 0.8, full curve (16 jobs).
   A single scenario, off by default.
4. **Trehalose**: a slider in the app. In equilibrium T = G · k (k grows when AKH falls). It acts only through H-energy,
   if G + T falls below a threshold.
5. **AKH → sNPF → GABA6** (bitter): unchanged from M2, M1c table.

## Predictions
- P1. dv reduces the measured GRN frequency for the same stimulus and shifts S50 to the right gradually (not as a step).
- P2. The fast knob also acts on top of the chronic state: g = 1 compensates at least in part for dv = 2 mV (hunger beating
  the diet, as in the flies of May 2019 tested after 18-24 h of starvation).
- P3. w × 0.9 changes S50 more than dv = 1 mV (the whole network is more sensitive than the GRNs alone, X1).
- P4. Already known from M2, not a prediction: with the new knobs the euglycaemic clamp with DILP 4 gives g = −0.5, which in M2
  brings MN9 to 0 Hz with GRNs at 65 Hz. Halving the slope is not enough: the satiety side of the model is steep in itself (the
  PER curve is narrow: from 0 to half maximum between g −0.5 and 0). Reported as a limit.

## Stated limits
InR slope and the days → dv map without numerical calibration until the values from the figures arrive. Bitter × sugar
combinations not tabulated (the app shows them separately).
