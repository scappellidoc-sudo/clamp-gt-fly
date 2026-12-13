# Esperimento 6 · M2b: manopole separate, stato cronico, H-energia

Scritto prima dei dati, 13/12/2026, dopo il confronto con la letteratura (quaderno, L1). Approvato da Simone nell'ordine
"prima M2b, poi l'app".

## Cosa cambia rispetto a M2
1. **Due manopole veloci sui GRN zucchero** (guadagno delle uscite), invece di una.
   - Dopamina (fame; Inagaki 2014): g_DA = clip(−ln(DILP)/ln 4, 0, 1). Sale solo quando DILP < 1.
   - Insulina sul recettore InR dei GRN (Arntsen 2026): g_InR = −½ · clip(ln(DILP)/ln 4, 0, 1,5). Agisce solo quando
     DILP > 1, con metà della pendenza di M2 (M2 era troppo ripido rispetto ai dati, L1), e minimo −0,75.
   - **La fame prevale** (Arntsen 2026: InR conta solo da sazi): g_InR efficace = g_InR · (1 − g_DA).
   - Guadagno totale: (1 + g_DA)(1 + g_InR efficace). Questi valori sono già coperti dalla tabella di M2 (g da −0,9 a 1):
     **nessuna nuova simulazione**.
2. **Stato cronico** (dieta zuccherina, OGT; May 2019): soglia dei GRN zucchero alzata di dv mV, fissata prima dello
   stimolo. Cambia *quanto spara* il GRN allo stesso zucchero, non quanto pesa la sua uscita. Giorni → dv da calibrare
   sulle figure di May 2019 (nessun effetto a 1 giorno, calo progressivo fino a 7-10 giorni). Simulazione: dv = 1, 2, 3,
   4 mV × g = −0,5, 0, 1 × curva intera (96 job).
3. **H-energia** (trealosio + glucosio sotto soglia): pesi sinaptici di tutta la rete × 0,9 e × 0,8, curva intera (16 job).
   Solo uno scenario, spento di default.
4. **Trealosio**: cursore nell'app. In equilibrio T = G · k (k cresce quando AKH scende). Agisce solo attraverso H-energia,
   se G + T scende sotto una soglia.
5. **AKH → sNPF → GABA6** (amaro): invariato da M2, tabella di M1c.

## Previsioni
- P1. dv riduce la frequenza misurata dei GRN allo stesso stimolo e sposta S50 a destra in modo graduale (non a gradino).
- P2. La manopola veloce agisce anche sopra lo stato cronico: g = 1 compensa almeno in parte dv = 2 mV (fame che vince
  sulla dieta, come nelle mosche di May 2019 testate dopo 18-24 h di digiuno).
- P3. w × 0,9 cambia S50 più di dv = 1 mV (la rete intera è più sensibile dei soli GRN, X1).
- P4. Già noto da M2, non una previsione: con le nuove manopole il clamp euglicemico con DILP 4 dà g = −0,5, che in M2
  porta MN9 a 0 Hz con GRN a 65 Hz. Dimezzare la pendenza non basta: il lato sazietà del modello è ripido di suo (la
  curva del PER è stretta: da 0 a metà massimo fra g −0,5 e 0). Si riporta come limite.

## Limiti dichiarati
Pendenza di InR e mappa giorni → dv senza calibrazione numerica finché non arrivano i valori delle figure. Combinazioni
amaro × zucchero non tabulate (l'app le mostra separate).
