CSS = r'''
:root {--navy:#071D33;--navy2:#0B2948;--teal:#00A6A6;--cyan:#19C3C3;--slate:#607080;--soft:#F4F7FA;--gold:#C9A227;--red:#D9534F;--green:#1B9E77;}
.block-container{padding-top:.65rem;padding-bottom:1.4rem;max-width:1500px;}
[data-testid="stAppViewContainer"]{background:linear-gradient(180deg,#F6F9FC 0%,#FFFFFF 55%);}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#071D33 0%,#0B2948 100%);}
[data-testid="stSidebar"] *{color:#F5F8FB;}
[data-testid="stMetric"]{background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;padding:14px 16px;box-shadow:0 5px 14px rgba(7,29,51,.05);}
[data-testid="stMetricValue"]{font-weight:900;color:var(--navy);letter-spacing:-.03em;}
[data-testid="stMetricLabel"]{font-weight:700;color:#52616B;}
.main-title{font-size:2.55rem;font-weight:900;margin:0;color:var(--navy);letter-spacing:-.045em;line-height:1.05;}
.subtitle{font-size:1rem;color:var(--slate);margin:.28rem 0 .8rem 0;}
.version-tag{font-size:.75rem;font-weight:900;letter-spacing:.12em;color:var(--teal);text-transform:uppercase;margin-bottom:.2rem;}
.status-ribbon{display:grid;grid-template-columns:1.35fr .8fr 1fr .8fr .8fr;gap:0;background:linear-gradient(90deg,#071D33 0%,#0B2948 70%,#0E3A5F 100%);color:white;border-radius:16px;overflow:hidden;margin:.25rem 0 1.1rem 0;box-shadow:0 8px 24px rgba(7,29,51,.15);}
.ribbon-cell{padding:14px 18px;border-right:1px solid rgba(255,255,255,.14);min-height:74px;}.ribbon-cell:last-child{border-right:0;}
.ribbon-label{font-size:.69rem;text-transform:uppercase;letter-spacing:.08em;opacity:.72;font-weight:800;}.ribbon-value{font-size:1.02rem;font-weight:900;margin-top:5px;}.green{color:#70E1B1}.amber{color:#FFD166}
.pill{display:inline-block;padding:4px 9px;border-radius:999px;background:#E8F8F7;color:#087F7F;font-weight:800;font-size:.75rem;margin-right:5px;}
.footer{font-size:.8rem;color:#6b7280;border-top:1px solid #e5e7eb;padding-top:10px;margin-top:25px;}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:800;border:1px solid #0B2948;}
@media(max-width:900px){.status-ribbon{grid-template-columns:1fr 1fr}.ribbon-cell{min-height:66px}.main-title{font-size:2rem}}
'''
