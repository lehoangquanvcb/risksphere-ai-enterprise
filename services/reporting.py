from __future__ import annotations

def board_pack_text(base, severe, df, fmt_vnd):
    delta = severe["CAR"] - base["CAR"]
    top_sector = df.groupby("Sector")["Credit_RWA"].sum().idxmax()
    return f"""EXECUTIVE RISK AND CAPITAL SUMMARY

Capital position
- CET1 ratio: {base['CET1 Ratio']:.2%}
- Tier 1 ratio: {base['Tier 1 Ratio']:.2%}
- Total CAR: {base['CAR']:.2%}
- Total RWA: {fmt_vnd(base['Total RWA'])}

Portfolio risk
- Expected loss: {fmt_vnd(df['Expected_Loss'].sum())}
- NPL proxy: {df['NPL_Flag'].mean():.2%}
- Largest RWA sector: {top_sector}

Severe scenario
- Severe CAR: {severe['CAR']:.2%}
- CAR movement: {delta:.2%}

Management attention
1. Validate exposure-class and risk-weight mapping exceptions.
2. Reconcile capital ledger and RWA engine outputs before regulatory reporting.
3. Limit growth in high-LTV commercial real estate and lower-rated corporate exposures.
4. Maintain a documented capital contingency plan and reverse-stress trigger.
"""
