"""Turning per-sample rows into daily variant counts."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


def normalize_variant(variant: str) -> str:
    """Accept ``HK.3``, ``HK.3*`` and ``HK.3.*`` as the same variant."""
    v = variant.strip().rstrip("*").rstrip(".")
    if not v:
        raise ValueError("변이 이름(--variant)이 비어 있습니다.")
    return v


def match_variant(lineages: pd.Series, variant: str) -> pd.Series:
    """True for the lineage itself and its Pango descendants.

    ``HK.3`` matches ``HK.3`` and ``HK.3.1`` but not ``HK.30``. Aliased
    descendants (a sublineage that got a new alias) are not followed.
    """
    v = normalize_variant(variant)
    return (lineages == v) | lineages.str.startswith(v + ".")


@dataclass(frozen=True)
class Window:
    """Analysis period; both ends are included."""

    start: pd.Timestamp
    end: pd.Timestamp

    @property
    def days(self) -> int:
        return int((self.end - self.start).days)


def select_window(
    df: pd.DataFrame,
    variant: str,
    months: int | None = None,
    min_days: int = 30,
) -> Window:
    """Pick the analysis period.

    The period ends on the last date the variant was sequenced. Without
    ``months`` it starts on the first date in the data; with ``months`` it
    covers the ``months`` months before the end (start day excluded, as in
    the 2024 docker version).
    """
    is_variant = match_variant(df["lineage"], variant)
    if not is_variant.any():
        raise ValueError(f"'{normalize_variant(variant)}' 계통(하위 계통 포함)이 데이터에 없습니다.")
    end = df.loc[is_variant, "date"].max()

    if months is None:
        start = df["date"].min()
    else:
        if months <= 0:
            raise ValueError("--months는 1 이상이어야 합니다.")
        cutoff = end - pd.DateOffset(months=months)
        in_window = (df["date"] > cutoff) & (df["date"] <= end)
        start = df.loc[in_window, "date"].min()

    window = Window(start=start, end=end)
    if window.days < min_days:
        raise ValueError(
            f"분석 기간이 너무 짧습니다: {start:%Y-%m-%d} ~ {end:%Y-%m-%d} ({window.days}일). "
            f"최소 {min_days}일이 필요합니다."
        )
    return window


def daily_counts(
    df: pd.DataFrame,
    variant: str,
    window: Window,
    by: str | None = None,
) -> pd.DataFrame:
    """Count sequenced samples per day (and per ``by`` group) inside the window.

    Returns columns ``[by], date, t, sequenced, variant, other`` where ``t`` is
    days since ``window.start``. Days without any sequence are absent.
    """
    inside = df[(df["date"] >= window.start) & (df["date"] <= window.end)]
    keys = ["date"] if by is None else [by, "date"]
    counts = (
        inside.assign(_is_variant=match_variant(inside["lineage"], variant).astype(int))
        .groupby(keys, as_index=False)
        .agg(sequenced=("lineage", "size"), variant=("_is_variant", "sum"))
    )
    counts["other"] = counts["sequenced"] - counts["variant"]
    counts["t"] = (counts["date"] - window.start).dt.days
    return counts[[*keys, "t", "sequenced", "variant", "other"]].reset_index(drop=True)
