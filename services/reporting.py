from __future__ import annotations
import pandas as pd


def board_pack_text(cap: dict, severe: dict, df: pd.DataFrame, fmt_vnd) -> str:
    ewi = float(df["EWI_Flag"].mean()) if len(df) else 0.0
    return f"""EXECUTIVE SUMMARY — ABC COMMERCIAL BANK

1. Capital adequacy remains above the internal planning threshold, with CAR at {cap['CAR']:.2%}.
2. Severe stress reduces CAR to {severe['CAR']:.2%}, highlighting the importance of management actions and capital contingency planning.
3. Total RWA is {fmt_vnd(cap['RWA'])}; expected loss is {fmt_vnd(df['Expected_Loss'].sum())}.
4. Early-warning accounts represent {ewi:.2%} of the portfolio.
5. Priority actions: complete RWA engine UAT, strengthen concentration controls, validate data lineage, and refresh ICAAP assumptions.

DECISIONS REQUIRED
- Endorse the UAT exit criteria and parallel-run plan.
- Approve the capital management action library.
- Approve the target risk data mart and data-quality remediation plan.
"""
