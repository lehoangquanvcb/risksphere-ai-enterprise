from __future__ import annotations

import io
from dataclasses import dataclass
import numpy as np
import pandas as pd

SECTORS = ["Manufacturing", "Real Estate", "Energy", "Infrastructure", "Retail Trade", "Agriculture", "Logistics", "Financial Institutions", "Construction", "Services"]
REGIONS = ["North", "Central", "South"]
EXPOSURE_CLASSES = ["Sovereign", "Bank", "Corporate", "SME", "Retail", "Residential Mortgage", "Commercial Real Estate", "Project Finance", "Past Due"]
RATINGS = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC", "Unrated"]
COLLATERAL_TYPES = ["Cash / Deposit", "Residential Real Estate", "Commercial Real Estate", "Equipment / Inventory", "Guarantee", "Unsecured"]
FACILITY_TYPES = ["Term Loan", "Overdraft", "Guarantee", "Letter of Credit", "Undrawn Commitment", "Bond Investment"]

PD_MAP = {"AAA":0.0005, "AA":0.0010, "A":0.0030, "BBB":0.0100, "BB":0.0350, "B":0.1000, "CCC":0.3000, "Unrated":0.0250}
LGD_MAP = {"Cash / Deposit":0.05, "Residential Real Estate":0.20, "Commercial Real Estate":0.35, "Equipment / Inventory":0.45, "Guarantee":0.40, "Unsecured":0.60}
CCF_MAP = {"Term Loan":1.00, "Overdraft":0.75, "Guarantee":0.50, "Letter of Credit":0.40, "Undrawn Commitment":0.50, "Bond Investment":1.00}

# Simplified Basel-standardised mapping for demonstration only.
BANK_RW = {"AAA":0.20, "AA":0.20, "A":0.50, "BBB":0.50, "BB":1.00, "B":1.50, "CCC":1.50, "Unrated":0.50}
CORP_RW = {"AAA":0.20, "AA":0.20, "A":0.50, "BBB":0.75, "BB":1.00, "B":1.50, "CCC":1.50, "Unrated":1.00}

REQUIRED_COLUMNS = ["Loan_ID", "Customer_ID", "Exposure_Class", "Sector", "Region", "Rating", "Collateral_Type", "Facility_Type", "On_Balance_Exposure", "Undrawn_Amount", "Days_Past_Due"]

@dataclass(frozen=True)
class CapitalInputs:
    cet1: float = 30_000e9
    at1: float = 1_500e9
    tier2: float = 4_000e9
    deductions: float = 750e9
    market_rwa: float = 18_000e9
    operational_rwa: float = 24_000e9


def risk_weight_standardised(row: pd.Series) -> tuple[float, str]:
    cls = str(row["Exposure_Class"])
    rating = str(row["Rating"])
    dpd = float(row["Days_Past_Due"])
    ltv = float(row.get("LTV", 0.0))

    if dpd >= 90 or cls == "Past Due":
        return 1.50, "Past-due exposure: 150%"
    if cls == "Sovereign":
        return (0.00 if rating in {"AAA", "AA"} else 0.20 if rating == "A" else 0.50 if rating == "BBB" else 1.00), "Sovereign mapping"
    if cls == "Bank":
        return BANK_RW.get(rating, 0.50), "Bank counterparty mapping"
    if cls == "Retail":
        return 0.75, "Regulatory retail portfolio"
    if cls == "SME":
        return 0.85, "SME supporting-factor proxy"
    if cls == "Residential Mortgage":
        return (0.35 if ltv <= 0.80 else 0.50), "Residential mortgage LTV band"
    if cls == "Commercial Real Estate":
        return (1.00 if ltv <= 0.70 else 1.50), "CRE LTV band"
    if cls == "Project Finance":
        return 1.20, "Project finance specialised lending proxy"
    return CORP_RW.get(rating, 1.00), "Corporate external-rating mapping"


