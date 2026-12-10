# E6 su Tesla T4

```
{
  "device": "cuda",
  "gpu": "Tesla T4",
  "torch": "2.14.1+cu130",
  "small_net": {
    "spikes_numpy": 9433,
    "spikes_gpu": 9433,
    "identical": true,
    "r_counts": 1.0
  },
  "speed": [
    {
      "batch": 10,
      "seconds": 19.7,
      "s_per_trial": 1.97
    },
    {
      "batch": 30,
      "seconds": 38.5,
      "s_per_trial": 1.28
    },
    {
      "batch": 100,
      "seconds": 104.4,
      "s_per_trial": 1.04
    }
  ]
}
```

| Ingresso | Neurone | NumPy (T0) | GPU | p (Welch) |
| --- | --- | --- | --- | --- |
| 0 Hz | MN9_L | 0.0 ± 0.0 | 0.0 ± 0.0 | nan |
| 0 Hz | MN9_R | 0.0 ± 0.0 | 0.0 ± 0.0 | nan |
| 25 Hz | MN9_L | 0.1 ± 0.4 | 0.0 ± 0.0 | 0.33 |
| 25 Hz | MN9_R | 0.1 ± 0.3 | 0.0 ± 0.0 | 0.16 |
| 50 Hz | MN9_L | 10.4 ± 4.9 | 11.0 ± 5.1 | 0.63 |
| 50 Hz | MN9_R | 12.7 ± 6.0 | 13.6 ± 6.4 | 0.59 |
| 100 Hz | MN9_L | 48.8 ± 5.3 | 46.8 ± 4.4 | 0.12 |
| 100 Hz | MN9_R | 60.6 ± 4.6 | 61.6 ± 5.8 | 0.48 |
| 200 Hz | MN9_L | 63.1 ± 5.4 | 63.0 ± 5.3 | 0.94 |
| 200 Hz | MN9_R | 88.8 ± 4.2 | 89.7 ± 5.4 | 0.45 |