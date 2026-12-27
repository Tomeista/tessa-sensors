| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | ensemble_conformal | 0.926 [0.878, 0.966] | 0.026 | 46.4 | 61.4 | 0.041 | yes | 1 |
| FD001 | ensemble | 0.940 [0.894, 0.978] | 0.040 | 51.6 | 62.6 | 0.049 | yes | 2 |
| FD001 | gaussian | 0.914 [0.868, 0.951] | 0.014 | 48.4 | 63.6 | 0.034 | yes | 3 |
| FD001 | mc_dropout | 0.948 [0.913, 0.979] | 0.048 | 57.5 | 67.0 | 0.065 | yes | 4 |
| FD001 | conformal | 0.917 [0.873, 0.957] | 0.017 | 51.8 | 67.2 | 0.034 | yes | 5 |
| FD002 | ensemble_conformal | 0.932 [0.906, 0.955] | 0.032 | 46.2 | 55.4 | 0.036 | yes | 1 |
| FD002 | gaussian | 0.946 [0.925, 0.965] | 0.046 | 51.9 | 59.0 | 0.046 | yes | 2 |
| FD002 | conformal | 0.929 [0.904, 0.951] | 0.029 | 55.1 | 64.9 | 0.035 | yes | 3 |
| FD002 | ensemble | 0.963 [0.943, 0.981] | 0.063 | 54.1 | 58.6 | 0.064 | no | 4 |
| FD002 | mc_dropout | 0.967 [0.952, 0.982] | 0.067 | 59.1 | 63.0 | 0.076 | no | 5 |
| FD003 | ensemble | 0.921 [0.878, 0.959] | 0.021 | 49.2 | 65.2 | 0.027 | yes | 1 |
| FD003 | ensemble_conformal | 0.883 [0.834, 0.930] | 0.017 | 44.5 | 66.8 | 0.034 | yes | 2 |
| FD003 | gaussian | 0.903 [0.863, 0.939] | 0.003 | 47.8 | 69.5 | 0.029 | yes | 3 |
| FD003 | mc_dropout | 0.937 [0.904, 0.967] | 0.037 | 56.5 | 70.9 | 0.049 | yes | 4 |
| FD003 | conformal | 0.879 [0.834, 0.923] | 0.021 | 51.4 | 75.0 | 0.034 | yes | 5 |
| FD004 | ensemble | 0.903 [0.873, 0.933] | 0.003 | 52.9 | 72.2 | 0.021 | yes | 1 |
| FD004 | ensemble_conformal | 0.860 [0.824, 0.895] | 0.040 | 46.1 | 74.8 | 0.040 | yes | 2 |
| FD004 | mc_dropout | 0.919 [0.893, 0.945] | 0.019 | 58.7 | 75.0 | 0.034 | yes | 3 |
| FD004 | gaussian | 0.884 [0.852, 0.915] | 0.016 | 51.8 | 75.6 | 0.027 | yes | 4 |
| FD004 | conformal | 0.875 [0.842, 0.908] | 0.025 | 54.9 | 82.5 | 0.034 | yes | 5 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **ensemble_conformal** (mean rank 1.5).
