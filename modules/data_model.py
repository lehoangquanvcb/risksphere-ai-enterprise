import numpy as np
import pandas as pd

SECTORS = ["Manufacturing", "Real Estate", "Energy", "Infrastructure", "Retail Trade", "Agriculture", "Logistics", "Financial Institutions", "Construction", "Services"]
REGIONS = ["North", "Central", "South"]
EXPOSURE_CLASSES = ["Corporate", "SME", "Retail", "Mortgage", "Financial Institution", "Sovereign", "Project Finance"]
RATINGS = ["AAA", "AA", "A", "BBB", "BB", "B", "CCC"]
PD_MAP = {"AAA":0.0020, "AA":0.0045, "A":0.0095, "BBB":0.0230, "BB":0.0680, "B":0.1500, "CCC":0.4000}
LGD_MAP = {"Cash / Deposit":0.10, "Real Estate Collateral":0.25, "Equipment / Inventory":0.40, "Partially Secured":0.45, "Unsecured":0.60}
CCF_MAP = {"Term Loan":1.00, "Overdraft":0.75, "Guarantee":0.50, "LC":0.40, "Undrawn Commitment":0.50, "Bond Investment":1.00}
BASE_RW_BY_RATING = {"AAA":0.20, "AA":0.30, "A":0.50, "BBB":0.75, "BB":1.00, "B":1.50, "CCC":1.50}
EXPOSURE_CLASS_ADJ = {"Sovereign":0.25, "Financial Institution":0.75, "Mortgage":0.50, "Retail":0.75, "SME":0.85, "Corporate":1.00, "Project Finance":1.20}


def generate_portfolio(n=4500, seed=42):
    rng = np.random.default_rng(seed)
    exposure_class = rng.choice(EXPOSURE_CLASSES, n, p=[.34,.18,.15,.09,.08,.04,.12])
    sectors = []
    for cls in exposure_class:
        if cls == "Financial Institution": sectors.append("Financial Institutions")
        elif cls == "Sovereign": sectors.append("Services")
        elif cls == "Mortgage": sectors.append("Real Estate")
        elif cls == "Project Finance": sectors.append(rng.choice(["Energy","Infrastructure","Real Estate"], p=[.40,.35,.25]))
        else: sectors.append(rng.choice(SECTORS, p=[.17,.10,.08,.07,.14,.08,.09,.02,.08,.17]))
    ratings = rng.choice(RATINGS, n, p=[.03,.08,.18,.33,.23,.11,.04])
    collateral = rng.choice(list(LGD_MAP.keys()), n, p=[.08,.38,.16,.23,.15])
    facility = rng.choice(list(CCF_MAP.keys()), n, p=[.50,.12,.12,.06,.14,.06])
    exposure = rng.lognormal(mean=25.2, sigma=1.00, size=n)
    exposure = np.clip(exposure, 1e9, 1.2e12)
    customers = [f"C{rng.integers(1,1500):05d}" for _ in range(n)]
    df = pd.DataFrame({
        "Loan_ID": [f"LN{i:06d}" for i in range(1, n+1)],
        "Customer_ID": customers,
        "Exposure_Class": exposure_class,
        "Sector": sectors,
        "Region": rng.choice(REGIONS, n, p=[.46,.17,.37]),
        "Rating": ratings,
        "Collateral_Type": collateral,
        "Facility_Type": facility,
        "Exposure": exposure,
        "Maturity_Years": rng.integers(1,10,n),
        "Days_Past_Due": rng.choice([0,0,0,0,15,30,60,90,120], n, p=[.70,.08,.07,.05,.03,.025,.02,.017,.008]),
        "Business_Line": rng.choice(["Wholesale Banking", "Retail Banking", "Treasury", "FI", "Project Finance"], n, p=[.42,.20,.06,.10,.22])
    })
    df["PD"] = df["Rating"].map(PD_MAP)
    df["LGD"] = df["Collateral_Type"].map(LGD_MAP)
    df["CCF"] = df["Facility_Type"].map(CCF_MAP)
    df["EAD"] = df["Exposure"] * df["CCF"]
    df["Base_RW"] = df["Rating"].map(BASE_RW_BY_RATING)
    df["Class_Adjustment"] = df["Exposure_Class"].map(EXPOSURE_CLASS_ADJ)
    df["Risk_Weight"] = np.clip(df["Base_RW"] * df["Class_Adjustment"], 0.0, 1.5)
    df.loc[df["Days_Past_Due"] >= 90, "Risk_Weight"] = np.maximum(df.loc[df["Days_Past_Due"] >= 90, "Risk_Weight"], 1.50)
    df["RWA"] = df["EAD"] * df["Risk_Weight"]
    df["Expected_Loss"] = df["PD"] * df["LGD"] * df["EAD"]
    df["NPL_Flag"] = df["Days_Past_Due"] >= 90
    df["EWI_Flag"] = (df["Days_Past_Due"] >= 30) | (df["PD"] >= .068) | (df["Sector"].isin(["Real Estate","Construction"]) & (df["Rating"].isin(["B","CCC"])))
    df["Stage"] = np.select([df["NPL_Flag"], df["EWI_Flag"]], ["Stage 3", "Stage 2"], default="Stage 1")
    return df


