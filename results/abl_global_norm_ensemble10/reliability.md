| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.917 [0.863, 0.963] | 0.017 | 44.0 | 62.4 | 0.037 | yes | 1 |
| FD001 | gaussian | 0.923 [0.873, 0.963] | 0.023 | 48.7 | 62.5 | 0.039 | yes | 2 |
| FD001 | ensemble | 0.940 [0.893, 0.980] | 0.040 | 52.0 | 63.7 | 0.061 | yes | 3 |
| FD001 | conformal | 0.917 [0.870, 0.963] | 0.017 | 50.3 | 65.2 | 0.025 | yes | 4 |
| FD001 | mc_dropout | 0.960 [0.920, 0.990] | 0.060 | 58.0 | 67.2 | 0.072 | no | 5 |
| FD002 | ensemble_conformal | 0.936 [0.909, 0.959] | 0.036 | 49.6 | 56.5 | 0.033 | yes | 1 |
| FD002 | conformal | 0.950 [0.929, 0.968] | 0.050 | 59.2 | 66.6 | 0.040 | yes | 2 |
| FD002 | gaussian | 0.955 [0.934, 0.973] | 0.055 | 55.6 | 61.3 | 0.047 | no | 3 |
| FD002 | mc_dropout | 0.970 [0.952, 0.985] | 0.070 | 61.6 | 64.7 | 0.074 | no | 4 |
| FD002 | ensemble | 0.973 [0.956, 0.988] | 0.073 | 57.8 | 60.6 | 0.060 | no | 5 |
| FD003 | ensemble_conformal | 0.910 [0.860, 0.953] | 0.010 | 42.9 | 64.4 | 0.033 | yes | 1 |
| FD003 | ensemble | 0.937 [0.893, 0.973] | 0.037 | 50.7 | 64.6 | 0.033 | yes | 2 |
| FD003 | gaussian | 0.933 [0.890, 0.970] | 0.033 | 51.0 | 66.6 | 0.028 | yes | 3 |
| FD003 | mc_dropout | 0.947 [0.907, 0.977] | 0.047 | 59.4 | 69.2 | 0.061 | yes | 4 |
| FD003 | conformal | 0.887 [0.837, 0.930] | 0.013 | 50.5 | 69.6 | 0.017 | yes | 5 |
| FD004 | gaussian | 0.913 [0.883, 0.941] | 0.013 | 61.8 | 78.0 | 0.025 | yes | 1 |
| FD004 | ensemble | 0.910 [0.879, 0.940] | 0.010 | 61.6 | 79.7 | 0.034 | yes | 2 |
| FD004 | mc_dropout | 0.915 [0.887, 0.941] | 0.015 | 66.6 | 79.7 | 0.035 | yes | 3 |
| FD004 | ensemble_conformal | 0.868 [0.832, 0.905] | 0.032 | 52.7 | 81.0 | 0.038 | yes | 4 |
| FD004 | conformal | 0.880 [0.845, 0.914] | 0.020 | 60.6 | 86.7 | 0.035 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.8).
