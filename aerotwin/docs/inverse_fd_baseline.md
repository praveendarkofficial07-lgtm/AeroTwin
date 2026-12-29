# FD Baseline: Noise and Sensor-Count Study

Init alpha: `0.02` | True alpha: `0.05`

| Sensors | Noise (%) | Recovered alpha | Rel. error | Time (s) |
| :---: | :---: | :---: | :---: | :---: |
| 20 | 0% | 0.05000 | 0.00% | 0.0067 |
| 20 | 2% | 0.05007 | 0.14% | 0.0009 |
| 20 | 5% | 0.05016 | 0.33% | 0.0009 |
| 10 | 0% | 0.05000 | 0.00% | 0.0009 |
| 10 | 2% | 0.05014 | 0.28% | 0.0009 |
| 10 | 5% | 0.05035 | 0.70% | 0.0011 |
| 5 | 0% | 0.05000 | 0.00% | 0.0009 |
| 5 | 2% | 0.05018 | 0.36% | 0.0009 |
| 5 | 5% | 0.05038 | 0.76% | 0.0007 |

The classical FD least-squares fit is orders of magnitude faster than the PINN and recovers `alpha` accurately even at 5 sensors and 5% noise on the clean analytical cube problem.
