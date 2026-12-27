| subset | method | cov90 [95% CI] | |cov90 - 0.9| | width90 | winkler90 | cal_err | calibrated | rank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FD001 | conformal | 0.858 [0.801, 0.912] | 0.042 | 40.2 | 62.2 | 0.043 | yes | 1 |
| FD001 | cqr | 0.916 [0.877, 0.952] | 0.016 | 72.3 | 79.2 | 0.028 | yes | 2 |
| FD001 | quantile | 0.854 [0.801, 0.904] | 0.046 | 66.9 | 80.4 | 0.082 | yes | 3 |
| FD002 | conformal | 0.895 [0.860, 0.927] | 0.005 | 44.3 | 59.4 | 0.018 | yes | 1 |
| FD002 | quantile | 0.915 [0.886, 0.941] | 0.015 | 72.4 | 79.4 | 0.059 | yes | 2 |
| FD002 | cqr | 0.927 [0.901, 0.952] | 0.027 | 73.4 | 79.6 | 0.035 | yes | 3 |
| FD003 | conformal | 0.882 [0.828, 0.934] | 0.018 | 42.9 | 60.7 | 0.035 | yes | 1 |
| FD003 | cqr | 0.868 [0.813, 0.917] | 0.032 | 66.5 | 84.3 | 0.045 | yes | 2 |
| FD003 | quantile | 0.819 [0.755, 0.878] | 0.081 | 62.2 | 86.7 | 0.076 | no | 3 |
| FD004 | conformal | 0.856 [0.817, 0.892] | 0.044 | 42.5 | 71.5 | 0.055 | yes | 1 |
| FD004 | cqr | 0.860 [0.822, 0.896] | 0.040 | 64.9 | 81.1 | 0.059 | yes | 2 |
| FD004 | quantile | 0.853 [0.814, 0.890] | 0.047 | 64.1 | 81.5 | 0.075 | yes | 3 |

Rule: calibrated = |cov90 - 0.9| <= 0.05 (mean over seeds); calibrated methods ranked by winkler90 (lower is better), then the others by their coverage gap. Most reliable = calibrated on all 4 subset(s) with the lowest mean rank.

Most reliable: **conformal** (mean rank 1).
