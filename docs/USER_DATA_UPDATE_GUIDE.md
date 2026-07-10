# User Data Update Guide

## 1. Prepare the portfolio file
Use `data/portfolio_input_template.csv`. Required columns are:
`Loan_ID`, `Customer_ID`, `Exposure_Class`, `Sector`, `Region`, `Rating`,
`Collateral_Type`, `Facility_Type`, `On_Balance_Exposure`, `Undrawn_Amount`, and `Days_Past_Due`.

Optional but recommended columns: `Collateral_Value` and `Maturity_Years`.

## 2. Upload in the application
Select **Upload CSV** in the sidebar, then upload the prepared file. The application validates the schema, converts numeric fields, calculates CCF, EAD, LTV, PD, LGD, expected loss and credit RWA.

## 3. Read the calculation chain
`On-balance exposure + Undrawn amount × CCF = EAD`

`EAD × Risk weight = Credit RWA`

`Total eligible capital ÷ Total RWA = CAR`

## 4. Production use
Replace demonstration mappings with the bank-approved SBV/Basel policy, reconcile capital inputs to the general ledger, document overrides, and obtain independent validation before regulatory use.
