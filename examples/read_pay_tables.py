"""Quickstart example: load 2026 & projected 2027 U.S. military pay tables (stdlib only)."""

import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def lookup_comparison(pay_grade: str, yos_min: int) -> dict[str, str]:
    with (DATA_DIR / "pay_comparison_2027.csv").open(encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            if row["pay_grade"] == pay_grade and int(row["yos_min"]) == yos_min:
                return row
    raise LookupError(f"No applicable rate for {pay_grade} with yos_min={yos_min}")


def main() -> None:
    row = lookup_comparison("E-5", 6)
    print(f"E-5 (over 6 YOS) monthly basic pay:")
    print(f"  2026 DFAS published:             ${float(row['basic_2026_monthly_usd']):,.2f}")
    print(f"  2027 H.Doc. 119-189 (projected): ${float(row['hdoc_119_189_2027_monthly_usd']):,.2f} (+${float(row['hdoc_119_189_diff_monthly_usd']):,.2f}/mo, {row['hdoc_119_189_effective_pct']}%)")
    print(f"  2027 H.R. 11244 (projected):     ${float(row['hr_11244_2027_monthly_usd']):,.2f} (+${float(row['hr_11244_diff_monthly_usd']):,.2f}/mo, {row['hr_11244_effective_pct']}%)")
    print(f"  2027 3.6% ECI (projected):       ${float(row['eci_3_6_2027_monthly_usd']):,.2f} (+${float(row['eci_3_6_diff_monthly_usd']):,.2f}/mo, {row['eci_3_6_effective_pct']}%)")

    bas = json.loads((DATA_DIR / "bas_2026_2027.json").read_text(encoding="utf-8"))
    enlisted_bas = next(
        r["monthly_usd"]
        for r in bas["records"]
        if r["year"] == 2026 and r["category"] == "enlisted"
    )
    print(f"\n2026 Enlisted BAS (tax-exempt): ${enlisted_bas:,.2f}/mo")


if __name__ == "__main__":
    main()
