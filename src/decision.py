"""Maintenance decisions on top of RUL predictions (objective O3).

Threshold policy, simulated cycle by cycle on run-to-failure engines:

    maintain at the first cycle where  statistic < tau

`statistic` is the point prediction (baseline policy, `point`) or the lower bound of a prediction
interval (interval policy, e.g. `lo90`: maintain as soon as an early failure is plausible).
The lower bound is used unclipped, so tau can be negative (see uq.py).

Cost per engine, with true remaining life r at the maintenance cycle:
    maintained with r > 0      c_early * r      (unused life thrown away)
    never maintained, or r = 0 c_late           (unprevented failure; r = 0 is the failure cycle itself)

The ratio c_late / c_early is swept (configs/base.yaml -> decision.ratios). tau is tuned separately
for every policy and ratio on the validation engines, so a policy cannot win just by being more
cautious, and the tuned policy is then scored on the held-out decision engines (`data.dec`).
Policies can only act from the first full window on (cycle = window length).
"""
from __future__ import annotations

import numpy as np

from .evaluate import level_tag


def trigger_rul(unit, cycle, rul_true, statistic, taus) -> np.ndarray:
    """True RUL at the first cycle with statistic < tau, per engine and tau: shape (n_engines, n_taus).

    0 means the policy only fired at the failure cycle, -1 that it never fired; both count as failures.
    """
    unit, cycle = np.asarray(unit), np.asarray(cycle)
    rul_true, statistic = np.asarray(rul_true, dtype=float), np.asarray(statistic, dtype=float)
    taus = np.asarray(taus, dtype=float)
    out = []
    for u in np.unique(unit):
        idx = np.flatnonzero(unit == u)
        idx = idx[np.argsort(cycle[idx], kind="stable")]
        # running minimum: the first cycle with statistic < tau is the first with min-so-far < tau
        neg_min = -np.minimum.accumulate(statistic[idx])  # non-decreasing
        first = np.searchsorted(neg_min, -taus, side="right")  # first t with -min_t > -tau
        r = np.append(rul_true[idx], -1.0)  # index len(idx) = never fired
        out.append(r[first])
    return np.array(out)


def policy_cost(rul_at_trigger: np.ndarray, c_early: float, c_late: float) -> np.ndarray:
    failed = rul_at_trigger <= 0
    return np.where(failed, c_late, c_early * np.maximum(rul_at_trigger, 0.0))


def tune_and_score(val, val_stat, dec, dec_stat, taus, c_early: float, c_late: float) -> dict:
    """Pick tau with the lowest mean cost on the validation engines, then score it on the decision engines."""
    val_cost = policy_cost(trigger_rul(val.unit, val.cycle, val.rul, val_stat, taus), c_early, c_late).mean(0)
    best = int(np.argmin(val_cost))  # ties -> smallest tau (latest maintenance)
    tau = float(taus[best])
    r = trigger_rul(dec.unit, dec.cycle, dec.rul, dec_stat, [tau])[:, 0]
    failed = r <= 0
    return {"tau": tau, "cost": float(policy_cost(r, c_early, c_late).mean()), "fail": float(failed.mean()),
            "unused": float(r[~failed].mean()) if (~failed).any() else float("nan")}


def policies(pred, levels) -> dict[str, np.ndarray]:
    """Statistic of each policy: point prediction and the (unclipped) lower bound of each interval level."""
    bounds = pred.raw_intervals or pred.intervals
    return {"point": pred.point, **{f"lo{level_tag(lv)}": bounds[lv][0] for lv in levels}}


def decision_metrics(val, val_pred, dec, dec_pred, ratios=(10, 50, 100), c_early: float = 1.0,
                     levels=(0.9,), tau_min: float = -100, tau_max: float = 150, tau_step: float = 1) -> dict:
    """cost / tau / fail / unused for every policy and cost ratio, e.g. cost_lo90_r50.

    cost: mean cost per decision engine (in units of c_early, i.e. cycles of unused life)
    fail: share of decision engines that failed     unused: mean unused cycles of maintained engines
    """
    taus = np.arange(tau_min, tau_max + tau_step / 2, tau_step)
    val_pol, dec_pol = policies(val_pred, levels), policies(dec_pred, levels)
    out = {}
    for ratio in ratios:
        for name in val_pol:
            res = tune_and_score(val, val_pol[name], dec, dec_pol[name], taus, c_early, ratio * c_early)
            for key, value in res.items():
                out[f"{key}_{name}_r{ratio:g}"] = value
    return out
