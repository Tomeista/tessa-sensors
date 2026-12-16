"""Engine-level bootstrap confidence intervals (percentile method, seeded so tables are reproducible).

Engines are resampled, never windows: the windows of one engine are strongly correlated. The reported
value of a metric is its mean over seeds, so every bootstrap replicate resamples the engines and then
averages over the seeds as well:

* `shared_engines`: the official test engines are the same in every seed, so one engine resample is
  applied to all seeds (the seeds stay paired);
* `tuned_delta`: each seed draws its own validation and decision engines (new split per seed), so each
  seed is resampled on its own (stratified by seed, and by subset when subsets are pooled). Both engine
  sets are resampled and the threshold tau is re-tuned in every replicate, so the interval also covers
  the uncertainty of the tuned threshold, not only which decision engines happened to be drawn.
"""
from __future__ import annotations

import numpy as np


def _interval(estimate: float, boots: np.ndarray, level: float) -> tuple[float, float, float]:
    a = (1 - level) / 2
    lo, hi = np.quantile(boots, [a, 1 - a])
    return float(estimate), float(lo), float(hi)


def shared_engines(values, transform=None, n_boot: int = 2000, level: float = 0.95,
                   seed: int = 0) -> tuple[float, float, float]:
    """CI of a metric computed on the same engines in every seed.

    values: (n_seeds, n_engines) per-engine contribution, e.g. the squared error for the RMSE.
    The metric of one seed is transform(mean over engines), e.g. sqrt for the RMSE; the reported value is
    its mean over seeds. -> (estimate, ci_low, ci_high)
    """
    values = np.atleast_2d(np.asarray(values, dtype=float))
    f = transform or (lambda m: m)
    n = values.shape[1]
    idx = np.random.default_rng(seed).integers(0, n, size=(n_boot, n))
    boots = f(values[:, idx].mean(-1)).mean(0)  # (n_seeds, n_boot, n) -> (n_boot,)
    return _interval(f(values.mean(1)).mean(), boots, level)


def _weights(rng, n: int, n_boot: int) -> np.ndarray:
    """(n_boot, n) resampling weights: how often each engine is drawn, divided by n."""
    return rng.multinomial(n, np.full(n, 1 / n), size=n_boot) / n


def tuned_delta(per_seed, n_boot: int = 2000, level: float = 0.95, seed: int = 0) -> tuple[float, float, float]:
    """CI of the paired cost difference of two threshold policies a - b (e.g. lo90 - point), mean over seeds.

    per_seed: one list of strata per seed, e.g. [one subset] or [all four subsets]. A stratum is
    (val_a, dec_a, val_b, dec_b): cost matrices (n_engines, n_taus) of both policies on its validation engines
    (tau = argmin of the mean cost, ties -> smallest tau) and its decision engines (where the tuned tau is
    scored). Every stratum keeps its own tau; the strata of a seed are pooled, weighted by their number of
    decision engines. Every replicate resamples both engine sets of every stratum, the same way for a and b
    (paired), and re-tunes tau for each policy. -> (estimate, ci_low, ci_high)
    """
    rng = np.random.default_rng(seed)
    rows = np.arange(n_boot)
    estimates, boots = [], []
    for strata in per_seed:
        total, total_boot, n = 0.0, np.zeros(n_boot), 0
        for val_a, dec_a, val_b, dec_b in strata:
            m = len(dec_a)
            total += m * (dec_a[:, val_a.mean(0).argmin()].mean() - dec_b[:, val_b.mean(0).argmin()].mean())
            wv, wd = _weights(rng, len(val_a), n_boot), _weights(rng, m, n_boot)
            tau_a, tau_b = (wv @ val_a).argmin(1), (wv @ val_b).argmin(1)
            total_boot += m * ((wd @ dec_a)[rows, tau_a] - (wd @ dec_b)[rows, tau_b])
            n += m
        estimates.append(total / n)
        boots.append(total_boot / n)
    return _interval(np.mean(estimates), np.mean(boots, axis=0), level)
