"""Fast unit tests for the shared pipeline (no dataset download needed): uv run pytest"""
import numpy as np
import pandas as pd
import pytest

from src import uq
from src.data import SENSORS_ALL, SETTINGS, Preprocessor, Windows, make_windows, split_units
from src.run import load_config
from src.decision import decision_metrics, policy_cost, trigger_rul, tune_and_score
from src.evaluate import coverage, nasa_score, winkler_score
from src.models.gbm import window_features


def toy_engine(unit: int, n: int) -> pd.DataFrame:
    return pd.DataFrame({"unit": unit, "cycle": np.arange(1, n + 1), "rul": np.arange(n - 1, -1, -1)})


def test_windows_labels_and_padding():
    df = pd.concat([toy_engine(1, 5), toy_engine(2, 40)], ignore_index=True)
    X = np.arange(len(df), dtype=np.float32)[:, None]  # feature = row index, makes the slicing visible
    w = make_windows(X, df, window=10, rul_cap=25)
    assert w.X.shape == (1 + 31, 10, 1)
    # engine 1 is shorter than the window: one window, front-padded with its first row
    assert w.X[0, :, 0].tolist() == [0, 0, 0, 0, 0, 0, 1, 2, 3, 4]
    assert w.unit[0] == 1 and w.rul[0] == 0
    # engine 2: first window ends at cycle 10 -> true RUL 30, target capped at 25
    assert w.cycle[1] == 10 and w.rul[1] == 30 and w.y[1] == 25
    assert w.X[-1, -1, 0] == len(df) - 1 and w.y[-1] == 0
    last = make_windows(X, df, window=10, last_only=True)
    assert len(last) == 2 and last.cycle.tolist() == [5, 40]


def test_preprocessor_handles_single_block_frames():
    # API requests arrive as one float block; pandas 3 hands out read-only views of those
    df = pd.DataFrame(np.random.default_rng(0).normal(size=(50, 24)), columns=SETTINGS + SENSORS_ALL)
    X = Preprocessor().fit(df).transform(df)
    assert X.shape == (50, 14) and np.allclose(X.mean(0), 0, atol=1e-5)


def test_split_is_by_engine_and_disjoint():
    parts = split_units(np.repeat(np.arange(1, 101), 3), 0.15, 0.15, 0.15, seed=0)
    assert [len(p) for p in parts] == [55, 15, 15, 15]
    assert len(set(np.concatenate(parts))) == 100  # disjoint and complete


def test_nasa_score_penalises_late_predictions_more():
    y = np.array([50.0])
    assert nasa_score(y, y) == 0
    late, early = nasa_score(y, y + 10), nasa_score(y, y - 10)
    assert np.isclose(late, np.e - 1) and np.isclose(early, np.exp(10 / 13) - 1) and late > early


def test_winkler_score():
    y = np.array([10.0])
    assert winkler_score(y, np.array([5.0]), np.array([15.0]), 0.9) == 10  # inside: width only
    assert np.isclose(winkler_score(y, np.array([12.0]), np.array([15.0]), 0.9), 3 + 2 / 0.1 * 2)


def test_split_conformal_reaches_nominal_coverage():
    rng = np.random.default_rng(0)
    y_cal, y_test = 100 + rng.normal(size=2000), 100 + rng.normal(size=20000)
    qs = uq.calibrate(y_cal, np.full_like(y_cal, 100.0), 1.0, [0.8, 0.9])
    pred = uq.conformal_prediction(np.full_like(y_test, 100.0), 1.0, qs)
    for level, (lo, hi) in pred.intervals.items():
        assert abs(coverage(y_test, lo, hi) - level) < 0.02


def test_ensemble_combination_adds_epistemic_variance():
    mu, sigma, epistemic = uq.combine_gaussians(np.array([[10.0], [14.0]]), np.array([[3.0], [3.0]]))
    assert mu[0] == 12 and epistemic[0] == 4 and np.isclose(sigma[0], np.sqrt(9 + 4))


def test_window_features():
    ramp = np.arange(10, dtype=np.float32)[None, :, None]  # one window, one channel, slope 1 per cycle
    f = window_features(ramp)
    assert f.shape == (1, 6) and f[0, 0] == 9 and np.isclose(f[0, -1], 1.0)  # [last, ..., slope]


def run_to_failure(units_and_lengths, start: int = 1) -> Windows:
    """Toy decision windows: per engine cycles start..n with true RUL n - cycle (0 = failure cycle)."""
    unit, cycle = [], []
    for u, n in units_and_lengths:
        c = np.arange(start, n + 1)
        unit.append(np.full(len(c), u))
        cycle.append(c)
    unit, cycle = np.concatenate(unit), np.concatenate(cycle)
    n_of = dict(units_and_lengths)
    rul = np.array([n_of[u] - c for u, c in zip(unit, cycle)], dtype=float)
    return Windows(X=np.zeros((len(unit), 1, 1), np.float32), y=np.minimum(rul, 125), rul=rul, unit=unit, cycle=cycle)


