import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from .data_model import capital_position, apply_stress, apply_custom_stress, risk_appetite_table, fmt_vnd

CONFIG = {"displayModeBar": False, "responsive": True}


def section(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)


def kpi(label, value, delta=None):
    st.metric(label, value, delta=delta)


def executive_command_center(df):
    section("Executive Command Center", "Boardroom view of capital adequacy, risk appetite and stress impact for ABC Commercial Bank.")
    cap = capital_position(df)
    severe_cap = capital_position(apply_stress(df, "Severe"))
    c1,c2,c3,c4,c5,c6 = st.columns(6)
    c1.metric("CAR", f"{cap['CAR']:.2%}", "+0.12%")
    c2.metric("RWA", fmt_vnd(cap['RWA']), "-1.5%")
    c3.metric("Tier 1", f"{cap['Tier 1 Ratio']:.2%}")
    c4.metric("NPL Proxy", f"{df.NPL_Flag.mean():.2%}")
    c5.metric("Expected Loss", fmt_vnd(df.Expected_Loss.sum()))
    c6.metric("Severe CAR", f"{severe_cap['CAR']:.2%}", f"{(severe_cap['CAR']-cap['CAR']):.2%}")
    left, right = st.columns([1.2, 1])
    with left:
        by_sector = df.groupby("Sector", as_index=False).agg(EAD=("EAD","sum"), RWA=("RWA","sum"), EL=("Expected_Loss","sum"))
        fig = px.bar(by_sector.sort_values("RWA", ascending=True), x="RWA", y="Sector", orientation="h", title="RWA by Sector")
        st.plotly_chart(fig, use_container_width=True, config=CONFIG)
    with right:
        rat = df.groupby("Rating", as_index=False).agg(EAD=("EAD","sum"))
        fig = px.pie(rat, names="Rating", values="EAD", title="Exposure by Rating")
        st.plotly_chart(fig, use_container_width=True, config=CONFIG)
    st.info("Consulting angle: the dashboard frames the conversation for Steering Committee: capital position, stress resilience, risk appetite exceptions, and decisions required.")


def risk_intelligence(df):
    section("Risk Intelligence Workspace", "Portfolio, borrower, facility, rating migration and early-warning exploration.")
    with st.expander("Filters", expanded=True):
        c1,c2,c3 = st.columns(3)
        sectors = c1.multiselect("Sector", sorted(df.Sector.unique()), default=list(sorted(df.Sector.unique())))
        classes = c2.multiselect("Exposure class", sorted(df.Exposure_Class.unique()), default=list(sorted(df.Exposure_Class.unique())))
        ratings = c3.multiselect("Rating", sorted(df.Rating.unique()), default=list(sorted(df.Rating.unique())))
    dff = df[df.Sector.isin(sectors) & df.Exposure_Class.isin(classes) & df.Rating.isin(ratings)]
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Loans", f"{len(dff):,}")
    c2.metric("EAD", fmt_vnd(dff.EAD.sum()))
    c3.metric("RWA", fmt_vnd(dff.RWA.sum()))
    c4.metric("EWI Loans", f"{int(dff.EWI_Flag.sum()):,}")
    col1,col2 = st.columns(2)
    with col1:
        top = dff.groupby("Customer_ID", as_index=False).agg(EAD=("EAD","sum"), RWA=("RWA","sum"), EL=("Expected_Loss","sum")).sort_values("EAD", ascending=False).head(20)
        st.dataframe(top, use_container_width=True, hide_index=True)
    with col2:
        fig = px.treemap(dff, path=["Exposure_Class","Sector"], values="EAD", color="Risk_Weight", title="Exposure Tree Map")
        st.plotly_chart(fig, use_container_width=True, config=CONFIG)
    st.download_button("Download filtered portfolio", dff.to_csv(index=False).encode("utf-8"), "filtered_portfolio.csv", "text/csv")


