| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble | 0.897 [0.840, 0.943] | 0.003 | 43.0 | 60.0 | 0.026 | yes | 1 |
| FD001 | ensemble_conformal | 0.873 [0.813, 0.927] | 0.027 | 41.7 | 60.7 | 0.030 | yes | 2 |
| FD001 | mc_dropout | 0.913 [0.863, 0.953] | 0.013 | 49.4 | 65.6 | 0.044 | yes | 3 |
| FD001 | gaussian | 0.870 [0.813, 0.920] | 0.030 | 43.7 | 67.1 | 0.043 | yes | 4 |
| FD001 | conformal | 0.910 [0.860, 0.953] | 0.010 | 53.3 | 67.3 | 0.037 | yes | 5 |
| FD002 | ensemble_conformal | 0.927 [0.900, 0.954] | 0.027 | 46.7 | 57.4 | 0.029 | yes | 1 |
| FD002 | ensemble | 0.927 [0.900, 0.954] | 0.027 | 47.0 | 57.7 | 0.038 | yes | 2 |
| FD002 | gaussian | 0.929 [0.905, 0.954] | 0.029 | 47.2 | 58.2 | 0.027 | yes | 3 |
| FD002 | conformal | 0.943 [0.921, 0.964] | 0.043 | 56.4 | 64.7 | 0.038 | yes | 4 |
| FD002 | mc_dropout | 0.951 [0.931, 0.970] | 0.051 | 52.5 | 60.3 | 0.048 | no | 5 |
| FD003 | ensemble | 0.923 [0.880, 0.960] | 0.023 | 46.5 | 61.3 | 0.041 | yes | 1 |
| FD003 | ensemble_conformal | 0.880 [0.827, 0.927] | 0.020 | 40.9 | 61.4 | 0.045 | yes | 2 |
| FD003 | mc_dropout | 0.907 [0.860, 0.947] | 0.007 | 43.0 | 61.8 | 0.025 | yes | 3 |
| FD003 | gaussian | 0.850 [0.797, 0.900] | 0.050 | 37.5 | 63.3 | 0.036 | yes | 4 |
| FD003 | conformal | 0.897 [0.850, 0.940] | 0.003 | 49.1 | 68.7 | 0.024 | yes | 5 |
| FD004 | ensemble | 0.905 [0.872, 0.934] | 0.005 | 44.3 | 60.8 | 0.019 | yes | 1 |
| FD004 | ensemble_conformal | 0.870 [0.833, 0.905] | 0.030 | 39.3 | 62.6 | 0.053 | yes | 2 |
| FD004 | mc_dropout | 0.886 [0.853, 0.918] | 0.014 | 43.6 | 67.7 | 0.034 | yes | 3 |
| FD004 | gaussian | 0.862 [0.828, 0.897] | 0.038 | 38.2 | 68.8 | 0.035 | yes | 4 |
| FD004 | conformal | 0.875 [0.841, 0.907] | 0.025 | 48.2 | 72.6 | 0.050 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble** (mean rank 1.2).
