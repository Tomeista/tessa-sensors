| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble | 0.915 [0.869, 0.954] | 0.015 | 42.3 | 55.3 | 0.033 | yes | 1 |
| FD001 | ensemble_conformal | 0.916 [0.872, 0.954] | 0.016 | 43.0 | 55.7 | 0.027 | yes | 2 |
| FD001 | mc_dropout | 0.910 [0.868, 0.947] | 0.010 | 44.4 | 62.2 | 0.039 | yes | 3 |
| FD001 | gaussian | 0.858 [0.812, 0.901] | 0.042 | 38.4 | 63.5 | 0.057 | yes | 4 |
| FD001 | conformal | 0.912 [0.871, 0.949] | 0.012 | 50.6 | 67.1 | 0.030 | yes | 5 |
| FD002 | ensemble_conformal | 0.912 [0.886, 0.936] | 0.012 | 41.2 | 51.6 | 0.028 | yes | 1 |
| FD002 | ensemble | 0.927 [0.904, 0.949] | 0.027 | 44.1 | 51.8 | 0.034 | yes | 2 |
| FD002 | mc_dropout | 0.915 [0.893, 0.936] | 0.015 | 45.0 | 57.1 | 0.030 | yes | 3 |
| FD002 | gaussian | 0.884 [0.857, 0.908] | 0.016 | 39.4 | 57.1 | 0.023 | yes | 4 |
| FD002 | conformal | 0.907 [0.882, 0.930] | 0.007 | 49.3 | 63.8 | 0.027 | yes | 5 |
| FD003 | ensemble | 0.886 [0.839, 0.928] | 0.014 | 39.4 | 59.2 | 0.032 | yes | 1 |
| FD003 | ensemble_conformal | 0.906 [0.865, 0.943] | 0.006 | 42.3 | 59.8 | 0.039 | yes | 2 |
| FD003 | mc_dropout | 0.856 [0.811, 0.899] | 0.044 | 38.3 | 65.4 | 0.042 | yes | 3 |
| FD003 | conformal | 0.895 [0.854, 0.932] | 0.005 | 49.3 | 70.1 | 0.035 | yes | 4 |
| FD003 | gaussian | 0.815 [0.765, 0.863] | 0.085 | 32.5 | 69.9 | 0.075 | no | 5 |
| FD004 | ensemble_conformal | 0.888 [0.857, 0.917] | 0.012 | 39.0 | 58.5 | 0.030 | yes | 1 |
| FD004 | ensemble | 0.925 [0.897, 0.949] | 0.025 | 45.3 | 58.9 | 0.043 | yes | 2 |
| FD004 | gaussian | 0.883 [0.855, 0.908] | 0.017 | 42.0 | 64.3 | 0.037 | yes | 3 |
| FD004 | mc_dropout | 0.914 [0.890, 0.935] | 0.014 | 48.1 | 64.5 | 0.038 | yes | 4 |
| FD004 | conformal | 0.887 [0.858, 0.915] | 0.013 | 47.6 | 69.1 | 0.031 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble** (mean rank 1.5).
