# Esperimento 1 (X1): la fame cambia il PER nel modello? Per quale via?

Disegno approvato da Simone il 10 dicembre 2026 (tutti i bracci). Le previsioni e i criteri di successo sono scritti qui prima di vedere i dati.

## Domanda

Negli animali la fame aumenta la risposta allo zucchero e riduce quella all'amaro. Il modello lo riproduce? E se sì, l'effetto arriva dai circuiti del connettoma o solo dalla modulazione che imponiamo noi?

## Cosa sappiamo dalla letteratura

- Il digiuno aumenta la sensibilità allo zucchero e riduce quella all'amaro con due cascate neuromodulatorie separate, una per modalità, che agiscono sui neuroni gustativi periferici. La sensibilità allo zucchero cambia già con poca fame, quella all'amaro solo con fame più intensa (Inagaki, Panse e Anderson 2014, [doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)).
- La dopamina aumenta il PER allo zucchero, ma non all'amaro né all'acqua. Un singolo neurone dopaminergico nel ganglio sottoesofageo innesca il PER e la sua attività cambia con la sazietà (Marella, Mann e Scott 2012, [doi:10.1016/j.neuron.2011.12.032](https://doi.org/10.1016/j.neuron.2011.12.032)).

## Pre-analisi sul connettoma (FAFB v783)

Distanza dei neuroni che sentono lo stato da MN9 e sinapsi chimiche in uscita (mediana per neurone):

| Gruppo | Passi fino a MN9 | Sinapsi in uscita |
| --- | --- | --- |
| Hugin (ghiandola ad anello) | 3 | 3 |
| DH44 (pars intercerebralis) | 2-3 | 10 |
| IPC (insulina) | 3 | 8 |
| CN (CRZ, pars lateralis) | 2-3 | 44 |
| GRN zucchero annotati | 2 | 172 |
| GRN amaro annotati | 2 | 136 |

I sensori dello stato sono vicini al circuito del PER ma hanno pochissime sinapsi chimiche: agiscono soprattutto con peptidi e ormoni, che il connettoma non contiene. Le poche sinapsi che portano verso MN9 hanno segno netto eccitatorio, anche per Hugin, che negli animali riduce l'alimentazione. Quindi la sola via sinaptica dovrebbe dare un effetto piccolo o di segno sbagliato.

## Variabile di stato e clamp

Livello di fame h da 0 (sazio) a 1 (digiuno di circa 24 ore), tenuto fisso per tutto il trial: 200 ms di solo stato e 1000 ms di stimolo. È un clamp nel senso che lo stato non cambia mentre si misura. È lecito perché il metabolismo cambia in minuti o ore e i neuroni in millisecondi.

**Questo non è ancora il clamp biochimico.** In X1 si blocca una variabile riassuntiva, "fame", non le grandezze misurabili (glucosio, trealosio, fruttosio, insulina/DILP). X1 chiede solo se il modello risponde allo stato e per quale via.

Il clamp biochimico vero è il passo successivo. Richiede il modulo M1, che traduce G, T, F e insulina negli effetti sui neuroni. Con M1 si potrà fare come in clinica: tenere fisso il glucosio e variare l'insulina, oppure dissociare glucosio e trealosio, per capire quale variabile causa l'effetto.

## Bracci

Tutti con 30 trial per condizione, h = 0; 0,25; 0,5; 0,75; 1, e 200 ms di stato prima dello stimolo.

| Braccio | Come entra la fame | Cosa dice |
| --- | --- | --- |
| A. Controllo | nessuno stato | riferimento |
| B. Via rete | h spinge DH44, CN e Hugin (diminuendo con la fame) e IPC, solo attraverso le loro sinapsi | il connettoma da solo trasmette lo stato al PER? |
| C. Via neuromodulazione | h aumenta il guadagno in uscita dei GRN zucchero (soglia di fame bassa) e lo riduce nei GRN amaro (soglia alta) | controllo positivo calibrato sulla letteratura: quanto deve cambiare il guadagno per spostare il PER? |
| D. Dissociazione | C con solo la parte zucchero o solo la parte amaro; C con w_syn ±20% | quale componente conta, e l'effetto supera l'incertezza di calibrazione? |

Stimoli:
1. zucchero sui GRN annotati del lato sinistro a 50 e 100 Hz;
2. miscela zucchero 100 Hz + amaro sui GRN amaro sinistri a 0, 50 e 100 Hz.

Lettura primaria: per ogni trial la media di MN9 sinistro e destro, sui 1000 ms di stimolo. Secondarie: probabilità di risposta (≥ 20 Hz) e neuroni del cervello che cambiano di più con h.

## Previsioni, scritte prima dei dati

- **P1 (braccio C).** Con zucchero a 50 Hz MN9 cresce in modo monotono con h. A h = 1 la differenza dal sazio è almeno 4 Hz, la minima rilevabile con 30 trial.
- **P2 (braccio C, miscela).** La soppressione del PER da parte dell'amaro si riduce solo ad h alta (≥ 0,75), dopo l'aumento della risposta allo zucchero: lo schema in due tempi di Inagaki 2014.
- **P3 (braccio B).** Effetto sotto la soglia di rilevabilità, oppure di segno opposto a quello atteso per Hugin. In entrambi i casi è un risultato: dice cosa manca al connettoma per rappresentare la fame.
- **P4 (braccio D).** Un effetto di stato uguale o minore di quello prodotto da w_syn ±20% non si può distinguere da un errore di calibrazione, e va dichiarato.

## Cosa non dimostra

Il braccio C produce l'effetto per costruzione: dice quanto guadagno serve, non che il modello "scopre" la fame. Il risultato scientifico nuovo è il confronto fra B e C. Il confronto con il comportamento resta qualitativo (direzione e ordine degli effetti), perché la letteratura misura probabilità di PER, non frequenze di MN9.

## Lavoro necessario (fatto il 10 dicembre)

1. Strato H in `coupling.yaml`: regole di guadagno su GRN zucchero e amaro in funzione di h, con le fonti.
2. Stato h nel protocollo e negli sweep, e stimoli multipli (miscela).
3. Config `configs/x1_hunger.yaml` e rapporto con le curve rispetto a h.
4. Sweep su GitHub Actions: circa 5 h × 4 bracci × 5 stimoli × 30 trial, cioè circa 3.000 trial, un'ora di Actions.
