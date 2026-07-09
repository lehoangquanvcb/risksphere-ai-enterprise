# BRD Template — RWA Calculation Engine

## 1. Objective
Implement a controlled Basel III RWA calculation engine covering exposure classification, CCF, EAD, risk weight, RWA and CAR reporting.

## 2. Scope
Corporate, SME, Retail, Mortgage, Financial Institution, Sovereign and Project Finance exposure classes.

## 3. Business Rules
- EAD = Exposure × CCF
- RWA = EAD × Risk Weight
- Defaulted assets receive minimum 150% risk weight proxy in this demo.

## 4. Controls
Source reconciliation, data validation, audit trail, exception log and monthly sign-off.
