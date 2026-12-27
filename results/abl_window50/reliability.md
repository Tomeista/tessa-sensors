| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.930 [0.880, 0.973] | 0.030 | 43.3 | 55.9 | 0.042 | yes | 1 |
| FD001 | gaussian | 0.937 [0.897, 0.970] | 0.037 | 51.8 | 62.5 | 0.050 | yes | 2 |
| FD001 | conformal | 0.910 [0.863, 0.953] | 0.010 | 50.3 | 63.6 | 0.028 | yes | 3 |
| FD001 | ensemble | 0.960 [0.923, 0.990] | 0.060 | 52.5 | 59.7 | 0.069 | no | 4 |
| FD001 | mc_dropout | 0.970 [0.940, 0.993] | 0.070 | 61.6 | 67.9 | 0.079 | no | 5 |
| FD002 | ensemble_conformal | 0.940 [0.914, 0.963] | 0.040 | 43.3 | 49.4 | 0.042 | yes | 1 |
| FD002 | conformal | 0.936 [0.912, 0.955] | 0.036 | 51.2 | 58.0 | 0.043 | yes | 2 |
| FD002 | gaussian | 0.959 [0.940, 0.974] | 0.059 | 48.2 | 52.7 | 0.045 | no | 3 |
| FD002 | ensemble | 0.972 [0.954, 0.987] | 0.072 | 50.1 | 52.9 | 0.069 | no | 4 |
| FD002 | mc_dropout | 0.985 [0.974, 0.994] | 0.085 | 56.9 | 58.4 | 0.088 | no | 5 |
| FD003 | gaussian | 0.943 [0.907, 0.973] | 0.043 | 48.0 | 58.2 | 0.032 | yes | 1 |
| FD003 | ensemble_conformal | 0.913 [0.867, 0.953] | 0.013 | 41.9 | 58.4 | 0.043 | yes | 2 |
| FD003 | conformal | 0.910 [0.867, 0.950] | 0.010 | 49.3 | 64.3 | 0.028 | yes | 3 |
| FD003 | mc_dropout | 0.963 [0.933, 0.987] | 0.063 | 56.5 | 62.1 | 0.065 | no | 4 |
| FD003 | ensemble | 0.963 [0.927, 0.990] | 0.063 | 51.2 | 59.9 | 0.049 | no | 5 |
| FD004 | ensemble | 0.915 [0.884, 0.945] | 0.015 | 49.6 | 64.6 | 0.025 | yes | 1 |
| FD004 | ensemble_conformal | 0.878 [0.843, 0.911] | 0.022 | 43.6 | 65.9 | 0.032 | yes | 2 |
| FD004 | gaussian | 0.899 [0.868, 0.927] | 0.001 | 47.9 | 67.9 | 0.018 | yes | 3 |
| FD004 | mc_dropout | 0.926 [0.898, 0.952] | 0.026 | 55.8 | 69.4 | 0.040 | yes | 4 |
| FD004 | conformal | 0.868 [0.833, 0.903] | 0.032 | 49.5 | 74.9 | 0.032 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.5).
