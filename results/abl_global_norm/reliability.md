| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.917 [0.863, 0.963] | 0.017 | 44.3 | 61.6 | 0.035 | yes | 1 |
| FD001 | gaussian | 0.923 [0.873, 0.963] | 0.023 | 48.7 | 62.5 | 0.039 | yes | 2 |
| FD001 | ensemble | 0.937 [0.887, 0.977] | 0.037 | 51.4 | 62.9 | 0.052 | yes | 3 |
| FD001 | conformal | 0.917 [0.870, 0.963] | 0.017 | 50.3 | 65.2 | 0.025 | yes | 4 |
| FD001 | mc_dropout | 0.953 [0.913, 0.987] | 0.053 | 57.7 | 67.1 | 0.070 | no | 5 |
| FD002 | ensemble_conformal | 0.936 [0.909, 0.960] | 0.036 | 50.0 | 56.8 | 0.032 | yes | 1 |
| FD002 | conformal | 0.950 [0.929, 0.968] | 0.050 | 59.2 | 66.6 | 0.040 | yes | 2 |
| FD002 | gaussian | 0.955 [0.934, 0.973] | 0.055 | 55.6 | 61.3 | 0.047 | no | 3 |
| FD002 | mc_dropout | 0.970 [0.954, 0.985] | 0.070 | 61.6 | 64.5 | 0.073 | no | 4 |
| FD002 | ensemble | 0.973 [0.956, 0.987] | 0.073 | 57.9 | 60.6 | 0.059 | no | 5 |
| FD003 | ensemble_conformal | 0.897 [0.847, 0.943] | 0.003 | 43.0 | 65.1 | 0.021 | yes | 1 |
| FD003 | ensemble | 0.937 [0.890, 0.973] | 0.037 | 49.7 | 65.3 | 0.033 | yes | 2 |
| FD003 | gaussian | 0.933 [0.890, 0.970] | 0.033 | 51.0 | 66.6 | 0.028 | yes | 3 |
| FD003 | conformal | 0.887 [0.837, 0.930] | 0.013 | 50.5 | 69.6 | 0.017 | yes | 4 |
| FD003 | mc_dropout | 0.957 [0.923, 0.983] | 0.057 | 58.9 | 69.5 | 0.055 | no | 5 |
| FD004 | gaussian | 0.913 [0.883, 0.941] | 0.013 | 61.8 | 78.0 | 0.025 | yes | 1 |
| FD004 | ensemble | 0.909 [0.878, 0.940] | 0.009 | 61.0 | 79.2 | 0.032 | yes | 2 |
| FD004 | mc_dropout | 0.922 [0.895, 0.949] | 0.022 | 66.7 | 79.9 | 0.035 | yes | 3 |
| FD004 | ensemble_conformal | 0.872 [0.837, 0.907] | 0.028 | 52.8 | 80.5 | 0.039 | yes | 4 |
| FD004 | conformal | 0.880 [0.845, 0.914] | 0.020 | 60.6 | 86.7 | 0.035 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.8).
