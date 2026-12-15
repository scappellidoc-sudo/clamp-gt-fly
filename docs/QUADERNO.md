# Quaderno di laboratorio

Registro unico di metodi, esperimenti, risultati e decisioni del progetto. Si aggiorna a ogni esperimento, in ordine cronologico, senza riscrivere le voci passate: le correzioni si aggiungono come nuove voci che rimandano a quella corretta.

Ogni voce dice: domanda, metodo, risultato, conclusione, e dove sta la prova (commit, run di Actions, file).

## 1. Obiettivo e ipotesi

**Obiettivo a lungo termine.** Un modello in silico che leghi lo stato metabolico (glucosio G, trealosio T, fruttosio F, insulina/DILP) al comportamento della drosophila, costruito sul connettoma, su cui far girare in futuro dati di pazienti (CGM, clamp, pompa, pasti misti).

**Ipotesi di lavoro.** Lo stato metabolico agisce sul cervello attraverso pochi gruppi di neuroni sensori di nutrienti (DH44, CN/CRZ, Hugin, IPC). Se si modula la loro attività su un modello LIF dell'intero cervello, i circuiti comportamentali a valle (per primo il riflesso di estensione della proboscide, PER) cambiano nella direzione nota dalla letteratura: fame aumenta la risposta allo zucchero, sazietà la riduce.

