| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble | 0.904 [0.850, 0.948] | 0.004 | 43.3 | 61.2 | 0.027 | yes | 1 |
| FD001 | ensemble_conformal | 0.900 [0.846, 0.944] | 0.000 | 44.3 | 61.5 | 0.035 | yes | 2 |
| FD001 | mc_dropout | 0.914 [0.870, 0.950] | 0.014 | 48.2 | 63.8 | 0.046 | yes | 3 |
| FD001 | gaussian | 0.877 [0.825, 0.920] | 0.023 | 42.4 | 64.8 | 0.044 | yes | 4 |
| FD001 | conformal | 0.917 [0.873, 0.956] | 0.017 | 52.1 | 66.0 | 0.029 | yes | 5 |
| FD002 | ensemble_conformal | 0.919 [0.892, 0.946] | 0.019 | 45.5 | 58.8 | 0.026 | yes | 1 |
| FD002 | ensemble | 0.928 [0.902, 0.954] | 0.028 | 47.3 | 59.1 | 0.039 | yes | 2 |
| FD002 | gaussian | 0.917 [0.891, 0.941] | 0.017 | 47.3 | 61.7 | 0.032 | yes | 3 |
| FD002 | mc_dropout | 0.938 [0.917, 0.959] | 0.038 | 52.7 | 63.0 | 0.048 | yes | 4 |
| FD002 | conformal | 0.929 [0.905, 0.951] | 0.029 | 54.7 | 66.7 | 0.028 | yes | 5 |
| FD003 | ensemble | 0.895 [0.849, 0.936] | 0.005 | 41.8 | 58.8 | 0.030 | yes | 1 |
| FD003 | ensemble_conformal | 0.893 [0.849, 0.934] | 0.007 | 41.8 | 59.1 | 0.045 | yes | 2 |
| FD003 | mc_dropout | 0.889 [0.845, 0.930] | 0.011 | 42.7 | 61.3 | 0.024 | yes | 3 |
| FD003 | conformal | 0.894 [0.850, 0.934] | 0.006 | 49.6 | 68.0 | 0.040 | yes | 4 |
| FD003 | gaussian | 0.840 [0.787, 0.888] | 0.060 | 36.7 | 64.5 | 0.047 | no | 5 |
| FD004 | ensemble | 0.916 [0.887, 0.942] | 0.016 | 46.8 | 62.6 | 0.030 | yes | 1 |
| FD004 | ensemble_conformal | 0.880 [0.848, 0.910] | 0.020 | 41.0 | 63.3 | 0.040 | yes | 2 |
| FD004 | mc_dropout | 0.908 [0.882, 0.933] | 0.008 | 49.7 | 67.3 | 0.034 | yes | 3 |
| FD004 | gaussian | 0.883 [0.854, 0.911] | 0.017 | 44.1 | 67.4 | 0.027 | yes | 4 |
| FD004 | conformal | 0.883 [0.854, 0.911] | 0.017 | 50.8 | 72.6 | 0.037 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble** (mean rank 1.2).
