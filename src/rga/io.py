"""Reading sequencing metadata tables."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS = ("date", "lineage")
OPTIONAL_COLUMNS = ("region",)


def _sniff_separator(path: Path) -> str:
    with path.open(encoding="utf-8-sig") as handle:
        header = handle.readline()
    if "\t" in header:
        return "\t"
    if "," in header:
        return ","
    return r"\s+"


def read_lineage_table(path: str | Path, sep: str | None = None) -> pd.DataFrame:
    """Read one row per sequenced sample.

    The file needs a header with at least ``date`` and ``lineage`` columns;
    ``region`` is optional. Tab, comma and whitespace separated files are
    detected from the header line. Every other column (sample ids, age, sex, ...)
    is dropped right after reading so it never travels further than this function.

    Rows with a missing or unparsable date or lineage are dropped; how many is
    stored in ``df.attrs["n_dropped"]``.
    """
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"입력 파일이 없습니다: {path}")

    sep = sep or _sniff_separator(path)
    df = pd.read_csv(path, sep=sep, dtype=str, encoding="utf-8-sig", keep_default_na=True)
    df.columns = [str(c).strip() for c in df.columns]

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(
            f"입력 파일에 필요한 열이 없습니다: {', '.join(missing)} "
            f"(필요: date, lineage / 선택: region, 현재 열: {', '.join(df.columns)})"
        )

    keep = [c for c in (*REQUIRED_COLUMNS, *OPTIONAL_COLUMNS) if c in df.columns]
    df = df[keep].copy()

    df["lineage"] = df["lineage"].str.strip()
    df["date"] = pd.to_datetime(df["date"], errors="coerce").dt.normalize()
    if "region" in df.columns:
        df["region"] = df["region"].str.strip()

    n_before = len(df)
    df = df.dropna(subset=["date", "lineage"])
    df = df[df["lineage"] != ""].reset_index(drop=True)
    df.attrs["n_dropped"] = n_before - len(df)
    if df.empty:
        raise ValueError("date와 lineage가 모두 있는 행이 하나도 없습니다.")
    return df
