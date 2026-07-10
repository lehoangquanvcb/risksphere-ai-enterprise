from __future__ import annotations
import pandas as pd
import plotly.express as px
import streamlit as st
from .data_model import CapitalInputs, apply_custom_stress, apply_stress, capital_position, fmt_vnd, reconciliation_table, risk_appetite_table
from services.reporting import board_pack_text

CONFIG={"displayModeBar":False,"responsive":True}

def section(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle: st.caption(subtitle)

def capital_controls(prefix="cap"):
    with st.expander("Capital and non-credit RWA assumptions", expanded=False):
        c1,c2,c3=st.columns(3)
        cet1=c1.number_input("CET1 before deductions (T VND)",0.0,200.0,30.0,.5,key=f"{prefix}_cet1")*1e12
        at1=c2.number_input("AT1 (T VND)",0.0,50.0,1.5,.1,key=f"{prefix}_at1")*1e12
        tier2=c3.number_input("Tier 2 (T VND)",0.0,80.0,4.0,.1,key=f"{prefix}_tier2")*1e12
        c4,c5,c6=st.columns(3)
        deductions=c4.number_input("Regulatory deductions (T VND)",0.0,50.0,.75,.05,key=f"{prefix}_ded")*1e12
        market=c5.number_input("Market-risk RWA (T VND)",0.0,200.0,18.0,1.0,key=f"{prefix}_mrwa")*1e12
        op=c6.number_input("Operational-risk RWA (T VND)",0.0,200.0,24.0,1.0,key=f"{prefix}_orwa")*1e12
    return CapitalInputs(cet1,at1,tier2,deductions,market,op)

def executive_command_center(df):
    section("Executive Command Center","CAR is calculated from capital resources and transaction-level standardised RWA.")
    inputs=capital_controls("exec")
    cap=capital_position(df,inputs)
    severe_df=apply_stress(df,"Severe")
    incremental_loss=max(severe_df.Expected_Loss.sum()-df.Expected_Loss.sum(),0)
    severe=capital_position(severe_df,inputs,stress_loss=incremental_loss)
    cols=st.columns(6)
    vals=[("CAR",f"{cap['CAR']:.2%}"),("CET1 ratio",f"{cap['CET1 Ratio']:.2%}"),("Total RWA",fmt_vnd(cap['Total RWA'])),("Credit RWA",fmt_vnd(cap['Credit RWA'])),("Expected loss",fmt_vnd(df.Expected_Loss.sum())),("Severe CAR",f"{severe['CAR']:.2%}")]
    for c,(label,value) in zip(cols,vals): c.metric(label,value)
    l,r=st.columns([1.2,1])
    by=df.groupby("Exposure_Class",as_index=False).agg(EAD=("EAD","sum"),Credit_RWA=("Credit_RWA","sum"))
    l.plotly_chart(px.bar(by.sort_values("Credit_RWA"),x="Credit_RWA",y="Exposure_Class",orientation="h",title="Credit RWA by exposure class"),use_container_width=True,config=CONFIG)
    appetite=risk_appetite_table(df,cap)
    r.dataframe(appetite.style.format({"Actual":"{:.2%}","Limit":"{:.2%}"}),use_container_width=True,hide_index=True)

def risk_intelligence(df):
    section("Risk Intelligence","Drill down from portfolio to borrower and transaction level.")
    c1,c2,c3=st.columns(3)
    sec=c1.multiselect("Sector",sorted(df.Sector.unique()),default=list(sorted(df.Sector.unique())))
    cls=c2.multiselect("Exposure class",sorted(df.Exposure_Class.unique()),default=list(sorted(df.Exposure_Class.unique())))
    rating=c3.multiselect("Rating",sorted(df.Rating.unique()),default=list(sorted(df.Rating.unique())))
    d=df[df.Sector.isin(sec)&df.Exposure_Class.isin(cls)&df.Rating.isin(rating)]
    k1,k2,k3,k4=st.columns(4)
    k1.metric("Facilities",f"{len(d):,}"); k2.metric("EAD",fmt_vnd(d.EAD.sum())); k3.metric("Credit RWA",fmt_vnd(d.Credit_RWA.sum())); k4.metric("EWI",f"{d.EWI_Flag.sum():,}")
    l,r=st.columns(2)
    top=d.groupby("Customer_ID",as_index=False).agg(EAD=("EAD","sum"),Credit_RWA=("Credit_RWA","sum"),EL=("Expected_Loss","sum")).nlargest(20,"EAD")
    l.dataframe(top,use_container_width=True,hide_index=True)
    r.plotly_chart(px.treemap(d,path=["Exposure_Class","Sector"],values="EAD",color="Risk_Weight",title="Portfolio map"),use_container_width=True,config=CONFIG)
    st.download_button("Download filtered workpaper",d.to_csv(index=False).encode(),"basel_workpaper.csv","text/csv")

def basel_engine(df):
    section("Basel Standardised Calculation Engine","On-balance + CCF-adjusted off-balance exposure → EAD → risk weight → credit RWA → total RWA → CAR.")
    inputs=capital_controls("engine")
    cap=capital_position(df,inputs)
    c=st.columns(6)
    metrics=[("On balance",df.On_Balance_Exposure.sum()),("Off balance",df.Undrawn_Amount.sum()),("EAD",df.EAD.sum()),("Credit RWA",cap["Credit RWA"]),("Total RWA",cap["Total RWA"]),("Total capital",cap["Total Capital"])]
    for col,(name,val) in zip(c,metrics): col.metric(name,fmt_vnd(val))
    st.markdown("#### CAR calculation")
    st.code(f"CAR = Total eligible capital / Total RWA = {fmt_vnd(cap['Total Capital'])} / {fmt_vnd(cap['Total RWA'])} = {cap['CAR']:.2%}",language="text")
    tabs=st.tabs(["Exposure mapping","RWA bridge","Reconciliation","Audit trail"])
    with tabs[0]:
        summary=df.groupby(["Exposure_Class","Rating"],as_index=False).agg(Facilities=("Loan_ID","count"),EAD=("EAD","sum"),Average_RW=("Risk_Weight","mean"),Credit_RWA=("Credit_RWA","sum"))
        st.dataframe(summary.style.format({"EAD":"{:,.0f}","Average_RW":"{:.1%}","Credit_RWA":"{:,.0f}"}),use_container_width=True,hide_index=True)
    with tabs[1]:
        bridge=pd.DataFrame({"Component":["Credit risk","Market risk","Operational risk"],"RWA":[cap["Credit RWA"],cap["Market RWA"],cap["Operational RWA"]]})
        st.plotly_chart(px.bar(bridge,x="Component",y="RWA",title="Total RWA composition"),use_container_width=True,config=CONFIG)
    with tabs[2]:
        rec=reconciliation_table(df,cap)
        st.dataframe(rec.style.format({"Amount":"{:,.0f}"}),use_container_width=True,hide_index=True)
    with tabs[3]:
        sample=df[["Loan_ID","Customer_ID","Exposure_Class","Rating","Facility_Type","On_Balance_Exposure","Undrawn_Amount","CCF","EAD","LTV","Risk_Weight","RW_Rationale","Credit_RWA"]].head(100)
        st.dataframe(sample,use_container_width=True,hide_index=True)
        st.caption("Each row preserves source fields, mapping rationale, calculation inputs and output for review and sign-off.")

def icaap_studio(df):
    section("ICAAP Studio","Capital planning under business growth, stress loss and management actions.")
    inputs=capital_controls("icaap")
    growth=st.slider("Annual credit-RWA growth",-10.0,25.0,8.0,.5)/100
    retention=st.slider("Annual retained earnings (T VND)",0.0,15.0,3.5,.25)*1e12
    years=[2026,2027,2028,2029]
    rows=[]
    capital=inputs.cet1-inputs.deductions+inputs.at1+inputs.tier2
    rwa=capital_position(df,inputs)["Total RWA"]
    for i,y in enumerate(years):
        if i>0: rwa*=1+growth; capital+=retention
        rows.append([y,rwa,capital,capital/rwa])
    plan=pd.DataFrame(rows,columns=["Year","Total RWA","Capital","CAR"])
    st.dataframe(plan.style.format({"Total RWA":"{:,.0f}","Capital":"{:,.0f}","CAR":"{:.2%}"}),use_container_width=True,hide_index=True)
    st.plotly_chart(px.line(plan,x="Year",y="CAR",markers=True,title="Capital adequacy plan"),use_container_width=True,config=CONFIG)
    target=st.number_input("Internal target CAR",8.0,20.0,11.0,.25)/100
    final=plan.iloc[-1]
    gap=max(target*final["Total RWA"]-final["Capital"],0)
    st.metric("2029 capital gap",fmt_vnd(gap))

def scenario_laboratory(df):
    section("Scenario Laboratory","Macro shocks drive rating migration, PD/LGD/EAD, expected loss, capital and CAR.")
    inputs=capital_controls("stress")
    c1,c2,c3,c4=st.columns(4)
    gdp=c1.slider("GDP shock (ppt)",-8.0,2.0,-2.5,.5)
    rate=c2.slider("Interest-rate shock (ppt)",0.0,7.0,2.0,.25)
    property_shock=c3.slider("Property-price shock (%)",-50.0,0.0,-20.0,1.0)
    downgrade=c4.slider("Rating downgrade notches",0,4,1)
    pdm=1+max(-gdp,0)*.10+rate*.04
    lgdm=1+max(-property_shock,0)*.008+rate*.02
    eadm=1+rate*.01
    stressed=apply_custom_stress(df,pdm,lgdm,eadm,downgrade)
    extra_loss=max(stressed.Expected_Loss.sum()-df.Expected_Loss.sum(),0)
    base=capital_position(df,inputs); stress=capital_position(stressed,inputs,stress_loss=extra_loss)
    c=st.columns(5)
    for col,(name,val,delta) in zip(c,[
        ("Base CAR",base["CAR"],None),("Stress CAR",stress["CAR"],stress["CAR"]-base["CAR"]),("Stress RWA",stress["Total RWA"],stress["Total RWA"]-base["Total RWA"]),("Incremental EL",extra_loss,None),("CET1 after loss",stress["CET1"],stress["CET1"]-base["CET1"]) ]):
        col.metric(name,f"{val:.2%}" if "CAR" in name else fmt_vnd(val),None if delta is None else (f"{delta:.2%}" if "CAR" in name else fmt_vnd(delta)))
    compare=pd.DataFrame({"Metric":["Credit RWA","Total RWA","Expected loss","Capital"],"Base":[base["Credit RWA"],base["Total RWA"],df.Expected_Loss.sum(),base["Total Capital"]],"Stress":[stress["Credit RWA"],stress["Total RWA"],stressed.Expected_Loss.sum(),stress["Total Capital"]]})
    st.plotly_chart(px.bar(compare.melt("Metric",var_name="Scenario",value_name="Value"),x="Metric",y="Value",color="Scenario",barmode="group",title="Base vs stress"),use_container_width=True,config=CONFIG)

def board_room(df):
    section("Board Room","Board-ready capital narrative generated from the transaction-level engine.")
    inputs=capital_controls("board")
    base=capital_position(df,inputs)
    s_df=apply_stress(df,"Severe")
    extra=max(s_df.Expected_Loss.sum()-df.Expected_Loss.sum(),0)
    severe=capital_position(s_df,inputs,extra)
    text=board_pack_text(base,severe,df,fmt_vnd)
    st.text_area("Board pack",text,height=360)
    c1,c2=st.columns(2)
    c1.download_button("Download TXT",text.encode(),"board_pack.txt","text/plain")
    c2.download_button("Download Markdown",("# Board Pack\n\n"+text).encode(),"board_pack.md","text/markdown")

def ai_risk_advisor():
    section("AI Risk Advisor","Offline advisory library; no API key or confidential data required.")
    agent=st.selectbox("Advisor",["Basel Mapping Reviewer","CAR Reconciliation Reviewer","ICAAP Advisor","Stress Testing Advisor","BRD Reviewer","UAT Reviewer","Board Writer"])
    task=st.text_area("Task","Review the calculation controls for the standardised credit-risk RWA engine.")
    notes={
        "Basel Mapping Reviewer":"Verify exposure class, external rating eligibility, CCF, CRM, past-due treatment, LTV and mapping exceptions.",
        "CAR Reconciliation Reviewer":"Reconcile credit, market and operational RWA to source ledgers; reconcile CET1, AT1, Tier 2 and deductions to finance records.",
        "ICAAP Advisor":"Assess Pillar 1 and Pillar 2 risks, buffers, stress outcomes, capital plan, triggers and management actions.",
        "Stress Testing Advisor":"Validate scenario severity, transmission, rating migration, PD/LGD/EAD shocks, P&L impact and reverse-stress thresholds.",
        "BRD Reviewer":"Check scope, data inputs, calculation logic, controls, exception handling, audit trail and sign-off.",
        "UAT Reviewer":"Cover positive, negative, boundary, reconciliation, override, regression and access-control tests.",
        "Board Writer":"State capital position, material risk drivers, stress impact, appetite breaches and decisions required."
    }
    if st.button("Generate advisory note"): st.info(f"{agent}\n\n{notes[agent]}\n\nContext: {task}")

def transformation_office():
    section("Transformation Office","Governance from BRD through UAT, parallel run and go-live.")
    tasks=pd.DataFrame([
        ["Regulatory interpretation","Completed","Risk",100,"Low"],["Data mapping","In progress","Data",78,"Medium"],["RWA engine build","In progress","IT / Vendor",68,"Medium"],["GL reconciliation","In progress","Finance",55,"High"],["SIT","Not started","IT",15,"High"],["UAT","Not started","Risk / Finance",0,"High"],["Parallel run","Not started","All",0,"High"],["Go-live","Not started","SteerCo",0,"Medium"]],columns=["Workstream","Status","Owner","Progress %","Risk"])
    st.dataframe(tasks,use_container_width=True,hide_index=True)
    st.plotly_chart(px.bar(tasks,x="Progress %",y="Workstream",orientation="h",color="Risk",title="Programme progress"),use_container_width=True,config=CONFIG)

def data_lineage():
    section("Risk Data Lineage","Trace every reported number to source, transformation and owner.")
    st.code("CBS / CRM / Collateral / Rating / GL → Risk Data Mart → EAD & mapping → Credit RWA → Total RWA → CAR → ICAAP / Board Pack",language="text")
    lin=pd.DataFrame([
        ["On-balance exposure","CBS","facility_balance","None","EAD engine","Credit RWA","Daily"],
        ["Undrawn amount","Limits system","available_limit","CCF mapping","EAD engine","Credit RWA","Daily"],
        ["External rating","Rating system","rating_code","Eligibility / grade map","RW engine","Credit RWA","Monthly"],
        ["Collateral value","Collateral system","market_value","Haircut / LTV","RW and LGD engines","RWA / EL","Monthly"],
        ["CET1 / AT1 / Tier 2","General ledger","capital_ledger","Regulatory deductions","CAR engine","Board pack","Monthly"],
    ],columns=["Element","Source","Field","Transformation","Engine","Output","Frequency"])
    st.dataframe(lin,use_container_width=True,hide_index=True)

def consulting_toolkit():
    section("Consulting Toolkit","Implementation artefacts aligned to the V6 calculation engine.")
    artefacts={
        "BRD — Credit RWA Engine":"Objective | Exposure scope | Source fields | CCF | EAD | Exposure class | Rating eligibility | RW mapping | CRM | Past-due rules | Reconciliation | Audit trail | Sign-off",
        "FSD — Mapping Rules":"Rule ID | Input field | Condition | Output exposure class | Risk weight | Exception | Effective date | Owner",
        "UAT — CAR Engine":"Test ID | Source balance | CCF | EAD | RW | Credit RWA | Market RWA | Op RWA | Capital | Expected CAR | Actual CAR | Evidence",
        "Parallel Run":"Reporting date | Legacy RWA | V6 RWA | Difference | Root cause | Resolution | Owner | Status",
        "Go-live Checklist":"Data freeze | Rule approval | SIT sign-off | UAT sign-off | Reconciliation | User access | Rollback | Hypercare",
    }
    selected=st.selectbox("Artefact",list(artefacts))
    st.code(artefacts[selected],language="text")
    st.download_button("Download template",artefacts[selected].encode(),selected.replace(" ","_").replace("—","-")+".txt","text/plain")

def transformation_framework():
    section("Transformation Framework","Six phases from diagnosis to sustainable regulatory reporting.")
    phases=pd.DataFrame([
        [1,"Current State","Regulatory diagnostic, process and data assessment"],[2,"Target Design","Governance, policy, target operating model"],[3,"Data Architecture","Dictionary, mapping, lineage and quality controls"],[4,"Basel Engine","Transaction-level EAD, RW, RWA, capital and CAR"],[5,"Implementation","BRD, FSD, SIT, UAT, reconciliation, parallel run, go-live"],[6,"Sustainability","Training, board reporting, model change and continuous improvement"]],columns=["Phase","Name","Deliverables"])
    st.dataframe(phases,use_container_width=True,hide_index=True)
    p=st.select_slider("Explore phase",options=phases.Phase.tolist(),value=4)
    row=phases[phases.Phase==p].iloc[0]
    st.info(f"Phase {p} — {row.Name}: {row.Deliverables}")
