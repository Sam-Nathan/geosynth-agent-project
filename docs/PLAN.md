# GeoSynth-Agent — working plan

Deadline: Pattern Recognition (Elsevier) special issue *Agentic AI for Pattern
Recognition*, submission by **31 Mar 2027**.

## Phases

| Phase | Objective | Output | Target |
|---|---|---|---|
| 0. Setup | – | Repo, package layout, registries, download script | Dec wk 1 |
| 1. Karnataka data | O1 | Parser for KSP Monthly Crime Review (all format variants 2023–2026), total checks, provenance → `karnataka_monthly.parquet`; annual 2015–2025 unit totals | Dec wk 1–3 |
| 2. Open data | O1 | Chicago, NYPD, LAPD, data.police.uk → monthly Parquet; crime-type crosswalk with confidence; regroup small areas into Karnataka-sized units | Dec wk 3 – Jan wk 1 |
| 3. Baselines | O4 | Evaluation harness, seasonal naive, LightGBM, Chronos-2, unusual-rise detection | Jan wk 1–2 |
| 4. Operators | O2 | Five counterfactual operators, unit-tested | Jan wk 2–4 |
| 5. Agent loop | O3 | A1 Gap finder → A2 Uncertainty → A3 Planner (LLM) → A4 Synthesis → A5 Selector, with decision log | Feb |
| 6. Evaluation | O4 | GAN-augmentation baseline, ablations, significance tests | Feb – Mar wk 1 |
| 7. Dashboard | O5 | GIS dashboard: maps, forecasts, uncertainty, agent log | Mar wk 1–2 |
| 8. Paper | – | Manuscript and submission | by 31 Mar |

## The five counterfactual operators (O2)

1. **Regroup** small source areas (community areas, precincts, LSOAs) into
   Karnataka-sized counterfactual units.
2. **Remap** foreign crime types to Karnataka crime heads through the
   crosswalk, carrying its confidence.
3. **Rescale / thin** counts to Karnataka-like levels (per unit population
   and per head).
4. **Re-time** seasonality (source-city seasons → Karnataka monsoon and
   festival calendar).
5. **Regime shift**: impose a reporting or legal break such as IPC → BNS
   (1 Jul 2024) or the LAPD records-system change (7 Mar 2024).

## Evaluation design (proposal, to be confirmed)

Monthly KSP data: Jan 2023 – Sep 2026 = 45 months per unit × head series.

| Split | Months | Who may see it |
|---|---|---|
| Train | Jan 2023 – Sep 2024 (21) | models and agents |
| Validation | Oct 2024 – Sep 2025 (12) | agents' keep/drop decision (A5) |
| Test | Oct 2025 – Sep 2026 (12) | final evaluation only; rolling origin |
| Bengaluru hold-out | all months, 3 units | never seen by agents; evaluated separately |

For the test stage, models are refitted on Jan 2023 – Sep 2025. The IPC → BNS
change falls inside the training window.

Extra series that do not enlarge the unit-level panel but help:
- each monthly report also gives **state-level** counts for the same month of
  the previous year, so state series reach back to Jan 2022;
- annual *Crime in Karnataka* 2015–2025 gives **yearly unit totals**, used
  as checks and as long-run level information.

## Open questions

- Hypotheses H1–H5 (slide 11 refers to H5): not yet written down.
- Whether to forecast the road-accident heads (FATAL / NON-FATAL) or drop them.
- LLM for the A3 Planner and how its key is provided.
