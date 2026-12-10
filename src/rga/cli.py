"""Command line interface: ``rga -i input.tsv -o outdir -v HK.3``."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="rga",
        description="SARS-CoV-2 변이의 상대 성장 우위(Relative Growth Advantage)를 추정합니다.",
    )
    p.add_argument("-i", "--input", required=True, type=Path, help="입력 파일 (date, lineage[, region] 열; tsv/csv)")
    p.add_argument("-o", "--outdir", required=True, type=Path, help="결과를 저장할 폴더 (없으면 만듦)")
    p.add_argument("-v", "--variant", default="HK.3", help="분석할 계통. 하위 계통 포함 (기본: HK.3)")
    p.add_argument("-g", "--generation-time", type=float, default=5.2, help="세대 시간, 일 (기본: 5.2)")
    p.add_argument("-r", "--reproduction-number", type=float, default=1.0, help="재생산수 R, fc 계산용 (기본: 1)")
    p.add_argument("-m", "--months", type=int, default=None, help="변이 마지막 검출일부터 거슬러 몇 개월을 볼지 (기본: 전체 기간)")
    p.add_argument("--alpha", type=float, default=0.95, help="신뢰수준 (기본: 0.95)")
    p.add_argument("--label", default="South Korea", help="그림과 표에 쓸 전체 지역 이름 (기본: South Korea)")
    p.add_argument("--by-region", action="store_true", help="region 열 기준으로 지역별 추정도 표에 추가")
    p.add_argument("--forecast-days", type=int, default=0, help="그림에서 적합 곡선을 마지막 날 이후로 연장할 일수 (기본: 0)")
    p.add_argument("--weekly-plot", action="store_true", help="주별 시퀀싱 수 그림도 저장")
    p.add_argument("--min-days", type=int, default=30, help="최소 분석 기간, 일 (기본: 30)")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from .analysis import run_rga
    from .io import read_lineage_table
    from .plot import plot_growth, plot_weekly_counts

    try:
        df = read_lineage_table(args.input)
        result = run_rga(
            df,
            variant=args.variant,
            generation_time=args.generation_time,
            reproduction_number=args.reproduction_number,
            months=args.months,
            alpha=args.alpha,
            by_region=args.by_region,
            label=args.label,
            min_days=args.min_days,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(f"오류: {exc}", file=sys.stderr)
        return 1

    args.outdir.mkdir(parents=True, exist_ok=True)
    stem = f"rga_{result.variant}"
    outputs = {
        "table": args.outdir / f"{stem}.csv",
        "daily": args.outdir / f"{stem}_daily.csv",
        "figure": args.outdir / f"{stem}.png",
    }
    result.to_table().to_csv(outputs["table"], index=False, float_format="%.6g")
    daily = result.daily if result.regional_daily is None else result.regional_daily
    daily.to_csv(outputs["daily"], index=False, date_format="%Y-%m-%d")

    fig = plot_growth(result, forecast_days=args.forecast_days)
    fig.savefig(outputs["figure"], dpi=150, bbox_inches="tight")
    plt.close(fig)
    if args.weekly_plot:
        outputs["weekly"] = args.outdir / f"{stem}_weekly.png"
        fig = plot_weekly_counts(result)
        fig.savefig(outputs["weekly"], dpi=150, bbox_inches="tight")
        plt.close(fig)

    if df.attrs.get("n_dropped"):
        print(f"참고: date 또는 lineage가 비어 있는 {df.attrs['n_dropped']:,}행은 제외했습니다.")
    print(result.summary())
    print("저장한 파일:")
    for path in outputs.values():
        print(f"  {path}")
    return 0
