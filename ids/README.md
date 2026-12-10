# Inventario neuroni

`fafb783_core_high.csv` — root ID FlyWire FAFB v783 usati nei controlli.

- dataset = FAFB_FlyWire_v783. Non copiare questi ID su BANC v888.
- CB0701 = MN9 (L 720575940618238523, R 720575940660219265).
- DNp01 = Giant Fiber (L 720575940622838154, R 720575940632499757).
- I GRN morfologici non sostituiscono la lista zucchero di Shiu usata nel controllo PER.

`fafb783_gustatory.csv` — GRN zucchero, amaro e acqua dalle annotazioni FlyWire (Schlegel et al. 2024, colonna `cell_sub_class`), entrambi i lati.

- Zucchero = `sugar` + `sugar/low_salt`: 33 a sinistra, 24 a destra.
- Attenzione: dei 20 GRN della lista di Shiu (tutti a sinistra), nelle annotazioni attuali 11 sono `sugar` o `sugar/low_salt`, 4 `putative_attractive` e 5 `high_salt/heavy_metal`.
