"""End-to-end RGA analysis: rows in, estimates and daily counts out."""

from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from .model import GrowthEstimate, fit_logistic_growth
from .prep import Window, daily_counts, normalize_variant, select_window

PARAMETERS = (
    ("a", "logistic growth rate (a, per day)"),
    ("t0", "sigmoid midpoint (t0, days from start)"),
    ("fd", "relative growth advantage, discrete (fd)"),
    ("fc", "relative growth advantage, continuous (fc)"),
)


@dataclass
class RGAResult:
    variant: str
    label: str
    window: Window
    daily: pd.DataFrame
    estimate: GrowthEstimate
    regional: dict[str, GrowthEstimate] = field(default_factory=dict)
    regional_daily: pd.DataFrame | None = None
    skipped_regions: dict[str, str] = field(default_factory=dict)

    @property
    def midpoint_date(self) -> pd.Timestamp:
        return self.window.start + pd.Timedelta(days=round(self.estimate.t0))

    def to_table(self) -> pd.DataFrame:
        """One row per (region, parameter) with estimate and confidence interval."""
        rows = []
        for region, est in [(self.label, self.estimate), *self.regional.items()]:
            for key, name in PARAMETERS:
                ci = getattr(est, f"{key}_ci")
                rows.append(
                    {
                        "region": region,
                        "parameter": key,
                        "description": name,
                        "estimate": getattr(est, key),
                        "ci_lower": ci.lower,
                        "ci_upper": ci.upper,
                    }
                )
        return pd.DataFrame(rows)

    def summary(self) -> str:
        est = self.estimate
        pct = lambda v: f"{v * 100:.1f}%"  # noqa: E731
        lines = [
            f"변이: {self.variant} ({self.label})",
            f"기간: {self.window.start:%Y-%m-%d} ~ {self.window.end:%Y-%m-%d} ({self.window.days}일)",
            f"시퀀싱: {est.n_sequenced:,}건 중 {self.variant} {est.n_variant:,}건",
            f"상대 성장 우위 fd: {pct(est.fd)} ({est.alpha:.0%} CI {pct(est.fd_ci.lower)} ~ {pct(est.fd_ci.upper)})",
            f"상대 성장 우위 fc: {pct(est.fc)} ({est.alpha:.0%} CI {pct(est.fc_ci.lower)} ~ {pct(est.fc_ci.upper)})",
            f"로지스틱 성장률 a: {est.a:.4f}/일, 50% 도달 추정일: {self.midpoint_date:%Y-%m-%d}",
        ]
        if self.regional:
            lines.append(f"지역별 추정: {len(self.regional)}개 지역")
        for region, reason in self.skipped_regions.items():
            lines.append(f"  - {region}: 건너뜀 ({reason})")
        return "\n".join(lines)


def run_rga(
    df: pd.DataFrame,
    variant: str,
    generation_time: float = 5.2,
    reproduction_number: float = 1.0,
    months: int | None = None,
    alpha: float = 0.95,
    by_region: bool = False,
    label: str = "South Korea",
    min_days: int = 30,
) -> RGAResult:
    """Run the RGA analysis on per-sample rows (see :func:`rga.io.read_lineage_table`)."""
    variant = normalize_variant(variant)
    window = select_window(df, variant, months=months, min_days=min_days)
    daily = daily_counts(df, variant, window)
    estimate = fit_logistic_growth(
        daily["t"], daily["variant"], daily["sequenced"], generation_time, reproduction_number, alpha
    )
    result = RGAResult(variant=variant, label=label, window=window, daily=daily, estimate=estimate)

    if by_region:
        if "region" not in df.columns:
            raise ValueError("--by-region을 쓰려면 입력 파일에 region 열이 있어야 합니다.")
        regional_daily = daily_counts(df.dropna(subset=["region"]), variant, window, by="region")
        result.regional_daily = regional_daily
        for region, d in regional_daily.groupby("region", sort=True):
            try:
                result.regional[region] = fit_logistic_growth(
                    d["t"], d["variant"], d["sequenced"], generation_time, reproduction_number, alpha
                )
            except ValueError as exc:
                result.skipped_regions[region] = str(exc)
    return result