def basel_engine(df):
    section("Basel Engine", "Interactive capital calculation chain: Exposure → CCF → EAD → Risk Weight → RWA → Capital → CAR.")
    cap = capital_position(df)
    nodes = ["Exposure", "CCF", "EAD", "Risk Weight", "RWA", "Capital", "CAR"]
    values = [df.Exposure.sum(), df.EAD.sum(), df.RWA.sum(), cap["Total Capital"]]
    fig = go.Figure(go.Sankey(
        node=dict(label=nodes, pad=20, thickness=18),
        link=dict(source=[0,1,2,3,4,5], target=[1,2,3,4,5,6], value=[values[0],values[1],values[1],values[2],values[2],values[3]])
    ))
    fig.update_layout(title="Basel Calculation Flow")
    st.plotly_chart(fig, use_container_width=True, config=CONFIG)
    by_class = df.groupby("Exposure_Class", as_index=False).agg(EAD=("EAD","sum"), RWA=("RWA","sum"), EL=("Expected_Loss","sum"))
    by_class["Avg_RW"] = by_class.RWA / by_class.EAD
    st.dataframe(by_class, use_container_width=True, hide_index=True)
    st.markdown("**Business rule example**")
    st.code("RWA = EAD × Risk Weight;  EAD = Exposure × Credit Conversion Factor;  CAR = Total Capital / RWA", language="text")


def icaap_studio(df):
    section("ICAAP Studio", "Three-year capital planning under baseline and stress scenarios.")
    cap0 = capital_position(df)
    growth = st.slider("Annual credit growth", -5, 20, 8, 1) / 100
    profit_retention = st.slider("Annual retained earnings / RWA", 0.0, 2.5, 0.8, 0.1) / 100
    years = [2026, 2027, 2028, 2029]
    rows = []
    rwa = cap0["RWA"]
    capital = cap0["Total Capital"]
    for y in years:
        car = capital / rwa
        rows.append({"Year": y, "RWA": rwa, "Capital": capital, "CAR": car, "Buffer vs 10.5%": car - .105})
        capital += rwa * profit_retention
        rwa *= (1 + growth)
    plan = pd.DataFrame(rows)
    c1,c2 = st.columns([1,1])
    with c1:
        st.dataframe(plan.assign(RWA_T=plan.RWA/1e12, Capital_T=plan.Capital/1e12)[["Year","RWA_T","Capital_T","CAR","Buffer vs 10.5%"]], use_container_width=True, hide_index=True)
    with c2:
        fig = px.line(plan, x="Year", y="CAR", markers=True, title="Projected CAR")
        fig.add_hline(y=.105, line_dash="dash", annotation_text="Management threshold 10.5%")
        st.plotly_chart(fig, use_container_width=True, config=CONFIG)
    st.markdown("**Management actions library**")
    st.write("Capital raising • Dividend restriction • RWA optimization • Portfolio rebalancing • Collateral enhancement • Pricing discipline • Credit limit tightening")


def scenario_laboratory(df):
    section("Scenario Laboratory", "Use macro levers to translate stress assumptions into PD, LGD, EAD and RWA pressure.")
    c1,c2,c3,c4 = st.columns(4)
    gdp = c1.slider("GDP shock", -8.0, 3.0, -2.0, .5)
    rate = c2.slider("Interest rate shock", 0.0, 6.0, 2.0, .25)
    prop = c3.slider("Property price shock", -40.0, 10.0, -15.0, 1.0)
    fx = c4.slider("FX depreciation", 0.0, 30.0, 8.0, 1.0)
    pd_mult = 1 + max(0, -gdp)*.08 + rate*.04 + fx*.01
    lgd_mult = 1 + max(0, -prop)*.006 + rate*.015
    ead_mult = 1 + fx*.003 + rate*.008
    rw_mult = 1 + max(0, -gdp)*.03 + max(0, -prop)*.004
    stressed = apply_custom_stress(df, pd_mult, lgd_mult, ead_mult, rw_mult)
    base_cap, stress_cap = capital_position(df), capital_position(stressed)
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("PD multiplier", f"{pd_mult:.2f}x")
    c2.metric("LGD multiplier", f"{lgd_mult:.2f}x")
    c3.metric("Stress CAR", f"{stress_cap['CAR']:.2%}", f"{stress_cap['CAR']-base_cap['CAR']:.2%}")
    c4.metric("Incremental EL", fmt_vnd(stressed.Expected_Loss.sum()-df.Expected_Loss.sum()))
    comp = pd.DataFrame({"Metric":["Base RWA","Stress RWA","Base EL","Stress EL"], "Value":[base_cap['RWA'], stress_cap['RWA'], df.Expected_Loss.sum(), stressed.Expected_Loss.sum()]})
    fig = px.bar(comp, x="Metric", y="Value", title="Base vs Stress Impact")
    st.plotly_chart(fig, use_container_width=True, config=CONFIG)


