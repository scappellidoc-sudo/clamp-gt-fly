# Esperimento 2 ridotto (X2r): il freno GABA del connettoma riproduce la perdita di sensibilità all'amaro?

Disegno del 12 dicembre 2026, scelto da Simone dopo il passo 0 (`docs/x2_passo0.md`). Previsioni scritte prima di simulare.

## Razionale

Negli animali la fame prolungata riduce la risposta all'amaro attraverso AKH → sNPF delle cellule neurosecretorie laterali → recettore sNPFR su neuroni GABAergici → inibizione dei neuroni gustativi dell'amaro (Inagaki et al. 2014, [doi:10.1016/j.neuron.2014.09.032](https://doi.org/10.1016/j.neuron.2014.09.032)). Il recettore non serve sui neuroni dell'amaro stessi.

Nel connettoma (FlyWire v783) tre coppie di neuroni GABAergici, CB0159, CB0860 e CB0211, ricevono ingresso dai GRN amaro e li inibiscono a loro volta: circa 1.700 sinapsi verso i GRN amaro, quasi nessuna verso i GRN zucchero. In simulazione si accendono solo con l'amaro (47,5 Hz). Sono i candidati naturali come bersagli dell'sNPF.

In X1 l'effetto della fame sull'amaro era imposto direttamente sui GRN amaro. Qui lo spostiamo dove la biologia dice che sta, e lasciamo che sia il connettoma a decidere se e quanto arriva al PER.

## Cosa resta imposto e cosa no

- Imposto: il livello di fame h e il fatto che l'sNPF agisca su quei 6 neuroni, aumentando la forza delle loro sinapsi in uscita (oppure, in una variante, abbassandone la soglia). Ampiezza: due valori, guadagno fino a ×2 e fino a ×4.
- Dal connettoma: chi ricevono quei neuroni, chi inibiscono, quanto pesa l'anello di freno sui GRN amaro rispetto alle altre loro uscite.
- Il segno dell'effetto di sNPFR sui neuroni GABA è un'ipotesi degli autori ("forse stimolando neuroni inibitori"), non una misura.

## Bracci

Stimolo: zucchero 100 Hz sui GRN annotati sinistri, con amaro sui GRN amaro sinistri a 0, 50 o 100 Hz. 30 prove per condizione, 200 ms di stato prima dello stimolo.

| Braccio | Cosa fa la fame | Livelli di fame |
| --- | --- | --- |
| A_controllo | niente | — |
| G1, G3 | guadagno in uscita dei 6 neuroni GABA fino a ×2 (G1) o ×4 (G3) | 0; 0,5; 0,75; 1 |
| T | soglia dei 6 neuroni GABA abbassata fino a 3 mV | 0; 1 |
| R1-R5 | come G3, ma su 6 neuroni GABA presi a caso con un numero di sinapsi in uscita simile | 1 |
| F | modello completo: dopamina sui GRN zucchero (regola di X1) + G3 | 0; 0,5; 1 |
| F_senza_sNPFR | lesione: solo la dopamina sui GRN zucchero | 0; 0,5; 1 |
| C_diretto | riferimento di X1: guadagno ridotto direttamente sui GRN amaro | 0; 1 |

Lettura primaria: media di MN9 sinistro e destro per prova. Lettura di meccanismo: frequenza media dei GRN amaro sinistri.

## Previsioni

- **Q1, effetto.** In G3, con zucchero 100 + amaro 100 Hz, MN9 a fame 1 supera MN9 a fame 0 di almeno 4 Hz, e i GRN amaro sparano meno.
- **Q2, specificità.** In G3, con solo zucchero, la differenza fra fame 1 e fame 0 resta sotto i 4 Hz, perché quei neuroni GABA sono muti senza amaro.
- **Q3, bersagli.** L'effetto di G3 sulla miscela 100 + 100 Hz supera quello di tutte e cinque le scelte casuali R1-R5.
- **Q4, lesione.** Con zucchero 100 + amaro 100 Hz a fame 1, F supera F_senza_sNPFR di almeno 4 Hz. Con solo zucchero la differenza resta sotto i 4 Hz.
- **Esplorativo.** Confronto dell'ampiezza con C_diretto, e la variante a soglia T.

## Come leggere gli esiti

- Q1-Q3 confermate: il freno GABA del connettoma basta a trasformare un segnale diffuso (sNPF) in un effetto specifico sull'amaro, come negli animali. È la prima parte del modello in cui il connettoma fa un lavoro non imposto.
- Q1 confermata ma Q3 no: l'effetto non dipende da quali neuroni GABA, quindi è un effetto generico di più inibizione.
- Q1 smentita: anche con guadagno ×4 il freno non basta, o le altre uscite di quei neuroni compensano. Va capito guardando i GRN amaro e gli altri bersagli.
