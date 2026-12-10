from pathlib import Path

import pandas as pd
import pytest

from rga import read_lineage_table, run_rga
from rga.cli import main

EXAMPLE = Path(__file__).resolve().parents[1] / "data" / "example" / "example_lineages.tsv"


def test_example_data_recovers_simulated_growth():
    result = run_rga(read_lineage_table(EXAMPLE), "HK.3", by_region=True)
    est = result.estimate
    assert est.a_ci.lower < 0.07 < est.a_ci.upper  # simulated growth rate
    assert set(result.regional) == {"Seoul", "Gyeonggi", "Busan", "Incheon"}
    assert result.window.end == pd.Timestamp("2023-10-31")


def test_cli_writes_outputs(tmp_path, capsys):
    code = main(["-i", str(EXAMPLE), "-o", str(tmp_path), "-v", "HK.3", "-m", "4", "--by-region", "--weekly-plot"])
    assert code == 0
    for name in ["rga_HK.3.csv", "rga_HK.3_daily.csv", "rga_HK.3.png", "rga_HK.3_weekly.png"]:
        assert (tmp_path / name).stat().st_size > 0
    table = pd.read_csv(tmp_path / "rga_HK.3.csv")
    assert table.columns.tolist() == ["region", "parameter", "description", "estimate", "ci_lower", "ci_upper"]
    assert table["region"].nunique() == 5
    assert "상대 성장 우위" in capsys.readouterr().out


@pytest.mark.parametrize(
    "args, message",
    [(["-v", "JN.1"], "없습니다"), (["-i", "missing.tsv"], "입력 파일이 없습니다")],
)
def test_cli_reports_errors(tmp_path, capsys, args, message):
    argv = ["-i", str(EXAMPLE), "-o", str(tmp_path)] + args
    assert main(argv) == 1
    assert message in capsys.readouterr().err
