# Experiment 5 · M2: the first clamps on the virtual fly

Draft of 13/12/2026, to be approved before the launch. Context: strategy S2, M1c.

## In one line
We fix glucose (G) and insulin (DILP) in the haemolymph, as in a clamp, and watch how the PER curve shifts.

## Scheme
```
 CLAMP (fixed state)            BATH RULES                      KNOBS (M1)                TEST (1 s)
 G  ──────────────┐                                                                     
                  ├─► DILP = secretion(G)   ──┐                                          
 infused DILP ────┘   (sensitivity K)         ├─► sugar knob g_s ───► sugar GRNs ────────┐
                                              │   (H-insulin: follows DILP;              ├─► MN9 = PER
 AKH = f(G[, DILP]) ──────────────────────────┴─► bitter knob g_b ──► GABA6 ─► bitter GRNs┘
                                                   H-glucose: follows G)
```

## The conditions
Units: multiples of baseline (baseline = fed fly, G = DILP = AKH = 1).
1. **Baseline.** G = 1, DILP = 1. It is the control of B0m and M1.
2. **Euglycaemic hyperinsulinaemic clamp.** G = 1; DILP = 1, 2, 4.
3. **Hyperglycaemic clamp in 6 steps.** G = 1; 1.5; 2; 3; 4; 6. DILP follows secretion:
   DILP(G) = 5 · G² / (G² + K²), with K = 2 (normal; DILP(1) = 1). "Reduced secretion" variant: K = 4.
4. **Positive control: starvation** (M1 reference): DILP = 0.25, AKH = 4.

## From variables to knobs (hypotheses, to be compared)
- **Sugar knob**, g_s = −ln(x) / ln 4, bounded between −0.9 and 1. With x = 0.25 (starvation) g_s = 1, i.e. the M1 value.
  - **H-insulin:** x = DILP. **H-glucose:** x = G.
  - "Insulin resistance" variant: the knob responds at half strength (g_s halved when x > 1).
- **Bitter knob**, g_b = 10 · ln(AKH) / ln 4, bounded between 0 and 10 (AKH = 4 gives g_b = 10, the M1 maximum).
  AKH = 1/G (variant A1) or 1/(G · DILP) (variant A2: insulin suppresses AKH, as glucagon in humans).

## What the hypotheses predict (computed before simulating)
| Condition | g_s with H-insulin | g_s with H-glucose |
| --- | --- | --- |
| Baseline | 0 | 0 |
| Euglycaemic, DILP 2 / 4 | −0.50 / −0.90 | 0 / 0 |
| Hyperglycaemic G 1.5 / 2 / 3 / ≥ 4 (K = 2) | −0.42 / −0.66 / −0.90 / −0.90 | −0.29 / −0.50 / −0.79 / −0.90 |
| Reduced secretion (K = 4), G = 1 / 2 / 3 | +0.88 / 0 / −0.42 | 0 / −0.50 / −0.79 |

- The euglycaemic clamp is the one that distinguishes the two hypotheses: with H-insulin the PER becomes "fed-like" at normal glycaemia, with H-glucose it does not change.
- In all clamps AKH ≤ 1, so the bitter knob stays at 0: the bitter route moves only towards hypoglycaemia or starvation.
- With reduced secretion and H-insulin the fly is "hungry" at normal glycaemia (g_s = 0.88). It is a phenotype to compare with patients.

## Simulation
A single reference table: PER curve (sugar GRNs 25-150 Hz, soft stimulus, 30 trials) for g_s = −0.9; −0.75; −0.5; −0.25; 0; 0.5; 1 (56 jobs). Each condition is then read by interpolation on g_s (S50, MN9 at 65 Hz), and two points are checked with direct simulations (euglycaemic DILP 4; hyperglycaemic G 3).

## And trehalose?
In steady-state clamps trehalose is in equilibrium with G (dT/dt = 0, hence T = G · k_GT / k_TG, with k_TG growing with AKH): it follows G and has no route of its own to the neurons (no known neuronal receptor; H-energy hypothesis off, active only below threshold). For this reason it does not appear as a knob. It is still reported for each condition (computed T), and an explicit null condition is added: **clamped trehalose** (T = 2 or 0.5 with G = 1), for which both hypotheses predict an unchanged PER (prediction P3 of the S2 document). If one day it needs to be distinguished, the glial route will be needed.

## What we do not know (stated now)
- The "more fed than fed" side (g_s < 0) is not calibrated by any data: Inagaki covers only starvation. The slope is extended by symmetry; as a variant, half the slope is used.
- The starvation values (DILP 0.25, AKH 4) are hypotheses, not measurements.
- Thresholds stay in Hz of GRN (conversion to mM open, experiment 4).
