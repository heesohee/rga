import numpy as np
import pytest

from rga.model import fit_logistic_growth, predict_proportion


def simulate(a=0.08, t0=60.0, days=120, n_per_day=200, seed=1):
    rng = np.random.default_rng(seed)
    t = np.arange(days)
    n = np.full(days, n_per_day)
    k = rng.binomial(n, 1 / (1 + np.exp(-a * (t - t0))))
    return t, k, n


def test_recovers_simulated_parameters():
    t, k, n = simulate()
    est = fit_logistic_growth(t, k, n, generation_time=5.2, reproduction_number=1.0)
    assert est.a_ci.lower < 0.08 < est.a_ci.upper
    assert est.t0_ci.lower < 60 < est.t0_ci.upper
    assert est.n_sequenced == n.sum() and est.n_variant == k.sum()


def test_advantage_formulas():
    t, k, n = simulate()
    est = fit_logistic_growth(t, k, n, generation_time=5.2, reproduction_number=1.3)
    assert est.fd == pytest.approx(np.exp(est.a * 5.2) - 1)
    assert est.fc == pytest.approx(est.a * 5.2 / 1.3)
    for key in ("a", "t0", "fd", "fc"):
        ci = getattr(est, f"{key}_ci")
        assert ci.lower < getattr(est, key) < ci.upper


def test_wider_interval_for_higher_confidence():
    t, k, n = simulate()
    narrow = fit_logistic_growth(t, k, n, alpha=0.8)
    wide = fit_logistic_growth(t, k, n, alpha=0.99)
    assert (wide.fd_ci.upper - wide.fd_ci.lower) > (narrow.fd_ci.upper - narrow.fd_ci.lower)


def test_days_without_sequences_are_ignored():
    t, k, n = simulate()
    n2, k2 = n.copy(), k.copy()
    n2[::7], k2[::7] = 0, 0
    est = fit_logistic_growth(t, k2, n2)
    keep = n2 > 0
    ref = fit_logistic_growth(t[keep], k2[keep], n2[keep])
    assert est.a == pytest.approx(ref.a)


def test_prediction_is_a_share_with_band():
    t, k, n = simulate()
    est = fit_logistic_growth(t, k, n)
    p, lower, upper = predict_proportion(est, np.arange(150))
    assert np.all((0 <= lower) & (lower <= p) & (p <= upper) & (upper <= 1))
    assert p[0] < 0.05 and p[-1] > 0.95


@pytest.mark.parametrize(
    "k, n",
    [([0, 0, 0], [10, 10, 10]), ([10, 10, 10], [10, 10, 10]), ([11, 0, 0], [10, 10, 10])],
)
def test_rejects_unusable_counts(k, n):
    with pytest.raises(ValueError):
        fit_logistic_growth([0, 1, 2], k, n)
