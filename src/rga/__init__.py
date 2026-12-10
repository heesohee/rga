"""Relative growth advantage (RGA) analysis of SARS-CoV-2 lineages."""

from .analysis import RGAResult, run_rga
from .io import read_lineage_table
from .model import GrowthEstimate, Interval, fit_logistic_growth, predict_proportion
from .prep import Window, daily_counts, match_variant, select_window

__version__ = "2.0.0"

__all__ = [
    "GrowthEstimate",
    "Interval",
    "RGAResult",
    "Window",
    "daily_counts",
    "fit_logistic_growth",
    "match_variant",
    "predict_proportion",
    "read_lineage_table",
    "run_rga",
    "select_window",
]
