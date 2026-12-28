| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.929 [0.884, 0.969] | 0.029 | 44.3 | 55.8 | 0.043 | yes | 1 |
| FD001 | gaussian | 0.926 [0.886, 0.962] | 0.026 | 48.4 | 59.5 | 0.039 | yes | 2 |
| FD001 | conformal | 0.909 [0.865, 0.950] | 0.009 | 50.5 | 62.9 | 0.031 | yes | 3 |
| FD001 | ensemble | 0.955 [0.917, 0.985] | 0.055 | 50.3 | 58.0 | 0.055 | no | 4 |
| FD001 | mc_dropout | 0.966 [0.933, 0.991] | 0.066 | 58.1 | 63.9 | 0.068 | no | 5 |
| FD002 | ensemble_conformal | 0.936 [0.910, 0.956] | 0.036 | 41.8 | 49.1 | 0.036 | yes | 1 |
| FD002 | gaussian | 0.939 [0.918, 0.956] | 0.039 | 46.0 | 54.2 | 0.039 | yes | 2 |
| FD002 | conformal | 0.926 [0.903, 0.945] | 0.026 | 50.2 | 59.0 | 0.029 | yes | 3 |
| FD002 | ensemble | 0.967 [0.948, 0.982] | 0.067 | 49.3 | 52.4 | 0.066 | no | 4 |
| FD002 | mc_dropout | 0.970 [0.957, 0.982] | 0.070 | 55.2 | 58.1 | 0.080 | no | 5 |
| FD003 | ensemble | 0.940 [0.904, 0.972] | 0.040 | 48.5 | 58.8 | 0.039 | yes | 1 |
| FD003 | gaussian | 0.906 [0.866, 0.943] | 0.006 | 44.9 | 59.3 | 0.023 | yes | 2 |
| FD003 | ensemble_conformal | 0.907 [0.864, 0.948] | 0.007 | 43.7 | 59.5 | 0.035 | yes | 3 |
| FD003 | conformal | 0.897 [0.854, 0.938] | 0.003 | 49.2 | 67.5 | 0.031 | yes | 4 |
| FD003 | mc_dropout | 0.955 [0.926, 0.980] | 0.055 | 53.9 | 61.8 | 0.057 | no | 5 |
| FD004 | ensemble | 0.927 [0.899, 0.952] | 0.027 | 50.6 | 64.1 | 0.026 | yes | 1 |
| FD004 | ensemble_conformal | 0.883 [0.851, 0.914] | 0.017 | 43.4 | 65.2 | 0.034 | yes | 2 |
| FD004 | gaussian | 0.903 [0.875, 0.929] | 0.003 | 49.2 | 67.9 | 0.020 | yes | 3 |
| FD004 | mc_dropout | 0.933 [0.910, 0.956] | 0.033 | 57.4 | 69.5 | 0.043 | yes | 4 |
| FD004 | conformal | 0.881 [0.848, 0.912] | 0.019 | 51.4 | 73.6 | 0.025 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.8).
