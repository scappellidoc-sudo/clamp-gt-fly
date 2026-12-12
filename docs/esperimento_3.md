# Esperimento 3: calibrazione dello stimolo morbido (C1) ed esplorativa sui produttori di peptide (E10)

Scritto il 12 dicembre 2026, prima delle simulazioni principali. La fase A di C1 (curva ingresso → uscita dei GRN) è una misura preparatoria e gira mentre scrivo: serve solo a mettere i pesi a confronto alla pari, non a scegliere.

Richiesta di Simone: "Calibra i 4 mV. Servono per tutto il progetto per avere la modulazione. Conferma inoltre se la rete può accendere i produttori di peptide in altro modo".

## C1. Calibrazione del peso per evento dello stimolo morbido

### Il problema

Nello stimolo di Shiu et al. 2024 ([doi:10.1038/s41586-024-07763-9](https://doi.org/10.1038/s41586-024-07763-9)) ogni evento di Poisson vale 68,75 mV e il neurone stimolato non ha periodo refrattario: spara a ogni evento, quindi la frequenza del GRN è esattamente quella imposta (10–200 Hz nel paper) e nessuna inibizione può cambiarla. Con lo stimolo morbido ogni evento vale w mV (finora 4, scelto a occhio), il refrattario è normale e l'inibizione può agire. Va scelto w.

### Come lo trattiamo

Lo stimolo morbido rappresenta la corrente del recettore gustativo: tanti piccoli contributi invece di uno grande. Al limite w → 0 (con λ·w costante) diventa una corrente continua, che è la descrizione più fisiologica. Quindi:

1. **Si confrontano i pesi alla pari.** Shiu definisce lo stimolo come frequenza del GRN, quindi per ogni w si usa la λ che dà la stessa frequenza di uscita dei GRN senza stato (fase A: 7 pesi da 0,25 a 8 mV, più lo standard).
2. **Fase B, a parità di frequenza** (zucchero e amaro morbidi con lo stesso w, GRN del lato sinistro, 30 prove da 1,2 s, primi 200 ms di solo stato), otto condizioni per ogni peso:

| Condizione | Cosa misura |
| --- | --- |
| zucchero 50 Hz; zucchero 100 Hz | MN9 senza modulazione: deve restare come con lo standard |
| zucchero 100 + amaro 50; + amaro 100 | soppressione del PER da parte dell'amaro; effetto dell'amaro sull'uscita dei GRN zucchero (Chu et al. 2014, [doi:10.1016/j.cub.2014.07.020](https://doi.org/10.1016/j.cub.2014.07.020): il GABA frena presinapticamente i GRN zucchero, anche quando c'è amaro) |
| zucchero 100 + amaro 50 / 100, con G3 (guadagno ×4 sui 6 neuroni GABA, fame 1) | l'effetto X2 su MN9 e sui GRN amaro |
| zucchero 100 + amaro 100, con i 6 neuroni GABA silenziati | inibizione endogena sui GRN amaro |
| zucchero 100, con i neuroni inibitori presinaptici ai GRN zucchero silenziati | inibizione endogena sui GRN zucchero |

### Regola di scelta (fissata ora)

- **R1, equivalenza.** Senza modulazione, a parità di frequenza dei GRN, MN9 con lo stimolo morbido differisce da quello standard di meno di 4 Hz (la differenza minima rilevabile con n = 30). Così la validazione di Shiu resta valida.
- **R2, convergenza.** Gli effetti dell'inibizione (G3 su MN9 e sui GRN amaro, silenziamenti) sono entro il 20% del valore al limite di corrente (w = 0,25 mV). Così il risultato non dipende dalla scelta arbitraria di w.
- **Si sceglie il w più grande che rispetta R1 e R2** (meno eventi da simulare, più vicino a Shiu). Se nessuno li rispetta, si sceglie il più piccolo e lo si dichiara.

La letteratura serve da controllo, non da criterio: Chu 2014 prevede che l'amaro riduca l'uscita dei GRN zucchero; con lo standard è impossibile per costruzione. Inagaki 2014 dà un cambiamento di soglia comportamentale per l'amaro di circa 4,8 volte col digiuno: servirà per calibrare l'ampiezza dell'sNPF (gmax), non w. È un passo successivo.

## E10. La rete può accendere i produttori di peptide?

Esplorativa: non ha previsioni, ma ha criteri fissati.

- **E10a, connettoma.** Per ogni gruppo di cellule neurosecretorie (80 cellule annotate, più i 2 NPFL1-I) si contano le sinapsi in ingresso per classe del presinaptico e si cerca un tipo presinaptico che da solo possa portarle a soglia (circa 51 sinapsi eccitatorie a 100 Hz).
- **E10b, screening degli ingressi senza attività di fondo.** Ogni gruppo sensoriale annotato (gustativo per sottoclasse, meccanosensoriale, olfattivo, igro e termosensoriale, sensoriale ascendente) e i neuroni ascendenti dal corpo che sono i presinaptici principali dei produttori, attivati bilateralmente a 100 Hz (stimolo standard), 5 prove. Criterio: un gruppo di produttori "si accende" se spara (> 0 Hz in media).
- **E10c, sufficienza dei presinaptici.** I tipi presinaptici più forti di ogni gruppo di produttori, attivati a 100 Hz. Dice se esiste una via, anche se nessun senso la usa.
- **E10d, cervello con attività di fondo.** Ogni neurone riceve un ingresso di Poisson indipendente e debole (stimolo morbido) tarato perché il cervello abbia un'attività spontanea di pochi Hz senza esplodere. Si ripete lo screening di E10b con 30 prove contro "solo fondo". Criterio: un gruppo di produttori cambia se la differenza è ≥ 1 Hz e p < 0,05 dopo correzione di Bonferroni sul numero di confronti.

Lettura: se nessun ingresso accende i produttori, nemmeno con il fondo, la conclusione del passo 0 è confermata (nel modello del solo cervello i livelli dei peptidi vanno imposti dall'esterno). Se qualcosa li accende, quella via entra nel modello al posto dei sensori imposti.
