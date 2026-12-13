# Esperimento 5 · M2: i primi clamp sulla mosca virtuale

Bozza del 13/12/2026, da approvare prima del lancio. Contesto: strategia S2, M1c.

## In una riga
Fissiamo glucosio (G) e insulina (DILP) nell'emolinfa, come in un clamp, e guardiamo come si sposta la curva del PER.

## Schema
```
 CLAMP (stato fisso)            REGOLE DEL BAGNO                MANOPOLE (M1)             TEST (1 s)
 G  ──────────────┐                                                                     
                  ├─► DILP = secrezione(G)  ──┐                                          
 DILP infusa ─────┘   (sensibilità K)         ├─► manopola zucchero g_s ─► GRN zucchero ─┐
                                              │   (H-insulina: segue DILP;               ├─► MN9 = PER
 AKH = f(G[, DILP]) ──────────────────────────┴─► manopola amaro g_b ──► GABA6 ─► GRN amaro┘
                                                   H-glucosio: segue G)
```

## Le condizioni
Unità: multipli del basale (basale = mosca nutrita, G = DILP = AKH = 1).
1. **Basale.** G = 1, DILP = 1. È il controllo di B0m e M1.
2. **Clamp euglicemico iperinsulinemico.** G = 1; DILP = 1, 2, 4.
3. **Clamp iperglicemico a 6 gradini.** G = 1; 1,5; 2; 3; 4; 6. DILP segue la secrezione:
   DILP(G) = 5 · G² / (G² + K²), con K = 2 (normale; DILP(1) = 1). Variante "secrezione ridotta": K = 4.
4. **Controllo positivo: digiuno** (riferimento di M1): DILP = 0,25, AKH = 4.

## Dalle variabili alle manopole (ipotesi, da confrontare)
- **Manopola zucchero**, g_s = −ln(x) / ln 4, limitata fra −0,9 e 1. Con x = 0,25 (digiuno) g_s = 1, cioè il valore di M1.
  - **H-insulina:** x = DILP. **H-glucosio:** x = G.
  - Variante "insulino-resistenza": la manopola risponde a metà (g_s dimezzato quando x > 1).
- **Manopola amaro**, g_b = 10 · ln(AKH) / ln 4, limitata fra 0 e 10 (AKH = 4 dà g_b = 10, il massimo di M1).
  AKH = 1/G (variante A1) oppure 1/(G · DILP) (variante A2: l'insulina sopprime AKH, come il glucagone nell'uomo).

## Cosa prevedono le ipotesi (calcolate prima di simulare)
| Condizione | g_s con H-insulina | g_s con H-glucosio |
| --- | --- | --- |
| Basale | 0 | 0 |
| Euglicemico, DILP 2 / 4 | −0,50 / −0,90 | 0 / 0 |
| Iperglicemico G 1,5 / 2 / 3 / ≥ 4 (K = 2) | −0,42 / −0,66 / −0,90 / −0,90 | −0,29 / −0,50 / −0,79 / −0,90 |
| Secrezione ridotta (K = 4), G = 1 / 2 / 3 | +0,88 / 0 / −0,42 | 0 / −0,50 / −0,79 |

- Il clamp euglicemico è quello che distingue le due ipotesi: con H-insulina il PER diventa "da sazio" a glicemia normale, con H-glucosio non cambia.
- In tutti i clamp AKH ≤ 1, quindi la manopola amaro resta a 0: la via dell'amaro si muove solo verso l'ipoglicemia o il digiuno.
- Con secrezione ridotta e H-insulina la mosca è "affamata" a glicemia normale (g_s = 0,88). È un fenotipo da confrontare con i pazienti.

## Simulazione
Una sola tabella di riferimento: curva del PER (GRN zucchero 25-150 Hz, stimolo morbido, 30 prove) per g_s = −0,9; −0,75; −0,5; −0,25; 0; 0,5; 1 (56 job). Ogni condizione si legge poi per interpolazione su g_s (S50, MN9 a 65 Hz), e si verificano con simulazioni dirette due punti (euglicemico DILP 4; iperglicemico G 3).

## E il trealosio?
Nei clamp a stato stazionario il trealosio è in equilibrio con G (dT/dt = 0, quindi T = G · k_GT / k_TG, con k_TG che cresce con AKH): segue G e non ha una via propria verso i neuroni (nessun recettore neuronale noto; ipotesi H-energia spenta, attiva solo sotto soglia). Per questo non compare come manopola. Lo si riporta comunque per ogni condizione (T calcolato), e si aggiunge una condizione nulla esplicita: **trealosio clampato** (T = 2 o 0,5 con G = 1), per cui entrambe le ipotesi prevedono PER invariato (previsione P3 del documento S2). Se un giorno servirà distinguerlo, servirà la via gliale.

## Cosa non sappiamo (dichiarato ora)
- Il lato "più sazio del nutrito" (g_s < 0) non è calibrato da nessun dato: Inagaki copre solo il digiuno. La pendenza è estesa per simmetria; come variante si usa metà pendenza.
- I valori di digiuno (DILP 0,25, AKH 4) sono ipotesi, non misure.
- Le soglie restano in Hz di GRN (conversione in mM aperta, esperimento 4).
