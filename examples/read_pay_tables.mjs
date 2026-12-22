// Quickstart example: load 2026 & projected 2027 U.S. military pay tables (Node.js ESM).

import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const dataDir = path.resolve(__dirname, '..', 'data');

const basic2026 = JSON.parse(
  fs.readFileSync(path.join(dataDir, 'basic_pay_2026.json'), 'utf8')
);
const comparison2027 = JSON.parse(
  fs.readFileSync(path.join(dataDir, 'pay_comparison_2027.json'), 'utf8')
);
const basData = JSON.parse(
  fs.readFileSync(path.join(dataDir, 'bas_2026_2027.json'), 'utf8')
);

const e5Matrix = basic2026.matrix_by_grade['E-5'].over_6;
const e5Comp = comparison2027.records.find(
  (r) => r.pay_grade === 'E-5' && r.yos_min === 6
);
const officerBas2026 = basData.records.find(
  (r) => r.year === 2026 && r.category === 'officer'
);

console.log(`E-5 (>6 YOS) 2026 monthly basic pay: $${e5Matrix.toFixed(2)}`);
console.log(
  `  2027 H.Doc. 119-189 (projected): $${e5Comp.hdoc_119_189_2027_monthly_usd.toFixed(2)} (${e5Comp.hdoc_119_189_effective_pct}%)`
);
console.log(
  `  2027 H.R. 11244 (projected):     $${e5Comp.hr_11244_2027_monthly_usd.toFixed(2)} (${e5Comp.hr_11244_effective_pct}%)`
);
console.log(
  `  2027 3.6% ECI (projected):       $${e5Comp.eci_3_6_2027_monthly_usd.toFixed(2)} (${e5Comp.eci_3_6_effective_pct}%)`
);
console.log(`2026 Officer BAS (tax-exempt): $${officerBas2026.monthly_usd.toFixed(2)}/mo`);
