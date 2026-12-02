# GeoSynth-Agent

**Agentic counterfactual data generation for robust crime pattern recognition —
a Karnataka and Bengaluru case study.**
M.Tech (AI & ML) dissertation, M.S. Ramaiah University of Applied Sciences.

Karnataka State Police publish monthly crime counts for 38 police units only as
PDF reports, so each series is short. GeoSynth-Agent lets AI agents turn open
foreign crime records (Chicago, NYPD, LAPD, data.police.uk) into
Karnataka-like training data, and keeps a synthetic batch only if it lowers
forecasting error on Karnataka validation months. Bengaluru's three units are
held out for testing.

## Layout

```
data/raw/ksp/monthly/   KSP Monthly Crime Review PDFs (committed)
data/raw/ksp/annual/    Crime in Karnataka annual PDFs (committed)
data/raw/open/          open foreign crime data (not committed: large)
data/interim/           intermediate extraction output (not committed)
data/processed/         clean research datasets
registry/               police units, unit-name aliases, crime heads
scripts/                download_ksp.py (run on a computer in India)
src/geosynth/           the Python package
tests/                  pytest tests
docs/                   PLAN.md (phases, evaluation design), DATA_NOTES.md
```

## Setup

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
```

## Getting the KSP PDFs

The KSP website does not answer cloud machines, so this runs on your own
computer. In VS Code:

1. Open `scripts/download_ksp.py` and press **Run** (triangle, top right).
   `LIST_ONLY = True`, so it only lists what it found.
2. If the names look right, set `LIST_ONLY = False`, save, press **Run** again.
   The PDFs go to `data/raw/ksp/` with a `manifest.csv`.
3. In **Source Control**, commit `data/raw/ksp` and press **Sync Changes**.
