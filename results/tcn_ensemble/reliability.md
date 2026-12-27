| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.917 [0.863, 0.963] | 0.017 | 44.3 | 61.6 | 0.035 | yes | 1 |
| FD001 | gaussian | 0.923 [0.873, 0.963] | 0.023 | 48.7 | 62.5 | 0.039 | yes | 2 |
| FD001 | ensemble | 0.937 [0.887, 0.977] | 0.037 | 51.4 | 62.9 | 0.052 | yes | 3 |
| FD001 | conformal | 0.917 [0.870, 0.963] | 0.017 | 50.3 | 65.2 | 0.025 | yes | 4 |
| FD001 | mc_dropout | 0.953 [0.913, 0.987] | 0.053 | 57.7 | 67.1 | 0.070 | no | 5 |
| FD002 | ensemble_conformal | 0.937 [0.910, 0.961] | 0.037 | 47.2 | 56.2 | 0.037 | yes | 1 |
| FD002 | gaussian | 0.949 [0.927, 0.969] | 0.049 | 51.8 | 58.9 | 0.046 | yes | 2 |
| FD002 | conformal | 0.933 [0.906, 0.958] | 0.033 | 54.8 | 64.2 | 0.035 | yes | 3 |
| FD002 | ensemble | 0.956 [0.933, 0.977] | 0.056 | 53.6 | 58.9 | 0.059 | no | 4 |
| FD002 | mc_dropout | 0.967 [0.949, 0.983] | 0.067 | 59.0 | 62.7 | 0.079 | no | 5 |
| FD003 | ensemble_conformal | 0.897 [0.847, 0.943] | 0.003 | 43.0 | 65.1 | 0.021 | yes | 1 |
| FD003 | ensemble | 0.937 [0.890, 0.973] | 0.037 | 49.7 | 65.3 | 0.033 | yes | 2 |
| FD003 | gaussian | 0.933 [0.890, 0.970] | 0.033 | 51.0 | 66.6 | 0.028 | yes | 3 |
| FD003 | conformal | 0.887 [0.837, 0.930] | 0.013 | 50.5 | 69.6 | 0.017 | yes | 4 |
| FD003 | mc_dropout | 0.957 [0.923, 0.983] | 0.057 | 58.9 | 69.5 | 0.055 | no | 5 |
| FD004 | ensemble | 0.903 [0.872, 0.934] | 0.003 | 53.2 | 70.7 | 0.018 | yes | 1 |
| FD004 | gaussian | 0.892 [0.860, 0.925] | 0.008 | 52.8 | 72.4 | 0.022 | yes | 2 |
| FD004 | ensemble_conformal | 0.859 [0.823, 0.898] | 0.041 | 46.5 | 73.0 | 0.041 | yes | 3 |
| FD004 | mc_dropout | 0.922 [0.895, 0.949] | 0.022 | 59.2 | 73.6 | 0.036 | yes | 4 |
| FD004 | conformal | 0.867 [0.832, 0.902] | 0.033 | 53.9 | 82.1 | 0.033 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.5).