def enrich_portfolio(raw: pd.DataFrame) -> pd.DataFrame:
    df = raw.copy()
    for col in ["On_Balance_Exposure", "Undrawn_Amount", "Days_Past_Due"]:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0.0)
    if "Collateral_Value" not in df:
        df["Collateral_Value"] = 0.0
    df["Collateral_Value"] = pd.to_numeric(df["Collateral_Value"], errors="coerce").fillna(0.0)
    if "Maturity_Years" not in df:
        df["Maturity_Years"] = 3
    df["CCF"] = df["Facility_Type"].map(CCF_MAP).fillna(1.0)
    df["EAD"] = df["On_Balance_Exposure"] + df["Undrawn_Amount"] * df["CCF"]
    df["LTV"] = np.where(df["Collateral_Value"] > 0, df["EAD"] / df["Collateral_Value"], 9.99)
    df["PD"] = df["Rating"].map(PD_MAP).fillna(PD_MAP["Unrated"])
    df["LGD"] = df["Collateral_Type"].map(LGD_MAP).fillna(0.60)
    mapped = df.apply(risk_weight_standardised, axis=1, result_type="expand")
    mapped.columns = ["Risk_Weight", "RW_Rationale"]
    df = pd.concat([df, mapped], axis=1)
    df["Credit_RWA"] = df["EAD"] * df["Risk_Weight"]
    df["Expected_Loss"] = df["PD"] * df["LGD"] * df["EAD"]
    df["NPL_Flag"] = df["Days_Past_Due"] >= 90
    df["EWI_Flag"] = (df["Days_Past_Due"] >= 30) | (df["Rating"].isin(["B", "CCC"])) | ((df["Sector"].isin(["Real Estate", "Construction"])) & (df["LTV"] > 0.85))
    df["Stage"] = np.select([df["NPL_Flag"], df["EWI_Flag"]], ["Stage 3", "Stage 2"], default="Stage 1")
    return df


