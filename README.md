# U.S. Military Pay Tables Dataset (2026 & Projected 2027)

Clean, machine-readable CSV and JSON dataset of **2026 DFAS-published U.S. active-duty military basic pay**, **Basic Allowance for Subsistence (BAS)**, special footnote rates, and **three clearly labeled projected FY2027 pay raise scenarios** covering all 27 pay grades (`E-1`–`E-9`, `W-1`–`W-5`, `O-1E`–`O-3E`, `O-1`–`O-10`) across all 22 DFAS years-of-service (YOS) brackets.

Maintained alongside [MilPayCalc](https://militarypaycalculator.app/) and the interactive [2027 military pay chart](https://militarypaycalculator.app/2027-military-pay-chart) for browser-based total pay, ZIP/MHA BAH, deployment pay, PCS, and BRS vs. High-3 retirement calculations.

> **Disclaimer:** MilPayCalc is an independent estimation tool based on public federal schedules and labeled 2027 projections; it is not affiliated with, endorsed by, or connected to the U.S. Department of Defense (DoD), DFAS, VA, or any military branch. All 2027 figures in this repository are **projected planning estimates**, not enacted DFAS rates. Always verify actual pay on your DFAS Leave and Earnings Statement (LES).

---

## Key Numbers at a Glance

| Dataset | Status | Rows / Coverage | Notes |
|---|---|---|---|
| 2026 Basic Pay | Published (DFAS, eff. `2026-01-01`) | 27 grades × 22 YOS = 594 cells (**541 applicable**, 53 statutorily unavailable) | Includes Executive Schedule Level II & V caps |
| 2027 Basic Pay (3 Scenarios) | **Projected** (eff. `2027-01-01` pending legislation) | 541 applicable rows per scenario | H.Doc. 119-189, H.R. 11244 § 601, and 3.6% ECI |
| BAS (2026 & 2027) | 2026 Published / 2027 Held Flat | 6 rows (Enlisted, Officer/Warrant, BAS II) | Tax-exempt subsistence allowance |
| Special Footnote Rates | 2026 Published / 2027 Projected | 8 rows | E-1 (`<4 months`) and Senior Enlisted Advisor CZTE base |

Sample comparison for **E-5 (over 6 years of service)**:

| Schedule | Status | Monthly Basic Pay | Annual Basic Pay | Change vs. 2026 |
|---|---|---:|---:|---:|
| 2026 DFAS Published | Published | $4,110.00 | $49,320.00 | — |
| 2027 H.Doc. 119-189 (`+7.0%`) | Projected | $4,397.70 | $52,772.40 | +$287.70/mo (+$3,452.40/yr) |
| 2027 H.R. 11244 § 601 (`+6.0%`) | Projected | $4,356.60 | $52,279.20 | +$246.60/mo (+$2,959.20/yr) |
| 2027 Statutory ECI (`+3.6%`) | Projected | $4,257.96 | $51,095.52 | +$147.96/mo (+$1,775.52/yr) |

---

## Repository Structure

```text
data/
├── basic_pay_2026.csv                 # 541 applicable 2026 basic pay rows (tidy CSV, zero empty cells)
├── basic_pay_2026.json                # 2026 metadata, records array, grade×YOS matrix, caps, unavailable list
├── pay_comparison_2027.csv            # 541 rows comparing 2026 vs. all three 2027 scenarios side by side
├── pay_comparison_2027.json           # Comparison dataset with scenario metadata & rounding documentation
├── basic_pay_2027_scenarios.json      # Separate structured objects for each 2027 scenario
├── bas_2026_2027.csv                  # 2026 published & 2027 held-flat BAS rates (Enlisted, Officer, BAS II)
├── bas_2026_2027.json                 # Structured BAS JSON with metadata and tax-exempt notes
└── special_pay_rates_2026_2027.csv    # E-1 (<4 mo) and Senior Enlisted Advisor CZTE base (2026 & 2027)
examples/
├── read_pay_tables.py                 # Minimal Python 3 stdlib quickstart
└── read_pay_tables.mjs                # Minimal Node.js ESM quickstart
scripts/
└── verify_data.py                     # Automated integrity checker (zero nulls/empties, Decimal math, anchors)
```

All CSV and JSON files are normalized to contain **zero `null` values, zero `NaN`s, and zero empty strings**. The 53 statutorily unavailable grade/YOS combinations (such as `E-8` under 8 YOS, `E-9` under 10 YOS, `W-5` / `O-9` / `O-10` under 20 YOS, and `O-1E`–`O-3E` at 4 YOS or less) are omitted from tabular rows and explicitly listed under `unavailable_brackets` in `data/basic_pay_2026.json`.

---

## Data Dictionary

### `data/basic_pay_2026.csv`

| Field | Type | Description |
|---|---|---|
| `pay_grade` | string | Pay grade code (`E-1`–`E-9`, `W-1`–`W-5`, `O-1E`–`O-3E`, `O-1`–`O-10`). |
| `category` | string | One of `enlisted`, `warrant`, `officer_prior_enlisted`, `officer`. |
| `yos_min` | integer | DFAS YOS threshold (`0` for under 2 years; `2, 3, 4, 6, ..., 40` for over *N* years). |
| `yos_label` | string | Machine-friendly bracket key (`under_2`, `over_2`, ..., `over_40`). |
| `yos_display` | string | Short display label (`<2`, `>2`, ..., `>40`). |
| `monthly_usd` | decimal | Published 2026 monthly basic pay in USD (two decimal places). |
| `annual_usd` | decimal | `monthly_usd × 12` in USD. |
| `cap_level` | string | Statutory Executive Schedule cap applied: `II`, `V`, or `none`. |
| `is_capped` | boolean | `true` if capped at Executive Schedule Level II or V, else `false`. |

### `data/pay_comparison_2027.csv`

Includes `pay_grade`, `category`, `yos_min`, `yos_label`, `basic_2026_monthly_usd`, `basic_2026_annual_usd`, `basic_2026_cap_level`, plus six columns per scenario prefix (`hdoc_119_189_`, `hr_11244_`, `eci_3_6_`):

| Suffix | Type | Description |
|---|---|---|
| `2027_monthly_usd` | decimal | Projected 2027 monthly basic pay (capped at held-2026 Level II / V limits). |
| `2027_annual_usd` | decimal | `2027_monthly_usd × 12`. |
| `diff_monthly_usd` | decimal | Monthly dollar difference (`2027 - 2026`). |
| `diff_annual_usd` | decimal | Annualized dollar difference (`diff_monthly_usd × 12`). |
| `effective_pct` | decimal | Actual percent change vs. 2026 (`0.00` when already capped). |
| `cap_level` | string | `II`, `V`, or `none`. |

### `data/bas_2026_2027.csv`

| Field | Type | Description |
|---|---|---|
| `year` | integer | `2026` or `2027`. |
| `status` | string | `published` (2026) or `projected_held_flat` (2027). |
| `category` | string | `enlisted` ($476.95/mo), `officer` ($328.48/mo), or `bas_ii_enlisted` ($953.90/mo). |
| `description` | string | Plain-English label for the BAS category. |
| `monthly_usd` | decimal | Tax-exempt monthly BAS amount in USD. |
| `annual_usd` | decimal | `monthly_usd × 12`. |
| `effective_date` | date | `2026-01-01` or `2027-01-01`. |
| `source_url` | URL | DFAS BAS reference URL. |
| `note` | string | Eligibility or projection caveat. |

### `data/special_pay_rates_2026_2027.csv`

Tracks two DFAS footnote rates omitted from the standard 27×22 grid:

- `e1_under_4_months`: Monthly basic pay for E-1 during the first 4 months of active duty (`$2,225.70` in 2026).
- `senior_enlisted_advisor_czte_base`: DFAS Enlisted Note 3 base rate used with actual HFP/IDP to calculate the officer Combat Zone Tax Exclusion (CZTE) monthly cap (`$11,166.90` in 2026).

---

## Quickstart Examples

### Python (stdlib only)

```python
import csv

with open("data/pay_comparison_2027.csv", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

e5_6 = next(r for r in rows if r["pay_grade"] == "E-5" and int(r["yos_min"]) == 6)
print("2026 DFAS:", e5_6["basic_2026_monthly_usd"])
print("2027 H.Doc. 119-189 (projected):", e5_6["hdoc_119_189_2027_monthly_usd"])
print("2027 H.R. 11244 (projected):", e5_6["hr_11244_2027_monthly_usd"])
print("2027 3.6% ECI (projected):", e5_6["eci_3_6_2027_monthly_usd"])
```

Run the included script:

```bash
python3 examples/read_pay_tables.py
```

### JavaScript (Node.js ESM)

```javascript
import fs from 'node:fs';

const table2026 = JSON.parse(fs.readFileSync('data/basic_pay_2026.json', 'utf8'));
const bas = JSON.parse(fs.readFileSync('data/bas_2026_2027.json', 'utf8'));

console.log('E-5 over 6 YOS (2026):', table2026.matrix_by_grade['E-5'].over_6);
console.log('2026 Enlisted BAS:', bas.records.find(r => r.year === 2026 && r.category === 'enlisted').monthly_usd);
```

Run the included script:

```bash
node examples/read_pay_tables.mjs
```

### Run Data Integrity Checks

```bash
python3 scripts/verify_data.py
```

`verify_data.py` checks zero nulls / `NaN`s / empty strings across all JSON and CSV files, confirms `541 applicable + 53 unavailable = 594` cells, recomputes every 2027 projection using exact `Decimal` `ROUND_HALF_UP` arithmetic, and validates published DFAS anchor rates.

---

## Methodology & Public Sources

Last verified against public federal schedules on **2026-12-20** (exported **2026-12-22**).

### 1. 2026 Basic Pay & BAS (Published)

- **DFAS Basic Pay Tables:** <https://www.dfas.mil/MilitaryMembers/payentitlements/Pay-Tables/Basic-Pay/> (sub-tables: `EM`, `WO`, `CO`, `CO_FE`).
- **DFAS BAS Rates:** <https://www.dfas.mil/MilitaryMembers/payentitlements/Pay-Tables/bas/> (Enlisted `$476.95/mo`, Officer `$328.48/mo`, BAS II `$953.90/mo`).
- **Executive Schedule Caps (2026):** Level II (`$18,999.90/mo`) limits `O-7`–`O-10`; Level V (`$15,408.30/mo`) limits `O-1`–`O-6` and `O-1E`–`O-3E`.
- **O-1E through O-3E:** Require more than 4 qualifying years of prior enlisted or warrant service, or more than 1,460 qualifying reserve points.

### 2. 2027 Projected Raise Scenarios

Because FY2027 pay legislation remains pending as of December 2026, this dataset publishes **three labeled planning projections** applied to the 2026 DFAS baseline:

1. **Presidential Alternative Plan (`hdoc_119_189`):** Transmitted Aug 26, 2026 under 37 U.S.C. § 1009(e) — `+7.0%` for `E-1`–`E-5` (incl. `E-1 <4 mo`), `+6.0%` for `E-6`–`E-9`, `W-1`–`W-5`, `O-1E`–`O-3E`, and `O-1`–`O-3`, and `+5.0%` for `O-4`–`O-10`. Scheduled to take effect Jan 1, 2027 unless superseded by enacted legislation.
   - Source: <https://www.govinfo.gov/content/pkg/CDOC-119hdoc189/html/CDOC-119hdoc189.htm>
2. **H.R. 11244 § 601 (`hr_11244`):** Proposed FY2027 NDAA maximums — `+6.0%` for `E-1`–`O-3` (incl. `W-1`–`W-5` and `O-1E`–`O-3E`), `+5.0%` for `O-4`–`O-10`. Failed House suspension vote (205–216) on Dec 16, 2026; pending further congressional action.
   - Source: <https://www.govinfo.gov/content/pkg/BILLS-119hr11244ih/xhtml/BILLS-119hr11244ih.html>
3. **Statutory ECI Baseline (`eci_3_6`):** `+3.6%` across all grades using the September 2025 BLS private-industry wage Employment Cost Index under 37 U.S.C. § 1009.
   - Source: <https://www.bls.gov/news.release/archives/eci_12102025.htm>

**Rounding & Cap Policy:** Projected rates are calculated in cents using round-half-up arithmetic (`round(cents * factor / 1000) / 100`) and then capped at the held-2026 Executive Schedule Level II (`$18,999.90/mo`) or Level V (`$15,408.30/mo`) limits pending published 2027 caps. 2027 BAS holds 2026 rates flat pending DFAS publication.

### 3. Housing Allowances (DoD DTMO Reference)

This repository focuses on basic pay, 2027 raise scenarios, and BAS. DoD DTMO ZIP-to-MHA **Basic Allowance for Housing (BAH)** rate archives (`BAH-ASCII-2026.zip` and `BAH-ASCII-2027.zip` from `travel.dod.mil`) are cross-checked separately in the interactive web tool, where you can check locality rates by 5-digit ZIP code, dependency status, and prior Dec 31 rate protection (`37 U.S.C. § 403(b)(6)`).

---

## Interactive Web Tools

For browser-based pay estimates (running locally with no sign-up or paywall), visit:

- [military pay calculator](https://militarypaycalculator.app/) — total active-duty pay estimator combining basic pay, tax-exempt BAS, ZIP/MHA BAH, deployment pay, PCS/PPM move allowances, and BRS vs. High-3 retirement modeling.
- [MilPayCalc 2027 pay chart](https://militarypaycalculator.app/2027-military-pay-chart) — side-by-side 2027 scenario switcher with monthly/annual toggles and 2026-to-2027 dollar diff highlighting across all 27 grades.

## License

Data compilation, scripts, and documentation are released under the [MIT License](LICENSE). Underlying federal pay schedules published by DFAS, DoD DTMO, BLS, and Congress are public U.S. government works.

*Independent reference; not affiliated with the U.S. Department of Defense or DFAS. Contact: `support@militarypaycalculator.app`.*
