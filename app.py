from __future__ import annotations
import streamlit as st
from config.settings import APP_NAME, APP_VERSION, BANK_NAME, PROGRAMME_NAME, AUTHOR
from config.theme import CSS
from modules.data_model import apply_stress, capital_position, generate_portfolio, validate_upload
from modules.ui import executive_command_center,risk_intelligence,basel_engine,icaap_studio,scenario_laboratory,board_room,ai_risk_advisor,transformation_office,data_lineage,consulting_toolkit,transformation_framework

st.set_page_config(page_title=f"{APP_NAME} V{APP_VERSION} Author: Le Hoang Quan",layout="wide",page_icon="🧭")
st.markdown(f"<style>{CSS}</style>",unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"## {APP_NAME} Author: Le Hoang Quan")
    st.caption("Transaction-level Basel Standardised Engine")
    st.markdown(f"**{BANK_NAME}**")
    data_mode=st.radio("Data source",["Synthetic portfolio","Upload CSV"])
    uploaded=None
    if data_mode=="Synthetic portfolio":
        n=st.slider("Synthetic facilities",1000,20000,6000,500)
        seed=st.number_input("Random seed",value=42,step=1)
    else:
        uploaded=st.file_uploader("Upload portfolio CSV",type=["csv"])
        st.caption("Use data/portfolio_input_template.csv as the schema.")
    st.divider()
    workspace=st.radio("Workspace",["1 Executive Command Center","2 Risk Intelligence","3 Basel Engine","4 ICAAP Studio","5 Scenario Laboratory","6 Board Room","7 AI Risk Advisor","8 Transformation Office","9 Risk Data Lineage","10 Consulting Toolkit","11 Transformation Framework"],label_visibility="collapsed")
    st.divider(); st.caption("Synthetic / user-supplied data only. Demonstration mapping must be validated against applicable regulation.")

@st.cache_data
def load_synthetic(n,seed): return generate_portfolio(n=n,seed=seed)

if data_mode=="Synthetic portfolio":
    df=load_synthetic(n,int(seed))
else:
    if uploaded is None:
        st.info("Upload a CSV to begin. A template is included in the package.")
        st.stop()
    df,errors=validate_upload(uploaded.getvalue())
    if errors:
        for e in errors: st.error(e)
        st.stop()

base=capital_position(df)
sev_df=apply_stress(df,"Severe")
extra=max(sev_df.Expected_Loss.sum()-df.Expected_Loss.sum(),0)
severe=capital_position(sev_df,stress_loss=extra)
st.markdown(f'<div class="version-tag">Enterprise Edition V{APP_VERSION} • Transaction-level standardised approach</div>',unsafe_allow_html=True)
st.markdown(f'<div class="main-title">{APP_NAME}</div>',unsafe_allow_html=True)
st.markdown('<div class="subtitle">Basel III • Credit RWA • CAR • ICAAP • Stress Testing • Implementation</div>',unsafe_allow_html=True)
st.markdown(f'''<div class="status-ribbon">
<div class="ribbon-cell"><div class="ribbon-label">Programme</div><div class="ribbon-value">{PROGRAMME_NAME}</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Engine</div><div class="ribbon-value green">● Standardised</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Facilities</div><div class="ribbon-value">{len(df):,}</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Base CAR</div><div class="ribbon-value">{base['CAR']:.2%}</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Severe CAR</div><div class="ribbon-value amber">{severe['CAR']:.2%}</div></div>
</div>''',unsafe_allow_html=True)

wid=workspace.split()[0]
{"1":executive_command_center,"2":risk_intelligence,"3":basel_engine,"4":icaap_studio,"5":scenario_laboratory,"6":board_room,"7":lambda _df: ai_risk_advisor(),"8":lambda _df: transformation_office(),"9":lambda _df: data_lineage(),"10":lambda _df: consulting_toolkit(),"11":lambda _df: transformation_framework()}[wid](df)
st.markdown(f'<div class="footer">{APP_NAME} V{APP_VERSION} | {AUTHOR} | Mapping is simplified and for demonstration only</div>',unsafe_allow_html=True)