def board_room(df):
    section("Board Room", "Automatically generated Board Pack narrative for the Steering Committee / Risk Committee.")
    cap = capital_position(df)
    severe = capital_position(apply_stress(df, "Severe"))
    appetite = risk_appetite_table(df, cap)
    breaches = appetite[appetite.Status != "Within appetite"]
    text = f"""
EXECUTIVE SUMMARY — ABC COMMERCIAL BANK BASEL III PROGRAM

1. Capital position remains adequate with CAR at {cap['CAR']:.2%}; however, severe stress reduces CAR to {severe['CAR']:.2%}.
2. Total RWA is {fmt_vnd(cap['RWA'])}, driven mainly by Corporate, Project Finance and Real Estate exposures.
3. Expected loss is {fmt_vnd(df.Expected_Loss.sum())}; early-warning loans account for {df.EWI_Flag.mean():.2%} of total accounts.
4. Risk appetite review identified {len(breaches)} watch/breach item(s), requiring management attention.
5. Recommended actions: refresh ICAAP assumptions, tighten sector concentration monitoring, validate source data lineage, and launch UAT for RWA calculation engine.

DECISIONS REQUIRED
- Approve target Basel III risk data mart design.
- Approve UAT scope for RWA/CAR engine.
- Endorse management action plan for stress capital buffer.
"""
    st.text_area("Generated Board Pack", text, height=360)
    st.download_button("Download Board Pack TXT", text.encode("utf-8"), "ABC_Bank_Board_Pack.txt", "text/plain")


def ai_consulting_assistant():
    section("AI Consulting Assistant", "Offline demo agents. No external API is required.")
    agent = st.selectbox("Select agent", ["Basel Expert", "ICAAP Expert", "Stress Testing Expert", "Project Manager", "BRD Reviewer", "UAT Reviewer", "Board Writer"])
    question = st.text_area("Question / task", "Generate key considerations for UAT of an RWA calculation engine.")
    if st.button("Generate response"):
        templates = {
            "Basel Expert": "Focus on exposure classification, CRM treatment, risk weights, defaulted assets, off-balance sheet CCF and reconciliation to GL.",
            "ICAAP Expert": "Assess Pillar 1 capital, Pillar 2 add-ons, stress buffer, management actions, capital plan and governance sign-off.",
            "Stress Testing Expert": "Define macro scenario, transmission model, PD/LGD/EAD shocks, portfolio segmentation, capital impact and reverse stress threshold.",
            "Project Manager": "Set up steering committee cadence, RAID log, sprint plan, decision log, UAT entry/exit criteria and executive escalation route.",
            "BRD Reviewer": "Check business rules, data lineage, calculation formula, field ownership, control evidence, reconciliation and exception handling.",
            "UAT Reviewer": "Test normal cases, edge cases, data quality exceptions, manual override, recalculation, audit trail and sign-off evidence.",
            "Board Writer": "Summarise capital position, key risks, scenario impact, appetite breach, management actions and decisions required."
        }
        st.success(f"{agent}: {templates[agent]}\n\nApplied to task: {question}")


