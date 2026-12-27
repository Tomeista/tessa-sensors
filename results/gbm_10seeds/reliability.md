| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | conformal | 0.902 [0.855, 0.944] | 0.002 | 46.7 | 58.5 | 0.024 | yes | 1 |
| FD001 | quantile | 0.861 [0.808, 0.914] | 0.039 | 66.9 | 77.8 | 0.045 | yes | 2 |
| FD001 | cqr | 0.918 [0.880, 0.955] | 0.018 | 72.7 | 77.9 | 0.035 | yes | 3 |
| FD002 | conformal | 0.938 [0.914, 0.959] | 0.038 | 51.7 | 61.4 | 0.033 | yes | 1 |
| FD002 | quantile | 0.936 [0.910, 0.958] | 0.036 | 75.4 | 80.2 | 0.078 | yes | 2 |
| FD002 | cqr | 0.941 [0.916, 0.961] | 0.041 | 76.4 | 80.5 | 0.077 | yes | 3 |
| FD003 | conformal | 0.880 [0.829, 0.929] | 0.020 | 45.7 | 61.6 | 0.032 | yes | 1 |
| FD003 | cqr | 0.890 [0.843, 0.932] | 0.010 | 66.7 | 78.4 | 0.043 | yes | 2 |
| FD003 | quantile | 0.852 [0.797, 0.901] | 0.048 | 64.4 | 78.7 | 0.062 | yes | 3 |
| FD004 | conformal | 0.889 [0.854, 0.923] | 0.011 | 46.4 | 73.0 | 0.035 | yes | 1 |
| FD004 | cqr | 0.851 [0.812, 0.888] | 0.049 | 66.0 | 83.0 | 0.067 | yes | 2 |
| FD004 | quantile | 0.839 [0.798, 0.878] | 0.061 | 64.9 | 83.6 | 0.083 | no | 3 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **conformal** (mean rank 1).
