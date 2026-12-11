# X2, passo 0: fattibilità (11 dicembre 2026)

Domanda: la versione "peptidergica" dell'ipotesi si può mettere alla prova con i dati che abbiamo? Tre controlli: cosa dice la letteratura sul meccanismo, cosa c'è nel connettoma, e quanta attività dei produttori di peptide arriva dalla rete.

## 1. Letteratura: il meccanismo è diverso da come lo avevo descritto

Dal testo completo di Inagaki, Panse e Anderson 2014 ([doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032), via PubMed Central):

| Effetto della fame | Quando | Catena |
| --- | --- | --- |
| Più risposta allo zucchero | soprattutto nelle prime 6 ore | neuroni dNPF → dopamina → recettore DopEcR sui GRN zucchero (Gr5a) |
| Meno risposta all'amaro | solo dopo circa 24 ore | AKH dai corpora cardiaca (fuori dal cervello, analogo del glucagone) → sNPF dalle 11-12 cellule neurosecretorie laterali (LNC) → recettore sNPFR su neuroni GABAergici → inibizione dei GRN amaro |

Il recettore sNPFR sui GRN amaro non serve: toglierlo o aumentarlo lì non cambia nulla. Serve invece nei neuroni GABAergici, quindi l'effetto sull'amaro è indiretto.

**Correzione.** Nei messaggi e nei file precedenti avevo attribuito l'aumento della risposta allo zucchero all'sNPF e la riduzione dell'amaro alla tachichinina. Era sbagliato: l'sNPF agisce sull'amaro (attraverso neuroni GABA) e la tachichinina non c'entra. Ho corretto `coupling.yaml` e la pagina illustrata. I risultati di X1 non cambiano: il braccio C imponeva la direzione giusta per entrambe le modalità, ma per l'amaro con un meccanismo semplificato (guadagno del GRN invece dei neuroni GABA).

## 2. Connettoma (FlyWire v783 con le annotazioni di Schlegel et al. 2024)

- **I GRN zucchero quasi non ricevono sinapsi dopaminergiche:** 0,3% dei loro ingressi, circa 20 sinapsi, soprattutto da una coppia di neuroni CB0573. La dopamina agisce quindi sui GRN zucchero fuori dalle sinapsi, come previsto per DopEcR.
- **I GRN amaro ricevono il 72% dei ingressi da neuroni GABAergici.** Tre coppie dominano: CB0159 (1.098 sinapsi), CB0860 (451) e CB0211 (185). Sono i candidati naturali come bersagli dell'sNPF, e il loro effetto sui GRN amaro è nel connettoma.
- **Le cellule produttrici non toccano questi bersagli con sinapsi.** Le 6 cellule CRZ della pars lateralis (che in letteratura coesprimono CRZ e sNPF), le 14 lNSC non identificate e i 2 neuroni NPFL1-I non hanno nessuna sinapsi sui neuroni GABA dei GRN amaro, né sui neuroni dopaminergici dei GRN zucchero. Il collegamento, se c'è, è paracrino.

## 3. Simulazione: quanta attività arriva dalla rete

5 prove da 1 s per condizione, motore NumPy, FAFB v783.

| Gruppo | Neuroni | Spinti direttamente | Solo sazietà | Amaro 100 Hz | Zucchero 100 Hz |
| --- | --- | --- | --- | --- | --- |
| LNC CRZ (sNPF) | 6 | 6 | 39,8 Hz | 0 | 0 |
| IPC | 18 | 18 | 41,1 | 0 | 0 |
| DH44 | 6 | 6 | 40,3 | 0 | 0 |
| Hugin-RG | 4 | 4 | 39,4 | 0 | 0 |
| lNSC non identificate | 14 | 0 | 0 | 0 | 0 |
| NPFL1-I | 2 | 0 | 0 | 0 | 0 |
| altre cellule neurosecretorie | 28 | 0 | 0 | 0 | 0 |
| DA sui GRN zucchero (CB0573) | 2 | 0 | 0 | 0 | 51,9 |
| GABA sui GRN amaro (CB0159, CB0860, CB0211) | 6 | 0 | 0 | 47,5 | 0 |

- **Dalla rete non arriva nulla.** Con i sensori di sazietà accesi a circa 40 Hz si attivano solo i 34 neuroni spinti direttamente: nessun altro neurone del cervello supera zero. Nel modello di Shiu, che è muto senza ingressi, l'attività dei produttori di peptide è esattamente quella che imponiamo.
- **I bersagli invece sono attivi, e nel modo giusto.** I neuroni GABA che frenano i GRN amaro si accendono con lo stimolo amaro stesso (47,5 Hz): esiste un anello di retroinibizione nel connettoma. I neuroni dopaminergici CB0573 si accendono con lo zucchero (51,9 Hz).

## 4. Copertura della mappa dei recettori

Per i recettori che servono al PER la letteratura dà già il livello necessario: DopEcR sui GRN zucchero, sNPFR sui neuroni GABAergici. Restano tre buchi, che gli atlanti di trascrittomica difficilmente colmano a livello di singolo tipo cellulare:
1. quali neuroni GABAergici portano sNPFR (ipotesi: quelli presinaptici ai GRN amaro);
2. dove agisce l'AKH a monte delle LNC;
3. quale fonte di dopamina agisce sui GRN zucchero (CB0573 è un candidato, non una certezza).

Per questo non ho scaricato gli atlanti: non servono per la versione di X2 qui sotto.

## Conclusione: X2 va ridimensionato e diventa più preciso

- **La fase 1 "dalla rete ai peptidi" non porta informazione nel modello attuale:** l'attività dei produttori è quella che imponiamo. Fingere il contrario sarebbe circolare.
- **Resta un test non banale:** imporre i livelli di peptide (come oggi) ma far agire l'sNPF sui neuroni GABA del connettoma invece che direttamente sui GRN amaro. La domanda diventa: aumentare il guadagno di 6 neuroni GABA specifici, che si accendono solo con l'amaro, riproduce la perdita di sensibilità all'amaro? Con il controllo a bersagli rimescolati (altrettanti neuroni GABA a caso) e la lesione (senza sNPFR nei GABA).
- **La parte "sensori → peptidi" richiede un cervello con attività di fondo,** oppure un modello fisiologico dei sensori (modulo M1). È un passo successivo.
