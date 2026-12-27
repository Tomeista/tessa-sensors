"""Run one experiment config = one results table.

    uv run python -m src.run configs/tcn_ensemble.yaml
    uv run python -m src.run configs/gbm.yaml --subsets FD001 --seeds 0
    uv run python -m src.run configs/tcn_ensemble.yaml --set data.normalization=global --name ablation_global_norm
    uv run python -m src.run configs/tcn_ensemble.yaml --smoke     # quick end-to-end check

Every config is merged on top of configs/base.yaml. Outputs go to results/<name>/:
    runs.csv        one row per (subset, seed, method) with all metrics
    decision_curves/  O3: true RUL at the trigger of every validation and decision engine for every tau and
                      policy (.npz), so report.py can re-tune tau in the bootstrap without retraining
    predictions/    per-engine test predictions and intervals; *_dec.csv: every cycle of the decision engines
    config.yaml     the fully resolved config, meta.json: package versions + git commit
and the tables and figures of src/report.py (summary.md, decision.md, bootstrap.md, reliability.md,
calibration_<subset>.pdf, ...), which can be rebuilt from these files without retraining:
    uv run python -m src.report results/<name>
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import platform
import subprocess
import time
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import uq
from .data import build_dataset
from .decision import decision_evaluation, save_curves
from .evaluate import evaluate_prediction, interval_metrics, level_tag
from .report import write_reports

ROOT = Path(__file__).resolve().parents[1]
BASE_CONFIG = ROOT / "configs" / "base.yaml"


# --- config handling -------------------------------------------------------------------------

def deep_update(base: dict, other: dict | None) -> dict:
    out = copy.deepcopy(base)
    for key, value in (other or {}).items():
        out[key] = deep_update(out[key], value) if isinstance(value, dict) and isinstance(out.get(key), dict) else value
    return out


def set_value(cfg: dict, assignment: str) -> None:
    """Apply a `--set a.b.c=value` override (value parsed as YAML, e.g. 40, true, [FD001, FD002])."""
    key, sep, raw = assignment.partition("=")
    if not sep:
        raise ValueError(f"--set expects KEY=VALUE, got {assignment!r}")
    *parents, leaf = key.split(".")
    node = cfg
    for part in parents:
        node = node.setdefault(part, {})
    node[leaf] = yaml.safe_load(raw)


INTERVALS = (90, 95, 99)  # selectable confidence levels of the main interval, in percent


def load_config(path, overrides=(), name=None, subsets=None, seeds=None, smoke=False, interval=None) -> dict:
    cfg = deep_update(yaml.safe_load(BASE_CONFIG.read_text()), yaml.safe_load(Path(path).read_text()))
    cfg["name"] = name or cfg.get("name") or Path(path).stem
    for assignment in overrides:
        set_value(cfg, assignment)
    if interval is not None:
        cfg["interval"] = interval
        if not name:
            cfg["name"] += f"_ci{interval}"  # keep results of different levels apart
    set_interval(cfg)
    if subsets:
        cfg["data"]["subsets"] = list(subsets)
    if seeds:
        cfg["seeds"] = list(seeds)
    if smoke:
        cfg["name"] += "_smoke"
        cfg["seeds"] = cfg["seeds"][:1]
        cfg["data"]["subsets"] = cfg["data"]["subsets"][:1]
        cfg["train"]["epochs"] = 2
        cfg["uq"]["ensemble_size"] = 2
        cfg["uq"]["mc_samples"] = 5
        if cfg["model"]["type"] == "gbm":
            cfg["model"]["n_estimators"] = 30
    return cfg


def set_interval(cfg: dict) -> None:
    """Validate `interval`, make sure its level and every decision level are computed, and fill the interval
    into the report columns. The main interval is always one of the decision levels."""
    interval = cfg.get("interval", 90)
    if interval not in INTERVALS:
        raise ValueError(f"interval must be one of {INTERVALS} (percent), got {interval!r}")
    level = interval / 100
    decision = cfg.setdefault("decision", {})
    wanted = [level, *decision.get("levels", [])]
    for lv in wanted:
        if not any(np.isclose(lv, u) for u in cfg["uq"]["levels"]):
            cfg["uq"]["levels"] = sorted([*cfg["uq"]["levels"], lv])
    # snap to the computed levels: they are the dictionary keys of the predicted intervals
    snapped = {next(u for u in cfg["uq"]["levels"] if np.isclose(lv, u)) for lv in wanted}
    decision["levels"] = sorted(snapped)
    cfg["interval"] = interval
    cfg["report"] = [col.format(i=interval) for col in cfg["report"]]


# --- model runners: each fits once and returns (predict, artifact) ---------------------------
# predict(X) -> ({method: Prediction}, {method: extra metrics}); it is applied to the test, validation
# and decision engines, so every UQ method is scored on all of them with the same fitted models.

def setup_cuda() -> None:
    """Check that a GPU is there and make its kernels deterministic (same GPU + same image = same numbers)."""
    import torch

    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")  # needed for deterministic matmuls and LSTMs
    if not torch.cuda.is_available():
        raise SystemExit("--device cuda: PyTorch sees no GPU (CPU-only build, or no GPU passed to the container)")
    torch.use_deterministic_algorithms(True)
    torch.backends.cudnn.benchmark = False


def run_neural(data, cfg, seed):
    import torch

    from .models.nn import build_neural  # torch is only imported for deep models

    torch.set_num_threads(cfg["runtime"]["threads"])
    levels = cfg["uq"]["levels"]
    y_scale = float(data.rul_cap or data.train.y.max())
    members = []
    for m in range(cfg["uq"]["ensemble_size"]):
        model = build_neural(cfg["model"], cfg["train"], data.n_features, y_scale, seed=seed * 1000 + m,
                             device=cfg["runtime"]["device"])
        model.fit(data.train.X, data.train.y, data.val.X, data.val.y)
        best = model.history[model.best_epoch - 1] if model.best_epoch else model.history[-1]
        print(f"    member {m}: best epoch {model.best_epoch:3d}, val RMSE {best['rmse']:.2f}, val NLL {best['nll']:.3f}")
        members.append(model)

    single = members[0]
    cal_mu_1, _ = single.predict_dist(data.cal.X)
    cal_mu_e, cal_sigma_e, _ = uq.ensemble(members, data.cal.X)
    q_abs = uq.calibrate(data.cal.y, cal_mu_1, 1.0, levels)
    q_norm = uq.calibrate(data.cal.y, cal_mu_e, cal_sigma_e, levels)

    def predict(X):
        mu_1, sigma_1 = single.predict_dist(X)
        mu_mc, sigma_mc, _ = uq.mc_dropout(single, X, cfg["uq"]["mc_samples"])
        mu_e, sigma_e, epistemic = uq.ensemble(members, X)
        preds = {
            "gaussian": uq.gaussian_prediction(mu_1, sigma_1, levels),  # one network, aleatoric only
            "mc_dropout": uq.gaussian_prediction(mu_mc, sigma_mc, levels),  # same network, dropout at test time
            "ensemble": uq.gaussian_prediction(mu_e, sigma_e, levels),  # deep ensemble (aleatoric + epistemic)
            "conformal": uq.conformal_prediction(mu_1, 1.0, q_abs),  # split conformal on |residual|
            "ensemble_conformal": uq.conformal_prediction(mu_e, sigma_e, q_norm),  # normalised conformal
        }
        return preds, {"ensemble": {"epistemic_share": float(np.mean(epistemic / sigma_e**2))}}

    return predict, (members, q_norm)


def run_gbm(data, cfg, seed):
    from .models.gbm import GBMQuantile

    levels = cfg["uq"]["levels"]
    params = {k: v for k, v in cfg["model"].items() if k != "type"}
    model = GBMQuantile(levels, seed=seed, **params).fit(data.train.X, data.train.y, data.val.X, data.val.y)
    cal_point, cal_bounds = model.predict(data.cal.X)
    q_abs = uq.calibrate(data.cal.y, cal_point, 1.0, levels)

    def predict(X):
        point, bounds = model.predict(X)
        return {
            "quantile": uq.quantile_prediction(point, bounds),  # raw quantile regression
            "cqr": uq.cqr(data.cal.y, cal_bounds, point, bounds),  # conformalised quantile regression
            "conformal": uq.conformal_prediction(point, 1.0, q_abs),
        }, {}

    return predict, None


RUNNERS = {"gbm": run_gbm, "tcn": run_neural, "lstm": run_neural}


# --- output ----------------------------------------------------------------------------------

def environment_info(device: str = "cpu") -> dict:
    import lightgbm
    import scipy
    import sklearn

    info = {"python": platform.python_version(), "platform": platform.platform(), "numpy": np.__version__,
            "pandas": pd.__version__, "scikit-learn": sklearn.__version__, "scipy": scipy.__version__,
            "lightgbm": lightgbm.__version__, "device": device}
    try:
        import torch
        info["torch"] = torch.__version__
        if device == "cuda":
            info["gpu"], info["cuda"] = torch.cuda.get_device_name(0), torch.version.cuda
    except ImportError:
        pass
    try:
        git = lambda *a: subprocess.check_output(["git", *a], cwd=ROOT, text=True, stderr=subprocess.DEVNULL).strip()
        info["git_commit"] = git("rev-parse", "HEAD")
        info["git_dirty"] = bool(git("status", "--porcelain"))
    except (OSError, subprocess.CalledProcessError):
        pass
    return info


def save_predictions(path: Path, windows, pred) -> None:
    df = pd.DataFrame({"unit": windows.unit, "cycle": windows.cycle, "rul_true": windows.rul,
                       "target": windows.y, "point": pred.point})
    for lv, (lo, hi) in sorted(pred.intervals.items()):
        df[f"lo{level_tag(lv)}"], df[f"hi{level_tag(lv)}"] = lo, hi
    if pred.sigma is not None:
        df["sigma"] = pred.sigma
    df.to_csv(path, index=False, float_format="%.4f")


# --- main ------------------------------------------------------------------------------------

def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("config", help="experiment YAML, merged on top of configs/base.yaml")
    ap.add_argument("--subsets", nargs="+", help="override data.subsets, e.g. FD001 FD003")
    ap.add_argument("--seeds", nargs="+", type=int, help="override seeds")
    ap.add_argument("--name", help="results folder name (default: config file name)")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE", help="override any value, e.g. data.window=40")
    ap.add_argument("--interval", type=int, choices=INTERVALS,
                    help="confidence level of the main interval in percent (default: `interval` in the config, 90); "
                         "results go to <name>_ci<level> unless --name is given")
    ap.add_argument("--smoke", action="store_true", help="1 subset, 1 seed, 2 epochs: checks the pipeline end to end")
    ap.add_argument("--threads", type=int, default=max(1, min(8, (os.cpu_count() or 2) // 2)),
                    help="PyTorch CPU threads (default: min(8, cores/2); more threads are often slower for these small nets)")
    ap.add_argument("--device", choices=("cpu", "cuda"), default="cpu",
                    help="where the deep models run (default: cpu); the GBM always runs on the CPU")
    args = ap.parse_args(argv)

    cfg = load_config(args.config, args.set, args.name, args.subsets, args.seeds, args.smoke, args.interval)
    device = "cpu" if cfg["model"]["type"] == "gbm" else args.device
    if device == "cuda":
        setup_cuda()
    cfg["runtime"] = {"threads": args.threads, "device": device}
    runner = RUNNERS[cfg["model"]["type"]]
    out = ROOT / "results" / cfg["name"]
    (out / "predictions").mkdir(parents=True, exist_ok=True)
    (out / "decision_curves").mkdir(exist_ok=True)
    (out / "config.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False))
    (out / "meta.json").write_text(json.dumps(environment_info(device), indent=2))
    data_cfg = {k: v for k, v in cfg["data"].items() if k != "subsets"}

    rows = []
    for subset in cfg["data"]["subsets"]:
        for seed in cfg["seeds"]:
            t0 = time.time()
            print(f"[{cfg['name']}] {subset} seed={seed}")
            data = build_dataset(subset, seed=seed, **data_cfg)
            print(f"    windows: train {len(data.train)}, val {len(data.val)}, cal {len(data.cal)}, "
                  f"dec {len(data.dec)}, test {len(data.test)} engines, {data.n_features} features")
            predict, artifact = runner(data, cfg, seed)
            preds, extra = predict(data.test.X)
            decide = len(data.dec) > 0  # dec_frac = 0 switches the decision evaluation off
            val_preds, _ = predict(data.val.X) if decide else ({}, {})
            dec_preds, _ = predict(data.dec.X) if decide else ({}, {})
            dec_target = data.dec.y if cfg["data"]["cap_test"] else data.dec.rul  # same target as the test metrics
            ratios = cfg["decision"]["ratios"]
            for method, pred in preds.items():
                row = {"subset": subset, "seed": seed, "method": method,
                       **evaluate_prediction(data.test.y, pred, rul_raw=data.test.rul)}
                if decide:  # all decision levels in one run (lo90, lo95, lo99): no retraining per level
                    metrics, curves = decision_evaluation(data.val, val_preds[method], data.dec, dec_preds[method],
                                                          **cfg["decision"])
                    row.update(metrics)
                    row.update(interval_metrics(dec_target, dec_preds[method], prefix="dec_"))  # every cycle
                    save_curves(out / "decision_curves" / f"{subset}_seed{seed}_{method}.npz", curves)
                rows.append({**row, **extra.get(method, {})})
                save_predictions(out / "predictions" / f"{subset}_seed{seed}_{method}.csv", data.test, pred)
                if decide:
                    save_predictions(out / "predictions" / f"{subset}_seed{seed}_{method}_dec.csv", data.dec,
                                     dec_preds[method])
                r = rows[-1]
                i = cfg["interval"]
                costs = "  ".join(f"r{q:g} {r[f'cost_point_r{q:g}']:5.1f}/{r[f'cost_lo{i}_r{q:g}']:5.1f}"
                                  for q in ratios if f"cost_lo{i}_r{q:g}" in r)
                print(f"    {method:<20} RMSE {r['rmse']:6.2f}  NASA {r['nasa']:8.1f}  "
                      f"cov{i} {r.get(f'cov{i}', float('nan')):.2f}  width{i} {r.get(f'width{i}', float('nan')):6.1f}  "
                      f"cost point/lo{i} {costs}")
            if artifact and cfg.get("save_artifact") and seed == cfg["seeds"][0]:
                from .artifact import save_bundle

                members, q_norm = artifact
                save_bundle(ROOT / "artifacts" / cfg["name"] / subset, members, data.preprocessor, cfg["model"],
                            data.window, q_norm, subset)
            pd.DataFrame(rows).to_csv(out / "runs.csv", index=False)  # keep partial results if a later run fails
            print(f"    done in {time.time() - t0:.0f}s")

    texts = write_reports(out)
    print("\n\n".join(texts[k] for k in ("summary.md", "decision.md", "reliability.md") if k in texts))
    print(f"\nresults written to {out}")



if __name__ == "__main__":
    main()
