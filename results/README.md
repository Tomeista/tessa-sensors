# Results

All runs in this folder were computed on one machine in the Docker image of this branch: TCN and LSTM on an
NVIDIA RTX 2070 SUPER (`train-gpu`), the GBM on the CPU (`train`). The files in each folder are described in the
[main README](../README.md#reproducing-the-results).

**For the paper, use the 10-seed runs.** The 3-seed runs contain the same seeds 0–2 and give the same
numbers for them, except for some 99 % decision policies of the LSTM (see "Threshold grid" below).

## Runs

| Folder | Model | History (`data.window`) | Seeds |
|---|---|---|---|
| `gbm_10seeds`, `lstm_10seeds`, `tcn_10seeds` | all three | 30 cycles (default) | 10 |
| `gbm_window50_10seeds`, `lstm_window50_10seeds`, `tcn_window50_10seeds` | all three | 50 cycles | 10 |
| `gbm`, `lstm_ensemble`, `tcn_ensemble` | all three | 30 cycles (default) | 3 |
| `abl_*` | TCN, all combinations of 50 cycles, global normalisation and 10 networks | see name | 3 |

## Accuracy

Test RMSE, mean ± std over 10 seeds (`summary.md`). LSTM and TCN: deep ensemble of 5 networks. "Mean" is the plain
average of the four subsets.

| Model | History | FD001 | FD002 | FD003 | FD004 | Mean |
|---|---|---|---|---|---|---|
| GBM | 30 | 13.1 ± 0.7 | 14.1 ± 0.2 | 13.5 ± 0.9 | 15.5 ± 0.4 | 14.06 |
| LSTM | 30 | 14.4 ± 0.8 | 14.4 ± 0.4 | 14.2 ± 1.0 | 15.3 ± 1.0 | 14.58 |
| TCN | 30 | 14.7 ± 0.3 | 14.5 ± 0.5 | 15.9 ± 0.9 | 17.8 ± 0.3 | 15.73 |
| GBM | 50 | 13.4 ± 0.6 | 13.5 ± 0.2 | 13.2 ± 0.4 | 15.4 ± 0.2 | 13.87 |
| LSTM | 50 | 13.6 ± 0.8 | 13.5 ± 0.4 | 14.3 ± 1.0 | 14.3 ± 1.0 | 13.93 |
| TCN | 50 | 13.8 ± 0.4 | 13.1 ± 0.5 | 14.7 ± 0.8 | 16.1 ± 0.2 | 14.41 |

## Intervals

90 % interval of the most reliable method per run (`reliability.md`), averaged over the four subsets. Coverage should
be 0.90; a lower Winkler score is better.

| Model | History | Most reliable method | Coverage | Winkler score |
|---|---|---|---|---|
| GBM | 30 | `conformal` | 0.902 | 63.6 |
| LSTM | 30 | `ensemble` | 0.911 | 60.4 |
| TCN | 30 | `ensemble_conformal` | 0.900 | 64.6 |
| GBM | 50 | `conformal` | 0.873 | 63.4 |
| LSTM | 50 | `ensemble` | 0.913 | 56.3 |
| TCN | 50 | `ensemble_conformal` | 0.914 | 57.4 |

## Maintenance decision (O3)

Cost at cost ratio 50, pooled over all subsets (`decision.md`). `lo90` decides on the lower bound of the 90 % interval
instead of the point prediction; a negative difference means that the interval saves money. Methods: GBM `quantile`,
LSTM and TCN `ensemble`. The other methods, levels and cost ratios are in `decision.md`.

| Model | History | Point | `lo90` | Difference [95 % CI] |
|---|---|---|---|---|
| GBM | 30 | 12.7 | 8.4 | −4.3 [−5.2, −2.9] |
| LSTM | 30 | 9.1 | 8.7 | −0.5 [−1.1, 0.9] |
| TCN | 30 | 9.1 | 9.9 | 0.8 [−0.2, 1.9] |
| GBM | 50 | 11.7 | 8.8 | −2.9 [−4.2, −1.8] |
| LSTM | 50 | 8.0 | 8.1 | 0.1 [−0.8, 1.1] |
| TCN | 50 | 9.2 | 9.5 | 0.3 [−0.3, 1.7] |

The interval clearly lowers the cost for the GBM only, and there it starts from a more expensive point policy.

## TCN ablations

Mean of the four subsets, 3 seeds, method `ensemble_conformal`.

| Folder | RMSE | Winkler score (90 %) |
|---|---|---|
| `tcn_ensemble` (default) | 15.65 | 64.0 |
| `abl_ensemble10` | 15.67 | 64.1 |
| `abl_global_norm` | 16.25 | 66.0 |
| `abl_global_norm_ensemble10` | 16.29 | 66.1 |
| `abl_window50` | 14.41 | 57.4 |
| `abl_window50_ensemble10` | 14.39 | 56.9 |
| `abl_window50_global_norm` | 14.62 | 58.3 |
| `abl_window50_global_norm_ensemble10` | 14.61 | 58.2 |

A longer history helps, 10 instead of 5 networks changes almost nothing, and global normalisation is worse on
FD002 and FD004.

## Good to know

- **Choice of 50 cycles:** we saw that 50 cycles work better by comparing test results. The paper should say so, or
  report both histories.
- **Left out:** the raw files `predictions/` and `decision_curves/` and the trained models. The branch `results` has
  the raw files except `predictions/*_dec.csv` (every cycle of the decision engines, about 1 GB). To rebuild the
  reports with `uv run python -m src.report results/<name>`, use that branch. The metrics on the decision engines are
  in `runs.csv` (columns `dec_*`).
- **Threshold grid:** the 10-seed runs search the decision threshold τ from −300 (now the default) instead of −100, because some 99 %
  lower bounds had reached the edge of the grid. This changes some `lo99` costs of the LSTM; for the GBM and the TCN
  the costs stay the same.
- **Resumed runs:** `lstm_window50_10seeds` and `tcn_window50_10seeds` were interrupted. The missing subsets and seeds
  were computed separately with the same settings and then merged.

To repeat a run, for example:

```bash
docker compose run --rm --build train-gpu configs/lstm_ensemble.yaml --seeds 0 1 2 3 4 5 6 7 8 9 \
  --set data.window=50 --set decision.tau_min=-300 --name lstm_window50_10seeds
```
