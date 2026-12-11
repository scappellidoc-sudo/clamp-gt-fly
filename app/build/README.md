# App: neuroni del gusto in diretta

`app/index.html` simula nel browser il sottocircuito del gusto (620 neuroni, 33.742 sinapsi di FAFB v783) con il LIF di Shiu et al. 2024 e anima gli spike. Si apre servendo la cartella `app/` (es. `python -m http.server -d app`).

Come è stato costruito, in ordine:

1. `sim_grid.py` — cervello intero, zucchero 0–200 Hz x amaro 0–200 Hz x fame 0/1 (strato H), 2 trial, 1 s. Circa 7 minuti su 4 CPU.
2. `extract.py` — neuroni con almeno uno spike (620) e sinapsi fra loro.
3. `validate.py` — il sottocircuito nel motore numpy contro il cervello intero: rate di MN9 r = 0,998, differenza media 1,4 Hz su 46 condizioni.
4. `build_data.py` — scrive `app/data.json` con posizioni dei somi dalle annotazioni FlyWire. Prima: `curl -L -o app/build/out/ann.tsv https://raw.githubusercontent.com/flyconnectome/flywire_annotations/main/supplemental_files/Supplemental_file1_neuron_annotations.tsv`
5. `val.js` — `node app/build/val.js`: il motore JS (`app/sim.js`) riproduce gli stessi rate di MN9.
