"""Verify dataset completeness, zero nulls/empties, math consistency, and DFAS anchors."""

import csv
import json
import math
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

CAPS = {"II": Decimal("18999.90"), "V": Decimal("15408.30")}


def check_no_nulls(obj, path="root"):
    if obj is None:
        raise AssertionError(f"Found null at {path}")
    if isinstance(obj, float) and not math.isfinite(obj):
        raise AssertionError(f"Found non-finite float at {path}: {obj}")
    if isinstance(obj, str) and obj.strip() == "":
        raise AssertionError(f"Found empty string at {path}")
    if isinstance(obj, dict):
        for k, v in obj.items():
            check_no_nulls(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            check_no_nulls(v, f"{path}[{i}]")


def check_csv(filename: str, expected_rows: int) -> list[dict[str, str]]:
    p = DATA_DIR / filename
    with p.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        if not reader.fieldnames:
            raise AssertionError(f"{filename}: missing header")
    if len(rows) != expected_rows:
        raise AssertionError(f"{filename}: expected {expected_rows} rows, got {len(rows)}")
    for idx, row in enumerate(rows, 2):
        for k, v in row.items():
            if v is None or v.strip() == "":
                raise AssertionError(f"{filename}:{idx} column '{k}' is empty")
    return rows


def project(amount: Decimal, grade: str, scenario: str) -> Decimal:
    if scenario == "eci_3_6":
        factor = Decimal("1.036")
    elif scenario == "hdoc_119_189":
        if grade in {"E-1", "E-2", "E-3", "E-4", "E-5"}:
            factor = Decimal("1.07")
        elif grade in {"O-4", "O-5", "O-6", "O-7", "O-8", "O-9", "O-10"}:
            factor = Decimal("1.05")
        else:
            factor = Decimal("1.06")
    else:  # hr_11244
        if grade in {"O-4", "O-5", "O-6", "O-7", "O-8", "O-9", "O-10"}:
            factor = Decimal("1.05")
        else:
            factor = Decimal("1.06")
    raw = (amount * factor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    if grade.startswith("O-"):
        cap = CAPS["II"] if grade in {"O-7", "O-8", "O-9", "O-10"} else CAPS["V"]
        return min(raw, cap)
    return raw


def main() -> None:
    # 1. Check JSON files contain zero nulls, NaNs, or empty strings
    for jf in sorted(DATA_DIR.glob("*.json")):
        data = json.loads(jf.read_text(encoding="utf-8"))
        check_no_nulls(data, jf.name)

    # 2. Check CSV files row counts and zero empty cells
    basic_rows = check_csv("basic_pay_2026.csv", 541)
    comp_rows = check_csv("pay_comparison_2027.csv", 541)
    bas_rows = check_csv("bas_2026_2027.csv", 6)
    special_rows = check_csv("special_pay_rates_2026_2027.csv", 8)

    # 3. Cross-check counts and math
    basic_json = json.loads((DATA_DIR / "basic_pay_2026.json").read_text(encoding="utf-8"))
    assert len(basic_json["grade_order"]) == 27
    assert len(basic_json["yos_thresholds"]) == 22
    assert len(basic_json["records"]) == 541
    assert len(basic_json["unavailable_brackets"]) == 53
    assert 541 + 53 == 27 * 22

    # Verify matrix_by_grade matches records 1:1
    matrix_count = sum(len(v) for v in basic_json["matrix_by_grade"].values())
    assert matrix_count == 541

    # Verify projections and diffs in pay_comparison_2027.csv using Decimal half-up math
    for r in comp_rows:
        g = r["pay_grade"]
        m26 = Decimal(r["basic_2026_monthly_usd"])
        a26 = Decimal(r["basic_2026_annual_usd"])
        assert m26 > 0
        assert a26 == m26 * 12

        for sc in ("hdoc_119_189", "hr_11244", "eci_3_6"):
            expected = project(m26, g, sc)
            got = Decimal(r[f"{sc}_2027_monthly_usd"])
            assert got == expected, f"{g} {r['yos_min']} {sc}: got {got}, expected {expected}"
            got_annual = Decimal(r[f"{sc}_2027_annual_usd"])
            assert got_annual == got * 12
            got_diff_m = Decimal(r[f"{sc}_diff_monthly_usd"])
            assert got_diff_m == got - m26
            got_diff_a = Decimal(r[f"{sc}_diff_annual_usd"])
            assert got_diff_a == got_diff_m * 12

    # 4. Anchor spot checks against published DFAS 2026 figures
    lookup26 = {(r["pay_grade"], int(r["yos_min"])): Decimal(r["monthly_usd"]) for r in basic_rows}
    assert lookup26[("E-1", 0)] == Decimal("2407.20")
    assert lookup26[("E-4", 4)] == Decimal("3658.50")
    assert lookup26[("E-5", 6)] == Decimal("4110.00")
    assert lookup26[("E-9", 30)] == Decimal("9730.20")
    assert lookup26[("W-2", 8)] == Decimal("6051.00")
    assert lookup26[("O-1E", 6)] == Decimal("5576.70")
    assert lookup26[("O-3", 6)] == Decimal("7737.00")
    assert lookup26[("O-6", 40)] == Decimal("15408.30")
    assert lookup26[("O-10", 40)] == Decimal("18999.90")

    bas_lookup = {(int(r["year"]), r["category"]): Decimal(r["monthly_usd"]) for r in bas_rows}
    assert bas_lookup[(2026, "enlisted")] == Decimal("476.95")
    assert bas_lookup[(2026, "officer")] == Decimal("328.48")
    assert bas_lookup[(2026, "bas_ii_enlisted")] == Decimal("953.90")
    assert bas_lookup[(2027, "enlisted")] == Decimal("476.95")

    special_lookup = {(r["rate_id"], int(r["year"]), r["scenario"]): Decimal(r["monthly_usd"]) for r in special_rows}
    assert special_lookup[("e1_under_4_months", 2026, "dfas_2026_published")] == Decimal("2225.70")
    assert special_lookup[("e1_under_4_months", 2027, "presidential_2027_alternative")] == Decimal("2381.50")
    assert special_lookup[("senior_enlisted_advisor_czte_base", 2026, "dfas_2026_published")] == Decimal("11166.90")
    assert special_lookup[("senior_enlisted_advisor_czte_base", 2027, "eci_2027_default")] == Decimal("11568.91")

    print("OK: All JSON/CSV files validated (zero nulls, zero empties, 541 applicable + 53 unavailable = 594 cells, Decimal math verified).")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"FAIL: {exc}", file=sys.stderr)
        sys.exit(1)