def test_trigger_rul_fires_at_first_crossing_only():
    w = run_to_failure([(1, 10)])  # true RUL 9, 8, ..., 0
    stat = np.array([9, 3, 8, 7, 6, 5, 4, 2, 1, 0.0])  # dips at cycle 2, recovers: the policy must not wait
    r = trigger_rul(w.unit, w.cycle, w.rul, stat, [0, 0.5, 3, 3.5, 10])
    # tau 0: never fires; 0.5: fires at the failure cycle (RUL 0); 3: first stat < 3 is cycle 8 (RUL 2);
    # 3.5: cycle 2 (RUL 8); 10: first cycle (RUL 9)
    assert r[0].tolist() == [-1, 0, 2, 8, 9]
    assert policy_cost(r[0], 1.0, 50.0).tolist() == [50, 50, 2, 8, 9]


def test_trigger_rul_ignores_row_order():
    w = run_to_failure([(1, 6), (2, 4)])
    perm = np.random.default_rng(0).permutation(len(w))
    stat = w.rul + 1.0  # optimistic by one cycle
    a = trigger_rul(w.unit, w.cycle, w.rul, stat, [2, 3])
    b = trigger_rul(w.unit[perm], w.cycle[perm], w.rul[perm], stat[perm], [2, 3])
    assert a.tolist() == b.tolist() == [[0, 1], [0, 1]]  # stat < 2 at RUL 0 (failure), stat < 3 at RUL 1


def test_tau_is_tuned_on_validation_and_scored_on_decision_engines():
    val, dec = run_to_failure([(1, 50), (2, 80)]), run_to_failure([(3, 60)])
    taus = np.arange(0, 51)
    # perfect predictions: the best tau maintains one cycle before failure (stat < 2 -> RUL 1, cost 1)
    res = tune_and_score(val, val.rul, dec, dec.rul, taus, c_early=1.0, c_late=10.0)
    assert res == {"tau": 2.0, "cost": 1.0, "fail": 0.0, "unused": 1.0}
    # predictions 5 cycles too optimistic: tau must be raised by 5 to keep the same decision
    res = tune_and_score(val, val.rul + 5, dec, dec.rul + 5, taus, c_early=1.0, c_late=10.0)
    assert res["tau"] == 7.0 and res["cost"] == 1.0
    # failures cheap (ratio 1): never maintaining (cost 1 per engine) ties with RUL 1 -> smallest tau wins
    assert tune_and_score(val, val.rul, dec, dec.rul, taus, 1.0, 1.0)["tau"] == 0.0


def test_decision_metrics_columns():
    val, dec = run_to_failure([(1, 40)]), run_to_failure([(2, 40)])
    pred = lambda w: uq.gaussian_prediction(w.rul, np.full(len(w), 5.0), [0.9])
    m = decision_metrics(val, pred(val), dec, pred(dec), ratios=[10, 100], levels=[0.9], tau_max=50)
    assert {"cost_point_r10", "tau_lo90_r100", "fail_point_r100", "unused_lo90_r10"} <= set(m)
    # the lower bound sits ~8.2 cycles below the mean, so its tuned tau is lower by about that much
    assert m["tau_lo90_r10"] < m["tau_point_r10"]


def test_constant_width_interval_policy_matches_point_policy():
    # conformal lower bound = point - q: with tau tuned freely, both policies must make the same decisions,
    # even where the lower bound is negative (it is clipped at 0 for the interval metrics only)
    val, dec = run_to_failure([(1, 50), (2, 80), (3, 65)]), run_to_failure([(4, 60), (5, 90)])
    noisy = lambda w, s: w.rul + np.random.default_rng(s).normal(0, 6, len(w))
    pv = uq.conformal_prediction(noisy(val, 0), 1.0, {0.9: 23.0})
    pd_ = uq.conformal_prediction(noisy(dec, 1), 1.0, {0.9: 23.0})
    assert pv.intervals[0.9][0].min() == 0 and pv.raw_intervals[0.9][0].min() < 0
    m = decision_metrics(val, pv, dec, pd_, ratios=[10, 50], levels=[0.9])
    for r in ("r10", "r50"):
        assert m[f"cost_lo90_{r}"] == m[f"cost_point_{r}"]
        assert m[f"tau_lo90_{r}"] == m[f"tau_point_{r}"] - 23


@pytest.mark.parametrize("interval", [90, 95, 99])
def test_interval_selects_report_columns_and_level(interval):
    cfg = load_config("configs/tcn_ensemble.yaml", interval=interval)
    assert cfg["interval"] == interval and cfg["name"] == f"tcn_ensemble_ci{interval}"
    assert interval / 100 in cfg["uq"]["levels"]
    assert f"cov{interval}" in cfg["report"] and f"cost_lo{interval}_r50" in cfg["report"]
    assert not any("{" in col for col in cfg["report"])


def test_interval_default_and_validation():
    cfg = load_config("configs/gbm.yaml")
    assert cfg["interval"] == 90 and cfg["name"] == "gbm" and "cov90" in cfg["report"]
    with pytest.raises(ValueError, match="interval must be one of"):
        load_config("configs/gbm.yaml", overrides=["interval=80"])
    # a level missing from uq.levels is added rather than silently unavailable
    cfg = load_config("configs/gbm.yaml", overrides=["uq.levels=[0.5, 0.9]"], interval=99)
    assert cfg["uq"]["levels"] == [0.5, 0.9, 0.99]


def test_empty_split_gives_empty_windows():
    df = toy_engine(1, 40).iloc[:0]
    w = make_windows(np.empty((0, 3), np.float32), df, window=10)
    assert len(w) == 0 and w.X.shape == (0, 10, 3)
