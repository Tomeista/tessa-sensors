| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.927 [0.873, 0.970] | 0.027 | 42.5 | 55.8 | 0.037 | yes | 1 |
| FD001 | gaussian | 0.937 [0.897, 0.970] | 0.037 | 51.8 | 62.5 | 0.050 | yes | 2 |
| FD001 | conformal | 0.910 [0.863, 0.953] | 0.010 | 50.3 | 63.6 | 0.028 | yes | 3 |
| FD001 | ensemble | 0.957 [0.920, 0.987] | 0.057 | 51.8 | 59.8 | 0.065 | no | 4 |
| FD001 | mc_dropout | 0.967 [0.937, 0.990] | 0.067 | 61.8 | 68.1 | 0.081 | no | 5 |
| FD002 | ensemble_conformal | 0.938 [0.911, 0.961] | 0.038 | 43.3 | 49.1 | 0.045 | yes | 1 |
| FD002 | conformal | 0.936 [0.912, 0.955] | 0.036 | 51.2 | 58.0 | 0.043 | yes | 2 |
| FD002 | gaussian | 0.959 [0.940, 0.974] | 0.059 | 48.2 | 52.7 | 0.045 | no | 3 |
| FD002 | ensemble | 0.973 [0.955, 0.987] | 0.073 | 50.2 | 52.7 | 0.068 | no | 4 |
| FD002 | mc_dropout | 0.981 [0.969, 0.990] | 0.081 | 57.0 | 58.5 | 0.087 | no | 5 |
| FD003 | gaussian | 0.943 [0.907, 0.973] | 0.043 | 48.0 | 58.2 | 0.032 | yes | 1 |
| FD003 | ensemble_conformal | 0.920 [0.877, 0.960] | 0.020 | 42.6 | 58.7 | 0.043 | yes | 2 |
| FD003 | conformal | 0.910 [0.867, 0.950] | 0.010 | 49.3 | 64.3 | 0.028 | yes | 3 |
| FD003 | ensemble | 0.957 [0.917, 0.987] | 0.057 | 50.9 | 59.9 | 0.051 | no | 4 |
| FD003 | mc_dropout | 0.960 [0.927, 0.987] | 0.060 | 56.4 | 62.8 | 0.066 | no | 5 |
| FD004 | ensemble | 0.923 [0.892, 0.950] | 0.023 | 50.3 | 62.7 | 0.023 | yes | 1 |
| FD004 | ensemble_conformal | 0.874 [0.837, 0.907] | 0.026 | 43.2 | 64.2 | 0.037 | yes | 2 |
| FD004 | gaussian | 0.899 [0.868, 0.927] | 0.001 | 47.9 | 67.9 | 0.018 | yes | 3 |
| FD004 | mc_dropout | 0.922 [0.894, 0.948] | 0.022 | 55.7 | 69.3 | 0.039 | yes | 4 |
| FD004 | conformal | 0.868 [0.833, 0.903] | 0.032 | 49.5 | 74.9 | 0.032 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.5).
