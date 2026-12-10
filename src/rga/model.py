"""Logistic growth model of a variant's share and its relative growth advantage.

The share of the new variant among sequenced samples on day ``t`` is modelled as

    p(t) = 1 / (1 + exp(-a (t - t0)))

fitted by maximum likelihood (binomial GLM, logit link). From the logistic
growth rate ``a`` and the generation time ``g`` two relative growth advantages
follow:

    fd = exp(a g) - 1     (discrete generations)
    fc = a g / R          (continuous generations, R = reproduction number)

Confidence intervals for t0, a, fd and fc use the delta method on the
covariance of the fitted coefficients. See docs/method.md.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import statsmodels.api as sm
from scipy.special import expit
from scipy.stats import norm


@dataclass(frozen=True)
class Interval:
    lower: float
    upper: float


@dataclass(frozen=True)
class GrowthEstimate:
    a: float
    a_ci: Interval
    t0: float
    t0_ci: Interval
    fd: float
    fd_ci: Interval
    fc: float
    fc_ci: Interval
    alpha: float
    generation_time: float
    reproduction_number: float
    n_sequenced: int
    n_variant: int
    coef: tuple[float, float]
    cov: np.ndarray


def _z(alpha: float) -> float:
    if not 0 < alpha < 1:
        raise ValueError("alpha(신뢰수준)는 0과 1 사이여야 합니다.")
    return float(norm.ppf(1 - (1 - alpha) / 2))


def fit_logistic_growth(
    t,
    k,
    n,
    generation_time: float = 5.2,
    reproduction_number: float = 1.0,
    alpha: float = 0.95,
) -> GrowthEstimate:
    """Fit the logistic model to ``k`` variant sequences out of ``n`` on day ``t``."""
    t = np.asarray(t, dtype=float)
    k = np.asarray(k, dtype=np.int64)
    n = np.asarray(n, dtype=np.int64)
    if not (t.shape == k.shape == n.shape):
        raise ValueError("t, k, n의 길이가 같아야 합니다.")
    if np.any(k < 0) or np.any(k > n):
        raise ValueError("변이 수(k)는 0 이상, 전체 시퀀싱 수(n) 이하여야 합니다.")
    if generation_time <= 0 or reproduction_number <= 0:
        raise ValueError("세대 시간과 재생산수는 0보다 커야 합니다.")
    total_k, total_n = int(k.sum()), int(n.sum())
    if total_k == 0 or total_k == total_n:
        raise ValueError("변이 비율이 기간 내내 0% 또는 100%라서 성장률을 추정할 수 없습니다.")

    keep = n > 0
    X = sm.add_constant(t[keep], has_constant="add")
    endog = np.column_stack([k[keep], n[keep] - k[keep]])
    try:
        result = sm.GLM(endog, X, family=sm.families.Binomial()).fit()
    except Exception as exc:  # perfect separation, singular matrix, ...
        raise ValueError(f"로지스틱 모형 적합에 실패했습니다: {exc}") from exc

    beta0, beta1 = (float(v) for v in result.params)
    cov = np.asarray(result.cov_params())
    if beta1 == 0 or not np.all(np.isfinite(cov)):
        raise ValueError("로지스틱 모형 적합 결과가 유효하지 않습니다 (기울기 0 또는 공분산 계산 실패).")

    g, r = float(generation_time), float(reproduction_number)
    estimates = np.array([-beta0 / beta1, beta1, np.expm1(beta1 * g), beta1 * g / r])
    jacobian = np.array(
        [
            [-1 / beta1, beta0 / beta1**2],  # t0
            [0.0, 1.0],  # a
            [0.0, g * np.exp(beta1 * g)],  # fd
            [0.0, g / r],  # fc
        ]
    )
    half_width = _z(alpha) * np.sqrt(np.diag(jacobian @ cov @ jacobian.T))
    t0, a, fd, fc = estimates
    t0_h, a_h, fd_h, fc_h = half_width

    return GrowthEstimate(
        a=a,
        a_ci=Interval(a - a_h, a + a_h),
        t0=t0,
        t0_ci=Interval(t0 - t0_h, t0 + t0_h),
        fd=fd,
        fd_ci=Interval(fd - fd_h, fd + fd_h),
        fc=fc,
        fc_ci=Interval(fc - fc_h, fc + fc_h),
        alpha=alpha,
        generation_time=g,
        reproduction_number=r,
        n_sequenced=total_n,
        n_variant=total_k,
        coef=(beta0, beta1),
        cov=cov,
    )


def predict_proportion(estimate: GrowthEstimate, t, alpha: float | None = None):
    """Fitted variant share at days ``t`` with a pointwise delta-method interval.

    Returns ``(p, lower, upper)`` as arrays of shares between 0 and 1.
    """
    alpha = estimate.alpha if alpha is None else alpha
    t = np.asarray(t, dtype=float)
    X = np.column_stack([np.ones_like(t), t])
    p = expit(X @ np.asarray(estimate.coef))
    gradient = X * (p * (1 - p))[:, None]
    se = np.sqrt(np.einsum("ij,jk,ik->i", gradient, estimate.cov, gradient))
    z = _z(alpha)
    return p, np.clip(p - z * se, 0, 1), np.clip(p + z * se, 0, 1)
