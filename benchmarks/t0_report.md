# Traguardo 0: B0 blindato

Sweep del 8 dicembre 2026 su GitHub Actions ([run 48122317598](https://github.com/scappellidoc-sudo/clamp-gt-fly/actions/runs/48122317598), config `configs/t0_hardening.yaml`): 7 varianti x 6 intensità x 30 trial, più 6 x 30 trial col codice Brian2 originale di Shiu. 1.440 trial in tutto, FAFB v783.

## Cosa dice

1. **Il motore è equivalente a Brian2.** Su MN9 nessuna differenza significativa a nessuna intensità (12 confronti, il più basso p = 0,05 su MN9 destro a 100 Hz: 60,6 contro 63,3 Hz, atteso per caso su 12 test). Sull'intero cervello la correlazione dei rate è 0,9995-0,9998 fra 50 e 200 Hz, con gli stessi neuroni attivi (395 contro 395 a 100 Hz).
2. **30 trial bastano.** Con n = 30 per gruppo si vede una differenza di circa 4 Hz su MN9 (alfa 0,05, potenza 80%). Per vedere 5 Hz ne servono 18-23.
3. **Il pre-stimolo di 200 ms non introduce artefatti.** Con stato spento la curva coincide con la base a tutte le intensità (p da 0,26 a 0,87).
4. **Il peso sinaptico è il parametro critico.** Con w_syn −20% MN9 a 100 Hz scende da 49 a 16 Hz, e a 50 Hz si spegne. Con +20% a 50 Hz sale da 10 a 34 Hz. Il peso sposta la soglia dell'arco. Quindi conviene leggere solo effetti relativi (stato contro controllo, a parità di peso) e non valori assoluti, e ricordare che un effetto di stato grande quanto un cambio di guadagno del 20% è indistinguibile da un errore di calibrazione.
5. **La zona utile è 50-100 Hz di ingresso.** Sotto i 25 Hz MN9 è muto, a 200 Hz è vicino al tetto. È lì che vanno cercati gli effetti di stato.
6. **La lista di Shiu e i due lati non sono equivalenti.**
    - I 20 GRN della lista di Shiu sono tutti a sinistra e, nelle annotazioni FlyWire attuali, solo 11 sono `sugar` o `sugar/low_salt` (4 `putative_attractive`, 5 `high_salt/heavy_metal`).
    - I 33 GRN zucchero annotati a sinistra danno più risposta della lista di Shiu a 50 Hz (22 / 36 Hz contro 10 / 13 Hz).
    - **I 24 GRN zucchero annotati a destra quasi non attivano MN9**, nemmeno a 200 Hz (4,6 / 2,4 Hz). Nel grafo hanno in media 125 sinapsi in uscita per neurone contro 265 a sinistra: probabile ricostruzione meno completa del lato destro, da verificare.
    - Stimolando i due lati insieme la curva non è monotona (a 100 Hz MN9 è più basso che col solo lato sinistro), quindi il lato destro recluta inibizione.

## Verifica del lato destro su FAFB

Sinapsi in uscita per neurone (mediana), sinistra / destra, dalle annotazioni FlyWire e dal grafo v783:

| Classe | Neuroni sx / dx | Sinapsi in uscita sx / dx |
| --- | --- | --- |
| GRN zucchero | 20 / 12 | 250 / 169 |
| GRN zucchero / sale basso | 13 / 12 | 170 / 60 |
| GRN amaro | 21 / 21 | 158 / 86 |
| GRN acqua | 15 / 15 | 204 / 48 |
| taste peg | 37 / 36 | 149 / 74 |
| olfattivi (tutti) | 1.118 / 1.134 | 122 / 121 |
| meccanosensoriali (tutti) | 1.367 / 1.300 | 51 / 54 |
| igrosensoriali (tutti) | 39 / 35 | 333 / 299 |

Il deficit riguarda tutte le classi gustative del nervo labiale a destra, e nessun'altra modalità sensoriale. Le vie a tre sinapsi verso MN9 esistono da entrambi i lati con peso confrontabile; il lato destro non porta i primi interneuroni a soglia. Interpretazione più probabile: ricostruzione incompleta degli assoni gustativi destri in FAFB, non asimmetria biologica.

## Verifica su BANC v888

Metadati ed edgelist dal deposito Dataverse (doi:10.7910/DVN/7WTH1N), analizzati in GitHub Actions con `experiments/banc_side_check.py`. Mediane per neurone, sinistra / destra:

| Neuroni del labello (BANC) | n sx / dx | proofread sx / dx | cavo (µm) sx / dx | sinapsi in uscita sx / dx |
| --- | --- | --- | --- | --- |
| GRN delle setole gustative | 111 / 121 | 86% / 99% | 155 / 293 | 24 / 129 |
| GRN dei taste peg | 31 / 30 | 100% / 97% | 160 / 220 | 37 / 74 |
| neuroni tattili dei taste peg | 40 / 37 | 90% / 100% | 197 / 334 | 35 / 131 |

Nel tipo LB3b, simile allo zucchero in FAFB, i neuroni in BANC sono 20 / 40 con 17 / 123 sinapsi in uscita. I GRN delle zampe sono invece simmetrici (zampa anteriore 105 / 88, mediana 128 / 128, posteriore 83 / 89), e così le altre modalità.

**Conclusione.** In entrambi i cervelli i neuroni del labello di un solo lato sono ricostruiti in modo incompleto. In BANC la parte troncata è a sinistra, con cavo dimezzato e sia i gustativi sia i tattili colpiti; in FAFB è a destra. Un deficit che cambia lato da un animale all'altro e colpisce solo il nervo labiale è un limite della ricostruzione di quella regione, non biologia. Il lato buono è il sinistro in FAFB e il destro in BANC.

## Conseguenze per i prossimi passi

- Il riferimento resta la lista di Shiu, per confrontarsi col paper. Per gli esperimenti di stato conviene usare i GRN annotati del lato sinistro, che sono quelli più completi, e dichiararlo.
- Le curve di stato vanno fatte a 50 e 100 Hz, con 30 trial, riportando la differenza dal controllo e non il valore assoluto.
- Gli esperimenti di stato su FAFB usano i GRN del lato sinistro; su BANC quelli del lato destro. Va dichiarato nei metodi come limite dei dati.

## Tabelle complete

Generate da `experiments/report_t0.py`. Ogni cella delle curve: MN9 sinistra / MN9 destra, Hz, media ± deviazione standard. Dati per trial e per neurone negli artifact del run; riassunto in `t0_summary.csv`.

30 trial per condizione, trial di 1000 ms. Rate di MN9 in Hz, media ± deviazione standard.

### Curve per variante

| Variante | 0 Hz | 10 Hz | 25 Hz | 50 Hz | 100 Hz | 200 Hz |
| --- | --- | --- | --- | --- | --- | --- |
| base | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.1 ± 0.4 / 0.1 ± 0.3 | 10.4 ± 4.9 / 12.7 ± 6.0 | 48.8 ± 5.3 / 60.6 ± 4.6 | 63.1 ± 5.4 / 88.8 ± 4.2 |
| w080 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.2 / 0.0 ± 0.0 | 16.1 ± 4.6 / 20.8 ± 5.5 | 53.4 ± 4.0 / 77.6 ± 4.3 |
| w120 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 1.8 ± 2.2 / 2.5 ± 3.0 | 34.4 ± 3.3 / 41.9 ± 4.2 | 53.6 ± 4.5 / 71.4 ± 5.6 | 66.8 ± 6.0 / 96.9 ± 6.4 |
| tpre200 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 9.9 ± 4.3 / 12.5 ± 5.4 | 47.4 ± 5.5 / 61.8 ± 5.0 | 61.6 ± 5.2 / 89.1 ± 5.6 |
| annot_left | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.2 ± 0.6 / 0.4 ± 0.9 | 22.1 ± 3.9 / 35.9 ± 5.0 | 49.2 ± 5.2 / 74.7 ± 4.7 | 58.5 ± 5.4 / 94.1 ± 6.2 |
| annot_right | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.4 ± 1.1 / 0.4 ± 0.9 | 4.6 ± 2.5 / 2.4 ± 2.0 |
| annot_both | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.5 ± 1.2 / 1.0 ± 1.6 | 24.8 ± 5.4 / 34.7 ± 7.4 | 26.5 ± 9.9 / 42.0 ± 11.3 | 48.8 ± 4.4 / 78.3 ± 6.1 |
| brian2 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 0.0 ± 0.0 / 0.0 ± 0.0 | 11.2 ± 4.3 / 13.4 ± 4.8 | 48.5 ± 5.9 / 63.3 ± 5.6 | 62.2 ± 4.9 / 89.3 ± 3.8 |

Ogni cella: MN9 sinistra / MN9 destra.

### Accordo con Brian2 (codice originale di Shiu)

| Ingresso | MN9_L flystate | MN9_L Brian2 | p (Welch) | MN9_R flystate | MN9_R Brian2 | p (Welch) | r sui neuroni attivi | neuroni attivi flystate / Brian2 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 ± 0.0 | 0.0 ± 0.0 |  | 0.0 ± 0.0 | 0.0 ± 0.0 |  |  | 0 / 0 |
| 10 Hz | 0.0 ± 0.0 | 0.0 ± 0.0 |  | 0.0 ± 0.0 | 0.0 ± 0.0 |  | 0.9907 | 40 / 39 |
| 25 Hz | 0.1 ± 0.4 | 0.0 ± 0.0 | 0.33 | 0.1 ± 0.3 | 0.0 ± 0.0 | 0.16 | 0.9982 | 89 / 75 |
| 50 Hz | 10.4 ± 4.9 | 11.2 ± 4.3 | 0.47 | 12.7 ± 6.0 | 13.4 ± 4.8 | 0.63 | 0.9995 | 340 / 357 |
| 100 Hz | 48.8 ± 5.3 | 48.5 ± 5.9 | 0.84 | 60.6 ± 4.6 | 63.3 ± 5.6 | 0.05 | 0.9996 | 395 / 395 |
| 200 Hz | 63.1 ± 5.4 | 62.2 ± 4.9 | 0.49 | 88.8 ± 4.2 | 89.3 ± 3.8 | 0.63 | 0.9998 | 446 / 447 |

p alto = nessuna differenza rilevabile fra i due simulatori con questi trial.

### Potenza statistica (variante base)

Differenza minima rilevabile fra due condizioni con n trial per gruppo, alfa 0,05 bilaterale, potenza 80%: 2,8 × sd × √(2/n).

| Ingresso | sd MN9_L | sd MN9_R | minima rilevabile con n = 30 (Hz) | n per vedere 5 Hz |
| --- | --- | --- | --- | --- |
| 25 Hz | 0.4 | 0.3 | 0.3 | 1 |
| 50 Hz | 4.9 | 6.0 | 4.3 | 23 |
| 100 Hz | 5.3 | 4.6 | 3.8 | 18 |
| 200 Hz | 5.4 | 4.2 | 3.9 | 19 |

### Sensibilità: peso sinaptico −20%

w_syn = 0,22 mV invece di 0,275.

| Ingresso | MN9_L base | MN9_L w080 | p | MN9_R base | MN9_R w080 | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.0 | 0.326 | 0.1 | 0.0 | 0.161 |
| 50 Hz | 10.4 | 0.0 | 0.000 | 12.7 | 0.0 | 0.000 |
| 100 Hz | 48.8 | 16.1 | 0.000 | 60.6 | 20.8 | 0.000 |
| 200 Hz | 63.1 | 53.4 | 0.000 | 88.8 | 77.6 | 0.000 |

### Sensibilità: peso sinaptico +20%

w_syn = 0,33 mV invece di 0,275.

| Ingresso | MN9_L base | MN9_L w120 | p | MN9_R base | MN9_R w120 | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 1.8 | 0.000 | 0.1 | 2.5 | 0.000 |
| 50 Hz | 10.4 | 34.4 | 0.000 | 12.7 | 41.9 | 0.000 |
| 100 Hz | 48.8 | 53.6 | 0.000 | 60.6 | 71.4 | 0.000 |
| 200 Hz | 63.1 | 66.8 | 0.017 | 88.8 | 96.9 | 0.000 |

### Pre-stimolo di 200 ms con stato spento

Deve coincidere con la base: altrimenti il disegno v0.3 introduce un artefatto. Lettura 200-1000 ms, rate riportato sugli 800 ms.

| Ingresso | MN9_L base | MN9_L tpre200 | p | MN9_R base | MN9_R tpre200 | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.0 | 0.326 | 0.1 | 0.0 | 0.161 |
| 50 Hz | 10.4 | 9.9 | 0.682 | 12.7 | 12.5 | 0.874 |
| 100 Hz | 48.8 | 47.4 | 0.311 | 60.6 | 61.8 | 0.356 |
| 200 Hz | 63.1 | 61.6 | 0.263 | 88.8 | 89.1 | 0.780 |

### GRN zucchero annotati, lato sinistro

Stimolo dai GRN `sugar` e `sugar/low_salt` delle annotazioni FlyWire invece della lista di Shiu.

| Ingresso | MN9_L base | MN9_L annot_left | p | MN9_R base | MN9_R annot_left | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.2 | 0.274 | 0.1 | 0.4 | 0.048 |
| 50 Hz | 10.4 | 22.1 | 0.000 | 12.7 | 35.9 | 0.000 |
| 100 Hz | 48.8 | 49.2 | 0.749 | 60.6 | 74.7 | 0.000 |
| 200 Hz | 63.1 | 58.5 | 0.002 | 88.8 | 94.1 | 0.000 |

### GRN zucchero annotati, lato destro

Stimolo dai GRN `sugar` e `sugar/low_salt` delle annotazioni FlyWire invece della lista di Shiu.

| Ingresso | MN9_L base | MN9_L annot_right | p | MN9_R base | MN9_R annot_right | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.0 | 0.326 | 0.1 | 0.0 | 0.161 |
| 50 Hz | 10.4 | 0.0 | 0.000 | 12.7 | 0.0 | 0.000 |
| 100 Hz | 48.8 | 0.4 | 0.000 | 60.6 | 0.4 | 0.000 |
| 200 Hz | 63.1 | 4.6 | 0.000 | 88.8 | 2.4 | 0.000 |

### GRN zucchero annotati, entrambi i lati

Stimolo dai GRN `sugar` e `sugar/low_salt` delle annotazioni FlyWire invece della lista di Shiu.

| Ingresso | MN9_L base | MN9_L annot_both | p | MN9_R base | MN9_R annot_both | p |
| --- | --- | --- | --- | --- | --- | --- |
| 0 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 10 Hz | 0.0 | 0.0 |  | 0.0 | 0.0 |  |
| 25 Hz | 0.1 | 0.5 | 0.053 | 0.1 | 1.0 | 0.005 |
| 50 Hz | 10.4 | 24.8 | 0.000 | 12.7 | 34.7 | 0.000 |
| 100 Hz | 48.8 | 26.5 | 0.000 | 60.6 | 42.0 | 0.000 |
| 200 Hz | 63.1 | 48.8 | 0.000 | 88.8 | 78.3 | 0.000 |

