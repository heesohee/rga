import pandas as pd
import pytest

from rga.io import read_lineage_table
from rga.prep import daily_counts, match_variant, select_window


def frame(rows):
    df = pd.DataFrame(rows, columns=["date", "lineage"])
    df["date"] = pd.to_datetime(df["date"])
    return df


def test_variant_matches_descendants_only():
    lineages = pd.Series(["HK.3", "HK.3.1", "HK.3.1.2", "HK.30", "HK.31.1", "XBB.1.16"])
    assert match_variant(lineages, "HK.3").tolist() == [True, True, True, False, False, False]
    assert match_variant(lineages, "HK.3*").tolist() == match_variant(lineages, "HK.3").tolist()
    assert match_variant(lineages, "HK.3.*").tolist() == match_variant(lineages, "HK.3").tolist()


def test_window_ends_on_last_variant_date():
    df = frame([("2023-01-01", "A"), ("2023-02-15", "HK.3.1"), ("2023-03-01", "A")])
    w = select_window(df, "HK.3")
    assert (w.start, w.end) == (pd.Timestamp("2023-01-01"), pd.Timestamp("2023-02-15"))


def test_window_months_excludes_cutoff_day():
    df = frame([("2023-01-15", "A"), ("2023-01-16", "A"), ("2023-04-15", "HK.3")])
    w = select_window(df, "HK.3", months=3)
    assert w.start == pd.Timestamp("2023-01-16")


def test_window_errors():
    df = frame([("2023-01-01", "A"), ("2023-01-10", "HK.3")])
    with pytest.raises(ValueError, match="짧습니다"):
        select_window(df, "HK.3")
    with pytest.raises(ValueError, match="없습니다"):
        select_window(df, "JN.1")


def test_daily_counts():
    df = frame([("2023-01-01", "A"), ("2023-01-01", "HK.3"), ("2023-01-03", "HK.3.2"), ("2023-02-01", "HK.30")])
    w = select_window(df, "HK.3", min_days=0)
    d = daily_counts(df, "HK.3", w)
    assert d["t"].tolist() == [0, 2]
    assert d["sequenced"].tolist() == [2, 1]
    assert d["variant"].tolist() == [1, 1]
    assert d["other"].tolist() == [1, 0]


@pytest.mark.parametrize("sep", ["\t", ",", " "])
def test_reads_any_separator_and_drops_extra_columns(tmp_path, sep):
    path = tmp_path / "in.txt"
    lines = ["id date lineage age", "1 2023-01-01 HK.3 40", "2 2023-01-02 XBB.1.16 33", "3 not-a-date XBB 20"]
    path.write_text("\n".join(line.replace(" ", sep) for line in lines) + "\n", encoding="utf-8")
    df = read_lineage_table(path)
    assert df.columns.tolist() == ["date", "lineage"]
    assert len(df) == 2 and df.attrs["n_dropped"] == 1


def test_missing_columns(tmp_path):
    path = tmp_path / "in.tsv"
    path.write_text("date\tclade\n2023-01-01\tGRA\n", encoding="utf-8")
    with pytest.raises(ValueError, match="lineage"):
        read_lineage_table(path)