def project_office():
    section("Digital Consulting Project Office", "PMO control tower for a simulated ABC Bank Basel III transformation program.")
    tasks = pd.DataFrame([
        ["Current State Assessment", "Completed", "Risk", "2026-07-01", "2026-07-15", "Low"],
        ["Risk Data Mart Design", "In progress", "Data/IT", "2026-07-16", "2026-08-10", "Medium"],
        ["RWA Engine BRD", "In progress", "Risk/Finance", "2026-07-20", "2026-08-20", "Medium"],
        ["Functional Specification", "Not started", "Vendor", "2026-08-21", "2026-09-05", "Medium"],
        ["SIT", "Not started", "IT/Vendor", "2026-09-06", "2026-10-10", "High"],
        ["UAT", "Not started", "Risk/Finance", "2026-10-11", "2026-11-05", "High"],
        ["Parallel Run", "Not started", "All", "2026-11-06", "2026-12-15", "High"],
        ["Go Live", "Not started", "SteerCo", "2026-12-16", "2027-01-15", "Medium"],
    ], columns=["Task","Status","Owner","Start Date","Due Date","Risk"])
    st.dataframe(tasks, use_container_width=True, hide_index=True)
    fig = px.timeline(tasks, x_start="Start Date", x_end="Due Date", y="Task", color="Risk", title="Transformation Roadmap")
    st.plotly_chart(fig, use_container_width=True, config=CONFIG)
    st.markdown("**RAID snapshot:** 6 risks • 4 issues • 3 assumptions • 5 decisions pending")


def data_lineage():
    section("Risk Data Lineage", "Traceability from source systems to Board reporting.")
    st.markdown("""
```text
Core Banking System ─┐
Collateral System ───┼─> Data Warehouse ─> Risk Data Mart ─> PD/LGD/EAD Engine ─> RWA Engine ─> CAR / ICAAP ─> Board Pack
CRM / Rating System ─┤
General Ledger ──────┘
```
""")
    lineage = pd.DataFrame([
        ["Exposure", "CBS", "Loan Master", "EAD Engine", "RWA / CAR", "Daily"],
        ["Collateral Value", "Collateral System", "Collateral Table", "LGD Engine", "Expected Loss", "Monthly"],
        ["Customer Rating", "Rating System", "Rating History", "PD Engine", "Stress Testing", "Monthly"],
        ["Capital", "General Ledger", "Capital Ledger", "CAR Engine", "Board Pack", "Monthly"],
    ], columns=["Data Element","Source","Data Mart Table","Engine","Report","Frequency"])
    st.dataframe(lineage, use_container_width=True, hide_index=True)


def consulting_toolkit():
    section("Digital Consulting Toolkit", "Reusable artefacts for Basel III implementation delivery.")
    artefacts = {
        "BRD Outline": "Objective | Scope | Business Rules | Data Inputs | Calculation Logic | Outputs | Controls | Sign-off",
        "UAT Test Case": "Test ID | Scenario | Input | Expected Result | Actual Result | Evidence | Status | Owner",
        "RACI Matrix": "Activity | Responsible | Accountable | Consulted | Informed",
        "Risk Register": "Risk | Impact | Probability | Mitigation | Owner | Due Date | Status",
        "Go-live Checklist": "Data freeze | Reconciliation | UAT sign-off | Access rights | Rollback plan | Hypercare"
    }
    selected = st.selectbox("Select artefact", list(artefacts.keys()))
    st.code(artefacts[selected], language="text")


def methodology():
    section("Le Hoang Quan Risk Transformation Methodology", "A Big4-style delivery model customized for Basel III Credit Risk Transformation.")
    st.markdown("""
| Phase | Objective | Key Deliverables |
|---|---|---|
| 1. Current State | Understand regulatory, data and operating model gaps | Diagnostic report, stakeholder map |
| 2. Target Design | Define risk governance and target architecture | TOM, policy, procedures |
| 3. Data Architecture | Build data lineage and risk data mart | Data dictionary, mapping, DQ rules |
| 4. Basel Engine | Implement RWA, CAR, ICAAP and stress logic | Calculation engine, dashboard |
| 5. Implementation | Move from design to production | BRD, FSD, SIT, UAT, parallel run |
| 6. Change Management | Sustain capability after go-live | Training, KT, board pack, continuous improvement |
""")
