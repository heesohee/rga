"""Generate the synthetic example input in data/example/.

Everything here is simulated: no real sample, patient or date of collection.
A new variant (HK.3 and two sublineages) grows logistically with
a = 0.07 per day and reaches 50% on day 140 of the period, against a mix of
background lineages, over four regions.

    python scripts/make_example_data.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 20231023
START, END = "2023-05-01", "2023-10-31"
GROWTH_RATE, MIDPOINT_DAY = 0.07, 140
REGIONS = {"Seoul": 0.35, "Gyeonggi": 0.35, "Busan": 0.15, "Incheon": 0.15}
VARIANT_LINEAGES = {"HK.3": 0.5, "HK.3.1": 0.3, "HK.3.2": 0.2}
BACKGROUND_LINEAGES = ["XBB.1.5", "XBB.1.9.2", "XBB.1.16", "EG.5.1", "HK.30"]  # HK.30 is a decoy: not a descendant of HK.3

OUT = Path(__file__).resolve().parents[1] / "data" / "example" / "example_lineages.tsv"


def main() -> None:
    rng = np.random.default_rng(SEED)
    dates = pd.date_range(START, END, freq="D")
    rows = []
    for t, day in enumerate(dates):
        weekday_factor = 0.5 if day.weekday() >= 5 else 1.0
        n = rng.poisson(110 * weekday_factor)
        share = 1 / (1 + np.exp(-GROWTH_RATE * (t - MIDPOINT_DAY)))
        is_variant = rng.random(n) < share
        background_weights = rng.dirichlet(np.ones(len(BACKGROUND_LINEAGES)) * 5)
        background_weights[-1] *= 0.1  # keep the decoy rare
        background_weights /= background_weights.sum()
        lineages = np.where(
            is_variant,
            rng.choice(list(VARIANT_LINEAGES), size=n, p=list(VARIANT_LINEAGES.values())),
            rng.choice(BACKGROUND_LINEAGES, size=n, p=background_weights),
        )
        regions = rng.choice(list(REGIONS), size=n, p=list(REGIONS.values()))
        rows.extend(zip([day.strftime("%Y-%m-%d")] * n, lineages, regions))

    df = pd.DataFrame(rows, columns=["date", "lineage", "region"])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, sep="\t", index=False)
    print(f"{len(df):,} rows -> {OUT}")


if __name__ == "__main__":
    main()
