# Uncertainty-aware RUL prediction on NASA C-MAPSS

Intelligence Engineering project. We predict the remaining useful life (RUL) of turbofan engines with
**prediction intervals** instead of point estimates, compare uncertainty methods side by side, and test whether
calibrated intervals lead to cheaper maintenance decisions than point predictions.

## Quickstart

Needs [uv](https://docs.astral.sh/uv/getting-started/installation/) (Windows: `winget install astral-sh.uv`,
macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`). uv installs Python 3.12 and the exact package
versions pinned in `uv.lock`, so everyone runs identical code.

```bash
uv sync                                                     # .venv with all pinned dependencies
uv run python data/download.py                              # C-MAPSS -> data/raw/ (SHA-256 checked, not in git)
uv run pytest                                               # unit tests, a few seconds
uv run python -m src.run configs/tcn_ensemble.yaml --smoke  # end-to-end check, < 1 min
```

Add packages with `uv add <package>` (never `pip install`), so `pyproject.toml` and `uv.lock` stay in sync.

## Reproducing the results

One command per results table. Each run covers FD001–FD004 × 3 seeds:

| Table | Command | Runtime (laptop CPU) |
|---|---|---|
| GBM baseline | `uv run python -m src.run configs/gbm.yaml` | ~4 min |
| TCN deep ensemble (main) | `uv run python -m src.run configs/tcn_ensemble.yaml` | ~6–7 h (FD001: ~17 min per seed; FD002/FD004 are ~3× larger) |
| LSTM challenger | `uv run python -m src.run configs/lstm_ensemble.yaml` | similar to TCN |

Outputs in `results/<name>/`: `summary.md` (mean ± std over seeds, ready for the paper), `decision.md` (O3: tuned
τ and maintenance cost per policy and cost ratio), `runs.csv` (every
metric per subset/seed/method), `summary.csv`, per-engine predictions, the fully resolved `config.yaml` and
`meta.json` (package versions + git commit). Useful flags: `--subsets FD001`, `--seeds 0`, `--name`,
`--threads N`, `--set key=value`. Long runs can be split across machines or terminals by subset.

**Confidence level:** the main prediction interval is 90 % by default. Choose 90, 95 or 99 % with
`--interval 95` (results go to `results/<name>_ci95/`) or `interval: 95` in a config. It selects the interval of
the decision policy (`lo95`) and the interval columns of `summary.md` (`cov95`, `width95`, ...). Coverage and
width are always computed for 50/80/90/95/99 %, so `runs.csv` has all of them.

**Ablations** = same config, one value changed:

```bash
uv run python -m src.run configs/tcn_ensemble.yaml --set data.normalization=global --name abl_global_norm
uv run python -m src.run configs/tcn_ensemble.yaml --set data.window=50 --name abl_window50
uv run python -m src.run configs/tcn_ensemble.yaml --set uq.ensemble_size=10 --name abl_ensemble10
```

## Pipeline

```
data/download.py -> src/data.py -> src/models/ -> src/uq.py -> src/evaluate.py, src/decision.py -> results/
                    shared         gbm|tcn|lstm   intervals     metrics, maintenance cost
                                                                src/artifact.py -> serve/ (FastAPI + Docker)
```

### Data protocol: identical for every model (`src/data.py`, `configs/base.yaml`)

- **Target:** RUL capped at 125 cycles (piecewise-linear target). The test target is capped the same way
  (`cap_test`); the RMSE against the uncapped true RUL is reported as `rmse_uncapped`.
- **Inputs:** the 14 informative sensors (s2, s3, s4, s7, s8, s9, s11, s12, s13, s14, s15, s17, s20, s21).
- **Normalisation:** z-score per operating condition. FD002/FD004 have 6 conditions, found with k-means on the
  3 operating settings; those subsets also get the condition one-hot as input. Fitted on training engines only.
- **Windows:** 30 cycles, stride 1, label = RUL at the window's last cycle. Test engines shorter than 30 cycles
  are front-padded with their first row.
- **Splits by engine, never by window:** 55 % train / 15 % validation (early stopping, decision threshold τ) /
  15 % calibration (conformal) / 15 % decision engines (maintenance simulation). The split changes with the seed,
  so mean ± std covers split variance too.
- **Test protocol:** one window per test engine, ending at its last observed cycle (official `RUL_FD00x.txt`).

### Models (`src/models/`)

| Role | Model | Question it answers |
|---|---|---|
| Baseline | LightGBM on window statistics (last, mean, std, min, max, slope) + quantile models | Is deep learning worth it at all? |
| Main | TCN (4 residual blocks, dilations 1-2-4-8) with Gaussian head (μ, σ), β-NLL, deep ensemble of 5 | Accuracy and uncertainty in one model |
| Challenger | LSTM (2 × 64) with the same head, training and UQ | Established reference |

A further challenger (e.g. a frozen time-series foundation model as encoder) only needs a backbone module,
see `src/models/__init__.py`. Ensembles, MC dropout and conformal calibration then work unchanged.

### Uncertainty methods (`src/uq.py`)

All variants come from the same trained networks, so differences are due to the UQ method only:

| Method | What it is |
|---|---|
| `gaussian` | one network's predicted σ (aleatoric uncertainty only) |
| `mc_dropout` | the same network, 50 stochastic forward passes with dropout on |
| `ensemble` | 5 networks (different seeds), mixture moment-matched: aleatoric + epistemic |
| `conformal` | split conformal on the absolute residuals of one network |
| `ensemble_conformal` | normalised split conformal: scores \|y − μ\| / σ of the ensemble |
| `quantile`, `cqr` (GBM) | raw quantile regression, and conformalised quantile regression |

### Metrics (`src/evaluate.py`, `src/decision.py`)

- **Point:** RMSE, MAE, NASA score (sum over engines; late predictions are penalised harder than early ones).
- **Intervals** at 50/80/90/95/99 %: coverage (`cov90` should be ≈ 0.90), mean width, Winkler interval score,
  calibration error (mean |coverage − level|), NLL and CRPS for the Gaussian methods.
- **Decision (O3):** each run-to-failure engine is followed cycle by cycle and maintained the first time the
  statistic drops below τ: the point prediction (`point`, baseline) or the lower bound of the main interval
  (`lo90`, `lo95` or `lo99`, see `--interval`). Maintenance with r cycles of life left costs c_early · r; a failure (never maintained, or only at the
  failure cycle) costs c_late, with c_late / c_early ∈ {10, 50, 100}. τ is tuned per method, policy and ratio on
  the validation engines and the tuned policy is scored on the held-out decision engines, so the interval policy
  cannot win just by being more cautious. Lower bounds are used unclipped for this (a bound clipped at 0 cannot
  express "earlier than τ"), so τ may be negative. Columns: `cost_lo90_r50`, `tau_point_r10`, `fail_*`
  (share of failed engines), `unused_*` (mean unused cycles). Settings in `configs/base.yaml` → `decision`.

### Known caveats (for the uncertainty and evaluation workstreams)

- Decision costs are noisy: FD001/FD003 have only 15 decision engines per seed, and one failure more or less
  moves the mean cost by c_late / 15. Compare policies within a seed (same engines) before comparing means, and
  prefer more seeds or engine-level bootstrap intervals for the paper.
- Conformal calibration uses all windows of the calibration engines. Windows of one engine are correlated and
  are not distributed exactly like the test engines' last windows, so the coverage guarantee is approximate.
- Deep models train on 55 % of the training engines (the rest is validation/calibration/decision), so RMSEs are
  worse than in papers that train on all engines. The comparison between our models stays fair.
- Capped target vs. CQR: many calibration windows have true RUL = 125 = the upper quantile prediction, so their
  CQR score is exactly 0. If more than 10 % of the scores are 0, the 90 % correction is 0 and CQR returns the raw
  quantile intervals (seen on FD003 in the first GBM run). An asymmetric CQR (separate lower/upper correction)
  would avoid this.

## Deployment (`serve/`)

Trained models are not versioned: everything under `artifacts/` (and any `*.pt`, `*.joblib`, ...) is
git-ignored, and the Docker image contains no models. Train the served TCN ensembles first; each subset is
saved to `artifacts/tcn_ensemble/<subset>/` (first seed: 5 TCNs + preprocessor + conformal quantiles):

```bash
uv run python data/download.py
uv run python -m src.run configs/tcn_ensemble.yaml --subsets FD001 --seeds 0   # ~15–20 min on a laptop CPU
uv run python -m src.run configs/tcn_ensemble.yaml                            # all subsets + seeds, ~6–7 h

docker compose up --build                     # Docker: mounts ./artifacts, API on http://localhost:8000, docs at /docs
uv run uvicorn serve.app:app --port 8000      # without Docker, same service

curl -X POST localhost:8000/predict -H "Content-Type: application/json" -d @serve/example_request.json
# -> {"rul": ..., "lower": ..., "upper": ..., "level": 0.9, "sigma": ..., "method": "deep ensemble + ..."}

RUL_INTERVAL=95 docker compose up             # 95 % intervals by default (90 | 95 | 99)
```

| Endpoint | |
|---|---|
| `POST /predict` | `{"rows": [[op1, op2, op3, s1, ..., s21], ...], "level": 0.95}`: one engine's history, oldest cycle first. `level` is optional: 0.9, 0.95 or 0.99 (or 90/95/99), default `RUL_INTERVAL` (90 %). Returns RUL, calibrated interval (deep ensemble + normalised conformal) and σ. `serve/example_request.json` is FD001 test engine 1 (true RUL 112). |
| `GET /health` | 200 + model info when the model is loaded, 503 otherwise (used by the Docker healthcheck) |
| `GET /docs` | interactive OpenAPI docs |

- **Choosing the model:** `RUL_ARTIFACT=artifacts/tcn_ensemble/FD004 docker compose up` (default FD001).
- **Confidence level:** `RUL_INTERVAL=90|95|99` sets the default; each request can still ask for another of
  these with `level`. Other values are rejected (the service does not start with a bad `RUL_INTERVAL`). Bundles
  trained before 99 % was added have no 99 % calibration: the API then offers 90/95 % only, until retrained.
- **New models:** retraining overwrites `artifacts/tcn_ensemble/`; restart the container to load them (no rebuild,
  `compose.yaml` mounts `./artifacts` read-only). Without Docker: `docker run ... -v "$PWD/artifacts:/app/artifacts:ro,z"`.
- **No models yet:** the API still starts but answers 503 on `/health` and `/predict` with the missing path.
- **Image** (`serve/Dockerfile`): multi-stage build on `python:3.12-slim`; uv installs exactly the versions in
  `uv.lock` (CPU-only PyTorch, x86_64 and arm64/Apple Silicon); runs as a non-root user; healthcheck on `/health`.
  Only code and lockfile go into the image (`.dockerignore` is an allow-list); models are mounted at runtime.
- **CI** (`.github/workflows/ci.yml`): every push runs the unit tests (the API tests are skipped there: no trained
  model), trains a throwaway 2-epoch smoke model, builds the image, starts it with that model mounted, waits for
  the healthcheck and sends `example_request.json` to `/predict`.

## Repository layout and workstreams

| Path | Content | Workstream |
|---|---|---|
| `data/download.py` | download + hash check | Data & preprocessing |
| `src/data.py`, `configs/base.yaml` (`data`) | loading, labels, normalisation, windows, splits | Data & preprocessing |
| `src/models/` | GBM, TCN, LSTM, training loop | Modelling |
| `src/uq.py` | ensembles, MC dropout, conformal, CQR | Uncertainty |
| `src/evaluate.py`, `src/decision.py` | metrics, maintenance cost | Evaluation & decision |
| `src/run.py`, `src/artifact.py`, `serve/`, `compose.yaml`, `.github/`, `tests/`, README | experiment runner, deployment, CI, reproducibility | Reproducibility & paper |
| `artifacts/tcn_ensemble/` | served model bundles (5 TCNs + preprocessor + conformal quantiles per subset), git-ignored: train them | Reproducibility & paper |
| `notebooks/` | exploration only, no result may depend on it | everyone |