def generate_portfolio(n: int = 6000, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    classes = rng.choice(EXPOSURE_CLASSES[:-1], n, p=[.04,.08,.30,.18,.14,.10,.06,.10])
    sectors = []
    for cls in classes:
        if cls == "Bank": sectors.append("Financial Institutions")
        elif cls == "Sovereign": sectors.append("Services")
        elif cls in {"Residential Mortgage", "Commercial Real Estate"}: sectors.append("Real Estate")
        elif cls == "Project Finance": sectors.append(rng.choice(["Energy","Infrastructure","Real Estate"], p=[.42,.38,.20]))
        else: sectors.append(rng.choice(SECTORS, p=[.17,.09,.08,.07,.14,.08,.09,.02,.08,.18]))
    ratings = rng.choice(RATINGS, n, p=[.03,.07,.16,.29,.21,.10,.03,.11])
    facility = rng.choice(FACILITY_TYPES, n, p=[.52,.12,.10,.07,.13,.06])
    on_balance = np.clip(rng.lognormal(mean=24.75, sigma=1.12, size=n), 2e8, 1.5e12)
    undrawn = np.where(np.isin(facility, ["Overdraft", "Guarantee", "Letter of Credit", "Undrawn Commitment"]), on_balance * rng.uniform(.10, .80, n), 0.0)
    collateral_type = rng.choice(COLLATERAL_TYPES, n, p=[.08,.28,.18,.17,.12,.17])
    provisional_ead = on_balance + undrawn * pd.Series(facility).map(CCF_MAP).to_numpy()
    coverage = np.select([
        collateral_type == "Cash / Deposit",
        collateral_type == "Residential Real Estate",
        collateral_type == "Commercial Real Estate",
        collateral_type == "Equipment / Inventory",
        collateral_type == "Guarantee",
    ], [rng.uniform(1.05,1.30,n), rng.uniform(.95,1.50,n), rng.uniform(.80,1.35,n), rng.uniform(.45,.90,n), rng.uniform(.50,1.00,n)], default=np.zeros(n))
    collateral_value = provisional_ead * coverage
    dpd = rng.choice([0,15,30,60,90,120,180], n, p=[.835,.045,.04,.03,.025,.015,.010])
    raw = pd.DataFrame({
        "Loan_ID":[f"LN{i:07d}" for i in range(1,n+1)],
        "Customer_ID":[f"C{rng.integers(1,max(1200,n//3)):06d}" for _ in range(n)],
        "Exposure_Class":classes,
        "Sector":sectors,
        "Region":rng.choice(REGIONS,n,p=[.46,.17,.37]),
        "Rating":ratings,
        "Collateral_Type":collateral_type,
        "Facility_Type":facility,
        "On_Balance_Exposure":on_balance,
        "Undrawn_Amount":undrawn,
        "Collateral_Value":collateral_value,
        "Maturity_Years":rng.integers(1,11,n),
        "Days_Past_Due":dpd,
    })
    return enrich_portfolio(raw)


def validate_upload(data: bytes) -> tuple[pd.DataFrame | None, list[str]]:
    try:
        raw = pd.read_csv(io.BytesIO(data))
    except Exception as exc:
        return None, [f"Cannot read CSV: {exc}"]
    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        return None, ["Missing required columns: " + ", ".join(missing)]
    return enrich_portfolio(raw), []


def capital_position(df: pd.DataFrame, inputs: CapitalInputs = CapitalInputs(), stress_loss: float = 0.0) -> dict[str, float]:
    credit_rwa = float(df["Credit_RWA"].sum())
    total_rwa = credit_rwa + inputs.market_rwa + inputs.operational_rwa
    cet1 = max(inputs.cet1 - inputs.deductions - stress_loss, 0.0)
    tier1 = cet1 + inputs.at1
    total_capital = tier1 + inputs.tier2
    return {
        "Credit RWA":credit_rwa,
        "Market RWA":inputs.market_rwa,
        "Operational RWA":inputs.operational_rwa,
        "Total RWA":total_rwa,
        "CET1":cet1,
        "AT1":inputs.at1,
        "Tier 1":tier1,
        "Tier 2":inputs.tier2,
        "Total Capital":total_capital,
        "CET1 Ratio":cet1/total_rwa if total_rwa else 0.0,
        "Tier 1 Ratio":tier1/total_rwa if total_rwa else 0.0,
        "CAR":total_capital/total_rwa if total_rwa else 0.0,
    }


def apply_custom_stress(df: pd.DataFrame, pd_mult=1.0, lgd_mult=1.0, ead_mult=1.0, downgrade_notches=0) -> pd.DataFrame:
    out = df.copy()
    out["PD"] = np.minimum(out["PD"] * pd_mult, 1.0)
    out["LGD"] = np.minimum(out["LGD"] * lgd_mult, .95)
    out["EAD"] = out["EAD"] * ead_mult
    if downgrade_notches > 0:
        order = RATINGS
        rank = {r:i for i,r in enumerate(order)}
        out["Rating"] = out["Rating"].map(lambda r: order[min(rank.get(r,7)+downgrade_notches,7)])
    mapped = out.apply(risk_weight_standardised, axis=1, result_type="expand")
    out["Risk_Weight"] = mapped[0].to_numpy()
    out["RW_Rationale"] = mapped[1].to_numpy()
    out["Credit_RWA"] = out["EAD"] * out["Risk_Weight"]
    out["Expected_Loss"] = out["PD"] * out["LGD"] * out["EAD"]
    return out


def apply_stress(df: pd.DataFrame, scenario: str = "Baseline") -> pd.DataFrame:
    factors = {
        "Baseline":(1.00,1.00,1.00,0),
        "Adverse":(1.35,1.10,1.04,1),
        "Severe":(1.85,1.22,1.08,2),
        "Reverse Stress":(2.60,1.35,1.12,3),
    }[scenario]
    return apply_custom_stress(df,*factors)


def fmt_vnd(x: float) -> str:
    return f"{x/1e12:,.1f}T VND"


def reconciliation_table(df: pd.DataFrame, cap: dict[str,float]) -> pd.DataFrame:
    return pd.DataFrame([
        ["Gross on-balance exposure", df["On_Balance_Exposure"].sum(), "Loan master"],
        ["Off-balance amount", df["Undrawn_Amount"].sum(), "Facility master"],
        ["EAD after CCF", df["EAD"].sum(), "EAD engine"],
        ["Credit RWA", cap["Credit RWA"], "Standardised mapping engine"],
        ["Market RWA", cap["Market RWA"], "Market-risk input"],
        ["Operational RWA", cap["Operational RWA"], "Operational-risk input"],
        ["Total RWA", cap["Total RWA"], "CAR denominator"],
        ["Total Capital", cap["Total Capital"], "Capital ledger"],
    ], columns=["Line Item","Amount","Source / Engine"])


def risk_appetite_table(df: pd.DataFrame, cap: dict[str,float]) -> pd.DataFrame:
    top20 = df.groupby("Customer_ID")["EAD"].sum().nlargest(20).sum()/max(df["EAD"].sum(),1)
    rows = [
        ("CAR",cap["CAR"],.105,"Higher is better"),
        ("CET1 Ratio",cap["CET1 Ratio"],.075,"Higher is better"),
        ("NPL Proxy",df["NPL_Flag"].mean(),.035,"Lower is better"),
        ("EWI Rate",df["EWI_Flag"].mean(),.120,"Lower is better"),
        ("Top 20 Concentration",top20,.250,"Lower is better"),
        ("CRE Share",df.loc[df["Exposure_Class"]=="Commercial Real Estate","EAD"].sum()/max(df["EAD"].sum(),1),.180,"Lower is better"),
    ]
    out = pd.DataFrame(rows,columns=["Metric","Actual","Limit","Direction"])
    out["Status"] = out.apply(lambda r: "Within appetite" if (r.Actual>=r.Limit if r.Direction=="Higher is better" else r.Actual<=r.Limit) else "Breach / Watch",axis=1)
    return out
