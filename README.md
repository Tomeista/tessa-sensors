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

One command per results table. Each run covers FD001–FD004 × 10 seeds, as in the paper:

| Table | Command | Runtime for 3 seeds (laptop CPU) |
|---|---|---|
| GBM baseline | `uv run python -m src.run configs/gbm.yaml --name gbm_10seeds` | ~4 min |
| TCN deep ensemble (main) | `uv run python -m src.run configs/tcn_ensemble.yaml --name tcn_10seeds` | ~6–7 h (FD001: ~17 min per seed; FD002/FD004 are ~3× larger) |
| LSTM challenger | `uv run python -m src.run configs/lstm_ensemble.yaml --name lstm_10seeds` | similar to TCN |

The 3-seed runs in `results/` (without `--name`) used `--seeds 0 1 2 --set decision.tau_min=-100`.

**In Docker** (no uv or Python needed on the host, downloads the data itself, same arguments as `src.run`):

```bash
docker compose run --rm --build train configs/tcn_ensemble.yaml --smoke   # quick check
docker compose run --rm --build train configs/tcn_ensemble.yaml           # full run
```

**On an NVIDIA GPU** use the service `train-gpu` instead of `train` (Docker inside WSL2, needs only the normal
Windows driver; the image is ~8 GB larger). The first build downloads several GB; if a download breaks off, run the
same command again. The GBM always runs on the CPU.

```bash
docker compose run --rm --build train-gpu configs/tcn_ensemble.yaml
```

GPU and CPU runs give slightly different numbers, also between GPU models: never mix them in one table.
`meta.json` records the device.

The image fixes the OS, the libraries, the number of threads (4) and the CPU instruction set, so the host has as
little influence on the last decimals as possible. This is not a bitwise guarantee across different CPUs: produce
all numbers of one table on the same machine. `meta.json` has no git commit for Docker runs.

Outputs in `results/<name>/`, tables ready for the paper:

| File | Content |
|---|---|
| `summary.md` | mean ± std over seeds of the main columns (O1, O2) |
| `decision.md` | O3: cost per policy (point, lo90, lo95, lo99) and cost ratio, and the paired difference to the point policy with a 95 % engine-level bootstrap CI; per subset and `all (pooled)` over the decision engines of all subsets |
| `bootstrap.md` | test metrics of the main interval (RMSE, NASA, coverage, width, Winkler) with 95 % bootstrap CIs |
| `reliability.md` | O2: ranking of the UQ methods by the "most reliable" rule (see Metrics) |
| `calibration_<subset>.pdf/.png` | calibration curve: nominal vs. empirical coverage per method, test engines (last window) and decision engines (all cycles) |

Raw data behind them: `runs.csv` (every metric per subset/seed/method), `summary.csv`, `calibration.csv`,
`bootstrap.csv`, per-engine predictions (`predictions/`), the decision outcome of every engine for every τ
(`decision_curves/`), the fully resolved `config.yaml` and `meta.json` (package versions + git commit).
The tables and figures are pure post-processing: after changing `analysis` settings or the report code, rebuild
them in seconds without retraining with `uv run python -m src.report results/<name>`.

Useful flags: `--subsets FD001`, `--seeds 0`, `--name`, `--threads N`, `--set key=value`. Long runs can be split
across machines or terminals by subset.

**Confidence level:** the main prediction interval is 90 % by default. It only selects the interval columns of
`summary.md` and `reliability.md` (`cov90`, `width90`, ...): the decision policies of all three levels (`lo90`,
`lo95`, `lo99`, `decision.levels`) are evaluated in every run, and coverage and width are always computed for
50/80/90/95/99 %. So **no extra run is needed per level**: every level is already in `runs.csv`,
`summary.csv` and `decision.md`. `--interval 95` (results go to `results/<name>_ci95/`) retrains everything
just to change those main columns.

**Ablations** = same config, one value changed:

```bash
uv run python -m src.run configs/tcn_ensemble.yaml --set data.normalization=global --seeds 0 1 2 --name abl_global_norm
uv run python -m src.run configs/tcn_ensemble.yaml --set data.window=50 --seeds 0 1 2 --name abl_window50
uv run python -m src.run configs/tcn_ensemble.yaml --set uq.ensemble_size=10 --seeds 0 1 2 --name abl_ensemble10
```

## Pipeline

