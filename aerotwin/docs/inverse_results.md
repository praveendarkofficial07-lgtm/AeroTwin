# Inverse Problem Results (Sensor Data)

Data source: `data/inverse_alpha0p05_noise0.npz` (train=15 sensors, held-out=5 sensors)
True alpha: `0.05000000074505806` | Steps: `4000` | `lr_net=0.001`, `lr_alpha=0.003`, `w_pde=5.0`, `w_data=50.0`

## Summary

| Init alpha | Recovered alpha | Alpha rel. error | Held-out MAE | Held-out rel. L2 |
| :---: | :---: | :---: | :---: | :---: |
| 0.02 | 0.04827 | 3.45% | 8.3098e-03 | 3.83% |
| 0.20 | 0.04778 | 4.44% | 6.6861e-03 | 3.23% |

## Alpha vs. Training Step

### Start: `init_alpha = 0.02`
| Step | Alpha |
| :---: | :---: |
| 0 | 0.02000 |
| 1000 | 0.04697 |
| 2000 | 0.04989 |
| 3000 | 0.04884 |
| 4000 | 0.04827 |

### Start: `init_alpha = 0.2`
| Step | Alpha |
| :---: | :---: |
| 0 | 0.20000 |
| 1000 | 0.04941 |
| 2000 | 0.05034 |
| 3000 | 0.04792 |
| 4000 | 0.04778 |

## Noise and Sensor-Count Study (PINN)

Init alpha: `0.02` | True alpha: `0.05` | Steps: `2000`

| Sensors | Noise (%) | Recovered alpha | Rel. error | Time (s) |
| :---: | :---: | :---: | :---: | :---: |
| 20 | 0% | 0.05093 | 1.86% | 18.9 |
| 20 | 2% | 0.05102 | 2.04% | 17.7 |
| 20 | 5% | 0.05115 | 2.30% | 17.7 |
| 10 | 0% | 0.05085 | 1.70% | 18.0 |
| 10 | 2% | 0.05100 | 2.01% | 17.7 |
| 10 | 5% | 0.05107 | 2.14% | 17.7 |
| 5 | 0% | 0.04944 | 1.13% | 17.8 |
| 5 | 2% | 0.04975 | 0.50% | 17.7 |
| 5 | 5% | 0.05019 | 0.39% | 17.7 |

Recovery degrades most strongly at **5 sensors and 5% noise**, where fewer spatial points make it harder to separate PDE residuals from measurement noise.
