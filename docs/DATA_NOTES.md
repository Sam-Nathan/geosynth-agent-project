# KSP data notes

Findings from reading the reports. Page numbers are **PDF pages** (the printed
page number is in brackets).

## Sources

| Source | Coverage | Where |
|---|---|---|
| Monthly Crime Review | Jan 2023 – Sep 2026 (per KSP page) | https://ksp.karnataka.gov.in/new-page/Monthly%20Crime%20Review/en |
| Crime in Karnataka (annual) | 2015 – 2025 (per KSP page) | https://ksp.karnataka.gov.in/new-page/Crime%20in%20Karnataka/en |

The KSP server drops connections from the cloud sessions (the host is allowed
but the connection is reset, most likely an India-only restriction). PDFs are
downloaded on a computer in India with `scripts/download_ksp.py` and committed
under `data/raw/ksp/`.

## Monthly Crime Review — Sept 2026 layout (56 pages)

| PDF page | Content | Use |
|---|---|---|
| 42 (40) | **Major Heads for the month**: 38 units × 22 heads, units grouped by Range | **primary target table** |
| 43 (41) | Major Heads, year to date: 38 × 22 | check: YTD(m) − YTD(m−1) = month m |
| 20 (18) | District-wise reported cases: 38 units (alphabetical columns) × ~30 heads, incl. SLL total, NDPS, cyber, cheating, MV theft, BNSS preventive sections | extra heads |
| 41 (39) | IPC/BNS and SLL per unit: month and YTD | unit totals; state IPC 11,630 and SLL 4,371 |
| 3–19 (1–17) | Narrative per head: current month, previous month, same month last year (state) | state checks / back-fill |
| 21–39 (19–37) | State tables by sub-head (motive etc.): YTD, same month last year, previous month, current month | state level only |
| 46–49 (44–47) | Comparative Crime Statement 17, 2024–2026, disposal columns | state level |
| 44–45, 50–56 | Sakala, e-Sign, vehicle logs, Seva Sindhu, COTPA | not used |

Footnotes on page 19: classification as in Police IT **as on 01/10/2026**;
**2025 and 2026 figures are provisional**. Store the snapshot date with every
value; later reports may revise earlier months.

## Data-quality issues already seen (Sept 2026)

| Issue | Detail | Handling |
|---|---|---|
| Arithmetic error in official narrative | Burglary printed 313, but night 270 + day 89 = 359 (Aug: 290+73=363 ✓; Sep 2025: 305+97=402 ✓) | never trust printed totals blindly; recompute and flag |
| Tables disagree | POCSO: narrative & p42 = 354, p20 = 351. SC/ST: 232 vs 228. NDPS: narrative 491, p20 499 | p42 is source of truth for the 22 heads; p20 only for heads not on p42 |
| Blank cells | p20 NDPS row has 4 blank unit cells; row sum of the rest = printed total 499 | parse by x-position, keep blank as missing, never shift |
| Robbery / theft totals include sub-heads | Robbery 107 = 46 + 61 chain snatching; theft 1552 = 1514 + 38 snatching | heads kept separate in the panel |

## Crime in Karnataka 2025 (520 pages)

- Yearly only. District-wise for 2023–2025; state totals 2011–2025 (p24).
- p23: IPC/BNS and SLL per unit, 2025 (38 units) → check against the sum of
  the 12 monthly values.
- p17: rate per lakh population per unit → **population = count ÷ rate ×
  100,000** (2025 projection, Directorate of Economics & Statistics).
- Uses older names: Ramanagara (now Bengaluru South), Shimoga, Kalaburgi,
  Yadgiri, Chamarajnagar, KRailways; "Kalaburagi Range" (now North Eastern
  Range). All are in `registry/unit_aliases.csv`.

## Still to check once all PDFs are in

- Layout of the 2023 and early-2024 reports (pre-BNS heads, Ramanagara).
- Month in which "Bengaluru South" first replaces "Ramanagara".
- First year Vijayanagara appears as a separate unit.
- Whether any month is missing on the KSP page.
- Meaning of the "DP ACT" head.
