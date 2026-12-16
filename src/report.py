"""Tables and figures of one results folder. Pure post-processing: it also runs on its own, without retraining,

    uv run python -m src.report results/tcn_ensemble

and reads what src/run.py wrote there (config.yaml, runs.csv, decision_curves/, predictions/). It writes:

    summary.md / summary.csv      mean +- std over seeds of the `report` columns / of every metric
    decision.md                   O3: cost per policy and cost ratio (mean +- std over seeds) and the paired
                                  difference interval policy - point policy with an engine-level bootstrap CI,
                                  per subset and pooled over the decision engines of all subsets
    bootstrap.md / bootstrap.csv  test metrics of the main interval with engine-level bootstrap CIs
    reliability.md                O2: which UQ method gives the most reliable intervals (rule in `reliability`)
    calibration.csv               nominal vs. empirical coverage per method, mean +- std over seeds
    calibration_<subset>.pdf/.png the same as a figure: test engines (last window) and decision engines (all cycles)

Settings: configs/base.yaml -> analysis (bootstrap resamples, CI level, coverage tolerance).
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from . import bootstrap
from .decision import policy_cost, tune
from .evaluate import level_tag, nasa_terms, winkler_terms

ANALYSIS_DEFAULTS = {"n_boot": 2000, "ci": 0.95, "coverage_tol": 0.05}

# Display name, colour and marker per UQ method. Colours follow the method, never its rank, so a method looks
# the same in every figure (categorical slots of the dataviz reference palette); markers are a second cue
# for colour-blind readers and greyscale print.
METHODS = {
    "ensemble": ("deep ensemble", "#257de0", "o"),
    "mc_dropout": ("MC dropout", "#f47230", "s"),
    "conformal": ("split conformal", "#00b894", "^"),
    "ensemble_conformal": ("ensemble + normalised conformal", "#f2a600", "D"),
    "gaussian": ("single network (aleatoric)", "#ee7fac", "v"),
    "quantile": ("quantile regression", "#008a17", "P"),
    "cqr": ("CQR", "#6a4ce2", "X"),
}
SOURCES = {"test": ("cov", "Test engines, last window"), "dec": ("dec_cov", "Decision engines, all cycles")}


# --- formatting --------------------------------------------------------------------------------------

def _digits(value: float) -> int:
    return 0 if abs(value) >= 100 else 1 if abs(value) >= 10 else 3


def fmt(mean: float, std: float) -> str:
    if pd.isna(mean):
        return "-"
    d = _digits(mean)
    return f"{mean:.{d}f}" if pd.isna(std) else f"{mean:.{d}f} ± {std:.{d}f}"


def fmt_ci(estimate: float, lo: float, hi: float, digits: int | None = None) -> str:
    d = _digits(estimate) if digits is None else digits
    return f"{estimate:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def markdown(df: pd.DataFrame) -> str:
    rows = [list(df.columns), ["---"] * len(df.columns), *df.astype(str).values.tolist()]
    return "\n".join("| " + " | ".join(map(str, r)) + " |" for r in rows)


# --- tables --------------------------------------------------------------------------------------------

def summarize(runs: pd.DataFrame, report: list[str]):
    """-> (mean and std of every metric per subset and method, formatted table of the `report` columns)"""
    metrics = [c for c in runs.columns if c not in ("subset", "seed", "method")]
    grouped = runs.groupby(["subset", "method"], sort=False)[metrics]
    mean, std = grouped.mean(), grouped.std(ddof=1)  # std is NaN with a single seed
    full = mean.add_suffix("_mean").join(std.add_suffix("_std"))
    cols = [c for c in report if c in metrics]
    table = pd.DataFrame({c: [fmt(m, s) for m, s in zip(mean[c], std[c])] for c in cols}, index=mean.index)
    return full, table.reset_index()


def decision_levels(cfg: dict) -> list[float]:
    return cfg.get("decision", {}).get("levels") or [cfg["interval"] / 100]


POOLED = "all (pooled)"


def strata(curves: list, policy: str, c_early: float, c_late: float) -> list:
    """(val_a, dec_a, val_b, dec_b) cost matrices of `policy` (a) and the point policy (b), one per subset."""
    cost = lambda r: policy_cost(r, c_early, c_late)
    return [(cost(c[f"val__{policy}"]), cost(c[f"dec__{policy}"]), cost(c["val__point"]), cost(c["dec__point"]))
            for c in curves]


def pooled_cost(curves: list, policy: str, c_early: float, c_late: float) -> float:
    """Mean cost over the decision engines of all subsets of one seed, each subset with its own tuned tau."""
    costs = [policy_cost(c[f"dec__{policy}"][:, tune(c[f"val__{policy}"], c_early, c_late)], c_early, c_late)
             for c in curves]
    return float(np.concatenate(costs).mean())


def decision_table(out: Path, runs: pd.DataFrame, cfg: dict, an: dict) -> pd.DataFrame:
    """O3 rows per subset and method, plus pooled rows over all subsets when there is more than one.

    Pooled: every subset keeps its own models and tuned tau; costs and Δ are averaged over the decision
    engines of all subsets (weighted by engines), and the bootstrap resamples within each subset and seed.
    """
    ratios, c_early = cfg["decision"]["ratios"], cfg["decision"].get("c_early", 1.0)
    names = ["point", *[f"lo{level_tag(lv)}" for lv in decision_levels(cfg)]]
    load = lambda subset, seed, method: np.load(out / "decision_curves" / f"{subset}_seed{seed}_{method}.npz")
    groups = {}  # (subset, method) -> {seed: curves}
    for (subset, method), grp in runs.groupby(["subset", "method"], sort=False):
        groups[(subset, method)] = {seed: load(subset, seed, method) for seed in grp["seed"]}
    subsets = list(dict.fromkeys(runs["subset"]))
    if len(subsets) > 1:
        for method in dict.fromkeys(runs["method"]):
            seeds = sorted(set.intersection(*(set(groups[(s, method)]) for s in subsets)))
            groups[(POOLED, method)] = {seed: [groups[(s, method)][seed] for s in subsets] for seed in seeds}

    rows = []
    for (subset, method), by_seed in groups.items():
        per_seed = [c if subset == POOLED else [c] for c in by_seed.values()]  # list of subsets per seed
        for name in names:
            row = {"subset": subset, "method": method, "policy": name}
            for ratio in ratios:
                c_late = ratio * c_early
                costs = pd.Series([pooled_cost(c, name, c_early, c_late) for c in per_seed])
                row[f"cost r{ratio:g}"] = fmt(costs.mean(), costs.std(ddof=1))
                row[f"Δ r{ratio:g} [{an['ci']:.0%} CI]"] = "-" if name == "point" else fmt_ci(
                    *bootstrap.tuned_delta([strata(c, name, c_early, c_late) for c in per_seed], an["n_boot"],
                                           an["ci"]), digits=1)
            rows.append(row)
    return pd.DataFrame(rows)


def test_terms(df: pd.DataFrame, level: float) -> dict:
    """Per-engine contribution and transform of every bootstrapped test metric (metric = transform(mean))."""
    tag = level_tag(level)
    y, p = df["target"].to_numpy(), df["point"].to_numpy()
    lo, hi = df[f"lo{tag}"].to_numpy(), df[f"hi{tag}"].to_numpy()
    n = len(y)
    return {
        "rmse": ((p - y) ** 2, np.sqrt),
        "nasa": (nasa_terms(y, p), lambda m: m * n),  # summed over engines
        f"cov{tag}": (((y >= lo) & (y <= hi)).astype(float), None),
        f"width{tag}": (hi - lo, None),
        f"winkler{tag}": (winkler_terms(y, lo, hi, level), None),
    }


def test_bootstrap(out: Path, runs: pd.DataFrame, cfg: dict, an: dict) -> pd.DataFrame:
    """Engine-level bootstrap CIs of the test metrics, from the saved per-engine test predictions."""
    level = cfg["interval"] / 100
    rows = []
    for (subset, method), grp in runs.groupby(["subset", "method"], sort=False):
        frames = [pd.read_csv(out / "predictions" / f"{subset}_seed{seed}_{method}.csv").sort_values("unit")
                  for seed in grp["seed"]]
        if any(not np.array_equal(f["unit"], frames[0]["unit"]) for f in frames):
            raise ValueError(f"{subset}/{method}: test engines differ between seeds")
        terms = [test_terms(f, level) for f in frames]
        for metric, (_, transform) in terms[0].items():
            values = np.stack([t[metric][0] for t in terms])
            est, lo, hi = bootstrap.shared_engines(values, transform, an["n_boot"], an["ci"])
            rows.append({"subset": subset, "method": method, "metric": metric, "estimate": est,
                         "ci_low": lo, "ci_high": hi})
    return pd.DataFrame(rows)


def bootstrap_table(boot: pd.DataFrame) -> pd.DataFrame:
    cells = boot.assign(cell=[fmt_ci(e, lo, hi) for e, lo, hi in zip(boot.estimate, boot.ci_low, boot.ci_high)])
    table = cells.pivot(index=["subset", "method"], columns="metric", values="cell")
    order = list(dict.fromkeys(boot["metric"]))
    keys = list(dict.fromkeys(zip(boot["subset"], boot["method"])))
    return table.loc[keys, order].reset_index().rename_axis(columns=None)


def reliability(runs: pd.DataFrame, boot: pd.DataFrame, cfg: dict, an: dict) -> tuple[pd.DataFrame, str]:
    """Rule for "the most reliable UQ method": sharpness subject to calibration (Gneiting et al., 2007).

    On each subset a method counts as calibrated if the mean coverage of its main interval (over seeds) is
    within +- coverage_tol of the nominal level. Calibrated methods are ranked by Winkler score (narrow
    intervals that still contain the truth); the others come after them, ranked by their coverage gap.
    The most reliable method is calibrated on every subset and has the lowest mean rank.
    """
    i, tol = cfg["interval"], an["coverage_tol"]
    level = i / 100
    cov, width, wink = f"cov{i}", f"width{i}", f"winkler{i}"
    m = runs.groupby(["subset", "method"], sort=False)[[cov, width, wink, "cal_err"]].mean().reset_index()
    m["gap"] = (m[cov] - level).abs()
    m["calibrated"] = m["gap"] <= tol + 1e-12
    m["key"] = np.where(m["calibrated"], m[wink], np.inf)
    m = m.sort_values(["subset", "calibrated", "key", "gap"], ascending=[True, False, True, True], kind="stable")
    m["rank"] = m.groupby("subset").cumcount() + 1
    ci = boot[boot["metric"] == cov].set_index(["subset", "method"])
    table = pd.DataFrame({
        "subset": m["subset"], "method": m["method"],
        f"{cov} [{an['ci']:.0%} CI]": [fmt_ci(*ci.loc[(s, k), ["estimate", "ci_low", "ci_high"]])
                                        if (s, k) in ci.index else fmt(c, np.nan)
                                        for s, k, c in zip(m["subset"], m["method"], m[cov])],
        f"|{cov} - {level:g}|": [fmt(g, np.nan) for g in m["gap"]],
        width: [fmt(w, np.nan) for w in m[width]],
        wink: [fmt(w, np.nan) for w in m[wink]],
        "cal_err": [fmt(c, np.nan) for c in m["cal_err"]],
        "calibrated": np.where(m["calibrated"], "yes", "no"),
        "rank": m["rank"],
    })
    per_method = m.groupby("method", sort=False).agg(all_calibrated=("calibrated", "all"), mean_rank=("rank", "mean"))
    n_subsets = m["subset"].nunique()
    rule = (f"Rule: calibrated = |{cov} - {level:g}| <= {tol:g} (mean over seeds); calibrated methods ranked by "
            f"{wink} (lower is better), then the others by their coverage gap. Most reliable = calibrated on "
            f"all {n_subsets} subset(s) with the lowest mean rank.")
    ok = per_method[per_method["all_calibrated"]].sort_values("mean_rank")
    if len(ok):
        best = ok.index[0]
        verdict = f"Most reliable: **{best}** (mean rank {ok.loc[best, 'mean_rank']:.2g})."
    else:
        best = per_method.sort_values("mean_rank").index[0]
        verdict = (f"No method is calibrated on every subset; lowest mean rank: **{best}** "
                   f"({per_method.loc[best, 'mean_rank']:.2g}).")
    return table.reset_index(drop=True), f"{rule}\n\n{verdict}"


def calibration(runs: pd.DataFrame, cfg: dict) -> pd.DataFrame:
    """Nominal vs. empirical coverage per subset, method and evaluation set (mean and std over seeds)."""
    rows = []
    for (subset, method), grp in runs.groupby(["subset", "method"], sort=False):
        for source, (prefix, _) in SOURCES.items():
            for lv in cfg["uq"]["levels"]:
                col = f"{prefix}{level_tag(lv)}"
                if col in grp and grp[col].notna().any():
                    rows.append({"subset": subset, "method": method, "source": source, "level": lv,
                                 "coverage": grp[col].mean(), "std": grp[col].std(ddof=1)})
    return pd.DataFrame(rows)


def plot_calibration(cal: pd.DataFrame, out: Path) -> list[Path]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    files = []
    for subset, cs in cal.groupby("subset", sort=False):
        sources = list(dict.fromkeys(cs["source"]))
        fig, axes = plt.subplots(1, len(sources), figsize=(3.3 * len(sources), 3.5), sharey=True, squeeze=False)
        low = min(0.45, float(cs["coverage"].min()) - 0.05)
        for ax, source in zip(axes[0], sources):
            ax.plot([0, 1], [0, 1], color="#9c9c9c", lw=1, zorder=1, label="ideal")
            for method, d in cs[cs["source"] == source].groupby("method", sort=False):
                name, color, marker = METHODS.get(method, (method, "#666666", "o"))
                ax.plot(d["level"], d["coverage"], color=color, marker=marker, lw=1.5, ms=5.5, mec="white",
                        mew=0.8, label=name, zorder=3, solid_capstyle="round", solid_joinstyle="round")
            ax.set(xlim=(0.45, 1.0), ylim=(max(0.0, low), 1.0), xlabel="nominal level", title=SOURCES[source][1])
            ax.title.set_fontsize(9)
            ax.grid(color="#e5e5e5", lw=0.6)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color("#9c9c9c")
            ax.tick_params(colors="#666666", labelsize=8, labelcolor="#191919")
        axes[0][0].set_ylabel("empirical coverage")
        handles, labels = axes[0][0].get_legend_handles_labels()
        fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=8)
        fig.suptitle(f"Calibration, {subset} (mean over seeds)", fontsize=10)
        fig.tight_layout(rect=(0, 0.16, 1, 1))
        for ext in ("pdf", "png"):
            path = out / f"calibration_{subset}.{ext}"
            fig.savefig(path, dpi=200)
            files.append(path)
        plt.close(fig)
    return files


# --- main ----------------------------------------------------------------------------------------------

def write_reports(out) -> dict[str, str]:
    """Write every table and figure of the results folder `out`; returns the markdown texts by file name."""
    out = Path(out)
    cfg = yaml.safe_load((out / "config.yaml").read_text())
    an = {**ANALYSIS_DEFAULTS, **(cfg.get("analysis") or {})}
    runs = pd.read_csv(out / "runs.csv")
    texts = {}

    full, table = summarize(runs, cfg["report"])
    full.to_csv(out / "summary.csv")
    texts["summary.md"] = markdown(table)

    if (out / "decision_curves").is_dir() and any((out / "decision_curves").glob("*.npz")):
        note = (f"cost: mean ± std over seeds, per decision engine in cycles of unused life (c_early = 1). "
                f"Δ: cost of the policy - cost of the point policy on the same decision engines, mean over seeds; "
                f"negative = cheaper than the point policy. CI: engine-level bootstrap ({an['n_boot']} resamples "
                f"within each seed) of the validation and the decision engines, with τ re-tuned in every "
                f"resample, so it includes the uncertainty of the tuned threshold. `{POOLED}`: the decision "
                f"engines of all subsets together, each subset with its own models and tuned τ (weighted by "
                f"engines; resampled within each subset and seed).")
        if "conformal" in set(runs["method"]):
            note += ("\n\n`conformal` has a constant-width interval: its lower bound is the point prediction "
                     "minus a constant, which the tuned τ absorbs, so its true Δ is 0. A nonzero Δ there only "
                     "shows the τ-tuning noise (τ grid of 1 cycle, few validation engines); its CI should "
                     "contain 0. It is a sanity check, not a result.")
        if "cqr" in set(runs["method"]):
            note += ("\n\n`cqr` moves the bounds of `quantile` by a constant per level, so in O3 it makes the "
                     "same decisions as `quantile` up to the same τ-tuning noise.")
        texts["decision.md"] = markdown(decision_table(out, runs, cfg, an)) + "\n\n" + note

    boot = test_bootstrap(out, runs, cfg, an)
    boot.to_csv(out / "bootstrap.csv", index=False, float_format="%.4f")
    texts["bootstrap.md"] = (markdown(bootstrap_table(boot)) + "\n\n" +
                             f"Test engines, last window per engine; mean over seeds [{an['ci']:.0%} CI], "
                             f"engine-level bootstrap ({an['n_boot']} resamples, same resample in every seed).")

    rel, verdict = reliability(runs, boot, cfg, an)
    texts["reliability.md"] = markdown(rel) + "\n\n" + verdict

    cal = calibration(runs, cfg)
    cal.to_csv(out / "calibration.csv", index=False, float_format="%.4f")
    if len(cal):
        plot_calibration(cal, out)

    for name, text in texts.items():
        (out / name).write_text(text + "\n", encoding="utf-8")
    return texts


def main(argv=None) -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("results", help="results folder written by src/run.py, e.g. results/tcn_ensemble")
    args = ap.parse_args(argv)
    texts = write_reports(args.results)
    print("\n\n".join(texts[k] for k in ("decision.md", "reliability.md") if k in texts))
    print(f"\nreports written to {args.results}")


if __name__ == "__main__":
    main()
