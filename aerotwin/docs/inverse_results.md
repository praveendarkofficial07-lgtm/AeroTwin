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
