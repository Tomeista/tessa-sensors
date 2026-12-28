| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.917 [0.863, 0.963] | 0.017 | 44.0 | 62.4 | 0.037 | yes | 1 |
| FD001 | gaussian | 0.923 [0.873, 0.963] | 0.023 | 48.7 | 62.5 | 0.039 | yes | 2 |
| FD001 | ensemble | 0.940 [0.893, 0.980] | 0.040 | 52.0 | 63.7 | 0.061 | yes | 3 |
| FD001 | conformal | 0.917 [0.870, 0.963] | 0.017 | 50.3 | 65.2 | 0.025 | yes | 4 |
| FD001 | mc_dropout | 0.960 [0.920, 0.990] | 0.060 | 58.0 | 67.2 | 0.072 | no | 5 |
| FD002 | ensemble_conformal | 0.938 [0.911, 0.963] | 0.038 | 47.1 | 55.9 | 0.038 | yes | 1 |
| FD002 | gaussian | 0.949 [0.927, 0.969] | 0.049 | 51.8 | 58.9 | 0.046 | yes | 2 |
| FD002 | conformal | 0.933 [0.906, 0.958] | 0.033 | 54.8 | 64.2 | 0.035 | yes | 3 |
| FD002 | ensemble | 0.960 [0.939, 0.979] | 0.060 | 54.2 | 59.1 | 0.063 | no | 4 |
| FD002 | mc_dropout | 0.969 [0.952, 0.985] | 0.069 | 59.1 | 62.8 | 0.079 | no | 5 |
| FD003 | ensemble_conformal | 0.910 [0.860, 0.953] | 0.010 | 42.9 | 64.4 | 0.033 | yes | 1 |
| FD003 | ensemble | 0.937 [0.893, 0.973] | 0.037 | 50.7 | 64.6 | 0.033 | yes | 2 |
| FD003 | gaussian | 0.933 [0.890, 0.970] | 0.033 | 51.0 | 66.6 | 0.028 | yes | 3 |
| FD003 | mc_dropout | 0.947 [0.907, 0.977] | 0.047 | 59.4 | 69.2 | 0.061 | yes | 4 |
| FD003 | conformal | 0.887 [0.837, 0.930] | 0.013 | 50.5 | 69.6 | 0.017 | yes | 5 |
| FD004 | ensemble | 0.903 [0.871, 0.934] | 0.003 | 52.9 | 70.6 | 0.020 | yes | 1 |
| FD004 | gaussian | 0.892 [0.860, 0.925] | 0.008 | 52.8 | 72.4 | 0.022 | yes | 2 |
| FD004 | mc_dropout | 0.922 [0.895, 0.949] | 0.022 | 59.2 | 73.2 | 0.038 | yes | 3 |
| FD004 | ensemble_conformal | 0.859 [0.820, 0.897] | 0.041 | 45.9 | 73.5 | 0.044 | yes | 4 |
| FD004 | conformal | 0.867 [0.832, 0.902] | 0.033 | 53.9 | 82.1 | 0.033 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.8).
