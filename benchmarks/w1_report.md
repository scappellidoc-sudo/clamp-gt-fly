# W1: sensitivity of the PER threshold to w_syn, with the soft stimulus

30 trials per point. S50 in Hz of the sweet GRNs, read at 36.2 Hz of MN9; sensitivity = S50(fed, w = 1) / S50. g = 0 is the fed state, g = 1 the fasted one. The GRN column is what the same stimulus drives the GRNs to, which w_syn also changes. A value marked < is at the lowest rate tested (25 Hz): the true S50 lies below it.

| state | w_syn (× 0.275) | GRN at the 65 Hz stimulus | S50 (Hz) | sensitivity |
| --- | --- | --- | --- | --- |
| fed | 0.8 | 68.2 | 106.6 | 0.60x |
| fed | 0.9 | 66.4 | 78.2 | 0.82x |
| fed | 1 | 64.9 | 64.2 | 1.00x |
| fed | 1.1 | 63.5 | 54.4 | 1.18x |
| fed | 1.2 | 62.2 | 48.4 | 1.32x |
| fasted (g = 1) | 0.8 | 66.4 | 54.1 | 1.19x |
| fasted (g = 1) | 0.9 | 63.8 | 39.5 | 1.62x |
| fasted (g = 1) | 1 | 61.3 | 30.7 | 2.09x |
| fasted (g = 1) | 1.1 | 58.5 | < 25.0 | > 2.57x |
| fasted (g = 1) | 1.2 | 55.7 | < 25.0 | > 2.57x |

## The state effect, within each w_syn

The quantity the experiments report is the shift between states at one w_syn, not the absolute threshold.

| w_syn (× 0.275) | fed S50 | fasted S50 | fed / fasted |
| --- | --- | --- | --- |
| 0.8 | 106.6 | 54.1 | 1.97x |
| 0.9 | 78.2 | 39.5 | 1.98x |
| 1 | 64.2 | 30.7 | 2.09x |
| 1.1 | 54.4 | < 25.0 | > 2.18x |
| 1.2 | 48.4 | < 25.0 | > 1.94x |