def capital_position(df, tier1=31_500e9, tier2=4_000e9):
    rwa = float(df["RWA"].sum())
    total_capital = float(tier1 + tier2)
    return {"RWA": rwa, "Tier 1 Capital": float(tier1), "Tier 2 Capital": float(tier2), "Total Capital": total_capital, "CAR": total_capital / rwa if rwa else 0, "Tier 1 Ratio": float(tier1) / rwa if rwa else 0}


def apply_custom_stress(df, pd_mult=1.0, lgd_mult=1.0, ead_mult=1.0, rw_mult=1.0):
    out = df.copy()
    out["PD"] = np.minimum(out["PD"] * pd_mult, 1.0)
    out["LGD"] = np.minimum(out["LGD"] * lgd_mult, 0.95)
    out["EAD"] = out["EAD"] * ead_mult
    out["Risk_Weight"] = np.minimum(out["Risk_Weight"] * rw_mult, 1.5)
    out["RWA"] = out["EAD"] * out["Risk_Weight"]
    out["Expected_Loss"] = out["PD"] * out["LGD"] * out["EAD"]
    return out


def apply_stress(df, scenario="Baseline"):
    factors = {
        "Baseline": {"pd":1.00, "lgd":1.00, "ead":1.00, "rw":1.00},
        "Adverse": {"pd":1.35, "lgd":1.10, "ead":1.08, "rw":1.08},
        "Severe": {"pd":1.85, "lgd":1.22, "ead":1.15, "rw":1.15},
        "Reverse Stress": {"pd":2.65, "lgd":1.35, "ead":1.25, "rw":1.25},
    }[scenario]
    return apply_custom_stress(df, factors["pd"], factors["lgd"], factors["ead"], factors["rw"])


def fmt_vnd(x):
    return f"{x/1e12:,.1f}T VND"


def risk_appetite_table(df, cap):
    top20 = df.groupby("Customer_ID")["EAD"].sum().sort_values(ascending=False).head(20).sum()/df.EAD.sum()
    rows = [
        ("CAR", cap["CAR"], 0.105, "Higher is better"),
        ("Tier 1 Ratio", cap["Tier 1 Ratio"], 0.085, "Higher is better"),
        ("NPL Proxy", df["NPL_Flag"].mean(), 0.035, "Lower is better"),
        ("EWI Rate", df["EWI_Flag"].mean(), 0.120, "Lower is better"),
        ("Top 20 Borrower Concentration", top20, 0.250, "Lower is better"),
        ("Real Estate Exposure Share", df.loc[df.Sector=="Real Estate","EAD"].sum()/df.EAD.sum(), 0.220, "Lower is better"),
        ("Expected Loss / EAD", df.Expected_Loss.sum()/df.EAD.sum(), 0.025, "Lower is better"),
    ]
    out = pd.DataFrame(rows, columns=["Metric","Actual","Limit","Direction"])
    def status(r):
        if r.Direction == "Higher is better": return "Within appetite" if r.Actual >= r.Limit else "Breach / Watch"
        return "Within appetite" if r.Actual <= r.Limit else "Breach / Watch"
    out["Status"] = out.apply(status, axis=1)
    return out
