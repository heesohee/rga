"""Figures for an :class:`rga.analysis.RGAResult`."""

from __future__ import annotations

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .analysis import RGAResult
from .model import predict_proportion

COLORS = {"fit": "#151624", "band": "#BFBFBF", "points": "#67916E", "total": "#1883C6", "variant": "#73071F"}


def _date_axis(ax) -> None:
    locator = mdates.AutoDateLocator(minticks=5, maxticks=10)
    ax.xaxis.set_major_locator(locator)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(locator))


def plot_growth(result: RGAResult, ax=None, forecast_days: int = 0):
    """Daily variant share (points) with the logistic fit and its confidence band."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(9, 5))
    else:
        fig = ax.figure
    est, window, daily = result.estimate, result.window, result.daily

    t = np.arange(window.days + 1 + max(forecast_days, 0))
    dates = window.start + pd.to_timedelta(t, unit="D")
    p, lower, upper = predict_proportion(est, t)

    ax.fill_between(dates, lower * 100, upper * 100, color=COLORS["band"], label=f"{est.alpha:.0%} confidence interval")
    ax.plot(dates, p * 100, color=COLORS["fit"], label="Logistic fit")
    ax.scatter(
        daily["date"],
        daily["variant"] / daily["sequenced"] * 100,
        s=14,
        color=COLORS["points"],
        zorder=10,
        label=f"Daily share of {result.variant}*",
    )
    if forecast_days > 0:
        ax.axvline(window.end, color=COLORS["fit"], linestyle=":", linewidth=1)

    ax.set_xlim(dates[0], dates[-1])
    ax.set_ylim(0, 100)
    ax.set_ylabel(f"Share of {result.variant}* among sequenced (%)")
    _date_axis(ax)
    ax.set_title(f"{result.variant}* in {result.label}, {window.start:%Y-%m-%d} to {window.end:%Y-%m-%d}")
    ax.text(
        1.02,
        0.5,
        f"Growth advantage (fd)\n{est.fd * 100:.0f}%\n"
        f"{est.alpha:.0%} CI {est.fd_ci.lower * 100:.0f}~{est.fd_ci.upper * 100:.0f}%\n\n"
        f"g = {est.generation_time:g} days\nR = {est.reproduction_number:g}",
        transform=ax.transAxes,
        fontsize=10,
        va="center",
    )
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, frameon=False)
    fig.tight_layout()
    return fig


def plot_weekly_counts(result: RGAResult, ax=None):
    """Weekly total sequenced samples (line) and the variant's count (bars)."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(12, 4))
    else:
        fig = ax.figure
    weekly = result.daily.set_index("date")[["sequenced", "variant"]].resample("W-MON", label="left", closed="left").sum()

    ax.bar(weekly.index, weekly["variant"], width=5, color=COLORS["variant"], label=f"{result.variant}*")
    ax.plot(weekly.index, weekly["sequenced"], marker="o", color=COLORS["total"], label="All sequenced")
    ax.set_ylabel("Samples per week")
    _date_axis(ax)
    ax.set_title(f"Weekly sequenced samples and {result.variant}* in {result.label}")
    ax.legend(frameon=False)
    fig.tight_layout()
    return fig
