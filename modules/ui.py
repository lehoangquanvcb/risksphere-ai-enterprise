from __future__ import annotations
import streamlit as st
import pandas as pd
import plotly.express as px
from .data_model import capital_position, apply_stress, apply_custom_stress, risk_appetite_table, fmt_vnd
from services.reporting import board_pack_text

CONFIG={"displayModeBar":False,"responsive":True}

def section(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle: st.caption(subtitle)

def executive_command_center(df):
    section("Executive Command Center","Boardroom view of capital adequacy, risk appetite and stress resilience.")
    cap=capital_position(df); severe=capital_position(apply_stress(df,"Severe"))
    cols=st.columns(6)
    vals=[("CAR",f"{cap['CAR']:.2%}"),("RWA",fmt_vnd(cap['RWA'])),("Tier 1",f"{cap['Tier 1 Ratio']:.2%}"),("NPL Proxy",f"{df.NPL_Flag.mean():.2%}"),("Expected Loss",fmt_vnd(df.Expected_Loss.sum())),("Severe CAR",f"{severe['CAR']:.2%}")]
    for c,(l,v) in zip(cols,vals): c.metric(l,v)
    left,right=st.columns([1.2,1])
    by=df.groupby("Sector",as_index=False).agg(EAD=("EAD","sum"),RWA=("RWA","sum"),EL=("Expected_Loss","sum"))
    left.plotly_chart(px.bar(by.sort_values("RWA"),x="RWA",y="Sector",orientation="h",title="RWA by Sector"),use_container_width=True,config=CONFIG)
    rat=df.groupby("Rating",as_index=False).agg(EAD=("EAD","sum"))
    right.plotly_chart(px.pie(rat,names="Rating",values="EAD",title="Exposure by Rating"),use_container_width=True,config=CONFIG)
    st.markdown('<span class="pill">Capital</span><span class="pill">Risk Appetite</span><span class="pill">Stress</span><span class="pill">Management Actions</span>',unsafe_allow_html=True)

def risk_intelligence(df):
    section("Risk Intelligence","Portfolio exploration, early warning and data-quality readiness.")
    with st.expander("Portfolio filters",expanded=True):
        c1,c2,c3=st.columns(3)
        sec=c1.multiselect("Sector",sorted(df.Sector.unique()),default=list(sorted(df.Sector.unique())))
        cls=c2.multiselect("Exposure class",sorted(df.Exposure_Class.unique()),default=list(sorted(df.Exposure_Class.unique())))
        rat=c3.multiselect("Rating",sorted(df.Rating.unique()),default=list(sorted(df.Rating.unique())))
    d=df[df.Sector.isin(sec)&df.Exposure_Class.isin(cls)&df.Rating.isin(rat)]
    c1,c2,c3,c4=st.columns(4); c1.metric("Loans",f"{len(d):,}"); c2.metric("EAD",fmt_vnd(d.EAD.sum())); c3.metric("RWA",fmt_vnd(d.RWA.sum())); c4.metric("EWI",f"{int(d.EWI_Flag.sum()):,}")
    l,r=st.columns(2)
    top=d.groupby("Customer_ID",as_index=False).agg(EAD=("EAD","sum"),RWA=("RWA","sum"),EL=("Expected_Loss","sum")).sort_values("EAD",ascending=False).head(20)
    l.dataframe(top,use_container_width=True,hide_index=True)
    r.plotly_chart(px.treemap(d,path=["Exposure_Class","Sector"],values="EAD",color="Risk_Weight",title="Exposure Map"),use_container_width=True,config=CONFIG)
    st.markdown("#### Data Quality Readiness")
    dq=pd.DataFrame([["Missing mandatory fields",int(d.isna().sum().sum()),"Green" if d.isna().sum().sum()==0 else "Amber"],["Duplicate loan IDs",int(d.Loan_ID.duplicated().sum()),"Green"],["Invalid ratings",int((~d.Rating.isin(["AAA","AA","A","BBB","BB","B","CCC"])).sum()),"Green"],["Past due ≥90 days",int((d.Days_Past_Due>=90).sum()),"Amber"],["EWI records",int(d.EWI_Flag.sum()),"Amber"]],columns=["Control","Count","Status"])
    st.dataframe(dq,use_container_width=True,hide_index=True)
    st.download_button("Download filtered portfolio",d.to_csv(index=False).encode(),"filtered_portfolio.csv","text/csv")

def basel_engine(df):
    section("Basel Engine","Exposure → CCF → EAD → PD/LGD → EL → RWA → Capital → CAR")
    cap=capital_position(df)
    c1,c2,c3,c4=st.columns(4); c1.metric("Exposure",fmt_vnd(df.Exposure.sum())); c2.metric("EAD",fmt_vnd(df.EAD.sum())); c3.metric("RWA",fmt_vnd(cap['RWA'])); c4.metric("CAR",f"{cap['CAR']:.2%}")
    st.markdown("```text\nSource Data → Classification → Credit Risk Mitigation → Risk Weight / IRB Inputs → RWA → Capital Ratio\n```")
    by=df.groupby("Exposure_Class",as_index=False).agg(Exposure=("Exposure","sum"),EAD=("EAD","sum"),RWA=("RWA","sum"),EL=("Expected_Loss","sum"))
    st.dataframe(by,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(by,x="Exposure_Class",y=["EAD","RWA"],barmode="group",title="EAD and RWA by Exposure Class"),use_container_width=True,config=CONFIG)

def icaap_studio(df):
    section("ICAAP Studio","Capital planning, Pillar 2 add-ons, stress buffer and management actions.")
    cap=capital_position(df)
    growth=st.slider("Annual RWA growth",0.0,20.0,8.0,0.5)/100
    retention=st.slider("Profit retention",0.0,100.0,60.0,5.0)/100
    rows=[]; rwa=cap['RWA']; capital=cap['Eligible Capital']
    for y in range(2026,2030):
        profit=rwa*0.012; capital+=profit*retention; rwa*=1+growth; rows.append([y,rwa,capital,capital/rwa])
    plan=pd.DataFrame(rows,columns=["Year","RWA","Eligible Capital","CAR"])
    st.dataframe(plan,use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(plan,x="Year",y="CAR",markers=True,title="Capital Plan"),use_container_width=True,config=CONFIG)
    st.markdown("**Management action library:** capital raising, dividend restraint, RWA optimization, portfolio rebalancing, collateral enhancement and pricing discipline.")

def scenario_laboratory(df):
    section("Scenario Laboratory","Translate macro shocks into PD, LGD, EAD, expected loss and CAR impact.")
    c1,c2,c3,c4=st.columns(4)
    gdp=c1.slider("GDP shock",-8.0,3.0,-2.0,.5); rate=c2.slider("Rate shock",0.0,6.0,2.0,.25); prop=c3.slider("Property price shock",-40.0,10.0,-15.0,1.0); fx=c4.slider("FX depreciation",0.0,30.0,8.0,1.0)
    pdm=1+max(0,-gdp)*.08+rate*.04+fx*.01; lgdm=1+max(0,-prop)*.006+rate*.015; eadm=1+fx*.003+rate*.008; rwm=1+max(0,-gdp)*.03+max(0,-prop)*.004
    s=apply_custom_stress(df,pdm,lgdm,eadm,rwm); b=capital_position(df); sc=capital_position(s)
    c1,c2,c3,c4=st.columns(4); c1.metric("PD multiplier",f"{pdm:.2f}x"); c2.metric("LGD multiplier",f"{lgdm:.2f}x"); c3.metric("Stress CAR",f"{sc['CAR']:.2%}",f"{sc['CAR']-b['CAR']:.2%}"); c4.metric("Incremental EL",fmt_vnd(s.Expected_Loss.sum()-df.Expected_Loss.sum()))
    comp=pd.DataFrame({"Metric":["Base RWA","Stress RWA","Base EL","Stress EL"],"Value":[b['RWA'],sc['RWA'],df.Expected_Loss.sum(),s.Expected_Loss.sum()]})
    st.plotly_chart(px.bar(comp,x="Metric",y="Value",title="Base vs Stress"),use_container_width=True,config=CONFIG)

def board_room(df):
    section("Board Room","Generate board-ready narrative and downloadable reporting artefacts.")
    cap=capital_position(df); severe=capital_position(apply_stress(df,"Severe")); text=board_pack_text(cap,severe,df,fmt_vnd)
    st.text_area("Board Pack",text,height=330)
    c1,c2=st.columns(2); c1.download_button("Download TXT",text.encode(),"ABC_Bank_Board_Pack.txt","text/plain"); c2.download_button("Download Markdown",("# Board Pack\n\n"+text).encode(),"ABC_Bank_Board_Pack.md","text/markdown")

def ai_risk_advisor():
    section("AI Risk Advisor","Offline advisory agents; no API key required.")
    agent=st.selectbox("Advisor",["Basel Advisor","ICAAP Advisor","Stress Testing Advisor","Credit Risk Advisor","Policy Reviewer","BRD Reviewer","UAT Reviewer","Board Writer"])
    task=st.text_area("Task","Review the UAT scope for an RWA calculation engine.")
    library={"Basel Advisor":"Validate exposure classes, CRM, CCF, default treatment, risk weights and GL reconciliation.","ICAAP Advisor":"Assess Pillar 1, Pillar 2, stress buffer, capital plan, management actions and governance.","Stress Testing Advisor":"Define scenarios, transmission, PD/LGD/EAD shocks, capital impact and reverse-stress thresholds.","Credit Risk Advisor":"Review underwriting, portfolio quality, rating migration, concentration, collateral and EWI.","Policy Reviewer":"Check scope, ownership, limits, escalation, exceptions, monitoring and approval governance.","BRD Reviewer":"Check business rules, data lineage, calculations, controls, exceptions, ownership and sign-off.","UAT Reviewer":"Cover normal, boundary, negative, reconciliation, override, audit-trail and regression cases.","Board Writer":"Summarise capital, material risks, scenario impacts, actions and decisions required."}
    if st.button("Generate advisory note"): st.success(f"{agent}: {library[agent]}\n\nTask context: {task}")

def transformation_office():
    section("Transformation Office","PMO control tower for delivery governance, milestones and RAID management.")
    tasks=pd.DataFrame([["Current State Assessment","Completed","Risk","2026-07-01","2026-07-15","Low",100],["Risk Data Mart Design","In progress","Data/IT","2026-07-16","2026-08-10","Medium",70],["RWA Engine BRD","In progress","Risk/Finance","2026-07-20","2026-08-20","Medium",60],["Functional Specification","Not started","Vendor","2026-08-21","2026-09-05","Medium",10],["SIT","Not started","IT/Vendor","2026-09-06","2026-10-10","High",0],["UAT","Not started","Risk/Finance","2026-10-11","2026-11-05","High",0],["Parallel Run","Not started","All","2026-11-06","2026-12-15","High",0],["Go Live","Not started","SteerCo","2026-12-16","2027-01-15","Medium",0]],columns=["Task","Status","Owner","Start Date","Due Date","Risk","Progress %"])
    st.dataframe(tasks,use_container_width=True,hide_index=True)
    st.plotly_chart(px.timeline(tasks,x_start="Start Date",x_end="Due Date",y="Task",color="Risk",title="Transformation Roadmap"),use_container_width=True,config=CONFIG)
    st.markdown("**RAID snapshot:** 6 risks • 4 issues • 3 assumptions • 5 decisions pending")

def data_lineage():
    section("Risk Data Lineage","Traceability from source systems to regulatory and board reporting.")
    st.markdown("```text\nCBS / CRM / Collateral / GL → Data Warehouse → Risk Data Mart → PD/LGD/EAD → RWA/CAR → ICAAP → Board Pack\n```")
    lin=pd.DataFrame([["Exposure","CBS","Loan Master","EAD Engine","RWA / CAR","Daily"],["Collateral Value","Collateral System","Collateral Table","LGD Engine","Expected Loss","Monthly"],["Customer Rating","Rating System","Rating History","PD Engine","Stress Testing","Monthly"],["Capital","General Ledger","Capital Ledger","CAR Engine","Board Pack","Monthly"]],columns=["Data Element","Source","Data Mart Table","Engine","Report","Frequency"])
    st.dataframe(lin,use_container_width=True,hide_index=True)

def consulting_toolkit():
    section("Consulting Toolkit","Reusable Basel implementation artefacts and downloadable templates.")
    artefacts={"BRD Outline":"Objective | Scope | Business Rules | Data Inputs | Calculation Logic | Outputs | Controls | Sign-off","Functional Specification":"Field | Source | Transformation | Validation | Output | Error handling","UAT Test Case":"Test ID | Scenario | Input | Expected Result | Actual Result | Evidence | Status | Owner","RACI Matrix":"Activity | Responsible | Accountable | Consulted | Informed","Risk Register":"Risk | Impact | Probability | Mitigation | Owner | Due Date | Status","Go-live Checklist":"Data freeze | Reconciliation | UAT sign-off | Access | Rollback | Hypercare"}
    sel=st.selectbox("Artefact",list(artefacts)); st.code(artefacts[sel],language="text"); st.download_button("Download selected template",artefacts[sel].encode(),sel.replace(" ","_")+".txt","text/plain")

def transformation_framework():
    section("Transformation Framework","Six-phase delivery model for Basel III credit-risk transformation.")
    df=pd.DataFrame([[1,"Current State","Diagnostic, regulatory gap, stakeholder and data assessment"],[2,"Target Design","Governance, target operating model, policy and procedures"],[3,"Data Architecture","Data dictionary, mapping, lineage, data-quality controls"],[4,"Basel Engine","RWA, CAR, concentration, scenario and ICAAP engines"],[5,"Implementation","BRD, FSD, SIT, UAT, parallel run and go-live"],[6,"Sustainability","Training, knowledge transfer, board reporting and continuous improvement"]],columns=["Phase","Name","Core Deliverables"])
    st.dataframe(df,use_container_width=True,hide_index=True)
    phase=st.select_slider("Explore phase",options=list(df.Phase),value=4)
    row=df[df.Phase==phase].iloc[0]; st.info(f"Phase {phase} — {row['Name']}: {row['Core Deliverables']}")