```
data/download.py -> src/data.py -> src/models/ -> src/uq.py -> src/evaluate.py, src/decision.py -> results/ -> src/report.py
                    shared         gbm|tcn|lstm   intervals     metrics, maintenance cost             tables, CIs, figures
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
  calibration error (mean |coverage − level|), NLL and CRPS for the Gaussian methods. On the test engines (last
  window per engine, official protocol) and, with prefix `dec_`, on every cycle of the held-out decision engines.
- **Most reliable UQ method** (`reliability.md`): sharpness subject to calibration (Gneiting et al., 2007). A
  method counts as calibrated on a subset if its mean coverage of the main interval is within
  ± `analysis.coverage_tol` (0.05) of the nominal level; calibrated methods are ranked by Winkler score, the
  others after them by their coverage gap. Most reliable = calibrated on every subset, lowest mean rank.
- **Decision (O3):** each run-to-failure engine is followed cycle by cycle and maintained the first time the
  statistic drops below τ: the point prediction (`point`, baseline) or the lower bound of an interval
  (`lo90`, `lo95`, `lo99`, all in one run). Maintenance with r cycles of life left costs c_early · r; a failure
  (never maintained, or only at the failure cycle) costs c_late, with c_late / c_early ∈ {10, 50, 100}. τ is tuned
  per method, policy and ratio on the validation engines and the tuned policy is scored on the held-out decision
  engines, so the interval policy cannot win just by being more cautious. Lower bounds are used unclipped for
  this (a bound clipped at 0 cannot express "earlier than τ"), so τ may be negative. Columns: `cost_lo90_r50`,
  `tau_point_r10`, `fail_*` (share of failed engines), `unused_*` (mean unused cycles), `delta_lo90_r50` (cost
  of the interval policy − cost of the point policy on the same engines). Settings in `configs/base.yaml` →
  `decision`.
- **Confidence intervals** (`analysis` in `configs/base.yaml`): engine-level bootstrap, 2000 resamples, 95 %.
  Engines are resampled, never windows. Test metrics: the same engine resample in every seed (the test engines
  are shared). Decision Δ: validation and decision engines are resampled within each seed and τ is re-tuned in
  every resample, so the CI includes the uncertainty of the tuned threshold, not only which decision engines
  were drawn.
- **Pooled decision rows** (`all (pooled)` in `decision.md`, when a run has more than one subset): the decision
  engines of all subsets together, 15 + 39 + 15 + 37 = 106 per seed instead of 15 in FD001. Every subset keeps
  its own models and its own tuned τ (operating conditions differ); costs and Δ are averaged over all decision
  engines, so a subset counts by its number of engines, and the bootstrap resamples within each subset and
  seed. This is pure post-processing of the stored decision curves, no extra training.

### Known caveats (for the uncertainty and evaluation workstreams)

- Decision costs are noisy: FD001/FD003 have only 15 validation and 15 decision engines per seed (FD002: 39,
  FD004: 37), and one failure more or less moves the mean cost by c_late / 15. Read the paired Δ and its
  bootstrap CI in `decision.md`, not the difference of two mean costs, and for an overall answer the
  `all (pooled)` row. τ itself is uncertain too: with few validation engines a shift of the threshold by less
  than one cycle can move the optimum (see next point).
- Plain `conformal` is a sanity check in O3, not a result: its lower bound is the point prediction minus a
  constant, which the tuned τ absorbs, so its true Δ is 0 (peer feedback W1). A nonzero Δ there shows the
  τ-tuning noise (τ grid of 1 cycle; in the smoke run lo99 at ratio 50 gave Δ = −1.7 cycles), and its CI should
  contain 0. The interval policies that can differ from the point policy are the input-dependent ones:
  `ensemble`, `mc_dropout`, `gaussian`, `ensemble_conformal` (TCN/LSTM) and `quantile` (GBM). `cqr` moves the
  `quantile` bounds by a constant per level, so in O3 it makes the same decisions as `quantile` (up to the
  same τ noise); it differs from `quantile` only in O2 (coverage, width).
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
uv run python -m src.run configs/tcn_ensemble.yaml --seeds 0                  # all subsets (only the first seed is served)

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

## Repository layout and workstreams

| Path | Content | Workstream |
|---|---|---|
| `data/download.py` | download + hash check | Data & preprocessing |
| `src/data.py`, `configs/base.yaml` (`data`) | loading, labels, normalisation, windows, splits | Data & preprocessing |
| `src/models/` | GBM, TCN, LSTM, training loop | Modelling |
| `src/uq.py` | ensembles, MC dropout, conformal, CQR | Uncertainty |
| `src/evaluate.py`, `src/decision.py` | metrics, maintenance cost | Evaluation & decision |
| `src/report.py`, `src/bootstrap.py` | tables, bootstrap CIs, reliability ranking, calibration figures | Evaluation & decision |
| `src/run.py`, `src/artifact.py`, `serve/`, `compose.yaml`, `tests/`, README | experiment runner, deployment, reproducibility | Reproducibility & paper |
| `artifacts/tcn_ensemble/` | served model bundles (5 TCNs + preprocessor + conformal quantiles per subset), git-ignored: train them | Reproducibility & paper |
| `notebooks/` | exploration only, no result may depend on it | everyone |

