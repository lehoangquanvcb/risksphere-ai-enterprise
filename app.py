from __future__ import annotations
import streamlit as st
from config.settings import APP_NAME, APP_VERSION, BANK_NAME, PROGRAMME_NAME, AUTHOR
from config.theme import CSS
from modules.data_model import generate_portfolio, capital_position, apply_stress
from modules.ui import executive_command_center,risk_intelligence,basel_engine,icaap_studio,scenario_laboratory,board_room,ai_risk_advisor,transformation_office,data_lineage,consulting_toolkit,transformation_framework

st.set_page_config(page_title=f"{APP_NAME} V{APP_VERSION}",layout="wide",page_icon="🧭")
st.markdown(f"<style>{CSS}</style>",unsafe_allow_html=True)

with st.sidebar:
    st.markdown(f"## {APP_NAME}")
    st.caption("Enterprise Risk Transformation Platform")
    st.markdown(f"**{BANK_NAME}**")
    st.caption("Synthetic portfolio for Basel III, ICAAP and stress-testing analytics.")
    n=st.slider("Synthetic loan records",1000,9000,4500,500)
    seed=st.number_input("Random seed",value=42,step=1)
    st.divider()
    st.caption("EXECUTIVE")
    workspace=st.radio("Workspace",["1 Executive Command Center","2 Risk Intelligence","3 Basel Engine","4 ICAAP Studio","5 Scenario Laboratory","6 Board Room","7 AI Risk Advisor","8 Transformation Office","9 Risk Data Lineage","10 Consulting Toolkit","11 Transformation Framework"],label_visibility="collapsed")
    st.divider(); st.caption("Synthetic data only • No confidential bank information • No interview-demo content.")

@st.cache_data
def load_data(n,seed): return generate_portfolio(n=n,seed=seed)

df=load_data(n,seed); cap=capital_position(df); severe=capital_position(apply_stress(df,"Severe"))
st.markdown(f'<div class="version-tag">Enterprise Edition V{APP_VERSION} • Re-architected</div>',unsafe_allow_html=True)
st.markdown(f'<div class="main-title">{APP_NAME}</div>',unsafe_allow_html=True)
st.markdown('<div class="subtitle">Basel III • ICAAP • Stress Testing • Credit Risk • Transformation Delivery</div>',unsafe_allow_html=True)
st.markdown(f'''<div class="status-ribbon">
<div class="ribbon-cell"><div class="ribbon-label">Programme</div><div class="ribbon-value">{PROGRAMME_NAME}</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Status</div><div class="ribbon-value green">● On track</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Current phase</div><div class="ribbon-value">Build & UAT</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Current CAR</div><div class="ribbon-value">{cap['CAR']:.2%}</div></div>
<div class="ribbon-cell"><div class="ribbon-label">Severe CAR</div><div class="ribbon-value amber">{severe['CAR']:.2%}</div></div>
</div>''',unsafe_allow_html=True)

wid=workspace.split()[0]
{"1":executive_command_center,"2":risk_intelligence,"3":basel_engine,"4":icaap_studio,"5":scenario_laboratory,"6":board_room,"7":lambda _df: ai_risk_advisor(),"8":lambda _df: transformation_office(),"9":lambda _df: data_lineage(),"10":lambda _df: consulting_toolkit(),"11":lambda _df: transformation_framework()}[wid](df)
st.markdown(f'<div class="footer">{APP_NAME} V{APP_VERSION} | {AUTHOR} | Synthetic data only</div>',unsafe_allow_html=True)
