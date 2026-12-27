| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | conformal | 0.897 [0.843, 0.947] | 0.003 | 45.9 | 58.1 | 0.027 | yes | 1 |
| FD001 | quantile | 0.883 [0.830, 0.933] | 0.017 | 66.7 | 76.1 | 0.047 | yes | 2 |
| FD001 | cqr | 0.930 [0.890, 0.967] | 0.030 | 73.1 | 76.7 | 0.039 | yes | 3 |
| FD002 | conformal | 0.950 [0.928, 0.969] | 0.050 | 52.1 | 61.5 | 0.035 | yes | 1 |
| FD002 | quantile | 0.927 [0.897, 0.952] | 0.027 | 74.5 | 81.2 | 0.079 | yes | 2 |
| FD002 | cqr | 0.940 [0.914, 0.960] | 0.040 | 77.0 | 81.8 | 0.080 | yes | 3 |
| FD003 | conformal | 0.873 [0.817, 0.927] | 0.027 | 44.3 | 64.8 | 0.043 | yes | 1 |
| FD003 | quantile | 0.900 [0.853, 0.943] | 0.000 | 66.2 | 75.4 | 0.036 | yes | 2 |
| FD003 | cqr | 0.903 [0.857, 0.947] | 0.003 | 66.4 | 75.4 | 0.033 | yes | 3 |
| FD004 | conformal | 0.888 [0.852, 0.923] | 0.012 | 46.6 | 74.6 | 0.048 | yes | 1 |
| FD004 | cqr | 0.858 [0.819, 0.894] | 0.042 | 66.1 | 83.3 | 0.068 | yes | 2 |
| FD004 | quantile | 0.847 [0.805, 0.886] | 0.053 | 64.9 | 83.8 | 0.082 | no | 3 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **conformal** (mean rank 1).
