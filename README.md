# RiskSphere Enterprise V6

Transaction-level Basel Standardised Approach demonstration platform for credit RWA, total RWA, CAR, ICAAP and stress testing.

## What changed in V6

- CAR is no longer entered or derived from a pre-set total RWA.
- EAD is calculated per facility from on-balance exposure plus CCF-adjusted undrawn exposure.
- Risk weights are assigned per exposure using a transparent mapping engine.
- Credit RWA is calculated per facility and aggregated with editable market-risk and operational-risk RWA.
- Capital is split into CET1, AT1, Tier 2 and regulatory deductions.
- Stress scenarios affect rating, PD, LGD, EAD, expected loss, capital and CAR.
- Added upload validation, reconciliation, calculation audit trail and workpaper export.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Deploy

Push the folder contents to GitHub. On Streamlit Community Cloud select the repository, branch `main`, and main file `app.py`.

## CSV input

Use `data/portfolio_input_template.csv`. Required columns are documented in `docs/DATA_DICTIONARY.md`.

## Important limitation

The regulatory mappings are deliberately simplified for a synthetic consulting demonstration. They are not a substitute for the applicable Basel text, SBV regulations, approved bank policy, legal interpretation or independent model validation.
