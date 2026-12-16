"""Make a clean county table for Tableau from the raw NREL file."""

import csv
import sys
from pathlib import Path

RAW = Path("data/Emissions_Data_2023.csv")
OUT = Path("data/tableau_counties.csv")

# Positions of the household electricity columns (the raw file repeats header names)
COLUMNS = {
    "state": 1,
    "county": 2,
    "latitude": 5,
    "longitude": 6,
    "population": 8,
    "electricity_mwh": 14,
    "emissions_tons_co2e": 19,
}


def number(text: str) -> float | None:
    text = text.replace(",", "").strip()
    return float(text) if text else None


def main() -> None:
    with RAW.open(newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))[1:]

    out, skipped = [], 0
    for r in rows:
        rec = {k: r[i].strip() for k, i in COLUMNS.items()}
        pop = number(rec["population"])
        mwh = number(rec["electricity_mwh"])
        ghg = number(rec["emissions_tons_co2e"])
        if not pop or not mwh or ghg is None:
            skipped += 1
            continue
        rec.update(
            population=int(pop),
            electricity_mwh=round(mwh),
            emissions_tons_co2e=round(ghg),
            tons_per_person=round(ghg / pop, 3),
            mwh_per_person=round(mwh / pop, 3),
            grid_tons_per_mwh=round(ghg / mwh, 4),
        )
        out.append(rec)

    with OUT.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)

    total = sum(r["emissions_tons_co2e"] for r in out)
    rates = len({round(r["grid_tons_per_mwh"], 3) for r in out})
    print(f"counties written: {len(out)}  skipped: {skipped}")
    print(f"total emissions: {total / 1e6:.1f} million tons")
    print(f"distinct grid rates: {rates}")
    print("OK" if len(out) == 3142 and skipped == 0 else "CHECK")


if __name__ == "__main__":
    sys.exit(main())
