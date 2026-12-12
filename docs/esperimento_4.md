# Esperimento 4 · M1 v0 e v1: calibrazione delle due vie di Inagaki

Scritto prima dei dati, 12/12/2026. Contesto: strategia S2 (documento "M1 · Strategia S2"), X1m.

## Domanda
Quanto guadagno serve, su ciascuna delle due vie descritte da Inagaki et al. 2014
([doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)), per riprodurre gli spostamenti
comportamentali del digiuno?
- **v0, via dopamina** (dNPF → dopamina → DopEcR sui GRN zucchero): S50 dello zucchero scende di 4,6× in concentrazione;
  gran parte dello spostamento avviene nelle prime 6 h.
- **v1, via AKH → sNPF** (LNC → sNPFR sui neuroni GABA → inibizione dei GRN amaro): B50 dell'amaro sale di 4,8×, solo
  dopo circa 24 h. Nel test di Inagaki lo zucchero è "normalizzato": concentrazione scelta per avere 50-60% di PER in
  ogni stato (800, 300 e 200 mM di saccarosio in mosche sazie, a 1 e 2 giorni di digiuno).

## Metodo
Config `configs/m1_calibrazione.yaml` (da `experiments/make_m1_config.py`), rapporto `experiments/report_m1.py`.
Stimolo morbido 0,25 mV (C1), 30 prove da 1,2 s, lettura sugli ultimi 1000 ms.
- **v0.** Guadagno costante sulle uscite dei GRN zucchero, g ∈ {0; 0,5; 1; 2; 4} (uscite × (1 + g)), × GRN zucchero a
  25, 35, 50, 60, 65, 75, 100 e 150 Hz. S50 = frequenza dei GRN a cui MN9 arriva a metà del massimo del controllo.
- **v1.** Guadagno costante sulle uscite dei 6 neuroni GABA presinaptici ai GRN amaro (GABA6), g ∈ {0, 1, 3, 6, 10},
  × GRN amaro a 0, 25, 50, 75, 100 e 150 Hz, con zucchero fisso a 65 Hz (metà curva, B0m). B50 = frequenza dei GRN
  amaro a cui MN9 scende a metà del valore senza amaro.

## Previsioni
- P1. S50 scende in modo monotono con g; con g = 0,5 lo spostamento è circa 1,3× (atteso da X1m).
- P2. Il guadagno dei GRN zucchero satura: oltre g = 2 lo spostamento cresce poco, perché i GRN eccitano MN9 attraverso
  pochi passaggi e la curva base ha un massimo fisso.
- P3. B50 sale in modo monotono con g in v1; MN9 senza amaro non cambia oltre 4 Hz (la via è specifica per l'amaro).
- P4. In v1 la frequenza misurata dei GRN amaro scende con g (l'inibizione è presinaptica, C1).

## Dalla frequenza alla concentrazione
Il modello dà soglie in Hz di GRN; Inagaki le dà in mM. Per confrontarle serve la curva concentrazione → frequenza
dei GRN (zucchero e amaro). Non è ancora nel progetto: va cercata in letteratura (registrazioni dai sensilli del
labello). Fonte candidata trovata su PubMed: Hiroi et al. 2002
([doi:10.2108/zsj.19.1009](https://doi.org/10.2108/zsj.19.1009)), curve dose-risposta (tip recording) a vari zuccheri
per sensilli L, I e S; i valori sono nelle figure, non nel riassunto, e vanno letti dal testo completo. Fino ad allora il risultato si riporta come spostamento in frequenza, e la scelta di g resta aperta.
Criterio dichiarato ora: si sceglie il g più piccolo il cui spostamento in frequenza corrisponde, attraverso quella
curva, a 4,6× (zucchero) e 4,8× (amaro) in concentrazione. Se nessun g testato ci arriva, la via va spostata più a
valle o va aggiunta una seconda via (da riportare come risultato, non da correggere).

## Limiti
Guadagni costanti, non dinamica oraria: la scala dei tempi (6 h e 24 h) entra solo nel bagno (M2). Le due vie sono
calibrate separatamente; X1m mostra che nelle miscele interagiscono, quindi una verifica congiunta sulle miscele
segue la calibrazione.
