# Neuron inventory

`fafb783_core_high.csv` — FlyWire FAFB v783 root IDs used in the checks.

- dataset = FAFB_FlyWire_v783. Do not copy these IDs to BANC v888.
- CB0701 = MN9 (L 720575940618238523, R 720575940660219265).
- DNp01 = Giant Fiber (L 720575940622838154, R 720575940632499757).
- Morphological GRNs do not replace Shiu's sugar list used in the PER check.

`fafb783_gustatory.csv` — sweet, bitter and water GRNs from the FlyWire annotations (Schlegel et al. 2024, column `cell_sub_class`), both sides.

- Sugar = `sugar` + `sugar/low_salt`: 33 on the left, 24 on the right.
- Caution: of the 20 GRNs in Shiu's list (all on the left), in the current annotations 11 are `sugar` or `sugar/low_salt`, 4 `putative_attractive` and 5 `high_salt/heavy_metal`.
