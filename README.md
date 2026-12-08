# clamp-gt-fly

Stato metabolico (glucosio, trealosio, fruttosio, DILP) sul connettoma di *Drosophila*, per arrivare un giorno a far girare dati di paziente (CGM, clamp, pompa, pasti) sul cervello della mosca.

Il piano completo è nel documento "Piano: dal connettoma allo stato metabolico al comportamento" (8 dicembre 2026). Il protocollo v0.3 resta il riferimento biologico.

## Architettura

Quattro moduli, ognuno con una sola interfaccia:

| Modulo | Cosa fa | Dove | Stato |
| --- | --- | --- | --- |
| M1 Fisiologia lenta | pasti e insulina diventano G, T, F, DILP, AKH nel tempo | `flystate/physiology.py` | da fare (traguardo 3) |
| M2 Accoppiamento | quali neuroni vedono lo stato e come: drive, soglia, guadagno | `coupling.yaml`, `flystate/state.py` | regole v0.3 portate |
| M3 Rete LIF | modello di Shiu et al. 2024 su FAFB v783, vettoriale sui trial | `flystate/engine.py` | validato contro Brian2 |
| M4 Lettura | latenza, rate, picco, P(risposta) per effettore | `flystate/readout.py` | fatto |

Il clamp del protocollo v0.3 salta M1 e fissa lo stato a mano.

## Uso

```bash
pip install -e .[dev]
python -m flystate.data                       # scarica FAFB v783 in data/ (circa 100 MB)
python experiments/b0_per.py --seeds 10       # benchmark B0, PER senza stato
pytest                                         # test, incluso il confronto spike-per-spike con Brian2
```

## Il motore

`flystate/engine.py` riscrive il LIF di Shiu in numpy, con le stesse equazioni e costanti. Rispetto a Brian2:

- gira molti trial insieme (condizioni x semi in un solo batch);
- gli stimoli hanno onset e offset, per i 200 ms di stato prima dello stimolo;
- lo stato entra per neurone in tre modi: drive tonico in Hz, spostamento di soglia in mV, guadagno sulle sinapsi in uscita.

Validazione: su un neurone che riceve gli stessi spike presinaptici, i tempi di spike coincidono con Brian2 (test `test_matches_brian2_spike_for_spike`). Sull'intero cervello, GRN zucchero a 100 Hz, 8 trial ciascuno, la correlazione dei rate fra i 380 neuroni attivi è 0,9986, e i neuroni attivi sono gli stessi 380.

Un dettaglio che conta: Brian2 scarta l'input sinaptico che arriva a un neurone refrattario (le variabili sono `unless refractory`). Senza questa regola l'attività a valle risulta circa il 20% più alta.

## Benchmark

| # | Cosa | Stato |
| --- | --- | --- |
| B0 | PER a zucchero senza stato, sweep 0-200 Hz | vedi `benchmarks/b0_per_summary.csv` |
| B1 | il digiuno aumenta il PER a zucchero | da fare (traguardo 1) |
| B2 | il digiuno riduce il veto dell'amaro | da fare |
| B3 | Giant Fiber insensibile allo stato (controllo negativo) | da fare |
| B4 | il glucosio eccita CN e DH44 | da fare |

## Cartelle

- `flystate/` il pacchetto
- `coupling.yaml` la tabella stato-neuroni, con fonte e livello di evidenza per ogni regola
- `ids/` root ID FAFB v783 per ruolo (CB0701 = MN9, DNp01 = Giant Fiber)
- `experiments/` uno script per esperimento
- `benchmarks/` riassunti piccoli dei benchmark, versionati
- `legacy/` i notebook Colab del protocollo v0.3, intatti
- `data/`, `runs/` non versionati

## Dataset

FAFB / FlyWire v783 per ora. BANC v888 quando l'uscita è un motoneurone della corda: ID non mescolati.
