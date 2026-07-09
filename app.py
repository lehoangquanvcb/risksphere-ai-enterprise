import streamlit as st
from modules.data_model import generate_portfolio
from modules.ui import (
    executive_command_center, risk_intelligence, basel_engine, icaap_studio,
    scenario_laboratory, board_room, ai_consulting_assistant, project_office,
    data_lineage, consulting_toolkit, methodology
)

st.set_page_config(page_title="RiskSphere AI Enterprise Edition", layout="wide", page_icon="🧭")

st.markdown("""
<style>
:root {--navy:#071D33; --teal:#00A6A6; --slate:#52616B; --soft:#F4F7FA; --gold:#C9A227;}
.block-container {padding-top: .8rem; padding-bottom: 1.5rem; max-width: 1480px;}
.main-title {font-size: 2.4rem; font-weight: 900; margin-bottom: 0.05rem; color: var(--navy); letter-spacing: -0.04em;}
.subtitle {font-size: 1.02rem; color: var(--slate); margin-bottom: 1rem;}
.hero {border: 1px solid #d8dee4; border-left: 8px solid var(--teal); border-radius: 18px; padding: 18px 22px; background: linear-gradient(90deg,#ffffff 0%,#f4fbfc 100%); margin-bottom: 1rem;}
.workspace {font-size:.78rem; font-weight:800; letter-spacing:.08em; color:#00A6A6; text-transform:uppercase;}
.footer {font-size:.82rem; color:#6b7280; border-top:1px solid #e5e7eb; padding-top:10px; margin-top:25px;}
[data-testid="stMetricValue"] {font-weight:900; color:#071D33;}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="workspace">Enterprise Edition V3</div>', unsafe_allow_html=True)
st.markdown('<div class="main-title">RiskSphere AI</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">Enterprise Risk Transformation Platform • Basel III • ICAAP • Stress Testing • Credit Risk • AI Consulting</div>', unsafe_allow_html=True)
st.markdown('<div class="hero"><b>Purpose:</b> simulate a Big4-style Basel III Credit Risk Transformation platform using coherent synthetic banking data, risk calculation logic, scenario laboratory, project office, board reporting and offline AI consulting agents.</div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Platform Controls")
    st.markdown("**ABC Commercial Bank**")
    st.caption("Synthetic demo bank: 650,000 bn VND assets, diversified credit portfolio, Basel III transformation case.")
    n = st.slider("Synthetic loan records", 1000, 9000, 4500, 500)
    seed = st.number_input("Random seed", value=42, step=1)
    st.divider()
    workspace = st.radio("Workspace", [
        "1 Executive Command Center",
        "2 Risk Intelligence",
        "3 Basel Engine",
        "4 ICAAP Studio",
        "5 Scenario Laboratory",
        "6 Board Room",
        "7 AI Consulting Assistant",
        "8 Digital Project Office",
        "9 Risk Data Lineage",
        "10 Consulting Toolkit",
        "11 Methodology"
    ])
    st.divider()
    st.caption("All data are synthetic and designed only for interview / consulting portfolio demonstration.")

@st.cache_data
def load_data(n, seed):
    return generate_portfolio(n=n, seed=seed)

df = load_data(n, seed)

if workspace.startswith("1"): executive_command_center(df)
elif workspace.startswith("2"): risk_intelligence(df)
elif workspace.startswith("3"): basel_engine(df)
elif workspace.startswith("4"): icaap_studio(df)
elif workspace.startswith("5"): scenario_laboratory(df)
elif workspace.startswith("6"): board_room(df)
elif workspace.startswith("7"): ai_consulting_assistant()
elif workspace.startswith("8"): project_office()
elif workspace.startswith("9"): data_lineage()
elif workspace.startswith("10"): consulting_toolkit()
elif workspace.startswith("11"): methodology()

st.markdown('<div class="footer">RiskSphere AI Enterprise Edition V3 | Le Hoang Quan Risk Transformation Methodology | Synthetic data only</div>', unsafe_allow_html=True)