**Piano.** Quattro moduli: M1 fisiologia lenta, M2 accoppiamento stato-neuroni, M3 rete LIF, M4 lettura comportamentale. Benchmark B0-B4 e traguardi 0-4 nel [documento di piano](https://claude.ai/artifact/YVYEvnsj6mpXC4PmtFh7ae).

**Ipotesi riformulata dopo X1 e X1b (2026-12-11).** È caduta solo la versione sinaptica dell'ipotesi: i sensori di nutrienti (Hugin, DH44, CN, IPC) non raggiungono il PER con le loro poche sinapsi chimiche. Resta in piedi la versione peptidergica:
1. lo stato è letto dai neuroni neuroendocrini, che sono nel connettoma;
2. la loro attività determina il rilascio di peptidi e ormoni, che il connettoma non contiene;
3. i peptidi cambiano il guadagno o la soglia dei neuroni che esprimono il recettore;
4. il circuito del connettoma trasforma questo cambiamento in comportamento.

Il braccio C di X1 è la versione "imposta a mano" del punto 3. (Aggiornamento dopo E9: nel modello attuale il punto 2 è circolare, perché l'attività dei produttori è quella imposta.) Il prossimo passo è ricavarlo da 1 e 2: rilascio proporzionale all'attività simulata dei sensori, bersagli dati dall'espressione dei recettori per tipo cellulare. La copertura degli atlanti trascrittomici incrociabili con FlyWire è ancora da verificare. Limiti: un solo comportamento (PER, arco di 2-3 sinapsi) e solo gli Hugin della ghiandola ad anello.

## 2. Metodi (stato attuale)

### 2.1 Connettoma
- FlyWire FAFB v783: 138.639 neuroni, 15.091.983 connessioni pesate per numero di sinapsi con segno del neurotrasmettitore (file di Shiu et al. 2024).
- BANC v888 (Harvard Dataverse, doi:10.7910/DVN/7WTH1N) usato finora solo per un controllo anatomico, non per simulare.

### 2.2 Modello di rete (M3)
- LIF di Shiu et al. 2024, Nature (PMID 39358519), stessi parametri: v_0 = v_rst = −52 mV, v_th = −45 mV, τ_m = 20 ms, τ_syn = 5 ms, refrattario 2,2 ms, ritardo 1,8 ms, dt = 0,1 ms, w_syn = 0,275 mV per sinapsi, ingresso di Poisson con peso 250 × w_syn.
- Implementazione propria (`flystate/engine.py`): integrazione lineare esatta, ingresso scartato nei neuroni refrattari come fa Brian2, trial vettorizzati in batch, versione event-sparse (`run`) e densa di riferimento (`run_dense`).

### 2.3 Accoppiamento stato-neuroni (M2)
- `coupling.yaml`: per ogni gruppo una funzione di Hill h = xⁿ/(Kⁿ + xⁿ) della variabile metabolica, che agisce come corrente di Poisson (drive, Hz), spostamento di soglia (mV) o guadagno delle sinapsi in uscita. Ogni regola porta la sua fonte bibliografica e un livello di confidenza.
- Regole v0.3: DH44, CN (CRZ, "da verificare"), Hugin (drive fino a 50 Hz), IPC (disattivata).
- **Non ancora usato in nessun esperimento.**

### 2.4 Protocollo sperimentale (v0.3)
- Clamp: lo stato è tenuto costante durante il trial.
- 200 ms di solo stato prima dello stimolo, poi stimolo sensoriale per 1000 ms.
- Stimolo: Poisson sui neuroni gustativi a 0, 10, 25, 50, 100, 200 Hz.
- Lettura: rate di MN9 (motoneurone della proboscide, sinistro e destro), latenza, probabilità di risposta (≥ 20 Hz).
- 30 trial per condizione, semi derivati dal nome della condizione (zlib.crc32), quindi riproducibili.

### 2.5 Statistica
- Confronti tra condizioni: t di Welch su rate di MN9 per trial.
- Accordo su tutto il cervello: correlazione di Pearson dei rate per neurone, sui neuroni attivi.
- Potenza: differenza minima rilevabile MDD = 2,8 × sd × √(2/n) (α 0,05, potenza 80%).

### 2.6 Infrastruttura e riproducibilità
- Codice nel pacchetto `flystate`, configurazioni in `configs/*.yaml`, test in `tests/` (10 test, girano a ogni push).
- Sweep su GitHub Actions (`.github/workflows/sweep.yml`): matrice di job da 4 vCPU, rapporto finale generato dal codice.
- Ogni risultato è legato a un commit e a un run.
- Due motori con la stessa interfaccia (`engine.make_network`): `numpy`, sparso, per CPU e Actions; `torch`, denso, per GPU (Colab o Kaggle). Nei config si sceglie con `backend:`.

## 3. Registro degli esperimenti

### E1 · 2026-12-08 · Il motore riproduce Brian2 su reti piccole?
- **Domanda.** La nostra implementazione dà gli stessi spike del codice Brian2 di Shiu?
- **Metodo.** Reti di prova con ingresso deterministico, confronto spike per spike (`tests/test_engine.py`).
- **Risultato.** Prima versione circa 20% più attiva di Brian2. Causa: Brian2 ignora l'ingresso ai neuroni refrattari e il periodo refrattario dura 21 passi. Dopo la correzione gli spike coincidono uno per uno; la versione sparsa coincide con quella densa.
- **Conclusione.** Implementazione corretta a livello di singolo spike.
- **Prova.** commit 7eca343; test `test_engine.py`.

### E2 · 2026-12-08 · B0: PER senza stato (10 semi)
- **Domanda.** Stimolando i 20 GRN zucchero della lista di Shiu, MN9 risponde con una curva dose-risposta, come nel paper?
- **Metodo.** Sweep 0-200 Hz, 10 trial per intensità.
- **Risultato.** Curva monotona con soglia fra 25 e 50 Hz.
- **Conclusione.** B0 superato in forma preliminare.
- **Prova.** commit 9cd8497; `benchmarks/b0_per_summary.csv`.

### E3 · 2026-12-08 · T0: blindatura del traguardo 0
- **Domanda.** (a) Il motore è equivalente a Brian2 sul cervello intero? (b) Quanti trial servono? (c) Il pre-stimolo di 200 ms crea artefatti? (d) Quanto conta il peso sinaptico? (e) Lista di Shiu e GRN annotati sono equivalenti?
- **Metodo.** 7 varianti (base, w_syn ±20%, pre-stimolo 200 ms, GRN annotati sinistri/destri/entrambi) × 6 intensità × 30 trial, più 6 × 30 trial col codice Brian2 originale. 1.440 trial.
- **Risultato.**
  - (a) MN9: nessuna differenza significativa su 12 confronti (p minimo 0,05, atteso per caso). Cervello intero: r = 0,9995-0,9998 fra 50 e 200 Hz, stessi neuroni attivi (395 su 395 a 100 Hz).
  - Curva base (MN9 sx / dx, Hz): 0-25 Hz ≈ 0; 50 Hz 10,4 / 12,7; 100 Hz 48,8 / 60,6; 200 Hz 63,1 / 88,8.
  - (b) Con 30 trial si rileva una differenza di circa 4 Hz; per 5 Hz ne bastano 18-23.
  - (c) Nessun artefatto (p da 0,26 a 0,87).
  - (d) Molto sensibile: −20% porta MN9 a 100 Hz da 49 a 16 Hz e lo spegne a 50 Hz; +20% porta 50 Hz da 10 a 34 Hz.
  - (e) Solo 11 dei 20 GRN di Shiu sono annotati zucchero oggi. I 33 GRN zucchero annotati a sinistra danno più risposta; i 24 a destra quasi nessuna (4,6 / 2,4 Hz a 200 Hz).
- **Conclusione.** Piattaforma equivalente a quella pubblicata; si possono leggere solo effetti relativi (stato contro controllo); zona utile 50-100 Hz.
- **Prova.** run [48122317598](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48122317598); commit 37d3ad1, df3f0f4; `benchmarks/t0_report.md`, `benchmarks/t0_summary.csv`.

### E4 · 2026-12-09 · Il lato destro in FAFB è biologia o ricostruzione?
- **Domanda.** Perché i GRN zucchero destri non attivano MN9?
- **Metodo.** Sinapsi in uscita per neurone, per classe sensoriale e per lato, da annotazioni FlyWire e grafo v783.
- **Risultato.** Tutte le classi gustative del nervo labiale a destra hanno 40-75% di sinapsi in meno (zucchero 250 / 169, acqua 204 / 48, amaro 158 / 86). Olfattivi, meccanosensoriali e igrosensoriali sono simmetrici.
- **Conclusione.** Deficit confinato al nervo labiale destro: sospetta ricostruzione incompleta, da verificare su un secondo cervello.
- **Prova.** commit bd775f3; `benchmarks/t0_report.md`.

### E5 · 2026-12-09 · Controllo su un secondo cervello (BANC)
- **Domanda.** In BANC si vede la stessa asimmetria?
- **Metodo.** Metadati ed edgelist BANC v888 scaricati in Actions; confronto sinistra/destra di cavo, proofreading e sinapsi in uscita dei neuroni del labello e delle zampe (`experiments/banc_side_check.py`).
- **Risultato.** In BANC è troncato il lato sinistro: GRN delle setole cavo 155 / 293 µm, sinapsi in uscita 24 / 129; colpiti anche i tattili; LB3b 17 / 123 sinapsi. GRN delle zampe simmetrici.
- **Conclusione.** Il deficit cambia lato da un animale all'altro e riguarda solo il labello: è un limite della ricostruzione, non biologia. Lato buono: sinistro in FAFB, destro in BANC.
- **Prova.** commit a1ef512 → 921459f; workflow `explore.yml`; `benchmarks/t0_report.md`.

### E6 · 2026-12-10 · Il motore PyTorch (per GPU) è lo stesso modello?
- **Domanda.** Il nuovo motore in PyTorch (`flystate/engine_torch.py`), pensato per girare su GPU, dà gli stessi risultati del motore NumPy e di Brian2? La singola precisione basta?
- **Metodo.**
  - Rete casuale di 300 neuroni con stimolo, spinta tonica, soglie e guadagni diversi per neurone, ingresso di Poisson estratto con lo stesso generatore NumPy: confronto spike per spike con `run_dense` (`tests/test_engine_torch.py`, in CI a ogni push).
  - Cervello intero, protocollo B0 (20 GRN di Shiu, 1000 ms), 0/25/50/100/200 Hz, 30 trial per condizione: NumPy, PyTorch float32, PyTorch float64 (generatore casuale di torch, quindi trial diversi) e Brian2 originale. Config `configs/e6_torch.yaml`, PyTorch su CPU in GitHub Actions.
- **Risultato.**
  - Rete piccola: spike identici uno per uno, anche con neuroni silenziati e stimolo ritardato.
  - Cervello intero, MN9: nessuna differenza significativa fra PyTorch e NumPy (float32: p da 0,16 a 0,56; float64: p da 0,06 a 0,87). PyTorch float32 a 100 Hz: 47,6 / 62,2 Hz contro NumPy 48,8 / 60,6 e Brian2 47,5 / 61,9.
  - Tutto il cervello: r da 0,9994 a 0,9998 fra 50 e 200 Hz, con un numero di neuroni attivi simile (100 Hz: 388 contro 395).
  - A 25 Hz r = 0,998 ma meno neuroni attivi (67 contro 89 di NumPy e 90 di Brian2): sono neuroni con rate quasi nulli, quindi eventi rari. Da ricontrollare con più trial sulla GPU.
  - float32 e float64 non si distinguono.
  - Tempi su CPU: PyTorch è circa 12 volte più lento del motore NumPy sparso (12,5 contro 1,1 s per trial), come atteso. Aggiorna ogni neurone a ogni passo, cosa che conviene solo su GPU.
- **Conclusione.** Il motore PyTorch è lo stesso modello, verificato per costruzione su rete piccola e statisticamente sul cervello intero. Basta la singola precisione. Manca la misura dei tempi su GPU.
- **Prova.** commit 8b55ee9; run [48578270049](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48578270049); test in CI run 48578287797. Per la GPU: `notebooks/gpu_e6.ipynb` (Colab o Kaggle), che esegue `experiments/gpu_check.py`.

### E7 · 2026-12-10 · Il motore PyTorch su una GPU vera (Tesla T4, Colab)
- **Domanda.** Su GPU il motore resta lo stesso modello? Quanto è veloce?
- **Metodo.** `notebooks/gpu_e6.ipynb` su Colab, lanciato da Simone (Tesla T4, torch 2.14.1). Rete piccola con generatore NumPy; cervello intero B0, 30 trial per intensità, float32, generatore torch, confronto con la base NumPy di T0; tempi a 100 Hz con batch di 10, 30, 100 trial.
- **Risultato.**
  - Rete piccola: 9.433 spike su 9.433 identici al motore NumPy, anche su GPU.
  - Cervello intero, MN9: nessuna differenza dalla base (p da 0,12 a 0,94). A 100 Hz 46,8 / 61,6 Hz contro 48,8 / 60,6.
  - Tempi per trial di 1 s: 1,97 s (batch 10), 1,28 s (batch 30), 1,04 s (batch 100). Il motore NumPy sparso su un runner di Actions impiega 1,07 s.
- **Conclusione.** Correttezza confermata anche su GPU. Velocità: così com'è, una T4 vale quanto un singolo job di Actions, e Actions ne fa girare 20 in parallelo gratis. Oggi la GPU non conviene per gli sweep. Il collo di bottiglia è l'aggiornamento denso di tutti i 138.639 neuroni per ogni trial a ogni passo (circa 10 ms per passo con 100 trial) più il costo fisso per passo (circa 2 ms con 10 trial).
- **Prova.** `benchmarks/e6_gpu/` (report, tempi, trial).

### E8 · 2026-12-10 · Pre-analisi: quanto sono collegati al PER i neuroni che sentono lo stato?
- **Domanda.** I neuroni sensori dello stato metabolico (Hugin, DH44, CN, IPC) possono influenzare MN9 attraverso le sinapsi del connettoma?
- **Metodo.** Distanza minima (in passi sinaptici) da ciascun neurone a MN9 e sinapsi chimiche in uscita, su FAFB v783.
- **Risultato.** Distanza 2-3 passi, come i GRN. Ma le sinapsi in uscita sono pochissime (mediana: Hugin 3, IPC 8, DH44 10, CN 44, contro 172 dei GRN zucchero). Le sinapsi verso i neuroni a 1-2 passi da MN9 hanno segno netto eccitatorio, anche per Hugin.
- **Conclusione.** Questi neuroni agiscono soprattutto con peptidi e ormoni, che il connettoma non rappresenta. La sola via sinaptica dovrebbe dare effetti piccoli o di segno sbagliato. Questo orienta il disegno di X1 (`docs/esperimento_1.md`): confrontare la via sinaptica con quella neuromodulatoria.
- **Prova.** Analisi in sessione sul grafo v783; tabella in `docs/esperimento_1.md`.

### X1 · 2026-12-10 · Esperimento 1: la fame cambia il PER? Per quale via?
- **Disegno.** `docs/esperimento_1.md`, approvato da Simone con tutti i bracci (A controllo, B via rete, C via neuromodulazione, D dissociazioni e calibrazione). Previsioni P1-P4 scritte prima dei dati.
- **Metodo.** Config `configs/x1_hunger.yaml`: 45 condizioni, 90 job, 2.700 trial; regole degli strati H e B_h in `coupling.yaml`. Lettura primaria: media di MN9 sinistro e destro per trial.
- **Nota di trasparenza.** Prima del lancio ho fatto una prova del codice con 4 trial su 5 condizioni. Ha solo confermato che il braccio C agisce come costruito; non è un risultato.
- **Risultato** (MN9 in Hz, media; Δ fra h = 1 e h = 0; 30 trial).
  - **B, via rete.** Zucchero 50 Hz: da 32,0 a 29,6 (Δ −2,4, p 0,046). Zucchero 100 Hz: Δ +0,1 (p 0,89). Miscele: Δ fra −1,6 e +1,2. Tutti gli effetti sono sotto la soglia di rilevabilità (4 Hz) e, dove appena significativi, di segno opposto all'atteso: la sazietà aumenta di poco il PER. Lo stato cambia l'attività di 109 neuroni (più di 1 Hz), soprattutto i sensori stessi, ma non arriva a MN9.
  - **C, neuromodulazione.** Zucchero 50 Hz: 30,4 → 40,8 → 49,3 → 51,1 → 52,0 lungo h = 0 … 1 (Δ +21,6, p < 0,001), con saturazione da h = 0,5. Zucchero 100 Hz: Δ +9,6. Miscela zucchero 100 + amaro 100 Hz: da 8,0 a 49,9 (Δ +41,8). Cambiano 296 neuroni.
  - **D, dissociazione.** Con solo zucchero la componente zucchero spiega l'effetto (+17,9 a 50 Hz); la componente amaro non agisce senza amaro (+0,3). Nella miscela 100 + 100 Hz le due componenti contribuiscono quasi in parti uguali e si sommano (+23,4 e +22,6 contro +41,8 insieme).
  - **D, calibrazione.** L'effetto della fame a zucchero 50 Hz è +7,6 con w_syn −20%, +21,6 col valore nominale, +11,0 con +20%. La direzione è sempre la stessa, l'ampiezza cambia di quasi tre volte.
- **Previsioni.**
  - P1 (C monotono, almeno 4 Hz a h = 1): **confermata**, ma è per costruzione.
  - P2 (l'amaro perde efficacia solo ad h ≥ 0,75): **non confermata**. Il rapporto miscela/zucchero (100 + 50 Hz) cresce gradualmente: 0,59; 0,70; 0,78; 0,83; 0,87. L'aumento del guadagno dello zucchero basta da solo a vincere parte dell'amaro, quindi i due tempi imposti ai neuroni gustativi non si leggono su MN9.
  - P3 (B sotto soglia o di segno sbagliato): **confermata**, entrambe le cose.
  - P4 (effetto confrontabile con l'incertezza di w_syn): **confermata per l'ampiezza**. Gli effetti di stato vanno riportati come direzione e ordine, non come valori in Hz.
- **Conclusione.** Nel modello la sola rete sinaptica del connettoma non porta la fame al PER: i sensori di nutrienti cambiano stato ma le loro poche sinapsi non raggiungono il circuito motore. La fame funziona solo se entra come neuromodulazione sui neuroni gustativi, cioè fuori dal connettoma. Per il progetto vuol dire che lo strato M2 deve essere neuromodulatorio, e che parametri come gmax e K vanno calibrati su dati comportamentali (curve di PER di mosche sazie e digiune), non scelti.
- **Prova.** commit 1e36d18 e seguenti; run [48600848130](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48600848130); `benchmarks/x1_report.md`.

### X1b · 2026-12-11 · Rete e neuromodulazione interagiscono?
- **Domanda** (di Simone). In X1 la via rete (B) e la neuromodulazione (C) sono state provate solo separatamente. La rete conta quando la neuromodulazione è attiva?
- **Metodo.** Disegno fattoriale per ogni livello di fame: nessuna via (A), solo rete (B), solo neuromodulazione (C), entrambe (E). Zucchero 50 e 100 Hz, da solo o con amaro 50 Hz, 30 trial. Interazione = (E − C) − (B − A). Config `configs/x1b_interazione.yaml`. A, B e C hanno gli stessi nomi e quindi gli stessi semi di X1: riproducono X1 identici (controllo di determinismo, non una replica indipendente).
- **Risultato.**
  - Interazione sempre piccola: fra −4,8 e +0,6 Hz, quasi sempre sotto 2 Hz in valore assoluto. Due p sotto 0,05 su 20 confronti (h = 0,25 con zucchero 50 Hz: −4,8 Hz, p 0,028; h = 0 con miscela 50 + 50 Hz: −0,8 Hz su rate di circa 2 Hz, p 0,020), cioè quanti se ne aspettano per caso.
  - Con zucchero 50 Hz la curva di E coincide con quella di C: 30,4 / 38,1 / 49,4 / 50,8 / 52,0 contro 30,4 / 40,8 / 49,3 / 51,1 / 52,0.
  - Correzione a X1: a h = 0, E e B sono la stessa condizione (neuromodulazione nulla) con semi diversi, e danno 30,4 e 32,0 Hz. La differenza B − A di X1 (+3 Hz a h = 0, −2,4 Hz fra h = 1 e h = 0, p 0,046) è quindi dello stesso ordine del rumore fra due ripetizioni: non va letta come effetto.
- **Conclusione.** Nessuna interazione rilevabile: la via rete non aggiunge nulla anche quando la neuromodulazione è attiva. Con 30 trial il contrasto di interazione esclude effetti oltre circa 5 Hz (2,8 × sd × √(4/30), sd ≈ 5 Hz). Rafforza la conclusione di X1: nel modello la fame arriva al PER solo per via neuromodulatoria.
- **Prova.** commit c65d756; run [48864221713](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48864221713); `benchmarks/x1b_report.md`.

### E9 · 2026-12-11 · X2, passo 0: fattibilità della via peptidergica
- **Nota del 12/12.** La conclusione "dalla rete non arriva nulla ai produttori" vale per i sensori di sazietà scelti, non in generale: vedi E10.
- **Domanda.** Si può derivare la modulazione della fame da sensori → peptidi → recettori con i dati che abbiamo?
- **Metodo.** Testo completo di Inagaki 2014; ingressi dei GRN per neurotrasmettitore e contatti dei produttori di peptidi in FlyWire v783 (annotazioni Schlegel 2024); simulazione di 5 prove per condizione con sola sazietà, solo amaro, solo zucchero. Dettaglio in `docs/x2_passo0.md`.
- **Risultato.**
  - Meccanismo in letteratura: zucchero ↑ via dNPF → dopamina → DopEcR sui GRN zucchero (prime ore); amaro ↓ via AKH → sNPF delle LNC → sNPFR su neuroni GABA → inibizione dei GRN amaro (dopo circa 24 ore).
  - Connettoma: i GRN zucchero ricevono pochissime sinapsi dopaminergiche (0,3%); i GRN amaro ricevono il 72% degli ingressi da neuroni GABA, soprattutto tre coppie (CB0159, CB0860, CB0211). I produttori di peptidi (LNC CRZ/sNPF, NPFL1-I, lNSC) non hanno sinapsi su questi bersagli.
  - Simulazione: accendere i sensori di sazietà non attiva nessun altro neurone; i neuroni GABA dei GRN amaro si accendono con l'amaro (47,5 Hz), i dopaminergici CB0573 con lo zucchero (51,9 Hz).
- **Conclusione.** Nel modello attuale (muto senza ingressi) l'attività dei produttori è quella imposta: la fase "dalla rete ai peptidi" sarebbe circolare. Resta un test non banale: far agire l'sNPF sui neuroni GABA del connettoma invece che sui GRN amaro.
- **Correzione.** Avevo attribuito l'aumento dello zucchero all'sNPF e la riduzione dell'amaro alla tachichinina. È sbagliato (vedi sopra). Corretti `coupling.yaml` e la pagina illustrata; i risultati di X1 restano validi come direzione.
- **Prova.** `docs/x2_passo0.md`; analisi in sessione su FlyWire v783.

### X2r · 2026-12-12 · Il freno GABA del connettoma riproduce la perdita di sensibilità all'amaro?
- **Disegno.** `docs/esperimento_2.md`, scelto da Simone dopo il passo 0. Previsioni Q1-Q5 scritte prima del lancio.
- **Emendamento prima del lancio.** Nel modello di Shiu i neuroni stimolati sparano a ogni evento di Poisson (68,75 mV, nessun periodo refrattario), quindi l'inibizione sui GRN amaro stimolati non può agire. Aggiunto uno stimolo amaro "morbido" (4 mV per evento, refrattarietà normale) come seconda famiglia di bracci. Nuova opzione `weight_mv` di `Stimulus` in entrambi i motori; i test di equivalenza con Brian2 passano invariati. Una prova pilota da 6 prove aveva già indicato la direzione: Q1, Q2 e Q5 non sono del tutto cieche.
- **Metodo.** Config `configs/x2_gaba.yaml`, generata da `experiments/make_x2_config.py` (bersagli casuali con seme fisso fra 1.038 neuroni GABA centrali con uscita simile). 114 job, 3.420 prove, 30 per condizione.
- **Risultato** (MN9 in Hz, media dei due lati; zucchero 100 Hz sempre).
  - **Stimolo standard, amaro 100 Hz.** G3 (guadagno dei 6 GABA fino a ×4): da 8,2 a 12,2 a fame 1 (+4,0, p < 0,001). I GRN amaro restano a 99 Hz: l'effetto passa dalle altre uscite dei neuroni GABA. Le 5 scelte casuali: da −1,9 a +0,2. Riferimento X1 (guadagno ridotto direttamente sui GRN amaro): +22,4.
  - **Stimolo morbido, amaro 200 Hz.** G3: da 28,1 a 43,2 (+15,1, p < 0,001), con salita graduale lungo la fame (29,8; 33,9; 41,4; 43,2). I GRN amaro scendono da 65,8 a 55,7 Hz. Le 5 scelte casuali: da −2,1 a +2,4, GRN amaro invariati. Con amaro morbido a 100 Hz l'effetto è piccolo (+1,1): conta di più quando l'amaro è forte, perché i neuroni GABA sono più attivi.
  - **Solo zucchero.** G3 non cambia MN9 (−0,1 standard, +1,0 morbido).
  - **Lesione** (modello completo contro modello senza sNPFR, fame 1). Standard 100 + 100 Hz: +3,7 (p 0,006). Morbido 100 + 200 Hz: +7,5 (p < 0,001), e senza sNPFR i GRN amaro tornano a 66 Hz. Solo zucchero: −1,3 e +2,0.
  - **Variante a soglia (T).** Abbassare di 3 mV la soglia dei 6 neuroni GABA non ha effetto (da −1,1 a −0,2): conta la forza delle loro sinapsi in uscita, non la loro eccitabilità.
  - Due scelte casuali (R3, R4) riducono MN9 di circa 2 Hz anche con solo zucchero (p 0,02-0,03): effetti aspecifici piccoli dell'inibizione aggiunta a caso.
- **Previsioni.**
  - Q1 (effetto ≥ 4 Hz e GRN amaro più bassi): standard al limite per MN9 (+4,0) e smentita per i GRN amaro, come atteso dal limite del modello; **confermata** con lo stimolo morbido (+15,1, GRN amaro −10 Hz).
  - Q2 (nessun effetto con solo zucchero): **confermata** in entrambe le famiglie.
  - Q3 (i bersagli veri battono tutte le scelte casuali): **confermata** in entrambe (+4,0 contro al massimo +0,2; +15,1 contro al massimo +2,4).
  - Q4 (lesione ≥ 4 Hz con l'amaro, < 4 Hz senza): standard non raggiunta (+3,7, significativa); **confermata** con lo stimolo morbido (+7,5).
  - Q5 (GRN amaro più bassi solo con lo stimolo morbido): **confermata**.
- **Conclusione.** Nel connettoma esiste un freno GABA specifico per l'amaro: 6 neuroni che ricevono dai GRN amaro e li inibiscono. Potenziarne le uscite, come farebbe l'sNPF secondo Inagaki 2014, riduce l'effetto dell'amaro sul PER senza toccare lo zucchero, e 5 insiemi di neuroni GABA presi a caso non lo fanno. È la prima parte del modello in cui il connettoma decide dove e quanto arriva un segnale di stato che noi diffondiamo in modo generico. Però funziona pienamente solo se i GRN stimolati possono essere inibiti, cosa che lo stimolo standard di Shiu impedisce. Per gli esperimenti di stato lo stimolo standard è quindi inadatto, e lo stimolo morbido va validato da solo (curva B0, confronto col paper) prima di diventare quello di riferimento.
- **Limiti.** Stimolo morbido solo sull'amaro (lo zucchero resta standard, e anche i GRN zucchero ricevono il 71% degli ingressi da neuroni GABA, finora ignorati). Segno ed entità dell'azione di sNPFR sui neuroni GABA sono ipotesi. 4 mV per evento scelti senza calibrazione.
- **Prova.** commit aeb341d (disegno), b865994 e seguenti; run [48951946003](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48951946003); `benchmarks/x2_report.md`.

### C1 · 2026-12-12 · Calibrazione dello stimolo morbido
- **Domanda.** Quanti mV per evento deve valere lo stimolo morbido (finora 4, a occhio)? Richiesta di Simone: serve a tutto il progetto per far agire la modulazione sui neuroni stimolati.
- **Disegno.** `docs/esperimento_3.md`, scritto prima delle simulazioni principali. Lo stimolo morbido rappresenta la corrente del recettore; al limite w → 0 è una corrente continua. Pesi confrontati a parità di frequenza dei GRN (Shiu definisce lo stimolo come frequenza del GRN). Regola: R1, senza modulazione MN9 entro 4 Hz dallo standard (S50, S100); R2, effetti dell'inibizione entro ±20% del limite (w = 0,25 mV); scegliere il w più grande che rispetta entrambe, altrimenti il più piccolo provato.
- **Metodo.** Fase A (locale): curva ingresso → uscita dei GRN zucchero e amaro sinistri per w = 0,25; 0,5; 1; 2; 4; 6; 8 mV (`experiments/calib_transfer.py`, `benchmarks/calib/transfer.csv`); per ogni w la λ che dà 50 e 100 Hz. Fase B: 8 pesi (standard compreso) × 8 condizioni × 30 prove, zucchero e amaro morbidi con lo stesso w (`configs/c1_calibrazione.yaml`, `experiments/report_calib.py`).
- **Risultato** (zucchero 100 Hz salvo dove detto, Δ in Hz, tutte p < 0,001 salvo dove detto).
  - **Parità raggiunta:** GRN a 49,4–51,0 Hz e 99,5–102,8 Hz per tutti i pesi.
  - **R2, convergenza:** a 0,5 mV tutti gli effetti sono entro il 10% del limite. A 1 mV ne esce uno (0,78); a 4 mV gli effetti su MN9 con amaro forte sono il 73% del limite (G3 con amaro 100: +16,0 contro +21,9). Lo standard ne mostra il 1-45%.
  - **R1, equivalenza:** passa a S100 per tutti i pesi (Δ da −3,2 a +0,6), ma fallisce a S50 per tutti i pesi morbidi tranne 6 mV (da −3,7 a −13,9; con 0,25 mV MN9 16,1 contro 30,0). Il calo cresce al diminuire di w. Ipotesi: a parità di frequenza, i treni di spike morbidi sono più regolari di quelli di Poisson, e vicino alla soglia del PER conta la variabilità. Non è eliminabile scegliendo w.
  - **Effetti dell'inibizione al limite (0,25 mV), che lo standard non vede:** G3 (sNPF sui 6 GABA, fame 1) +21,9 su MN9 con amaro 100 e GRN amaro −19,6 Hz (standard: +5,5 e −0,2); silenziare i 6 GABA alza i GRN amaro di 9,6 Hz e abbassa MN9 di 5,0; silenziare i 18 inibitori dei GRN zucchero alza i GRN zucchero di 16,6 Hz e MN9 di 10,0 (standard: +0,3 e +2,0).
  - **Controllo con Chu et al. 2014:** l'amaro non riduce l'uscita dei GRN zucchero in nessun peso (da −0,4 a +0,4 Hz). Nel connettoma gli inibitori dei GRN zucchero sono quasi tutti diversi da quelli dei GRN amaro (1 su 18 in comune) e non sono accesi dall'amaro. Il modello riproduce il freno GABA sui GRN zucchero (Chu: GABA_B espande la gamma dinamica), non l'inibizione incrociata dall'amaro.
- **Scelta.** Nessun peso rispetta R1 e R2 insieme, quindi per regola **w = 0,25 mV**. 0,5 mV darebbe gli stessi effetti entro il 10%, quindi la scelta è robusta. R1 fallisce solo a zucchero 50 Hz e per tutti i pesi morbidi: con lo stimolo morbido la curva del PER si sposta a destra nella parte bassa, e la curva B0 va rifatta con esso.
- **Conseguenze per X2r.** Con 4 mV gli effetti erano sottostimati di circa il 20-30%: le conclusioni restano, l'ampiezza era conservativa.
- **Prova.** commit a4f3a9e; run [49005995164](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49005995164); `benchmarks/c1_report.md`.

### E10 · 2026-12-12 · La rete può accendere i produttori di peptide?
- **Domanda.** Richiesta di Simone, per non trascurare nulla: al passo 0 (E9), accendere i sensori di sazietà non attivava nessun altro neurone. Esiste un'altra via con cui la rete accende i produttori di peptide?
- **Disegno.** `docs/esperimento_3.md` (E10a-d), criteri fissati prima. Esplorativa.
- **Metodo.** E10a: ingressi sinaptici delle 80 cellule neurosecretorie annotate più i 2 NPFL1-I (`experiments/explore_inputs.py`, `benchmarks/explore/inputs.md`). E10b-d: 39 gruppi di ingresso (23 sensoriali per classe e sottoclasse, più 16 tipi presinaptici principali dei produttori; `ids/fafb783_explore.csv`), attivati bilateralmente a 100 Hz con lo stimolo standard, senza e con attività di fondo (Poisson 200 Hz × 1 mV su ogni neurone: mediana circa 3 Hz, 72% dei neuroni attivi). 20 prove da 0,7 s, lettura sugli ultimi 500 ms, 79 job (`configs/e10_esplorativa.yaml`, `experiments/report_explore.py`).
- **Risultato.**
  - **Connettoma.** CRZ (le LNC che fanno sNPF), Hugin e le lNSC ricevono il 31-62% delle sinapsi da neuroni ascendenti, che portano segnali dal corpo attraverso il cordone ventrale. DH44, IPC, DH31 e NPFL1-I ricevono soprattutto da neuroni centrali. Quasi tutti i gruppi hanno un tipo presinaptico con abbastanza sinapsi da accenderli da solo; ITP non ha ingressi nel modello.
  - **Sufficienza (E10c).** 14 dei 16 tipi presinaptici accendono il loro bersaglio anche senza fondo: per esempio CB3500 → DH44 27,7 Hz, CB4242 → CAPA 66,6, AN_multi_74 → Hugin 23,8, pC1d → NPFL1-I 10,2, CB0991 → IPC 9,2, AN_GNG_SAD_28 → CRZ 5,0.
  - **Sensi (E10b, senza fondo).** I GRN dello zucchero e dell'acqua del labello non accendono nessun produttore. Li accendono: i neuroni ascendenti tutti insieme (CRZ 12,3, Hugin 21,4, NPFL1-I 16,1, lNSC 2,9 Hz); i meccanosensoriali non classificati (CAPA 59,4, CRZ 12,5); i sensoriali "unknown" (DMS 9,6, DH44 3,8); olfatto, termo e igrosensazione solo i NPFL1-I (3-8 Hz).
  - **Con il fondo (E10d).** I produttori hanno un'attività spontanea (NPFL1-I 33,8 Hz, DH44 14,8, Hugin 14,3, CRZ 6,9, IPC 5,3). 53 effetti passano il criterio (|Δ| ≥ 1 Hz, Bonferroni su 429 confronti): soprattutto ascendenti (CRZ +14, Hugin +27, lNSC +18, NPFL1-I +11, IPC −5), sensoriali "unknown" (DH44 +39, DMS +28), faringei (DH44 +6, DMS +9), amaro (DMS +10, DH44 −4). Lo zucchero del labello resta senza effetto anche con il fondo (|Δ| ≤ 1 Hz ovunque).
- **Conclusione.** La conclusione del passo 0 va corretta: era vera per i sensori di sazietà che avevamo scelto, non in generale. Nel connettoma esistono vie che accendono i produttori di peptide, ma non partono dal gusto dello zucchero sul labello. Partono soprattutto dal corpo (neuroni ascendenti, compresi quelli che arrivano alle LNC dell'sNPF), dalla faringe e da sensori interni non classificati. In un modello del solo cervello queste vie sono mute finché non le alimentiamo. Quindi lo stato metabolico può entrare nel modello come attività di neuroni ascendenti o faringei, oltre che imponendo i livelli dei peptidi; per farlo serve sapere quali ascendenti portano informazioni sui nutrienti, ed è una domanda di letteratura e di dati del cordone ventrale (BANC lo include).
- **Limiti.** Attivare 1.736 ascendenti insieme non è fisiologico. Le classi sensoriali "unknown" e "mechanosensory" senza sottoclasse sono eterogenee. Stimolo standard per gli ingressi. Il fondo è una scelta (200 Hz × 1 mV), non calibrata su registrazioni.
- **Prova.** commit b7ca4e0; run [49006764071](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49006764071); `benchmarks/e10_report.md`, `benchmarks/explore/inputs.md`.

### B0m · 2026-12-12 · Curva base del PER con lo stimolo morbido calibrato
- **Domanda.** Come cambia la curva base del PER passando dallo stimolo standard di Shiu a quello morbido a 0,25 mV (C1)?
- **Metodo.** GRN zucchero sinistri a 10, 25, 35, 50, 60, 75, 100 e 150 Hz di uscita, standard (λ = frequenza) e morbido (λ dalla curva di `benchmarks/calib/transfer.csv`, da 1.190 a 7.446 Hz); 30 prove da 1,2 s, lettura sugli ultimi 1000 ms (`configs/b0_morbido.yaml`, `experiments/report_b0soft.py`). 150 Hz è il massimo raggiungibile con 0,25 mV a dt = 0,1 ms.
- **Risultato.** Frequenza dei GRN centrata in tutti i punti (entro 1 Hz, 150,7 contro 147,6 a 150). Il massimo di MN9 è lo stesso (72,5 contro 71,2 Hz), ma la curva morbida si sposta a destra: metà del massimo a circa 65 Hz di GRN invece di 54. Differenze: 35 Hz −6,9; 50 Hz −11,9 (P(risposta) 0,30 contro 0,97); 60 Hz −12,6; 75 Hz −4,5; 100 Hz −2,2 (p 0,018); 150 Hz +1,3 (n.s.).
- **Conclusione.** Con lo stimolo morbido il PER ha bisogno di circa 11 Hz di GRN in più per partire; sopra 75 Hz le due curve coincidono. Per gli esperimenti di stato con lo stimolo morbido, il punto di lavoro "a metà curva" va spostato da 50 a circa 65 Hz di GRN.
- **Prova.** run [49019079145](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49019079145); `benchmarks/b0_morbido_report.md`.

### E11 · 2026-12-12 · Da dove arrivano i segnali di nutrienti ai produttori di peptide?
- **Domanda.** Dopo E10: quali neuroni ascendenti o sensori interni portano informazioni sui nutrienti ai produttori di peptide?
- **Letteratura** (via PubMed).
  - Dus et al. 2015 ([doi:10.1016/j.neuron.2015.05.032](https://doi.org/10.1016/j.neuron.2015.05.032)): le 6 cellule DH44 sono accese direttamente dagli zuccheri nutritivi.
  - Oh et al. 2021 ([doi:10.1016/j.neuron.2021.04.028](https://doi.org/10.1016/j.neuron.2021.04.028)): da sazi le DH44 sono spente dallo stiramento del gozzo (Piezo) e da neuroni Hugin del cordone ventrale accesi dal glucosio interno.
  - Wang et al. 2020 ([doi:10.1016/j.neuron.2020.08.017](https://doi.org/10.1016/j.neuron.2020.08.017)): una parte delle IPC innerva il gozzo e sente il suo riempimento con Piezo.
  - Jourjine et al. 2016 ([doi:10.1016/j.cell.2016.06.046](https://doi.org/10.1016/j.cell.2016.06.046)): 4 neuroni ISN sentono l'AKH e l'osmolalità dell'emolinfa e spostano il consumo fra zucchero e acqua.
  - Cui et al. 2026 ([doi:10.1038/s41586-026-11315-8](https://doi.org/10.1038/s41586-026-11315-8)): neuroni sensoriali enterici dell'esofago (Gr43a) sentono lo zucchero ingerito ed eccitano IN1.
  - Chen et al. 2023 ([doi:10.1038/s41593-023-01281-z](https://doi.org/10.1038/s41593-023-01281-z)): gli ascendenti studiati codificano soprattutto movimento e azioni, non nutrienti.
- **BANC** (cervello più cordone ventrale; `experiments/banc_ascending.py`, workflow `explore-banc`, `benchmarks/explore/banc_e11.md`). Nelle cellule neurosecretorie del cervello:
  - IPC: 11% degli ingressi diretti dai "neuroni sensoriali dell'aorta" (5 neuroni, 1.062 sinapsi), che in FAFB sono CB0991, e un ascendente molto forte (AN27X017, circa 1.000 sinapsi).
  - DMS: 15% degli ingressi diretti da sensori del tratto digerente anteriore (gusto interno e multidendritici), che in FAFB sono gli ENS1-5.
  - DH44: 92% da neuroni centrali; a 2-3 passaggi pesano gusto interno di esofago e faringe e sensori dell'addome (circa 3% ciascuno).
  - CRZ (le LNC dell'sNPF): 36% da ascendenti (AN05B101_b, AN05B096, AN05B100, ANXXX139), che ricevono soprattutto da interneuroni del cordone; 14% da neuroni orfani dell'antenna.
  - Hugin del SEZ: 49% da ascendenti (AN06A030 = AN_multi_74 in FAFB).
  - I "sensori di nutrienti dell'emolinfa" annotati in BANC sono gli ISN (con Ilp3) e SLP444.
- **Simulazioni nel modello FAFB** (100 Hz, stimolo standard, 5 prove, senza fondo; `benchmarks/explore/candidati_fafb.csv`):
  - CB0991 (aorta) → IPC 8,9 Hz.
  - ENS1-5 (esofago) → DMS 11,4 Hz e DH44 4,3 Hz; nessun tipo ENS basta da solo.
  - AN_multi_74 → Hugin 28,0 Hz.
  - AN_multi_92 → CRZ 2,2 Hz.
  - ISN → nessun produttore; le corrispondenze FAFB di AN27X017 → nessuno (in FAFB gli ascendenti sono tagliati e le corrispondenze sono incerte).
- **Conclusione.** I segnali di nutrienti arrivano ai produttori soprattutto per via ormonale (glucosio, AKH, peptidi intestinali agiscono direttamente sulle cellule). Le vie nervose individuate sono quattro, tutte presenti nel modello FAFB: sensori del tratto digerente anteriore verso DMS e DH44; neuroni dell'aorta (CB0991) verso le IPC; ascendenti verso Hugin e verso le LNC dell'sNPF. Lo zucchero sul labello non è fra queste. Per i dati dei pazienti la conseguenza è pratica: il glucosio può entrare nel modello come azione diretta sulle cellule che lo sentono (DH44, IPC) e come attività dei sensori dell'esofago durante il pasto, invece di una "fame" generica.
- **Limiti.** Le corrispondenze BANC → FAFB degli ascendenti sono ambigue (un tipo BANC corrisponde a 4-5 tipi FAFB). L'influenza a più passaggi è strutturale, non dinamica. Funzione degli ascendenti verso CRZ sconosciuta.

### X1m · 2026-12-12 · X1 con lo stimolo morbido: quanto può spostare la curva il guadagno dei GRN?
- **Domanda.** X1 regge con lo stimolo morbido calibrato (C1)? Quanto margine di spostamento dà la neuromodulazione dei GRN, in vista di M1 v0?
- **Metodo.** Come X1 (`configs/x1m_morbido.yaml`, stessi bracci, regole e semi), con 0,25 mV per evento; zucchero a 65 e 100 Hz di GRN (λ 3.148,5 e 4.723,8), amaro a 0, 50 e 100 Hz di GRN (λ 0, 2.598,8, 4.715); 30 trial, 90 job.
- **Risultato** (MN9, Hz; Δ fra h = 1 e h = 0).
  - B, via rete: Δ fra −0,2 e +0,6 ovunque (n.s.). Come in X1, la rete non porta la fame al PER.
  - C, neuromodulazione: zucchero 65 Hz da 37,8 a 54,6 (Δ +16,8), saturo da h = 0,5; zucchero 100 Hz Δ +9,7. Miscele più sensibili che in X1: 65 + 50 Hz da 6,6 a 43,6 (Δ +37,0); 65 + 100 Hz da 0,0 a 25,9.
  - D: con zucchero solo agisce solo la componente zucchero (+13,9 a 65 Hz; amaro +1,7 n.s.). Nella miscela 65 + 100 Hz le due componenti da sole danno +3,5 e +1,8 ma insieme +25,9: con lo stimolo morbido si **sinergizzano** (in X1 standard si sommavano).
  - D, w_syn ±20%: Δ +26,5 (−20%), +16,8 (nominale), +7,0 (+20%). La direzione è stabile, l'ampiezza no.
  - **Margine di spostamento.** Letto sulla curva B0m, il guadagno massimo dei GRN zucchero (gmax 0,5, cioè ×1,5 sulle uscite) equivale a portare i GRN da 65 a circa 87 Hz e da 100 a circa 132 Hz: circa ×1,33 sulla frequenza dei GRN.
- **Conclusione.** Le conclusioni di X1 reggono con lo stimolo morbido. La neuromodulazione dei GRN sposta la curva di un fattore circa 1,3 in frequenza; se basti per lo spostamento di 4,6× in concentrazione di Inagaki dipende dalla curva concentrazione → frequenza dei GRN, che M1 v0 deve introdurre. Con stimoli inibibili le due vie di Inagaki interagiscono nelle miscele, quindi vanno calibrate insieme sulle miscele, non solo separatamente.
- **Prova.** commit 43413cf; run [49022463389](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49022463389); `benchmarks/x1m_report.md`.

### M1c · 2026-12-12 · M1 v0 e v1: quanto guadagno serve sulle due vie di Inagaki?
- **Disegno.** `docs/esperimento_4.md` (scritto prima dei dati). Config `configs/m1_calibrazione.yaml`, rapporto `experiments/report_m1.py`; stimolo morbido 0,25 mV, 30 prove, 70 job.
- **v0, via dopamina** (guadagno g sulle uscite dei GRN zucchero; S50 = GRN a cui MN9 arriva a metà del massimo del controllo, 36 Hz).
  - S50: 62,2 Hz (g = 0), 43,7 (g = 0,5; spostamento 1,42×), 31,1 (g = 1; 2,00×); con g = 2 e 4 MN9 supera la soglia già a 25 Hz, il più basso testato (spostamento > 2,5×).
  - Il guadagno alza anche il massimo: MN9 a 150 Hz da 72,0 (g = 0) a 99,2 (g = 4).
  - I GRN misurati a 65 Hz scendono un poco con g (65,0 → 59,6 a g = 2): l'inibizione presinaptica viene reclutata.
- **v1, via AKH → sNPF** (guadagno g sulle uscite dei 6 neuroni GABA presinaptici ai GRN amaro; zucchero 65 Hz; B50 = GRN amaro a cui MN9 scende a metà del valore senza amaro).
  - B50: 35,7 Hz (g = 0), 43,4 (1,22×), 53,9 (g = 3; 1,51×), 67,8 (g = 6; 1,90×), 81,4 (g = 10; 2,28×). Crescita sempre più lenta.
  - MN9 senza amaro invariato (38,4-38,8 Hz a ogni g): la via è specifica per l'amaro.
  - Frequenza misurata dei GRN amaro a 100 Hz obiettivo: 100 → 91 → 77 → 66 → 59 con g: l'effetto passa dall'inibizione presinaptica.
- **Previsioni.** P1 (S50 monotono, circa 1,3× a g = 0,5): **confermata** (1,42×). P2 (saturazione oltre g = 2): **smentita**, lo spostamento continua a crescere e il massimo si alza. P3 (B50 monotono, MN9 senza amaro invariato): **confermata**. P4 (GRN amaro misurati scendono con g): **confermata**.
- **Conclusione.** Entrambe le vie spostano la curva nella direzione giusta e in modo specifico. La via dopamina ha margine ampio (oltre 2,5× in frequenza), ma con guadagni alti cambia anche il massimo, cosa che nei dati comportamentali (frazione di PER) non si vede: conviene restare a g ≤ 1. La via GABA6 ha margine limitato (2,3× a g = 10, con rendimento decrescente). Se 4,8× in concentrazione equivalgano a più di circa 2× in frequenza dipende dalla curva concentrazione → frequenza dei GRN amaro: se sì, la sola via GABA6 non basta e serve un secondo bersaglio dell'sNPF. La scelta di g resta aperta fino a quella conversione (criterio in `docs/esperimento_4.md`).
- **Prova.** commit 0b9ac8e; run [49025953686](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49025953686); `benchmarks/m1_report.md`.

### M2 · 2026-12-13 · Primi clamp sulla mosca virtuale
- **Disegno.** `docs/esperimento_5.md`, approvato da Simone. Tabella di riferimento: curva del PER (GRN zucchero 25-150 Hz, stimolo morbido, 30 prove) per 12 valori della manopola zucchero g_s (`configs/m2_clamp.yaml`, 96 job); le condizioni di clamp si leggono sulla tabella (`experiments/report_m2.py`). g_s = −ln(x)/ln 4 fra −0,9 e 1, con x = DILP (H-insulina) o G (H-glucosio).
- **Tabella.** Lato fame come in M1c (g_s = 1: S50 31,2 Hz, 2,0×). Lato sazietà molto ripido: S50 76,3 (g_s −0,25), 103,4 (−0,5), 144,2 (−0,66), oltre 150 Hz da −0,75. A 65 Hz di GRN, MN9 va da 38,7 (g_s 0) a 17,2 (−0,25) e a 0 già a −0,5.
- **Clamp** (S50 in Hz di GRN / MN9 a 65 Hz).
  - Euglicemico iperinsulinemico: H-insulina, DILP 2 → 103,4 / 0,0, DILP 4 → PER assente fino a 150 Hz; H-glucosio, invariato (63,1 / 38,7). È la condizione che separa le ipotesi.
  - Iperglicemico (K = 2): con entrambe le ipotesi il PER crolla già fra G 1,5 e 2 (H-glucosio: 81,7 / 11,6 a G 1,5; 103,4 / 0 a G 2). I gradini da 3 a 6 sono tutti al pavimento.
  - Secrezione ridotta (K = 4) con H-insulina: a glicemia normale la mosca è "affamata" (32,6 / 58,7, come a 24 h di digiuno in M1c) e torna al basale solo a G 2. Con H-glucosio identica alla normale.
  - Variante resistenza (manopola a metà per x > 1): la risposta si distribuisce sui 6 gradini (G 1,5 → 74,3; G 3 → 97,6; G 6 → 114,2).
  - Trealosio clampato: invariato (per costruzione, nessuna via propria).
- **Conclusione.** Il clamp euglicemico è il test che decide fra insulina e glucosio come motore della via dopamina; con la secrezione ridotta le due ipotesi danno fenotipi opposti a glicemia normale. Il lato sazietà del modello è molto ripido: senza dati per calibrarlo, i clamp iperglicemici saturano ai primi gradini, e solo la variante a metà pendenza dà una curva graduata. Tutto dipende dalla legge stato → manopola, che non è calibrata sul lato sazietà: sono previsioni di ipotesi, non risultati sulla biologia.
- **Prova.** commit 77eb102; run [49098078146](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49098078146); `benchmarks/m2_report.md`.

### L1 · 2026-12-13 · M2 a confronto con la letteratura
- **Metodo.** Ricerca su PubMed (PER e sensibilità allo zucchero con dieta zuccherina, insulina, iperglicemia); dei due lavori chiave ho letto i passaggi pertinenti estratti per parola chiave dal testo completo, non l'articolo intero; i valori numerici sono nelle figure e non sono stati estratti.
- **Insulina sui GRN zucchero** (Arntsen et al. 2026, [doi:10.1016/j.isci.2026.117524](https://doi.org/10.1016/j.isci.2026.117524)). Il recettore dell'insulina (InR) è espresso nei GRN zucchero. Bloccarlo (InR dominante negativo o RNAi) aumenta il PER a tutte le concentrazioni di saccarosio, ma solo da sazi, non dopo 24 h di digiuno. InR costitutivamente attivo riduce le risposte di calcio dei GRN al saccarosio, ma non cambia il PER né l'assunzione in mosche a digiuno da 6 o 24 h. Non c'è effetto sui GRN delle zampe.
- **Zucchero cronico sui GRN** (May et al. 2019, [doi:10.1016/j.celrep.2019.04.027](https://doi.org/10.1016/j.celrep.2019.04.027)). Dieta con 30% di saccarosio: PER e risposte presinaptiche dei GRN invariate dopo 1 giorno, poi in calo progressivo fino a 7-10 giorni; le mosche rispondono ancora al 30% di saccarosio. Funzionano anche glucosio e fruttosio, non dolcificanti né grassi; non dipende dall'obesità né dai livelli di trascritto delle DILP. Meccanismo: OGT, sensore del metabolismo del glucosio, dentro i GRN. Correggere il deficit gustativo previene l'iperalimentazione e l'obesità. Seguono effetti centrali (May et al. 2020, [doi:10.7554/eLife.54530](https://doi.org/10.7554/eLife.54530)) e una riprogrammazione epigenetica in parte permanente (Vaziri et al. 2020, [doi:10.1126/sciadv.abc8492](https://doi.org/10.1126/sciadv.abc8492)).
- **Confronto con M2.**
  - Direzione: confermata per entrambe le ipotesi. Più insulina e più zucchero riducono la sensibilità allo zucchero, e agiscono proprio sui GRN zucchero, dove il modello mette la manopola.
  - Le due ipotesi non sono alternative ma lavorano su **scale di tempo diverse**: l'insulina agisce sui GRN in ore e soprattutto da sazi (H-insulina, rapida); il glucosio agisce attraverso OGT in giorni (H-glucosio, cronica). Il clamp a stato stazionario di M2 corrisponde solo alla prima.
  - Entità: il lato sazietà del modello è **troppo ripido**. Nei dati il PER si riduce ma non si spegne (dieta) e l'InR iperattivo non cambia il PER se la mosca è affamata; nel modello DILP 2 o G 2 spengono il PER a metà curva. La variante a metà pendenza è più vicina ai dati.
  - Interazione con la fame: nei dati la fame prevale sull'insulina (effetto di InR solo da sazi). Nel modello la manopola è una sola e somma tutto: le vie vanno separate (dopamina in su, InR in giù, con InR efficace solo da sazi).
- **Conclusione.** Il confronto qualitativo è favorevole e cambia il modello in tre punti: (1) due componenti della manopola, dopamina e InR, con la fame che prevale; (2) una componente lenta del glucosio (OGT, giorni), fuori dal clamp a stato stazionario; (3) lato sazietà meno ripido. Per calibrare l'entità servono i valori delle figure di Arntsen 2026 e May 2019 (PER per concentrazione).

### L2 · 2026-12-13 · Valori dalle figure: insulina, digiuno e dieta zuccherina
- **Fonte.** PDF forniti da Simone: Arntsen et al. 2026 ([doi:10.1016/j.isci.2026.117524](https://doi.org/10.1016/j.isci.2026.117524)), Fig. 2; May et al. 2019 ([doi:10.1016/j.celrep.2019.04.027](https://doi.org/10.1016/j.celrep.2019.04.027)), Fig. 1 e 3. Valori letti a occhio dalle barre e dai punti (incertezza circa ±3 punti percentuali), in `benchmarks/literatura/valori_figure.csv`. S50 per interpolazione log-lineare fra concentrazioni.
- **Insulina (Arntsen, femmine).** S50 al saccarosio: sazie WT 638 mM; sazie con InR bloccato (DN) 230 mM (2,8× più sensibili); digiuno 24 h WT 85 mM (7,5× rispetto alle sazie, coerente con il 4,6× di Inagaki). InR iperattivo (CA) da sazie: 871 contro 820 mM del controllo, nessun effetto (p 0,41).
  - Lettura: da sazie c'è già un freno insulinico attivo, che spiega circa metà dello spostamento del digiuno (in scala logaritmica, ln 2,8 / ln 7,5 ≈ 0,5). **Più insulina del normale non abbassa ulteriormente il PER**: il freno è già al massimo nella mosca nutrita.
- **Dieta zuccherina (May).** Calcio presinaptico dei GRN zucchero al 30% di saccarosio: 1,00 / 0,97 / 0,79 / 0,69 del controllo ai giorni 0 / 1 / 3 / 7 (curva c(d) = 1 − 0,31 · (1 − e^−(d−1)/1,8) per d > 1). PER a 7 giorni (mosche a digiuno 18-24 h): 0,74 / 0,54 / 0,38 contro 1,00 / 0,93 / 0,82 al 30 / 5 / 1%. Il deficit c'è **anche da affamate**: la fame non lo cancella.
- **Ponte concentrazione → frequenza dei GRN (assunzione dichiarata).** Si fa coincidere la forma della curva psicometrica: nelle mosche il PER va dal 10% al 90% in circa 1,5 decadi di concentrazione (Arntsen, sazie); nel modello MN9 va dal 10% al 90% del massimo fra circa 42 e 120 Hz di GRN (B0m). Ne segue frequenza ∝ concentrazione^0,3. Uno spostamento F in concentrazione vale F^0,3 in frequenza: digiuno 7,5× → 1,85×; Inagaki 4,6× → 1,59×; InR bloccato 2,8× → 1,37×; amaro 4,8× → 1,61×.
- **Conseguenze per il modello** (da tabelle M1c e M2): fame totale g ≈ 0,9 (M2: g 0,88 dà 1,94×), di cui circa g ≈ 0,4 dal rilascio del freno insulinico e il resto dalla dopamina; via amaro g_GABA6 ≈ 4 (M1c: 3 dà 1,51×, 6 dà 1,90×), cioè la sola via GABA6 basta; stato cronico: GRN a 0,79 e 0,69 della risposta a 3 e 7 giorni.
- **Cosa cambia per M2.** Il lato "più sazio del nutrito" del modello va reso **piatto**: oltre DILP = 1 l'insulina non agisce più. Nei clamp acuti (euglicemico iperinsulinemico, iperglicemico) il PER dovrebbe quindi cambiare poco con entrambe le ipotesi; le differenze vere stanno sul lato basso (insulina bassa, digiuno, secrezione ridotta) e nella componente cronica del glucosio (giorni).

### M2b · 2026-12-13 · Stato cronico dei GRN zucchero e H-energia
- **Disegno.** `docs/esperimento_6.md`. Soglia dei GRN zucchero alzata di dv = 1-4 mV (stato cronico, OGT) × manopola veloce g = −0,5, 0, 1; pesi globali × 0,9 e × 0,8 (H-energia). 112 job, 30 prove (`configs/m2b_cronico.yaml`, `experiments/report_m2b.py`).
- **Risultato** (S50 in Hz obiettivo di GRN; controllo dv 0, g 0: 63,1 Hz da M2).
  - Frequenza misurata dei GRN allo stimolo da 65 Hz: 64,8 / 55,9 / 48,5 / 41,8 / 36,1 Hz per dv 0-4 mV (0,86 / 0,75 / 0,65 / 0,56 del controllo). S50 con g = 0: 73,3 / 82,4 / 90,6 / 98,0.
  - La fame compensa la dieta: con g = 1, S50 = 39,6 / 46,3 / 54,2 / 59,2 per dv 1-4, sempre sotto il controllo nutrito; con g = −0,5 il PER resta spento fino a 100 Hz.
  - H-energia: w × 0,9 → S50 79,1 Hz; w × 0,8 → 105,6 Hz.
- **Previsioni.** P1 (spostamento graduale con dv): **confermata**. P2 (g = 1 compensa dv = 2): **confermata**, anzi sovracompensa (46,3 contro 63,1). P3 (w × 0,9 conta più di dv = 1): **confermata di poco** (79,1 contro 73,3). P4: limite già noto, riportato.
- **Calibrazione con L2.** Il calcio dei GRN di May 2019 (0,79 a 3 giorni, 0,69 a 7) corrisponde a dv ≈ 1,7 e ≈ 2,6 mV. Con 7 giorni di dieta (dv ≈ 2,6 mV) e fame (g ≈ 0,9) S50 ≈ 50 Hz, contro ≈ 31 Hz della mosca affamata a dieta normale: il deficit resta anche da affamate, come in May 2019 (Fig. 1C).
- **Prova.** run [49113025619](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/49113025619); `benchmarks/m2b_report.md`, `benchmarks/m2b_summary.csv`.

### M3 · 2026-12-13 · Modello unico: sottocircuito fedele, rete modulatoria e curve dal vivo
- **Domanda (Simone).** Un solo modello in stile app PR #2: stimoli dolce e amaro, stato interno completo (ormoni, zuccheri, rete che modula, dopamina, fame), firing e curve dose-risposta dalla stessa rete.
- **2 · Sottocircuito contro cervello intero.** Il motore JS dell'app (620 neuroni, 33.742 sinapsi) è stato fatto girare sulle 182 condizioni di M1c (v0, v1) e M2b, con gli stessi λ, 8 prove ciascuna (`experiments/sub_vs_brain/`, `benchmarks/sub_vs_brain.csv`).
  - Con lo stimolo morbido (0,25 mV, come gli sweep): v0 r = 0,998, errore medio 1,2 Hz; v1 r = 0,996, 1,0 Hz; M2b r = 0,999, 0,7 Hz; errore massimo 4,5 Hz. Anche i GRN sparano come nel cervello intero.
  - Con lo stimolo standard di Shiu (quello della prima app): v1 r = −0,70, M2b errore medio 12,7 Hz. Lo scarto visto nell'app (digiuno 58 contro 38 Hz) era dovuto allo stimolo, non a neuroni mancanti: i GRN stimolati con lo stimolo standard non possono essere inibiti (C1).
  - **Conclusione:** con lo stimolo morbido i 620 neuroni sono un emulatore fedele del cervello intero su tutte le manopole provate. Non serve una sweep nuova.
- **3 · Rete modulatoria nel connettoma** (annotazioni FlyWire, Schlegel et al. 2024).
  - Dopamina: gli unici neuroni dopaminergici con sinapsi dirette sui GRN zucchero sono i due **CB0573** (sinistro 6 sinapsi, destro 7), già fra i 620. Trovato inatteso: nel modello CB0573 è acceso dallo zucchero stesso (11-51 Hz con GRN 50-100 Hz). Se fosse il neurone della fame di Inagaki/Marella (TH-VUM) ci sarebbe un anello zucchero → dopamina → guadagno: ipotesi da verificare, non usata.
  - IPC: le 18 cellule dell'insulina sono aggiunte alla rete con le loro 90 sinapsi verso e dai 620 (`app/clamp_live/build_mod.py`).
  - sNPF: nessun neurone sNPF annotato è presinaptico ai 6 GABA; AKH viene dai corpi cardiaci, fuori dal connettoma. Restano un serbatoio ormonale.
  - **Regole (assunzioni):** IPC spinte a 5 Hz × DILP bersaglio; DILP in emolinfa = rate delle IPC / 5, filtrata con τ = 1 s; fame h = clip(−ln DILP / ln 4); CB0573 spinti a 2 + 28·h Hz; guadagno dopamina 0,36·h e freno InR 0,4·clip(−ln DILP/ln 4), come in L2. Il guadagno segue la spinta della fame, non il rate misurato di CB0573, per non introdurre l'anello non verificato.
  - Effetto veloce delle loro sinapsi su MN9: IPC a 20 Hz −3 Hz vicino alla soglia, CB0573 a 30 Hz +1,5 Hz.
- **1 · Curve dal vivo.** L'app calcola le curve dose-risposta (8 dosi di zucchero, 6 di amaro con zucchero a 65 Hz, 4 prove da 1,2 s) sulla stessa rete e nello stesso stato, in un worker del browser.
  - Controlli: nutrita S50 64 Hz (0,99×); digiuno 24 h 31 Hz (2,01×, cervello intero 1,95×); euglicemico DILP 4× 0,99×; dieta 7 giorni 89 Hz (0,71×, May 2019 0,72).
- **Limite.** Per l'amaro sotto fame il cervello intero non ha la tabella con guadagno zucchero e freno GABA insieme: lì la curva dal vivo non ha riferimento.
- **App.** `app/clamp_live/`, [Clamp sulla mosca virtuale (dal vivo)](https://claude.ai/artifact/HaShgERsUpkvgWN7nJrdvp).

### I1 · 2026-12-15 · Do the insulin-producing cells act on the taste circuit through synapses?
- **Question (Simone).** Before removing the IPC synapses, prove that even a very high IPC firing rate has no synaptic effect on any neuron of the circuit we study.
- **Why.** McKim et al. 2026 (doi:[10.7554/eLife.102684](https://doi.org/10.7554/eLife.102684)) report almost no synaptic output from the brain's neurosecretory cells. The M3 app instead gave the IPC a fast synaptic effect.
- **Design.** Whole brain, 30 trials of 1.2 s per condition. All 18 IPC driven with the hard Poisson stimulus at 100, 200 and 400 Hz, sweet GRNs (left) silent or at 65 Hz (soft stimulus), against two independent controls. Positive control: the dopaminergic pair CB0573 at 200 Hz (direct synapses on the sweet GRNs). Readout: every neuron of the brain, plus MN9 per trial. `configs/i1_ipc_output.yaml`, `experiments/report_i1.py`.
- **Result.** With the sugar off and the IPC at 385 Hz, no other neuron in the brain fires a single spike. With sugar at 65 Hz no neuron changes beyond the noise between the two controls, and the MN9 difference contains zero at every rate (IPC 400 Hz: −2.1 to +2.4 Hz). The positive control changes 132 circuit neurons and raises MN9 by 6.3 Hz (3.9 to 8.6), so the test does detect real effects.
- **Live sub-circuit.** Same answer: with the same random stream, deleting the 7 IPC → circuit edges (9 synapses) changes 0 of 53,726 circuit spikes over 10 trials at IPC 400 Hz. 21 of the 28 outgoing IPC edges in the app data are IPC → IPC.
- **Correction to M3.** The "IPC at 20 Hz: −3 Hz on MN9 near threshold" reported in M3 was noise, not an effect.
- **Consequence.** Layer C must be humoral. A hormone rule acts as a bath on InR-expressing targets; the IPC firing rate must never be expected to travel along the graph. Noted at the top of `coupling.yaml`.
- **Evidence.** `benchmarks/i1_report.md`, `benchmarks/i1_summary.csv`, `benchmarks/i1_subcircuit.json`.

### L4 · 2026-12-15 · Which corazonin neurons are the glucose sensors
- **Problem.** `CN_glucose_sensor` sent the glucose drive to all 6 `endocrine_CRZ_pars_lateralis`. McKim et al. 2026 show only one pair are the internal glucose sensors of Oh et al. 2019; the others carry the branch to the descending neuron DNg27 (wing neuropil, egg laying). The drive was therefore also switching on a motor branch.
- **Method.** Their supplementary table is not reachable from this environment, so the split was derived from the FAFB v783 connectome itself (`experiments/crz_subgroups.py`, `benchmarks/crz_subgroups.csv`).
- **Result.** A clean 2 + 4 split, one cell per side on each side of it: 720575940609268316 (left, 4 output synapses) and 720575940620332141 (right, 18) have no DNg27 output at all; the other four send 11 to 29 synapses to DNg27 and have it as their strongest target. The pair with no DNg27 output is the glucose sensor pair, now the role `CN_glucose_pair` in `ids/fafb783_mckim2026.csv`; the branch is `CRZ_DNg27_branch`.
- **DH44 checked too.** McKim warn that the two medial groups of 6 (DH44 and DMS) are told apart only indirectly. Our 6 `sensor_DH44_PI` ids all carry the FlyWire peptide annotation `Dh44` (known_nt), cell type DH44, hemibrain type PI1, and are disjoint from the 6 `NSC_DMS` ids already in `ids/fafb783_explore.csv`. No mix-up: nothing to change.
- **Not re-run.** No sweep used the CN rule, so no past result changes.

## 4. Cosa è dimostrato e cosa no

**Dimostrato.**
1. Il nostro motore riproduce il modello pubblicato di Shiu (spike per spike su reti piccole, r ≥ 0,9995 sul cervello intero).
2. Il baseline del PER senza stato è caratterizzato con 30 trial: curva, soglia, rumore, potenza statistica.
3. Il protocollo con 200 ms di pre-stimolo è neutro.
4. Il lato sinistro di FAFB è quello da usare per gli stimoli gustativi; il destro ha un difetto di ricostruzione confermato indirettamente su BANC.
5. Il motore PyTorch riproduce il motore NumPy spike per spike su rete piccola e statisticamente sul cervello intero, su CPU (E6) e su GPU T4 (E7).
6. Nel modello la sola rete sinaptica non trasmette la fame al PER, nemmeno insieme alla neuromodulazione (nessuna interazione oltre circa 5 Hz); la neuromodulazione dei GRN sì, con direzione robusta e ampiezza dipendente da w_syn (X1, X1b).
7. Un freno GABA del connettoma (6 neuroni presinaptici ai GRN amaro) trasforma un aumento generico di guadagno in un effetto specifico sull'amaro, se i GRN stimolati possono essere inibiti (X2r).
8. Lo stimolo morbido è calibrato: a 0,25-0,5 mV per evento gli effetti dell'inibizione sui GRN non dipendono più dal peso scelto. Con esso compare anche un freno GABA endogeno sui GRN zucchero, invisibile con lo stimolo standard (C1).
9. Nel connettoma i produttori di peptide possono essere accesi dalla rete: soprattutto da neuroni ascendenti dal corpo, dalla faringe e da sensori interni, mai dal gusto dello zucchero sul labello (E10). Corregge la conclusione generale del passo 0.
10. Le vie nervose verso i produttori che la letteratura lega ai nutrienti esistono nel modello FAFB e funzionano: esofago → DMS e DH44, neuroni dell'aorta → IPC, ascendenti → Hugin e LNC dell'sNPF (E11). Con lo stimolo morbido la curva base del PER si sposta di circa 11 Hz verso destra (B0m).
11. Le conclusioni di X1 reggono con lo stimolo morbido; il guadagno massimo dei GRN zucchero sposta la curva di circa ×1,3 in frequenza, e nelle miscele le vie zucchero e amaro si sinergizzano (X1m).
12. Le due vie di Inagaki funzionano nel modello in modo specifico: il guadagno dei GRN zucchero sposta S50 (2× a g = 1) senza limite evidente; il guadagno dei 6 neuroni GABA sposta B50 fino a 2,3× (g = 10), con rendimento decrescente, senza toccare la risposta allo zucchero (M1c).

13. Con lo stimolo morbido il sottocircuito di 620 neuroni riproduce il cervello intero su tutte le manopole di M1c e M2b (182 condizioni, r ≥ 0,996, errore medio circa 1 Hz): può essere il modello dal vivo (M3).

14. In this model the IPC have no synaptic effect on the taste circuit, nor on any other neuron of the brain, even at 400 Hz (I1). Hormone layers must be humoral.

**Non dimostrato.**
1. Nessun effetto di grandezze biochimiche (glucosio, trealosio, insulina): X1 usa una fame generica. I parametri della neuromodulazione non sono ancora calibrati su dati comportamentali.
2. Nessuna validazione biologica propria: la corrispondenza fra attività di MN9 nel modello e PER nell'animale si basa sul lavoro di Shiu, non su un nostro confronto con dati comportamentali.
3. I valori assoluti dei rate non hanno significato fisiologico (dipendono fortemente da w_syn).

## 5. Limiti noti
- Il modello LIF non ha neuromodulazione, plasticità, giunzioni elettriche né dinamiche lente: gli effetti metabolici possono entrare solo come corrente, soglia o guadagno.
- Segni sinaptici dedotti dal neurotrasmettitore predetto.
- Sensibilità forte a w_syn: un effetto di stato pari a un cambio di guadagno del 20% è indistinguibile da un errore di calibrazione.
- Lato gustativo destro di FAFB incompleto.

## 6. Decisioni
| Data | Decisione | Motivo |
| --- | --- | --- |
| 2026-12-08 | Ripartire nello stesso repo, su un branch nuovo | Scelta di Simone |
| 2026-12-08 | PER come primo comportamento; condizionamento appetitivo nei corpi fungini rimandato al traguardo 1 | Prima blindare la piattaforma |
| 2026-12-08 | Sweep su GitHub Actions, GPU in seguito | Repo pubblico, minuti gratuiti |
| 2026-12-09 | Esperimenti di stato su FAFB con GRN annotati del lato sinistro; lista di Shiu come riferimento | E3, E4, E5 |
| 2026-12-09 | BANC solo come controllo, non come secondo modello | Un solo connettoma finché non serve una replica |
| 2026-12-09 | Effetti riportati come differenza dal controllo, a 50 e 100 Hz, 30 trial | E3 |
| 2026-12-10 | Motore GPU in PyTorch accanto a quello NumPy, stessa interfaccia | Scelta di Simone; E6 |
| 2026-12-10 | Sweep restano su GitHub Actions (motore NumPy); GPU in riserva | E7: una T4 vale un job di Actions |
| 2026-12-12 | Integrare gli zuccheri con un bagno interno con bersagli (strategia S2) | Scelta di Simone; documento "M1 · Strategia S2" |
| 2026-12-12 | Primo uso del bagno: clamp classici a gradini (basale, iperinsulinemico euglicemico, iperglicemico a 6 gradini con sensibilità al glucosio delle DILP scelta); rampa rimandata | Scelta di Simone: gli stati stazionari si adattano al test PER di 1 s |
| 2026-12-15 | Layer C (hormones) is humoral, never synaptic; the CN glucose drive goes to the 2 sensor cells only | I1, L4, McKim et al. 2026 |
| 2026-12-13 | Modello unico nell'app: 640 neuroni con stimolo morbido, IPC e CB0573 come neuroni modulatori, curve dose-risposta dalla stessa rete; cervello intero come riferimento | Scelta di Simone; M3 |
| 2026-12-12 | Stimolo morbido di riferimento: 0,25 mV per evento, λ dalla curva di `benchmarks/calib/transfer.csv` | C1, regola fissata prima |

## 7. Prossimi passi
0. ~~Rifare X1 con lo stimolo morbido~~ fatto (X1m).
0a. M1 v0: via dopamina sui GRN zucchero calibrata sullo spostamento di S50 a 6 h (Inagaki 2014), con curva concentrazione → frequenza dei GRN.
0c. M1 v1: via AKH → sNPF → GABA6 calibrata su B50 a 24 h, verificata sulle miscele.
0d. M2: clamp a gradini (basale, iperinsulinemico euglicemico, iperglicemico a 6 gradini).
0b. Modulo M1 con due ingressi del glucosio coerenti con E11: azione diretta su DH44 e IPC (sensori di glucosio) e attività dei sensori dell'esofago durante il pasto.
1. Calibrare gmax e K della neuromodulazione su curve di PER di mosche sazie e digiune dalla letteratura (B1).
1b. Clamp biochimico: modulo M1 che porta G, T e insulina a h o direttamente ai guadagni.
2. GPU: per ora non serve (E7). Ottimizzarla solo se gli sweep del traguardo 1 diventano troppo grandi per Actions.
2b. M3, seguiti: tabella del cervello intero con guadagno zucchero e freno GABA insieme; mappa MN9 (Hz) → probabilità di PER; verificare se CB0573 è il neurone della fame (TH-VUM); corpo con il tempo (equazioni per G, T, DILP, AKH, ore dal pasto).
3. Scelta fra mappatura per percentili e modello fisiologico per tradurre i dati umani (domanda aperta nel documento di piano).
