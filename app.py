# -*- coding: utf-8 -*-
"""
app.py  -  PRJ-195  Low-Cost Desalination Screening Tool
Run:  streamlit run app.py

PRJ-195 | CSE7102 Mini Project | Presidency University, Bangalore
Team   : Yashaswini R, Shrusti B and Bhagyashree
Guide  : Dr. Jayavadivel Ravi, Associate Professor

NOTE: All cost and energy figures are model estimates based on published
literature ranges. They are NOT measured values and must not be used for
plant design or investment decisions.
"""

import io
import json
import os
import math
from dataclasses import replace

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import desal_model as dm

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PRJ-195 | Low-Cost Desalination Screening Tool",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL CSS  — high-contrast, navy/blue/white academic theme
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Roboto:wght@400;500;700&display=swap');

html, body, [class*="css"], .stMarkdown, p, li, td, th, label,
.stTextInput, .stNumberInput, .stSelectbox, .stSlider {
    font-family: 'Inter', 'Roboto', sans-serif !important;
    color: #12304A !important;
}

/* ── App background: clean white ── */
.stApp { background: #F4F8FC !important; }
.main .block-container { padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1300px; }

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background: #12304A !important;
    border-right: 3px solid #176B9A;
}
[data-testid="stSidebar"] * { color: #E8F0F7 !important; }
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 { color: #FFFFFF !important; font-weight: 700 !important; }
[data-testid="stSidebar"] .stMarkdown p { color: #C5D8E8 !important; font-size: 0.85rem; }
[data-testid="stSidebar"] label { color: #C5D8E8 !important; font-size: 0.84rem !important; font-weight: 500 !important; }
[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] { background:#1A4A6B !important; border-color:#2E6A96 !important; }
[data-testid="stSidebar"] .stSelectbox div[data-baseweb="select"] * { color:#FFFFFF !important; }
[data-testid="stSidebar"] .stNumberInput input { background:#1A4A6B !important; color:#FFFFFF !important; border-color:#2E6A96 !important; }
[data-testid="stSidebar"] .stSlider .st-emotion-cache-1dx1gwv { background:#2E6A96 !important; }
[data-testid="stSidebar"] hr { border-color: #2E6A96 !important; }
[data-testid="stSidebar"] small { color:#A8C4DC !important; }
[data-testid="stSidebar"] .stExpander { background:#1A4A6B !important; border-color:#2E6A96 !important; }
[data-testid="stSidebar"] .stExpander summary { color:#E8F0F7 !important; }
[data-testid="stSidebar"] .stCheckbox label { color:#C5D8E8 !important; }

/* ── TABS ── */
.stTabs [data-baseweb="tab-list"] {
    background: #FFFFFF;
    border-radius: 10px;
    padding: 5px 6px;
    gap: 4px;
    box-shadow: 0 2px 10px rgba(18,48,74,0.12);
    border: 1px solid #D0E4F0;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 7px;
    color: #12304A !important;
    font-weight: 600;
    font-size: 0.84rem;
    padding: 8px 16px;
    background: transparent;
}
.stTabs [data-baseweb="tab"]:hover { background: #E8F4FB; }
.stTabs [aria-selected="true"] {
    background: #176B9A !important;
    color: #FFFFFF !important;
}

/* ── HEADINGS ── */
h1 { color: #12304A !important; font-weight: 800 !important; }
h2 { color: #12304A !important; font-weight: 700 !important; border-bottom: 2px solid #D0E4F0; padding-bottom: 6px; }
h3 { color: #176B9A !important; font-weight: 700 !important; }
h4 { color: #12304A !important; font-weight: 600 !important; }

/* ── CARDS ── */
.card {
    background: #FFFFFF;
    border-radius: 10px;
    padding: 1.4rem 1.6rem;
    box-shadow: 0 2px 12px rgba(18,48,74,0.09);
    border: 1px solid #D0E4F0;
    margin-bottom: 1.1rem;
}
.card-blue  { border-left: 5px solid #176B9A; }
.card-teal  { border-left: 5px solid #087F70; }
.card-navy  { border-left: 5px solid #12304A; }
.card-amber { border-left: 5px solid #B45309; }
.card h4 { margin-top: 0; margin-bottom: 0.6rem; color: #12304A; }
.card p, .card li, .card td, .card th { color: #12304A; }

/* ── METRIC BOXES ── */
.metric-row { display:flex; gap:12px; margin-bottom:1rem; flex-wrap:wrap; }
.metric-box {
    background:#FFFFFF;
    border-radius:10px;
    padding:1rem 1.2rem;
    box-shadow: 0 2px 10px rgba(18,48,74,0.09);
    border: 1px solid #D0E4F0;
    flex: 1;
    min-width: 150px;
    text-align: center;
}
.metric-box .metric-label { font-size:0.78rem; font-weight:600; color:#176B9A; text-transform:uppercase; letter-spacing:0.04em; margin-bottom:4px; }
.metric-box .metric-value { font-size:1.6rem; font-weight:800; color:#12304A; line-height:1.1; }
.metric-box .metric-sub   { font-size:0.78rem; color:#4A6B85; margin-top:3px; }
.metric-box.best  { border-top: 4px solid #087F70; }
.metric-box.info  { border-top: 4px solid #176B9A; }
.metric-box.warn  { border-top: 4px solid #B45309; }

/* ── ALERT BOXES ── */
.alert-info {
    background:#EBF5FB; border:1px solid #93C9E0; border-radius:8px;
    padding:0.75rem 1rem; color:#0A3D5C; font-size:0.88rem; margin:0.5rem 0;
}
.alert-warn {
    background:#FEF9EC; border:1px solid #FBBF24; border-radius:8px;
    padding:0.75rem 1rem; color:#7C4A00; font-size:0.88rem; margin:0.5rem 0;
}
.alert-success {
    background:#EAFAF1; border:1px solid #34C571; border-radius:8px;
    padding:0.75rem 1rem; color:#0A5C2D; font-size:0.88rem; margin:0.5rem 0;
}
.alert-error {
    background:#FEF0F0; border:1px solid #F87171; border-radius:8px;
    padding:0.75rem 1rem; color:#7C0A0A; font-size:0.88rem; margin:0.5rem 0;
}

/* ── HERO ── */
.hero {
    background: linear-gradient(120deg, #12304A 0%, #176B9A 60%, #087F70 100%);
    border-radius: 12px;
    padding: 1.8rem 2.4rem;
    margin-bottom: 1.4rem;
    box-shadow: 0 6px 24px rgba(18,48,74,0.22);
}
.hero h1 { color: #FFFFFF !important; font-size: 1.75rem !important; margin: 0 0 4px 0 !important; border: none !important; }
.hero p  { color: #C5D8E8 !important; font-size: 0.9rem; margin: 0; line-height: 1.6; }
.hero .badge-hero {
    display:inline-block; background:rgba(255,255,255,0.15);
    border:1px solid rgba(255,255,255,0.3); border-radius:20px;
    padding:3px 12px; font-size:0.78rem; color:#FFFFFF; margin:6px 4px 0 0;
}

/* ── SECTION DIVIDER ── */
.section-title {
    font-size: 1.15rem; font-weight: 700; color: #12304A;
    border-left: 4px solid #176B9A; padding-left: 10px;
    margin: 1.4rem 0 0.8rem 0;
}

/* ── TABLES ── */
.stDataFrame { border-radius: 8px; overflow: hidden; }
thead tr th { background: #12304A !important; color: #FFFFFF !important; font-weight: 600; }
tbody tr:nth-child(even) td { background: #F4F8FC; }
tbody tr td { color: #12304A !important; }

/* ── BUTTONS ── */
.stButton > button {
    background: #176B9A; color: #FFFFFF; border: none;
    border-radius: 8px; padding: 10px 24px;
    font-weight: 600; font-size: 0.9rem;
    box-shadow: 0 2px 8px rgba(23,107,154,0.28);
    transition: all 0.2s;
}
.stButton > button:hover { background: #12304A; transform: translateY(-1px); }
.btn-teal > button { background: #087F70 !important; }
.btn-teal > button:hover { background: #065E52 !important; }
.btn-reset > button { background: #6B7280 !important; }
.btn-reset > button:hover { background: #374151 !important; }

/* ── EXPANDER ── */
.stExpander { border: 1px solid #D0E4F0 !important; border-radius: 8px !important; }
.stExpander summary { color: #176B9A !important; font-weight: 600; }

/* ── CAPTION / SMALL TEXT ── */
.stCaption, caption { color: #4A6B85 !important; font-size: 0.82rem; }

/* ── FOOTER ── */
.footer {
    text-align:center; padding:1.5rem 0 0.5rem;
    border-top: 2px solid #D0E4F0; margin-top: 2rem;
    font-size: 0.8rem; color: #4A6B85;
}

/* ── DISCLAIMER BOX ── */
.disclaimer {
    background: #FEF9EC; border: 1px solid #FBBF24; border-radius: 8px;
    padding: 0.7rem 1rem; font-size: 0.82rem; color: #7C4A00;
    margin: 0.6rem 0;
}

/* ── FORMULA BOX ── */
.formula-box {
    background: #EBF5FB; border: 1px solid #93C9E0;
    border-radius: 8px; padding: 0.8rem 1.2rem;
    font-family: 'Courier New', monospace; font-size: 0.9rem;
    color: #0A3D5C; margin: 0.5rem 0;
}

/* ── TAG BADGE ── */
.tag { display:inline-block; padding:2px 10px; border-radius:20px; font-size:0.76rem; font-weight:600; margin:2px; }
.tag-blue  { background:#DBEAFE; color:#1E3A8A; }
.tag-green { background:#D1FAE5; color:#065F46; }
.tag-red   { background:#FEE2E2; color:#991B1B; }
.tag-amber { background:#FEF3C7; color:#92400E; }
.tag-teal  { background:#CCFBF1; color:#134E4A; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────
TECH_COLORS = {
    "RO":    "#1F6FB2",
    "PVRO":  "#D97706",
    "ED":    "#087F70",
    "LTTD":  "#7B4FA3",
    "STILL": "#64748B",
}
TECH_LABELS = {
    "RO":    "Reverse Osmosis (Grid/Diesel)",
    "PVRO":  "Solar PV-RO",
    "ED":    "Electrodialysis",
    "LTTD":  "Low-Temp Thermal Desalination (LTTD)",
    "STILL": "Basin Solar Still",
}
PLOTLY_LAYOUT = dict(
    plot_bgcolor="#FFFFFF",
    paper_bgcolor="#FFFFFF",
    font=dict(family="Inter, Roboto, sans-serif", color="#12304A", size=13),
    title_font=dict(size=15, color="#12304A", family="Inter"),
    legend=dict(bgcolor="#F4F8FC", bordercolor="#D0E4F0", borderwidth=1,
                font=dict(color="#12304A", size=12)),
    xaxis=dict(gridcolor="#E8F0F6", linecolor="#C5D8E8", tickfont=dict(color="#12304A")),
    yaxis=dict(gridcolor="#E8F0F6", linecolor="#C5D8E8", tickfont=dict(color="#12304A")),
    margin=dict(l=60, r=30, t=55, b=55),
)

PRESET_VALS = {
    "S1 - Lakshadweep island community (100 m3/d)":  dict(tds=35000, ph=8.1, temp=28.0, demand=100.0, site="island", power="diesel", psh=5.5, land=5000.0),
    "S2 - Small island hamlet (10 m3/d)":             dict(tds=35000, ph=8.1, temp=28.0, demand=10.0,  site="island", power="diesel", psh=5.5, land=1000.0),
    "S3 - Inland brackish borewell (2500 mg/L)":      dict(tds=2500,  ph=7.6, temp=27.0, demand=20.0,  site="inland", power="grid",   psh=5.0, land=2000.0),
    "S4 - Inland high-salinity well (8000 mg/L)":     dict(tds=8000,  ph=7.4, temp=27.0, demand=20.0,  site="inland", power="grid",   psh=5.0, land=2000.0),
    "S5 - Off-grid inland village (no power)":         dict(tds=4000,  ph=7.5, temp=27.0, demand=5.0,   site="inland", power="none",   psh=5.5, land=1000.0),
    "S6 - Single household (30 L/d)":                 dict(tds=3000,  ph=7.5, temp=27.0, demand=0.03,  site="inland", power="none",   psh=5.5, land=60.0),
}
DEFAULT_PV = dict(tds=35000, ph=8.1, temp=28.0, demand=100.0, site="island", power="diesel", psh=5.5, land=5000.0)

# ─────────────────────────────────────────────────────────────────────────────
# SESSION STATE  (persist inputs across reruns)
# ─────────────────────────────────────────────────────────────────────────────
def _init_state():
    if "inputs" not in st.session_state:
        st.session_state.inputs = DEFAULT_PV.copy()
    if "last_preset" not in st.session_state:
        st.session_state.last_preset = "Custom"
    if "wc" not in st.session_state:
        st.session_state.wc = 0.40
    if "we" not in st.session_state:
        st.session_state.we = 0.20
    if "wo" not in st.session_state:
        st.session_state.wo = 0.20
    if "wg" not in st.session_state:
        st.session_state.wg = 0.20
    if "custom_tariff_on" not in st.session_state:
        st.session_state.custom_tariff_on = False
    if "custom_tariff" not in st.session_state:
        st.session_state.custom_tariff = 20.0

_init_state()

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## Site Parameters")
    st.markdown("---")

    st.markdown("### Scenario Presets")
    preset_options = ["Custom"] + list(PRESET_VALS.keys())
    chosen_preset = st.selectbox("Load a preset", preset_options, key="preset_sel")

    # When preset changes, update session state
    if chosen_preset != "Custom" and chosen_preset != st.session_state.last_preset:
        st.session_state.inputs = PRESET_VALS[chosen_preset].copy()
        st.session_state.last_preset = chosen_preset

    st.markdown("---")
    st.markdown("### Water Quality")
    inp = st.session_state.inputs

    tds = st.number_input(
        "Feed TDS (mg/L)", 100, 45000, int(inp["tds"]), step=500,
        help="Total Dissolved Solids in the raw water. Seawater ~ 35,000 mg/L; brackish ~ 1,000-10,000 mg/L.",
        key="tds_inp"
    )
    ph = st.number_input(
        "pH", 4.0, 10.0, float(inp["ph"]), 0.1,
        help="pH of the feed water. IS 10500 drinking water range: 6.5-8.5.",
        key="ph_inp"
    )
    temp = st.number_input(
        "Temperature (deg C)", 10.0, 40.0, float(inp["temp"]), 0.5,
        help="Feed water temperature. Higher temperature slightly reduces RO efficiency.",
        key="temp_inp"
    )

    # Salinity indicator
    if tds >= 15000:
        s_label, s_col = "Seawater", "#991B1B"
    elif tds >= 2000:
        s_label, s_col = "Brackish", "#92400E"
    elif tds >= 500:
        s_label, s_col = "Slightly Saline", "#1E3A8A"
    else:
        s_label, s_col = "Fresh - no treatment needed", "#065F46"
    st.markdown(
        f"<div style='background:{s_col}22;border-left:3px solid {s_col};"
        f"border-radius:5px;padding:5px 10px;font-size:0.82rem;"
        f"font-weight:600;color:{s_col};margin-top:4px;'>Water type: {s_label}</div>",
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("### Site & Power")
    site_type = st.selectbox(
        "Site type", ["island", "inland"],
        index=0 if inp["site"] == "island" else 1,
        help="Island = access to deep cold seawater (enables LTTD). Inland = no seawater access.",
        key="site_inp"
    )
    demand = st.number_input(
        "Water demand (m3/day)", 0.01, 5000.0, float(inp["demand"]), 5.0,
        help="Daily potable water requirement.",
        key="demand_inp"
    )
    power = st.selectbox(
        "Power source", ["diesel", "grid", "none"],
        index=["diesel", "grid", "none"].index(inp["power"]),
        help="'none' means fully off-grid. Only solar-based options will be viable.",
        key="power_inp"
    )
    psh = st.slider(
        "Peak Sun Hours (h/day)", 3.0, 7.0, float(inp["psh"]), 0.1,
        help="Avg peak sun hours at the site. Lakshadweep approx 5.5 h/day.",
        key="psh_inp"
    )
    land = st.number_input(
        "Land for solar / stills (m2)", 10.0, 100000.0, float(inp["land"]), 100.0,
        help="Area available for PV panels or solar stills.",
        key="land_inp"
    )

    with st.expander("Custom electricity tariff"):
        use_ct = st.checkbox("Override default tariff", value=st.session_state.custom_tariff_on)
        if use_ct:
            ct = st.number_input(
                "Tariff (INR/kWh)", 0.0, 50.0,
                float(st.session_state.custom_tariff), 0.5, key="tariff_val"
            )
            st.session_state.custom_tariff = ct
        st.session_state.custom_tariff_on = use_ct
    custom_tariff = st.session_state.custom_tariff if use_ct else None

    st.markdown("---")
    st.markdown("### Ranking Weights")
    st.caption("Adjust how much each factor matters.")
    wc = st.slider("Cost weight",        0.0, 1.0, st.session_state.wc, 0.05, key="wc_sl")
    we = st.slider("Energy weight",      0.0, 1.0, st.session_state.we, 0.05, key="we_sl")
    wo = st.slider("Ease of O&M weight", 0.0, 1.0, st.session_state.wo, 0.05, key="wo_sl")
    wg = st.slider("CO2 weight",         0.0, 1.0, st.session_state.wg, 0.05, key="wg_sl")
    st.session_state.wc = wc
    st.session_state.we = we
    st.session_state.wo = wo
    st.session_state.wg = wg

    st.markdown("---")
    # Buttons
    col_ab, col_rb = st.columns(2)
    with col_ab:
        analyze_clicked = st.button("Analyze", key="btn_analyze", use_container_width=True)
    with col_rb:
        reset_clicked = st.button("Reset", key="btn_reset", use_container_width=True)

    if reset_clicked:
        st.session_state.inputs = DEFAULT_PV.copy()
        st.session_state.last_preset = "Custom"
        st.session_state.wc = 0.40
        st.session_state.we = 0.20
        st.session_state.wo = 0.20
        st.session_state.wg = 0.20
        st.session_state.custom_tariff_on = False
        st.rerun()

    # Save current inputs to session state
    st.session_state.inputs = dict(
        tds=int(tds), ph=float(ph), temp=float(temp),
        demand=float(demand), site=site_type,
        power=power, psh=float(psh), land=float(land)
    )

# ─────────────────────────────────────────────────────────────────────────────
# COMPUTE RESULTS  (always live — Analyze button just acts as scroll anchor)
# ─────────────────────────────────────────────────────────────────────────────
if sum([wc, we, wo, wg]) == 0:
    wc = 0.4; we = 0.2; wo = 0.2; wg = 0.2

site = dm.Site(
    name="User site",
    tds=float(tds), ph=float(ph), temp=float(temp),
    demand=float(demand), site_type=site_type,
    power=power, tariff=custom_tariff,
    psh=float(psh), land_m2=float(land),
)
weights = dict(cost=wc, energy=we, om=wo, co2=wg)
result_df = dm.rank(dm.evaluate(site), weights)
feasible_df = result_df[result_df.feasible].copy()

# Pre-compute some derived values used across multiple tabs
ro_design = dm.ro_design(site)
osm_p = dm.osmotic_pressure_bar(tds)

# ─────────────────────────────────────────────────────────────────────────────
# HELPER: standard plotly layout apply
# ─────────────────────────────────────────────────────────────────────────────
def apply_layout(fig, title="", height=380, legend_bottom=False):
    kw = dict(**PLOTLY_LAYOUT, height=height)
    kw["title"] = dict(text=title, font=dict(size=15, color="#12304A"), x=0)
    if legend_bottom:
        kw["legend"] = dict(
            orientation="h", y=-0.22, x=0,
            bgcolor="#F4F8FC", bordercolor="#D0E4F0", borderwidth=1,
            font=dict(color="#12304A", size=11)
        )
    fig.update_layout(**kw)
    fig.update_xaxes(linecolor="#C5D8E8", gridcolor="#E8F0F6",
                     tickfont=dict(color="#12304A", size=12),
                     title_font=dict(color="#12304A", size=13))
    fig.update_yaxes(linecolor="#C5D8E8", gridcolor="#E8F0F6",
                     tickfont=dict(color="#12304A", size=12),
                     title_font=dict(color="#12304A", size=13))
    return fig

# ─────────────────────────────────────────────────────────────────────────────
# HELPER: CSV download button
# ─────────────────────────────────────────────────────────────────────────────
def download_csv(df, label="Download as CSV", filename="results.csv"):
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(label=label, data=csv, file_name=filename, mime="text/csv")

# ─────────────────────────────────────────────────────────────────────────────
# HERO HEADER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>Low-Cost Desalination Technology for Lakshadweep and Inland Saline Water Sources</h1>
  <p>
    <span class="badge-hero">PRJ-195</span>
    <span class="badge-hero">CSE7102 Mini Project</span>
    <span class="badge-hero">Presidency University, Bangalore</span>
    <span class="badge-hero">Decision-Support Screening Tool</span>
  </p>
  <p style="margin-top:8px;color:#C5D8E8;font-size:0.88rem;">
    A software-based engineering decision-support tool for identifying the most suitable
    low-cost desalination technology for island and inland saline water sources in India.
  </p>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# PRE-PROCESSING ALERTS
# ─────────────────────────────────────────────────────────────────────────────
a1, a2 = st.columns(2)
with a1:
    if tds < dm.BIS_ACCEPTABLE_TDS:
        st.markdown(f'<div class="alert-success">Feed TDS ({tds} mg/L) is already within the BIS acceptable limit of 500 mg/L. No desalination is required.</div>', unsafe_allow_html=True)
    elif tds < 1000:
        st.markdown(f'<div class="alert-info">Feed TDS ({tds} mg/L) is slightly above the BIS limit. Even simple filtration may help reduce it.</div>', unsafe_allow_html=True)
with a2:
    if not (6.5 <= ph <= 8.5):
        st.markdown(f'<div class="alert-warn">Feed pH ({ph:.1f}) is outside IS 10500 range (6.5-8.5). Pre-treatment for pH correction will be needed before or after desalination.</div>', unsafe_allow_html=True)
    if temp > 35:
        st.markdown('<div class="alert-warn">High feed temperature (&gt;35 deg C) may reduce RO membrane life and permeate quality.</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SUMMARY METRICS
# ─────────────────────────────────────────────────────────────────────────────
st.markdown('<div class="section-title">Quick Summary</div>', unsafe_allow_html=True)
mc1, mc2, mc3, mc4, mc5 = st.columns(5)
if len(feasible_df) > 0:
    best = feasible_df.iloc[0]
    mc1.metric("Recommended Technology", best["name"].replace("(", "").replace(")", "").strip())
    mc2.metric("Cost of Water (INR/m3)", f"Rs {best.lcow:,.0f}")
    mc3.metric("Specific Energy (kWh/m3)", f"{best.sec:.2f}")
    mc4.metric("CO2 Intensity (kg/m3)", f"{best.co2:.2f}")
    mc5.metric("Product TDS (mg/L)", f"{best.product_tds:.0f}")
else:
    st.markdown('<div class="alert-error">No technology satisfies the constraints for these inputs. Try adjusting TDS, power source or available land.</div>', unsafe_allow_html=True)

st.markdown("---")

# ─────────────────────────────────────────────────────────────────────────────
# TABS
# ─────────────────────────────────────────────────────────────────────────────
TAB_NAMES = [
    "1. Project Overview",
    "2. Water Quality",
    "3. Analysis",
    "4. All Scenarios",
    "5. Results & Recommendation",
    "6. Data Sources & Methodology",
    "7. Faculty Presentation",
]
tabs = st.tabs(TAB_NAMES)

# ═══════════════════════════════════════════════════════════════════════════════
# TAB 1 — PROJECT OVERVIEW
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[0]:
    st.markdown("## Project Overview")
    st.markdown('<div class="disclaimer">All cost and energy figures are estimates derived from published literature ranges. They are not experimentally validated. Use as a screening aid only.</div>', unsafe_allow_html=True)

    c1, c2 = st.columns([3, 2])
    with c1:
        st.markdown('<div class="card card-blue">', unsafe_allow_html=True)
        st.markdown("""#### Problem Statement
Lakshadweep has no natural freshwater beyond a thin, easily-contaminated groundwater lens.
Large parts of inland India sit on saline groundwater far exceeding safe drinking limits.
Desalination is the only viable solution, but conventional technologies are expensive and
energy-intensive for small, remote communities.

This project evaluates five low-cost desalination technologies and builds a software tool
to identify the most suitable option for a given site — based on water quality, demand,
power availability and cost.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card card-navy">', unsafe_allow_html=True)
        st.markdown("""#### Objectives
1. Review recent literature on low-cost and renewable-powered desalination.
2. Build a Python model estimating energy, cost and emissions for five technologies.
3. Filter and rank technologies against the Indian drinking-water standard IS 10500:2012.
4. Present results in an interactive dashboard.
5. Test the model on representative island and inland scenarios.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="card card-teal">', unsafe_allow_html=True)
        st.markdown("#### Technologies Compared")
        techs = [
            ("RO", "Reverse Osmosis", "Any salinity, reliable power"),
            ("PV-RO", "Solar PV-RO", "Off-grid, good solar resource"),
            ("ED", "Electrodialysis", "Brackish water, TDS <= 10,000 mg/L"),
            ("LTTD", "Low-Temp Thermal", "Lakshadweep islands only"),
            ("Still", "Basin Solar Still", "Household scale only"),
        ]
        for abbr, name, note in techs:
            st.markdown(f"**{abbr}** — {name}  \n<small style='color:#4A6B85'>{note}</small>", unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="card card-amber">', unsafe_allow_html=True)
        st.markdown("#### Target Regions")
        st.markdown("""
**Lakshadweep Islands** — Coral islands with no natural freshwater; totally dependent on desalination.

**Inland Saline Groundwater** — States including Rajasthan, Gujarat, AP and Telangana where borewells produce high-TDS water unfit to drink.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    # Architecture
    st.markdown('<div class="section-title">System Architecture</div>', unsafe_allow_html=True)
    arc_path = os.path.join("results", "fig_architecture.png")
    if os.path.exists(arc_path):
        st.image(arc_path, caption="Fig. 1 – Processing pipeline of the decision-support tool", use_container_width=True)
    else:
        st.markdown('<div class="card card-blue">', unsafe_allow_html=True)
        st.markdown("""
**Pipeline:**  
Input (TDS, pH, temp, demand, site) → Validation & pre-processing → Technology screening (feasibility filters) → Performance & cost model (SEC, LCOW, CO2) → Ranking & Dashboard
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    # Quick results for current inputs
    st.markdown('<div class="section-title">Current Input — Quick Results</div>', unsafe_allow_html=True)
    if len(feasible_df) > 0:
        qcols = st.columns(min(len(feasible_df), 5))
        medals = ["1st", "2nd", "3rd", "4th", "5th"]
        for i, (_, row) in enumerate(feasible_df.iterrows()):
            if i >= 5:
                break
            tc = TECH_COLORS.get(row["tech"], "#176B9A")
            with qcols[i]:
                st.markdown(
                    f"<div style='background:#FFFFFF;border-radius:9px;padding:1rem;text-align:center;"
                    f"border-top:4px solid {tc};border:1px solid #D0E4F0;"
                    f"box-shadow:0 2px 8px rgba(18,48,74,0.08);'>"
                    f"<div style='font-size:0.75rem;font-weight:700;color:{tc};text-transform:uppercase;letter-spacing:0.05em;'>{medals[i]}</div>"
                    f"<div style='font-weight:700;color:#12304A;font-size:0.88rem;margin:6px 0;'>{TECH_LABELS.get(row['tech'], row['tech'])}</div>"
                    f"<div style='font-size:1.05rem;font-weight:800;color:#12304A;'>Rs {row.lcow:,.0f}/m3</div>"
                    f"<div style='font-size:0.8rem;color:#4A6B85;margin-top:3px;'>{row.sec:.2f} kWh/m3</div>"
                    f"<div style='font-size:0.78rem;color:#4A6B85;'>Product TDS: {row.product_tds:.0f} mg/L</div>"
                    f"</div>",
                    unsafe_allow_html=True
                )
    else:
        st.markdown('<div class="alert-error">No feasible technology for current inputs. Adjust parameters in the sidebar.</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 2 — WATER QUALITY
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[1]:
    st.markdown("## Water Quality Analysis")

    ci1, ci2 = st.columns([1, 1])

    with ci1:
        st.markdown('<div class="section-title">Input Parameters</div>', unsafe_allow_html=True)
        input_table = pd.DataFrame({
            "Parameter": ["TDS (mg/L)", "pH", "Temperature (deg C)", "Demand (m3/day)",
                          "Site Type", "Power Source", "Peak Sun Hours", "Available Land (m2)"],
            "Value": [f"{tds:,}", f"{ph:.1f}", f"{temp:.1f}", f"{demand:.2f}",
                      site_type.capitalize(), power.capitalize(),
                      f"{psh:.1f}", f"{land:,.0f}"],
            "Status": [
                "Within BIS limit" if tds <= 500 else ("High — seawater" if tds >= 15000 else "Requires treatment"),
                "OK" if 6.5 <= ph <= 8.5 else "Outside IS 10500 range",
                "OK" if 15 <= temp <= 35 else "Check — may affect membrane",
                "OK", site_type.capitalize(),
                {"diesel": "Reliable", "grid": "Reliable", "none": "Off-grid only"}[power],
                "Good" if psh >= 4.5 else "Low — solar less viable",
                "OK" if land >= 100 else "Limited",
            ],
        })
        st.dataframe(input_table, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-title">TDS Classification (IS 10500)</div>', unsafe_allow_html=True)
        tds_class_df = pd.DataFrame({
            "Category":        ["Fresh Water",  "Slightly Saline",  "Brackish",          "Saline",              "Seawater"],
            "TDS Range (mg/L)":["< 500",        "500 - 1,000",      "1,000 - 10,000",    "10,000 - 25,000",     "> 25,000"],
            "Your Source":     [
                "Yes" if tds < 500 else "",
                "Yes" if 500 <= tds < 1000 else "",
                "Yes" if 1000 <= tds < 10000 else "",
                "Yes" if 10000 <= tds < 25000 else "",
                "Yes" if tds >= 25000 else "",
            ],
        })
        st.dataframe(tds_class_df, use_container_width=True, hide_index=True)

        st.markdown('<div class="section-title">Computed Feed Properties</div>', unsafe_allow_html=True)
        props = {
            "Osmotic Pressure": f"{osm_p:.1f} bar",
            "RO Operating Pressure (est.)": f"{ro_design['P']:.1f} bar",
            "RO Recovery Ratio": f"{ro_design['r']*100:.0f}%",
            "RO Salt Rejection": f"{ro_design['rej']*100:.1f}%",
            "Expected RO Product TDS": f"{tds * (1 - ro_design['rej']):.1f} mg/L",
            "Water Classification": s_label,
            "BIS Acceptable Limit": "500 mg/L",
            "BIS Permissible Limit": "2,000 mg/L",
        }
        for k, v in props.items():
            pa, pb = st.columns([2, 1])
            pa.markdown(f"**{k}**")
            pb.markdown(f"`{v}`")

    with ci2:
        # TDS Gauge
        st.markdown('<div class="section-title">Feed TDS Gauge</div>', unsafe_allow_html=True)
        fig_g = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=tds,
            title={"text": "Feed TDS (mg/L)", "font": {"size": 15, "color": "#12304A"}},
            delta={"reference": 500, "valueformat": ".0f", "suffix": " vs BIS 500 mg/L limit"},
            number={"suffix": " mg/L", "valueformat": ",.0f", "font": {"size": 24, "color": "#12304A"}},
            gauge={
                "axis": {"range": [0, 45000], "tickformat": ",.0f", "tickfont": {"color": "#12304A", "size": 11}},
                "bar": {"color": "#176B9A"},
                "bgcolor": "#F4F8FC",
                "borderwidth": 2,
                "bordercolor": "#D0E4F0",
                "steps": [
                    {"range": [0, 500],     "color": "#D1FAE5"},
                    {"range": [500, 1000],  "color": "#FEF3C7"},
                    {"range": [1000, 10000],"color": "#FED7AA"},
                    {"range": [10000, 25000],"color":"#FECACA"},
                    {"range": [25000, 45000],"color":"#FCA5A5"},
                ],
                "threshold": {"line": {"color": "#991B1B", "width": 3}, "thickness": 0.8, "value": 500},
            },
        ))
        fig_g.update_layout(
            height=280, margin=dict(l=20, r=20, t=50, b=20),
            paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
            font=dict(family="Inter, sans-serif", color="#12304A")
        )
        st.plotly_chart(fig_g, use_container_width=True)

    # Feed vs Product TDS comparison
    st.markdown('<div class="section-title">Feed vs Estimated Product TDS by Technology</div>', unsafe_allow_html=True)
    if len(feasible_df) > 0:
        fig_tds = go.Figure()
        fig_tds.add_trace(go.Bar(
            name="Feed TDS", x=feasible_df["name"],
            y=[tds] * len(feasible_df),
            marker_color="#94A3B8",
            text=[f"{tds:,.0f}" for _ in feasible_df["name"]],
            textposition="auto", textfont=dict(color="#12304A", size=12),
        ))
        fig_tds.add_trace(go.Bar(
            name="Product TDS",
            x=feasible_df["name"],
            y=feasible_df["product_tds"],
            marker_color=[TECH_COLORS.get(t, "#176B9A") for t in feasible_df["tech"]],
            text=[f"{v:.0f}" for v in feasible_df["product_tds"]],
            textposition="auto", textfont=dict(color="#FFFFFF", size=12),
        ))
        fig_tds.add_hline(
            y=500, line_dash="dash", line_color="#991B1B", line_width=2,
            annotation_text="BIS Acceptable Limit: 500 mg/L",
            annotation_font=dict(color="#991B1B", size=12),
            annotation_position="top right"
        )
        fig_tds = apply_layout(fig_tds, "Feed TDS vs Estimated Product TDS (mg/L)", height=400, legend_bottom=False)
        fig_tds.update_layout(barmode="group", xaxis_title="Technology", yaxis_title="TDS (mg/L)")
        st.plotly_chart(fig_tds, use_container_width=True)
        st.caption("All product TDS values must be <= 500 mg/L (BIS acceptable) to be listed as feasible. Note: IS 10500 permits up to 2,000 mg/L when no alternative exists.")
    else:
        st.markdown('<div class="alert-warn">No feasible technologies to compare. Adjust parameters.</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 3 — ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[2]:
    st.markdown("## Desalination Analysis — Current Inputs")

    if len(feasible_df) == 0:
        st.markdown('<div class="alert-error">No feasible technologies for the current inputs. Adjust parameters in the sidebar and the charts will update automatically.</div>', unsafe_allow_html=True)
    else:
        # Row 1: Energy and Cost
        rc1, rc2 = st.columns(2)
        with rc1:
            st.markdown('<div class="section-title">Specific Energy Consumption (kWh/m3)</div>', unsafe_allow_html=True)
            fig_e = go.Figure(go.Bar(
                x=feasible_df["name"], y=feasible_df["sec"],
                marker_color=[TECH_COLORS.get(t, "#176B9A") for t in feasible_df["tech"]],
                text=[f"{v:.2f}" for v in feasible_df["sec"]],
                textposition="outside", textfont=dict(color="#12304A", size=12),
            ))
            fig_e = apply_layout(fig_e, "Specific Energy Consumption (kWh/m3)", height=380)
            fig_e.update_layout(xaxis_title="Technology", yaxis_title="SEC (kWh/m3)")
            fig_e.update_yaxes(range=[0, feasible_df["sec"].max() * 1.25])
            st.plotly_chart(fig_e, use_container_width=True)

        with rc2:
            st.markdown('<div class="section-title">Levelised Cost of Water (INR/m3)</div>', unsafe_allow_html=True)
            fig_c = go.Figure(go.Bar(
                x=feasible_df["name"], y=feasible_df["lcow"],
                marker_color=[TECH_COLORS.get(t, "#176B9A") for t in feasible_df["tech"]],
                text=[f"Rs {v:.0f}" for v in feasible_df["lcow"]],
                textposition="outside", textfont=dict(color="#12304A", size=12),
            ))
            fig_c = apply_layout(fig_c, "Levelised Cost of Water — INR/m3", height=380)
            fig_c.update_layout(xaxis_title="Technology", yaxis_title="LCOW (INR/m3)")
            fig_c.update_yaxes(range=[0, feasible_df["lcow"].max() * 1.25])
            st.plotly_chart(fig_c, use_container_width=True)

        # Row 2: CO2 and Land
        rc3, rc4 = st.columns(2)
        with rc3:
            st.markdown('<div class="section-title">CO2 Intensity (kg CO2 / m3)</div>', unsafe_allow_html=True)
            fig_co2 = go.Figure(go.Bar(
                x=feasible_df["name"], y=feasible_df["co2"],
                marker_color=[TECH_COLORS.get(t, "#176B9A") for t in feasible_df["tech"]],
                text=[f"{v:.3f}" for v in feasible_df["co2"]],
                textposition="outside", textfont=dict(color="#12304A", size=12),
            ))
            fig_co2 = apply_layout(fig_co2, "CO2 Intensity (kg per m3 of product water)", height=350)
            fig_co2.update_layout(xaxis_title="Technology", yaxis_title="CO2 (kg/m3)")
            fig_co2.update_yaxes(range=[0, max(feasible_df["co2"].max() * 1.3, 0.1)])
            st.plotly_chart(fig_co2, use_container_width=True)
            st.caption("Grid emission factor: 0.71 kg CO2/kWh. Diesel: 0.90 kg CO2/kWh. Solar PV: 0 kg CO2/kWh. Source: CEA India 2021 / IPCC.")

        with rc4:
            st.markdown('<div class="section-title">Land Requirement (m2)</div>', unsafe_allow_html=True)
            land_df = feasible_df[feasible_df["land"] > 0]
            if len(land_df) > 0:
                fig_l = go.Figure(go.Bar(
                    x=land_df["name"], y=land_df["land"],
                    marker_color=[TECH_COLORS.get(t, "#176B9A") for t in land_df["tech"]],
                    text=[f"{v:,.0f} m2" for v in land_df["land"]],
                    textposition="outside", textfont=dict(color="#12304A", size=12),
                ))
                fig_l.add_hline(y=land, line_dash="dash", line_color="#991B1B", line_width=2,
                                annotation_text=f"Available: {land:,.0f} m2",
                                annotation_font=dict(color="#991B1B", size=12))
                fig_l = apply_layout(fig_l, "Land Required vs Available (m2)", height=350)
                fig_l.update_layout(xaxis_title="Technology", yaxis_title="Land (m2)")
                fig_l.update_yaxes(range=[0, max(land_df["land"].max() * 1.3, land * 1.3)])
                st.plotly_chart(fig_l, use_container_width=True)
            else:
                st.markdown('<div class="alert-info">No land-dependent technologies are feasible for these inputs.</div>', unsafe_allow_html=True)

        # Sensitivity: energy vs TDS
        st.markdown('<div class="section-title">Sensitivity: Specific Energy vs Feed TDS (Inland Water, Same Demand)</div>', unsafe_allow_html=True)
        tds_range = np.arange(500, 14001, 250)
        sec_ro_arr = [
            dm.ro_design(dm.Site(tds=float(t), demand=demand, site_type="inland", power="grid", temp=float(temp)))["sec"]
            for t in tds_range
        ]
        sec_ed_arr = [0.25 + 0.22 * (t / 1000.0 * 0.92) if t <= 10000 else np.nan for t in tds_range]

        fig_s = go.Figure()
        fig_s.add_trace(go.Scatter(
            x=tds_range / 1000, y=sec_ro_arr, name="Reverse Osmosis",
            line=dict(color=TECH_COLORS["RO"], width=3),
            mode="lines"
        ))
        fig_s.add_trace(go.Scatter(
            x=tds_range / 1000, y=sec_ed_arr, name="Electrodialysis",
            line=dict(color=TECH_COLORS["ED"], width=3),
            mode="lines"
        ))
        fig_s.add_vline(
            x=tds / 1000, line_dash="dot", line_color="#176B9A", line_width=2,
            annotation_text=f"Your TDS: {tds/1000:.1f} g/L",
            annotation_font=dict(color="#176B9A", size=12),
            annotation_position="top right"
        )
        LTTD_SEC = 4.0
        fig_s.add_hline(y=LTTD_SEC, line_dash="dashdot", line_color=TECH_COLORS["LTTD"],
                        annotation_text="LTTD (4 kWh/m3, island only)",
                        annotation_font=dict(color=TECH_COLORS["LTTD"], size=11))

        fig_s = apply_layout(fig_s,
            "Specific Energy vs Feed TDS — RO, ED and LTTD Comparison",
            height=420, legend_bottom=False
        )
        fig_s.update_layout(
            xaxis_title="Feed TDS (g/L)",
            yaxis_title="Specific Energy (kWh/m3)",
        )
        st.plotly_chart(fig_s, use_container_width=True)
        st.caption("Formula used: SEC_RO = 0.02778 x P x fT / eta x [1/r - e x (1-r)/r]. SEC_ED = 0.25 + 0.22 x (removed salt in g/L).")

        # Detailed data table
        st.markdown('<div class="section-title">Detailed Results Table (Feasible Technologies)</div>', unsafe_allow_html=True)
        disp = feasible_df[["name", "product_tds", "sec", "lcow", "co2", "land", "recovery", "score"]].copy()
        disp.columns = ["Technology", "Product TDS (mg/L)", "Energy (kWh/m3)",
                        "Cost (INR/m3)", "CO2 (kg/m3)", "Land (m2)", "Recovery", "Score (0-1)"]
        st.dataframe(disp.round(3), use_container_width=True, hide_index=True)

        # Download button
        download_csv(
            feasible_df[["name","product_tds","sec","lcow","co2","land","recovery","score"]].round(3),
            label="Download Analysis Results (CSV)",
            filename=f"desalination_analysis_tds{tds}_demand{demand}.csv"
        )


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 4 — ALL SCENARIOS
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[3]:
    st.markdown("## Technology Comparison — All Reference Scenarios")
    st.caption("These six scenarios represent typical use-cases for Lakshadweep and inland India. All cost and energy values are model estimates.")

    # Build combined table
    all_tables = []
    for s in dm.SCENARIOS:
        r = dm.rank(dm.evaluate(s), weights)
        r.insert(0, "scenario", s.name)
        all_tables.append(r)
    full_df = pd.concat(all_tables, ignore_index=True)

    sc_names_short = [s.name.split(" ", 1)[0] for s in dm.SCENARIOS]
    sc_names_full  = [s.name for s in dm.SCENARIOS]

    # LCOW grouped bar
    st.markdown('<div class="section-title">Cost of Water by Scenario and Technology (INR/m3)</div>', unsafe_allow_html=True)
    fig_lcow = go.Figure()
    for tech in ["RO", "PVRO", "ED", "LTTD", "STILL"]:
        vals = []
        for s in dm.SCENARIOS:
            r = dm.evaluate(s)
            rt = r[r.tech == tech].iloc[0]
            vals.append(rt.lcow if rt.feasible else None)
        fig_lcow.add_trace(go.Bar(
            name=TECH_LABELS[tech], x=sc_names_short, y=vals,
            marker_color=TECH_COLORS[tech],
            text=[f"Rs {v:.0f}" if v is not None else "N/A" for v in vals],
            textposition="auto", textfont=dict(color="#FFFFFF", size=11),
        ))
    fig_lcow = apply_layout(fig_lcow, "Levelised Cost of Water by Scenario and Technology (INR/m3)", height=460, legend_bottom=True)
    fig_lcow.update_layout(barmode="group", xaxis_title="Scenario", yaxis_title="LCOW (INR/m3)")
    st.plotly_chart(fig_lcow, use_container_width=True)
    st.caption("S1=Island 100 m3/d | S2=Island 10 m3/d | S3=Inland 2500 mg/L | S4=Inland 8000 mg/L | S5=Off-grid | S6=Household 30 L/d. Missing bars = technology not feasible.")

    # SEC grouped bar
    st.markdown('<div class="section-title">Specific Energy by Scenario and Technology (kWh/m3)</div>', unsafe_allow_html=True)
    fig_sec = go.Figure()
    for tech in ["RO", "PVRO", "ED", "LTTD", "STILL"]:
        vals = []
        for s in dm.SCENARIOS:
            r = dm.evaluate(s)
            rt = r[r.tech == tech].iloc[0]
            vals.append(rt.sec if rt.feasible else None)
        fig_sec.add_trace(go.Bar(
            name=TECH_LABELS[tech], x=sc_names_short, y=vals,
            marker_color=TECH_COLORS[tech],
            text=[f"{v:.2f}" if v is not None else "" for v in vals],
            textposition="auto", textfont=dict(color="#FFFFFF", size=11),
        ))
    fig_sec = apply_layout(fig_sec, "Specific Energy Consumption by Scenario and Technology (kWh/m3)", height=420, legend_bottom=True)
    fig_sec.update_layout(barmode="group", xaxis_title="Scenario", yaxis_title="SEC (kWh/m3)")
    st.plotly_chart(fig_sec, use_container_width=True)

    # Tariff sensitivity
    st.markdown('<div class="section-title">Electricity Tariff Sensitivity — Island Scenario S1 (100 m3/d, Diesel)</div>', unsafe_allow_html=True)
    tariff_arr = np.arange(4, 41, 1.0)
    sens = {t: [] for t in ["RO", "PVRO", "LTTD"]}
    for x in tariff_arr:
        r = dm.evaluate(replace(dm.SCENARIOS[0], tariff=float(x))).set_index("tech")
        for t in sens:
            sens[t].append(r.loc[t, "lcow"])

    fig_tar = go.Figure()
    for tech in ["RO", "PVRO", "LTTD"]:
        fig_tar.add_trace(go.Scatter(
            x=tariff_arr, y=sens[tech], name=TECH_LABELS[tech],
            line=dict(color=TECH_COLORS[tech], width=3),
            mode="lines+markers", marker=dict(size=4)
        ))

    pv_arr = np.array(sens["PVRO"]); ro_arr_t = np.array(sens["RO"])
    cross_idx = np.argmax(pv_arr < ro_arr_t)
    if cross_idx > 0:
        cp = tariff_arr[cross_idx]
        fig_tar.add_vline(x=cp, line_dash="dot", line_color="#176B9A", line_width=2,
                          annotation_text=f"PV-RO cheaper above Rs {cp:.0f}/kWh",
                          annotation_font=dict(color="#176B9A", size=12))

    fig_tar = apply_layout(fig_tar, "LCOW vs Electricity Tariff — S1 Island (100 m3/d)", height=420, legend_bottom=False)
    fig_tar.update_layout(xaxis_title="Electricity Tariff (INR/kWh)", yaxis_title="LCOW (INR/m3)")
    st.plotly_chart(fig_tar, use_container_width=True)
    st.caption("Shows how the cost of water changes with electricity price. PV-RO cost is independent of tariff (solar has zero fuel cost). The dashed line marks where PV-RO becomes cheaper than diesel-RO.")

    # Radar chart
    if len(feasible_df) > 0:
        st.markdown('<div class="section-title">Multi-Criteria Radar — Current Inputs (Feasible Technologies)</div>', unsafe_allow_html=True)
        cats = ["Low Cost", "Low Energy", "Easy O&M", "Low CO2", "High Recovery"]

        def norm_inv(series):
            mn, mx = series.min(), series.max()
            if mx == mn: return pd.Series([0.5] * len(series), index=series.index)
            return 1 - (series - mn) / (mx - mn)

        def norm_fwd(series):
            mn, mx = series.min(), series.max()
            if mx == mn: return pd.Series([0.5] * len(series), index=series.index)
            return (series - mn) / (mx - mn)

        fig_radar = go.Figure()
        nc = norm_inv(feasible_df["lcow"])
        ne = norm_inv(feasible_df["sec"])
        no = norm_inv(feasible_df["complexity"])
        ng = norm_inv(feasible_df["co2"])
        nr = norm_fwd(feasible_df["recovery"].fillna(0.5))

        for i, (_, row) in enumerate(feasible_df.iterrows()):
            tc = TECH_COLORS.get(row["tech"], "#176B9A")
            vals = [nc.iloc[i], ne.iloc[i], no.iloc[i], ng.iloc[i], nr.iloc[i]]
            fig_radar.add_trace(go.Scatterpolar(
                r=vals + [vals[0]], theta=cats + [cats[0]],
                fill="toself", name=TECH_LABELS.get(row["tech"], row["tech"]),
                line_color=tc, fillcolor=tc, opacity=0.25,
            ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 1], gridcolor="#D0E4F0",
                                tickfont=dict(color="#12304A", size=11)),
                angularaxis=dict(tickfont=dict(color="#12304A", size=12))
            ),
            showlegend=True, height=480,
            paper_bgcolor="#FFFFFF",
            font=dict(family="Inter, sans-serif", color="#12304A"),
            legend=dict(bgcolor="#F4F8FC", bordercolor="#D0E4F0", borderwidth=1,
                        font=dict(color="#12304A", size=12)),
            title=dict(text="Multi-Criteria Comparison (1 = best in that category)", font=dict(size=15, color="#12304A"), x=0)
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # Pivot feasibility table
    st.markdown('<div class="section-title">Feasibility Summary Across All Scenarios</div>', unsafe_allow_html=True)
    pivot_rows = []
    for s in dm.SCENARIOS:
        r_df = dm.evaluate(s)
        row_dict = {"Scenario": s.name, "TDS (mg/L)": f"{s.tds:,}", "Demand (m3/d)": str(s.demand), "Power": s.power}
        for tech in ["RO", "PVRO", "ED", "LTTD", "STILL"]:
            rt = r_df[r_df.tech == tech].iloc[0]
            row_dict[tech] = f"Yes — Rs {rt.lcow:.0f}" if rt.feasible else f"No — {rt.reason}"
        pivot_rows.append(row_dict)
    pivot_df = pd.DataFrame(pivot_rows)
    pivot_df.columns = ["Scenario", "TDS", "Demand", "Power", "RO", "PV-RO", "ED", "LTTD", "Still"]
    st.dataframe(pivot_df, use_container_width=True, hide_index=True)
    download_csv(full_df, label="Download Full Scenario Results (CSV)", filename="all_scenarios_results.csv")


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 5 — RESULTS & RECOMMENDATION
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[4]:
    st.markdown("## Results and Recommendation")

    # Full assessment table
    st.markdown('<div class="section-title">Complete Technology Assessment</div>', unsafe_allow_html=True)
    full_res = result_df[["name","feasible","reason","product_tds","sec","lcow","co2","land","recovery","complexity","score"]].copy()
    full_res.columns = ["Technology","Feasible","Reason if Not","Product TDS (mg/L)",
                        "Energy (kWh/m3)","Cost (INR/m3)","CO2 (kg/m3)",
                        "Land (m2)","Recovery","Complexity (1-5)","Score (0-1)"]
    full_res["Feasible"] = full_res["Feasible"].map({True: "Yes", False: "No"})
    st.dataframe(full_res.round(3), use_container_width=True, hide_index=True)

    if len(feasible_df) > 0:
        best = feasible_df.iloc[0]
        tk = best["tech"]

        # Recommendation card
        TECH_REC = {
            "RO": (
                "Reverse Osmosis (Grid/Diesel-Powered)",
                f"RO is the most mature and globally deployed desalination technology. "
                f"At your feed TDS of {tds:,} mg/L, the estimated specific energy is "
                f"{best.sec:.2f} kWh/m3 and the levelised cost is Rs {best.lcow:,.0f}/m3. "
                f"Product TDS is approximately {best.product_tds:.0f} mg/L — "
                f"{'within' if best.product_tds <= 500 else 'above'} the BIS acceptable limit of 500 mg/L. "
                f"RO requires a reliable power supply (grid or diesel) and regular membrane replacement "
                f"(typically every 5–7 years). It is suitable for both seawater and brackish water."
            ),
            "PVRO": (
                "Solar PV-Powered Reverse Osmosis",
                f"With {psh:.1f} peak sun hours per day at your site, solar PV-powered RO is recommended. "
                f"The same RO membrane process is used, but powered entirely by solar panels — "
                f"eliminating fuel costs and CO2 emissions. Water storage tanks replace batteries. "
                f"Estimated cost: Rs {best.lcow:,.0f}/m3. This is the standard solution for off-grid "
                f"and remote communities where diesel supply is unreliable or costly."
            ),
            "ED": (
                "Electrodialysis",
                f"At your feed TDS of {tds:,} mg/L (brackish water range), electrodialysis is recommended. "
                f"ED uses an electric field to remove salt ions through ion-exchange membranes. "
                f"Its energy use ({best.sec:.2f} kWh/m3) is lower than RO at this salinity. "
                f"Cost: Rs {best.lcow:,.0f}/m3. ED is limited to feeds up to ~10,000 mg/L TDS. "
                f"It requires reliable grid or diesel power."
            ),
            "LTTD": (
                "Low-Temperature Thermal Desalination (LTTD)",
                f"India's NIOT-developed LTTD technology is recommended for your island site. "
                f"It exploits the temperature difference between warm surface seawater and cold deep water "
                f"(~4-6 deg C at 500 m depth) to flash-evaporate water at low pressure. "
                f"Operational plants exist at Kavaratti, Agatti and Minicoy in Lakshadweep. "
                f"Estimated cost: Rs {best.lcow:,.0f}/m3. Product TDS is very low (~{best.product_tds:.0f} mg/L). "
                f"Requires marine civil infrastructure and minimum ~50 m3/day plant size."
            ),
            "STILL": (
                "Basin Solar Still",
                f"For your small-scale need of {demand:.2f} m3/day, a basin solar still is recommended. "
                f"Zero electricity required. It needs approximately {best.land:.0f} m2 of land — "
                f"within your available {land:.0f} m2. Cost: Rs {best.lcow:,.0f}/m3. "
                f"Best suited for household drinking and cooking water (up to ~50 L/day). "
                f"No moving parts, very low maintenance."
            ),
        }
        rec_title, rec_text = TECH_REC.get(tk, (best["name"], "See table above."))

        st.markdown(f"""
<div class="card card-teal">
<h4>Recommendation: {rec_title}</h4>
<p style="color:#12304A;line-height:1.7;">{rec_text}</p>
</div>
        """, unsafe_allow_html=True)

        # Side-by-side metrics
        rm1, rm2, rm3, rm4 = st.columns(4)
        rm1.metric("Cost of Water", f"Rs {best.lcow:,.0f} /m3")
        rm2.metric("Specific Energy", f"{best.sec:.2f} kWh/m3")
        rm3.metric("Product TDS", f"{best.product_tds:.0f} mg/L")
        rm4.metric("Weighted Score", f"{best.score:.3f} / 1.000")

        # Ranked options table
        if len(feasible_df) > 1:
            st.markdown('<div class="section-title">Ranked Feasible Options</div>', unsafe_allow_html=True)
            rank_df = feasible_df[["name","product_tds","sec","lcow","co2","score"]].copy()
            rank_df.insert(0, "Rank", range(1, len(rank_df)+1))
            rank_df.columns = ["Rank","Technology","Product TDS (mg/L)","Energy (kWh/m3)",
                               "Cost (INR/m3)","CO2 (kg/m3)","Weighted Score"]
            st.dataframe(rank_df.round(3), use_container_width=True, hide_index=True)

        # Score bar chart
        st.markdown('<div class="section-title">Weighted Score Breakdown</div>', unsafe_allow_html=True)
        fig_sc = go.Figure(go.Bar(
            x=feasible_df["name"], y=feasible_df["score"],
            marker_color=[TECH_COLORS.get(t, "#176B9A") for t in feasible_df["tech"]],
            text=[f"{v:.3f}" for v in feasible_df["score"]],
            textposition="outside", textfont=dict(color="#12304A", size=13),
        ))
        fig_sc = apply_layout(fig_sc, f"Weighted Multi-Criteria Score (Weights: Cost={wc:.2f}, Energy={we:.2f}, O&M={wo:.2f}, CO2={wg:.2f})", height=380)
        fig_sc.update_layout(xaxis_title="Technology", yaxis_title="Score (0 = worst, 1 = best)")
        fig_sc.update_yaxes(range=[0, 1.1])
        st.plotly_chart(fig_sc, use_container_width=True)
        st.caption("Score is computed by min-max normalising cost, energy, complexity and CO2, then taking a weighted sum. A higher score = better overall performance on all weighted criteria.")

        # Download
        download_csv(
            feasible_df[["name","product_tds","sec","lcow","co2","land","recovery","score"]].round(3),
            label="Download Recommendation Results (CSV)",
            filename="recommendation_results.csv"
        )

    else:
        st.markdown("""
<div class="alert-error">
<b>No feasible technology found.</b><br><br>
Possible reasons:<br>
- TDS is too high for ED (ED works up to 10,000 mg/L)<br>
- Site is inland — LTTD requires deep cold seawater<br>
- Power is "none" and land is too small for PV-RO or solar still<br>
- Product water cannot meet the BIS 500 mg/L limit<br><br>
Try increasing available land, changing the power source, or adjusting TDS in the sidebar.
</div>
        """, unsafe_allow_html=True)

    # All-scenarios best summary
    st.markdown("---")
    st.markdown('<div class="section-title">Best Technology per Reference Scenario</div>', unsafe_allow_html=True)
    sum_rows = []
    for s in dm.SCENARIOS:
        r_sc = dm.rank(dm.evaluate(s), weights)
        f_sc = r_sc[r_sc.feasible]
        if len(f_sc) > 0:
            top = f_sc.iloc[0]
            sum_rows.append({
                "Scenario": s.name, "Best Technology": top["name"],
                "Cost (INR/m3)": f"Rs {top.lcow:.0f}",
                "Energy (kWh/m3)": f"{top.sec:.2f}",
                "Product TDS (mg/L)": f"{top.product_tds:.0f}",
                "CO2 (kg/m3)": f"{top.co2:.2f}",
            })
        else:
            sum_rows.append({"Scenario": s.name, "Best Technology": "None feasible",
                             "Cost (INR/m3)": "-", "Energy (kWh/m3)": "-",
                             "Product TDS (mg/L)": "-", "CO2 (kg/m3)": "-"})
    st.dataframe(pd.DataFrame(sum_rows), use_container_width=True, hide_index=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 6 — DATA SOURCES, METHODOLOGY & ASSUMPTIONS (ACADEMIC TRANSPARENCY)
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[5]:
    st.markdown("## Data Sources, Methodology and Assumptions")
    st.markdown("""
<div class="card card-amber">
<h4>Academic Transparency Statement</h4>
<p>This project uses a <b>software simulation model</b> to compare desalination technologies.
All cost, energy, and performance values are <b>assumptions derived from published engineering
literature</b>. No physical experiments were conducted. No water samples were measured.
This tool is a <b>decision-support screening aid</b>, not a substitute for a detailed
engineering feasibility study.</p>
</div>
    """, unsafe_allow_html=True)

    # A. Dataset Sources
    st.markdown('<div class="section-title">A. Dataset and Data Sources</div>', unsafe_allow_html=True)
    st.markdown('<div class="card card-blue">', unsafe_allow_html=True)
    st.markdown("""
#### Where do the numbers come from?

This project does **not** use a measured or downloaded dataset. All input values and model
parameters are **assumed from ranges commonly cited in peer-reviewed literature and
government reports**. The table below documents every major parameter with its source category.

| Parameter | Value Used | Source Category | Notes |
|-----------|-----------|-----------------|-------|
| Seawater TDS (Lakshadweep) | 35,000 mg/L | Literature / Well-established | Standard seawater salinity; widely accepted |
| Brackish groundwater TDS | 1,000–10,000 mg/L | Literature | Typical range for Indian inland borewells |
| BIS Acceptable TDS limit | 500 mg/L | Government Standard | IS 10500:2012 (Bureau of Indian Standards) |
| BIS Permissible TDS limit | 2,000 mg/L | Government Standard | IS 10500:2012, when no alternative source exists |
| Seawater RO CAPEX | Rs 1.6 lakh per m3/day | Literature estimate | Assumed from Indian market ranges |
| Brackish RO CAPEX | Rs 0.7 lakh per m3/day | Literature estimate | Assumed |
| Electrodialysis CAPEX | Rs 1.1 lakh per m3/day | Literature estimate | Assumed |
| LTTD CAPEX | Rs 4.0 lakh per m3/day | Literature estimate | Assumed; driven by deep-water pipeline cost |
| Solar PV cost | Rs 55,000 per kWp | Literature estimate | Approximate 2022-2024 Indian market rate |
| Basin solar still cost | Rs 4,500 per m2 | Literature estimate | Assumed |
| Grid electricity tariff | Rs 7.0 per kWh | Assumed | Average industrial tariff in India |
| Diesel electricity tariff | Rs 20.0 per kWh | Assumed | Approximate cost including diesel logistics |
| CO2 factor (grid) | 0.71 kg/kWh | Government Source | CEA India 2021 / IPCC emission factors |
| CO2 factor (diesel) | 0.90 kg/kWh | Government Source | IPCC diesel emission factor |
| Osmotic pressure of seawater | ~27 bar at 35 g/L | Physics / Literature | Standard van't Hoff approximation |
| LTTD specific energy | 4.0 kWh/m3 | Literature / NIOT | Pumping and vacuum; approximate |
| Basin still productivity | 3 L/m2/day at 5.5 PSH | Literature | Commonly cited for Indian conditions |
| Discount rate | 8% per annum | Standard Engineering Practice | Used in LCOW (Levelised Cost of Water) calculation |
| Operating days | 330 per year | Standard Assumption | 35 days/year for maintenance |

**None of the above values are from a downloadable dataset, government survey database, or
physical experiment conducted by this team.** The six reference scenarios (S1–S6) are
**illustrative scenarios constructed by this project team** to represent typical use-cases.
They are not based on measurements from actual sites.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div class="card card-navy">', unsafe_allow_html=True)
    st.markdown("""
#### Published References Used

The following peer-reviewed papers, standards and government documents informed the
parameter choices:

| Ref. | Authors | Title | Journal / Source | Year |
|------|---------|-------|------------------|------|
| [1] | Kim et al. | A comprehensive review of energy consumption of seawater RO desalination plants | Applied Energy, vol. 254, p. 113652 | 2019 |
| [2] | Wang et al. | Pathways and challenges for efficient solar-thermal desalination | Science Advances, vol. 5, eaax0763 | 2019 |
| [3] | Goosen et al. | Solar desalination: Environmental, regulatory and economic issues | Solar Compass, vol. 5, p. 100034 | 2023 |
| [4] | Cai et al. | Advances in desalination technology and environmental assessment | Journal of Cleaner Production, vol. 397 | 2023 |
| [5] | Alawad et al. | Renewable energy systems for water desalination applications | Energy Conversion and Management, vol. 286 | 2023 |
| [6] | Zolghadr-Asli et al. | A review of limitations and potentials of desalination | Environ. Sci. Pollut. Res., vol. 30 | 2023 |
| [7] | Prado de Nicolas et al. | Desalination with renewables — ZLD/MLD | Renewable & Sustainable Energy Reviews, vol. 187 | 2023 |
| [8] | Shokri and Fard | Water-energy nexus: cutting edge desalination technologies | Sustainable Energy Technologies, vol. 57 | 2023 |
| [9] | Elimelech and Phillip | The future of seawater desalination | Science, vol. 333 | 2011 |
| [10] | Bureau of Indian Standards | IS 10500:2012 Drinking Water Specification | BIS, New Delhi | 2012 |
| [11] | WHO | Guidelines for Drinking-water Quality, 4th edition | World Health Organization | 2017 |
| [12] | Govt. of India | Lok Sabha Starred Question No. 77 — NIOT LTTD at Kavaratti | Ministry of Earth Sciences | 2009 |
| [13] | Drishti IAS | Green and self-powered desalination plant in Lakshadweep | drishtiias.com | 2023 |

**Important:** These references were used to understand typical parameter ranges, not to
directly extract measured data. The model parameters are the team's chosen values within
those ranges and have not been validated against real plant data.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # B. Calculation Methodology
    st.markdown('<div class="section-title">B. Calculation Methodology</div>', unsafe_allow_html=True)

    with st.expander("1. Osmotic Pressure"):
        st.markdown("""
**Formula:**
        """)
        st.markdown('<div class="formula-box">pi (bar) = 0.00077 x TDS (mg/L)</div>', unsafe_allow_html=True)
        st.markdown("""
**Explanation:** This linear approximation gives approximately 27 bar for 35 g/L seawater,
consistent with the well-known value for standard seawater. The coefficient 0.00077 bar/(mg/L)
is equivalent to approximately 0.77 bar per g/L.

**Unit:** bar  
**Assumption:** Linear relationship between TDS and osmotic pressure. Valid for dilute to
moderate salt concentrations. Actual osmotic pressure depends on ion composition (not just
total TDS), so this is an approximation.

**Source:** Elimelech and Phillip (2011), standard desalination engineering texts.
        """)

    with st.expander("2. RO Specific Energy (kWh/m3)"):
        st.markdown('<div class="formula-box">SEC_hyd = 0.02778 x P x fT / eta x [ 1/r  -  e x (1-r)/r ]</div>', unsafe_allow_html=True)
        st.markdown("""
**Variables:**

| Symbol | Meaning | Value |
|--------|---------|-------|
| P | Operating pressure (bar) | Computed from osmotic pressure + fouling margin |
| fT | Temperature correction factor | 1 - 0.008 x (T - 25), clamped to [0.85, 1.15] |
| eta | Pump efficiency | 0.75 (assumed) |
| r | Water recovery ratio | 0.42 for seawater; 0.50-0.80 for brackish |
| e | Energy recovery device efficiency | 0 if Q < 50 m3/d; 0.6 if Q < 200 m3/d; 0.9 otherwise |

**Additional allowance:** 0.6 kWh/m3 for seawater (intake, pre-treatment, post-treatment); 0.3 kWh/m3 for brackish.  
**Salt rejection:** 99.5% for seawater membranes; 98.5% for brackish membranes.  
**Unit:** kWh per m3 of product water.  
**Assumption:** Pump efficiency 0.75 is a standard engineering assumption. Temperature correction is a simplified model.
        """)

    with st.expander("3. Electrodialysis Specific Energy (kWh/m3)"):
        st.markdown('<div class="formula-box">SEC_ED = 0.25 + 0.22 x (removed_salt in g/L)</div>', unsafe_allow_html=True)
        st.markdown("""
**Where:** removed_salt (g/L) = feed TDS (g/L) x 0.92  (single-pass removal = 92%)  
**Unit:** kWh per m3 of product water  
**Validity:** Applied only for feed TDS <= 10,000 mg/L. ED becomes uneconomical and
insufficient at higher salinities.  
**Quality check:** If (1 - 0.92) x feed TDS > 500 mg/L, the product is above BIS acceptable
limit and the technology is marked infeasible.  
**Source:** Standard ED energy relationships from published reviews.
        """)

    with st.expander("4. LTTD Specific Energy"):
        st.markdown('<div class="formula-box">SEC_LTTD = 4.0 kWh/m3  (assumed constant)</div>', unsafe_allow_html=True)
        st.markdown("""
**Components:** Primarily pumping energy (surface and cold-water intake) and vacuum
maintenance.  
**Assumption:** This is a rough order-of-magnitude estimate from published reports on
NIOT's Kavaratti plant. Actual energy use depends on the depth of cold-water intake,
pipe length and pump efficiency.  
**Feasibility constraints:** Island site only; TDS >= 30,000 mg/L; demand >= 50 m3/day.  
**Source:** Government of India Lok Sabha Q77 (2009); published NIOT technical reports.
        """)

    with st.expander("5. Capital Cost and Economy of Scale"):
        st.markdown('<div class="formula-box">CAPEX = max(MIN_CAPEX, CAPEX_100 x 100 x (Q / 100) ^ 0.8)</div>', unsafe_allow_html=True)
        st.markdown("""
**Where:**
- CAPEX_100 = capital cost per m3/day at a 100 m3/day plant (see assumptions table)
- Q = plant capacity (m3/day)
- Exponent 0.8 = standard engineering economy-of-scale factor (six-tenths rule variant)
- MIN_CAPEX = Rs 20,000 (floor to prevent unrealistically low values for tiny units)

**Unit:** Indian Rupees (INR)  
**Assumption:** Economy of scale exponent 0.8 is a standard heuristic. It may not hold
accurately at very small (<1 m3/day) or very large (>1000 m3/day) capacities.
        """)

    with st.expander("6. Levelised Cost of Water (LCOW) — INR/m3"):
        st.markdown('<div class="formula-box">LCOW = [C x CRF + f_om x C] / (Q x 330)  +  SEC x tau  +  c_cons</div>', unsafe_allow_html=True)
        st.markdown('<div class="formula-box">CRF = i x (1 + i)^n  /  ((1 + i)^n - 1)       where i = 0.08, n = plant life (years)</div>', unsafe_allow_html=True)
        st.markdown("""
**Variables:**

| Symbol | Meaning | Typical Value |
|--------|---------|---------------|
| C | Capital cost (INR) | Computed from economy-of-scale formula |
| CRF | Capital Recovery Factor | 0.117 at 8%, 15 yr; 0.102 at 8%, 20 yr |
| f_om | O&M fraction of CAPEX per year | 0.03-0.04 (technology-dependent) |
| Q | Daily demand (m3/day) | Input |
| 330 | Operating days per year | Assumed |
| SEC | Specific energy (kWh/m3) | Computed per technology |
| tau | Electricity tariff (INR/kWh) | Rs 7 (grid), Rs 20 (diesel), Rs 0 (solar) |
| c_cons | Consumables per m3 | Rs 6 (RO), Rs 5 (ED), Rs 2 (LTTD), Rs 0 (Still) |

**Unit:** INR per m3 of product water  
**Note:** LCOW does not include land cost, brine disposal or water distribution. These are
real costs that would increase the total cost in a real project.
        """)

    with st.expander("7. Multi-Criteria Ranking and Weighted Score"):
        st.markdown("""
**Step 1:** Among all technologies, only those that pass feasibility filters (site type,
TDS range, power, land, product quality) are scored.

**Step 2:** For each criterion (cost, energy, complexity, CO2), values are min-max
normalised across the feasible set so that the best performer gets 1.0 and the worst gets 0.0.
For cost, energy, complexity and CO2, lower is better (so the formula inverts the normalisation).

**Step 3:** Weighted sum:
        """)
        st.markdown('<div class="formula-box">Score = (wc x norm_cost + we x norm_energy + wo x norm_OM + wg x norm_CO2) / sum(weights)</div>', unsafe_allow_html=True)
        st.markdown("""
**Default weights:** Cost = 0.4, Energy = 0.2, O&M ease = 0.2, CO2 = 0.2.  
**User-adjustable:** Via sidebar sliders. The weights do not need to sum to 1.  
**Assumption:** Complexity (ease of O&M) is a 1–5 subjective score assigned by the project team, not a measured value.
        """)

    # C. Technology explanation
    st.markdown('<div class="section-title">C. Technology Working Principles</div>', unsafe_allow_html=True)
    tech_exp = st.tabs(["Reverse Osmosis (RO)", "Electrodialysis (ED)", "LTTD", "Solar PV-RO", "Basin Solar Still"])

    with tech_exp[0]:
        st.markdown("""
**Working Principle:** RO uses hydraulic pressure — higher than the osmotic pressure of the feed
water — to force water molecules through a semi-permeable membrane. Salt ions are rejected and
concentrated in the brine stream. The driving force is mechanical pressure, which requires energy.

**Energy source:** Electric pump (grid or diesel). No heat is needed.

**Advantages:**
- Mature technology with well-established supply chains in India
- Works for a wide range of salinities (brackish to seawater)
- Compact footprint
- High water quality (product TDS as low as 10 mg/L)

**Limitations:**
- Energy-intensive — especially for seawater (typically 3–7 kWh/m3)
- Membranes require periodic replacement (every 5–7 years) — an ongoing cost
- Needs pre-treatment (filtration, anti-scalants) which adds complexity
- Brine must be safely disposed of

**Suitable for:** Lakshadweep islands (seawater), inland borewells (brackish), any site with reliable power.
        """)

    with tech_exp[1]:
        st.markdown("""
**Working Principle:** ED applies a direct electric current between alternating cation-
and anion-exchange membranes. Salt ions migrate toward the electrodes through the membranes,
leaving the product water stream with reduced salt content.

**Energy:** Scales with the amount of salt removed (not with volume), so it is energy-efficient
at low salinity. Formula: SEC = 0.25 + 0.22 x (removed salt in g/L).

**Advantages:**
- Lower energy than RO at TDS below approximately 5 g/L
- High water recovery (up to 90%)
- Less sensitive to suspended solids than RO

**Limitations:**
- Not suitable above ~10,000 mg/L TDS (product quality becomes insufficient)
- Higher capital cost than RO at equivalent capacity in Indian market
- Cannot remove uncharged contaminants (viruses, organics, bacteria) — additional disinfection needed

**Suitable for:** Inland brackish groundwater with TDS of 1,000–10,000 mg/L, with grid power.
        """)

    with tech_exp[2]:
        st.markdown("""
**Working Principle:** LTTD exploits the natural temperature gradient between warm surface
seawater (~28-30 deg C) and cold deep seawater (~6-8 deg C at 500 m depth). Warm water is
flash-evaporated inside a vacuum chamber at low pressure. The vapour condenses on a heat
exchanger cooled by the cold deep water. The condensate is pure distillate.

**India's experience:** NIOT installed a 100 kL/day plant at Kavaratti (Lakshadweep) in 2005.
Similar plants were set up at Agatti and Minicoy. These plants run on diesel generators.

**Energy:** Mainly pumping (~4 kWh/m3 assumed). No high-pressure pumps needed.

**Advantages:**
- No membranes to replace
- Very pure product water
- Uses a renewable (ocean thermal) gradient
- Long plant life (20 years assumed)

**Limitations:**
- Requires deep cold seawater close to shore — unique to coral island environments
- Large civil infrastructure (long underwater pipes)
- Minimum viable scale ~50 m3/day
- Current operating plants still depend on diesel generators

**Suitable for:** Lakshadweep islands only. Not applicable inland.
        """)

    with tech_exp[3]:
        st.markdown("""
**Working Principle:** Identical to conventional RO — the same membranes and process.
The difference is the power source: a solar photovoltaic array powers the pumps.
Water storage tanks (sized for 1–2 days demand) allow continuous supply even after sundown,
avoiding the need for expensive batteries.

**Key design element:** The PV array and RO plant are both oversized to produce full daily
demand during daylight hours only (~6–8 hours depending on solar resource).

**Advantages:**
- Zero fuel cost — eliminates the main recurring cost for remote diesel-powered sites
- Zero CO2 emissions during operation
- Suitable for off-grid sites

**Limitations:**
- Higher upfront capital cost than grid/diesel RO
- Dependent on solar resource (at least 4 peak sun hours per day needed)
- Requires sufficient land for PV panels
- Performance degrades if panels are dirty or shaded

**Suitable for:** Off-grid islands, remote inland villages with good solar resource and no grid connection.
        """)

    with tech_exp[4]:
        st.markdown("""
**Working Principle:** Saline water is placed in a shallow blackened basin covered with
a transparent sloping glass or plastic cover. Solar radiation heats the water and evaporates
it. Vapour condenses on the cooler cover and drips into a collection trough. No electricity is used.

**Productivity:** Approximately 3 L per m2 per day at 5.5 peak sun hours. This is very low,
so very large areas are needed for even modest demand.

**Advantages:**
- Zero electricity consumption
- Zero moving parts — extremely low maintenance
- Very low operating cost
- Can be built from locally available materials

**Limitations:**
- Very low productivity — only viable at household scale (<50 L/day)
- Large land footprint for even small output
- Output depends on solar radiation and ambient temperature
- Requires periodic cleaning to maintain transparency

**Suitable for:** Single households needing 20–50 L/day for drinking and cooking.
        """)

    # D. Limitations
    st.markdown('<div class="section-title">D. Limitations and What Cannot Be Established Without Experiments</div>', unsafe_allow_html=True)
    st.markdown('<div class="card card-amber">', unsafe_allow_html=True)
    st.markdown("""
#### What this simulation CANNOT establish

| Limitation | What Would Be Needed Instead |
|------------|------------------------------|
| Actual energy consumption of a real plant at this site | Physical pilot plant testing with power meters |
| Real capital cost for local Indian procurement | Actual vendor quotations for equipment |
| Water recovery in real operating conditions | Lab / pilot plant measurements |
| Membrane fouling rate and chemical cleaning frequency | Long-duration pilot tests (months) |
| Brine salinity and safe disposal options | Site-specific environmental assessment |
| Actual groundwater TDS at a specific location | Borewell sampling and laboratory analysis |
| Seasonal variation in feed water quality | Monthly sampling over at least one year |
| Impact of temperature on membrane permeability | Lab membrane testing |
| Social acceptability and willingness to pay | Community surveys and social assessment |
| Grid reliability and actual diesel cost at the site | Local utility / fuel survey |

#### What this simulation CAN do

- Compare technologies based on published parameter ranges to identify which options are likely to be feasible and cost-effective
- Help a project team shortlist 1–2 technologies for detailed investigation
- Show how the choice changes with key inputs (tariff, solar resource, TDS)
- Provide a structured, transparent framework for discussion with stakeholders

**Conclusion:** This tool is a screening aid. Before any real plant is built, the shortlisted
technology must be evaluated with actual water quality data, real vendor quotations, and an
engineering feasibility study.
    """)
    st.markdown('</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# TAB 7 — FACULTY PRESENTATION
# ═══════════════════════════════════════════════════════════════════════════════
with tabs[6]:
    st.markdown("## Faculty Presentation — Project Summary")

    # 1. Introduction
    st.markdown('<div class="section-title">1. Introduction</div>', unsafe_allow_html=True)
    st.markdown('<div class="card card-blue">', unsafe_allow_html=True)
    st.markdown("""
Access to safe drinking water is a fundamental human right, and yet large populations in India
still rely on water sources that are unsafe to drink. Two distinct geographies illustrate this
problem clearly.

**Lakshadweep Islands** are surrounded by seawater and have no rivers or lakes. Their only
natural freshwater is a thin, easily contaminated groundwater lens beneath the coral islands.
Population growth, tourism and climate change are increasing pressure on this limited resource.

**Inland India** contains vast aquifers whose water is too salty to drink. States including
Rajasthan, Gujarat, parts of Andhra Pradesh and Telangana report widespread occurrence of
borewells with TDS values of 2,000–15,000 mg/L — far above the BIS acceptable limit of 500 mg/L.

Desalination — removing dissolved salts from water — is the most direct solution. However,
the dominant technology (reverse osmosis) is expensive to install, requires skilled maintenance
and consumes substantial electricity. For a small island community or a remote village, these
challenges are particularly acute.

This project reviews the available desalination technologies and builds a software decision-support
tool that helps identify the most suitable, cost-effective and energy-efficient option for a
given site and water source.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # 2. Problem Statement
    st.markdown('<div class="section-title">2. Problem Statement</div>', unsafe_allow_html=True)
    st.markdown('<div class="card card-navy">', unsafe_allow_html=True)
    st.markdown("""
Lakshadweep and inland saline regions of India lack reliable access to potable water even though
large quantities of saline water are available. Existing desalination technologies — particularly
large-scale RO — require high capital investment, continuous skilled maintenance and significant
energy input. These requirements are poorly matched to small, remote communities with limited
financial resources, unreliable power grids and few technical experts.

What is needed is a framework for identifying which low-cost, energy-efficient desalination
technology is most appropriate for a given combination of water salinity, daily demand, power
availability and site type. This project addresses that need through a software prototype.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # 3. Objectives
    st.markdown('<div class="section-title">3. Objectives</div>', unsafe_allow_html=True)
    objectives = [
        "Review recent peer-reviewed literature on low-cost and renewable-powered desalination technologies.",
        "Build a Python-based engineering model that estimates specific energy consumption, product water quality, cost of water and CO2 emissions for five technologies.",
        "Implement feasibility filters based on site type, power availability, land area and IS 10500 water quality standards.",
        "Rank feasible technologies using a weighted multi-criteria scoring system with user-adjustable weights.",
        "Present results in an interactive Streamlit dashboard suitable for field use by planners.",
        "Test the model on six representative scenarios covering island and inland use-cases.",
    ]
    for i, obj in enumerate(objectives, 1):
        st.markdown(f"**{i}.** {obj}")

    # 4. Methodology Summary
    st.markdown('<div class="section-title">4. Methodology Summary</div>', unsafe_allow_html=True)
    mc_a, mc_b = st.columns(2)
    with mc_a:
        st.markdown('<div class="card card-teal">', unsafe_allow_html=True)
        st.markdown("""
**Technologies Modelled:**
1. Reverse Osmosis (RO) — grid/diesel
2. Solar PV-powered RO (PV-RO)
3. Electrodialysis (ED)
4. Low-Temperature Thermal Desalination (LTTD)
5. Basin Solar Still

**Model Inputs:**
- Feed TDS, pH, temperature
- Site type (island / inland)
- Daily water demand (m3/day)
- Power source (grid / diesel / none)
- Peak sun hours and available land
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    with mc_b:
        st.markdown('<div class="card card-blue">', unsafe_allow_html=True)
        st.markdown("""
**Model Outputs for Each Technology:**
- Specific Energy Consumption (kWh/m3)
- Product TDS (mg/L) and feasibility vs IS 10500
- Levelised Cost of Water (INR/m3)
- CO2 intensity (kg/m3)
- Land requirement (m2)
- Water recovery ratio
- Weighted multi-criteria score

**Feasibility Filters Applied:**
- Site type compatibility
- TDS range suitability
- Power requirement
- Land availability
- Product water quality vs BIS 500 mg/L limit
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    # 5. Results and Discussion
    st.markdown('<div class="section-title">5. Results and Discussion</div>', unsafe_allow_html=True)

    # Build results summary table from scratch
    disc_rows = []
    for s in dm.SCENARIOS:
        r_sc = dm.rank(dm.evaluate(s), weights)
        f_sc = r_sc[r_sc.feasible]
        ranked_names = " > ".join(r_sc[r_sc.feasible]["tech"].tolist())
        if len(f_sc) > 0:
            top = f_sc.iloc[0]
            disc_rows.append({
                "Scenario": s.name,
                "TDS (mg/L)": f"{s.tds:,}",
                "Demand": f"{s.demand} m3/d",
                "Power": s.power,
                "Ranked Options": ranked_names,
                "Best: Cost (INR/m3)": f"Rs {top.lcow:.0f}",
                "Best: Energy (kWh/m3)": f"{top.sec:.2f}",
            })
        else:
            disc_rows.append({
                "Scenario": s.name, "TDS (mg/L)": f"{s.tds:,}",
                "Demand": f"{s.demand} m3/d", "Power": s.power,
                "Ranked Options": "None feasible",
                "Best: Cost (INR/m3)": "-", "Best: Energy (kWh/m3)": "-",
            })
    st.dataframe(pd.DataFrame(disc_rows), use_container_width=True, hide_index=True)

    st.markdown('<div class="card card-blue">', unsafe_allow_html=True)
    st.markdown("""
**Key findings from the six scenarios:**

1. **Island scenarios (S1, S2):** Conventional RO was the cheapest option at all tested electricity
   tariffs. Solar PV-RO became cheaper than diesel-RO when the electricity tariff exceeded
   approximately Rs 28/kWh. LTTD was feasible at 100 m3/day (S1) but not at 10 m3/day (S2).

2. **Inland brackish water (S3, 2500 mg/L):** Both RO and ED were feasible. ED used less energy
   (0.76 vs 0.92 kWh/m3) but cost slightly more due to higher assumed CAPEX. With default weights
   favouring a balance of cost and energy, ED ranked first; with cost-only weighting, RO ranked first.

3. **Inland high-salinity (S4, 8000 mg/L):** ED was ruled out because a single pass at 92% removal
   still leaves the product TDS above 500 mg/L. RO and PV-RO were the only viable options.

4. **Off-grid village (S5):** PV-RO was the only feasible technology. Solar still was rejected
   due to insufficient land for 5 m3/day.

5. **Household (S6):** Both PV-RO and basin solar still were feasible. The solar still, though
   expensive per m3, needs only ~10 m2 for 30 L/day and has zero operating cost.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

    # 6. Conclusion
    st.markdown('<div class="section-title">6. Conclusion and Future Scope</div>', unsafe_allow_html=True)
    cc1, cc2 = st.columns(2)
    with cc1:
        st.markdown('<div class="card card-teal">', unsafe_allow_html=True)
        st.markdown("""
**Conclusions:**

- RO is the most cost-effective choice wherever reliable power (grid or diesel) exists.
- ED is competitive for brackish water below ~5 g/L TDS with reliable grid power.
- PV-RO is the practical solution for off-grid sites with good solar resource.
- LTTD is viable only for island-scale seawater plants (>= 50 m3/day).
- Basin solar stills are viable only at household scale.
- The choice is heavily influenced by the electricity price — the tariff sensitivity
  chart demonstrates that even modest changes in energy cost can change the
  recommended technology.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    with cc2:
        st.markdown('<div class="card card-navy">', unsafe_allow_html=True)
        st.markdown("""
**Future Scope:**

- Replace assumed capital costs with real vendor quotations from Indian suppliers.
- Integrate actual groundwater TDS data from CGWB (Central Ground Water Board) state surveys.
- Add brine disposal / brine management cost module.
- Evaluate hybrid systems (RO + ED, solar-assisted LTTD).
- Incorporate membrane replacement scheduling into lifecycle cost.
- Conduct Monte Carlo uncertainty analysis to quantify sensitivity to assumptions.
- Develop a mobile-friendly version for field use by gram panchayat officials.
- Pilot one scenario with a small physical RO or solar still unit to validate model estimates.
        """)
        st.markdown('</div>', unsafe_allow_html=True)

    # 7. References
    st.markdown('<div class="section-title">7. References</div>', unsafe_allow_html=True)
    refs = [
        "[1] J. Kim et al., 'Energy consumption of SWRO desalination plants,' Applied Energy, vol. 254, 2019. doi:10.1016/j.apenergy.2019.113652",
        "[2] Z. Wang et al., 'Pathways and challenges for efficient solar-thermal desalination,' Science Advances, vol. 5, eaax0763, 2019.",
        "[3] M. Goosen et al., 'Solar desalination: Environmental, regulatory and economic issues,' Solar Compass, vol. 5, 2023.",
        "[4] Y. Cai et al., 'Advances in desalination technology and environmental assessment,' Journal of Cleaner Production, vol. 397, 2023.",
        "[5] S.M. Alawad et al., 'Renewable energy systems for water desalination applications,' Energy Conversion and Management, vol. 286, 2023.",
        "[6] B. Zolghadr-Asli et al., 'A review of limitations and potentials of desalination,' Environ. Sci. Pollut. Res., vol. 30, 2023.",
        "[7] A. Prado de Nicolas et al., 'Desalination with renewables — ZLD/MLD,' Renewable & Sustainable Energy Reviews, vol. 187, 2023.",
        "[8] A. Shokri and M. Sanavi Fard, 'Water-energy nexus: cutting edge desalination technologies,' Sustainable Energy Technologies, vol. 57, 2023.",
        "[9] M. Elimelech and W.A. Phillip, 'The future of seawater desalination,' Science, vol. 333, pp. 712-717, 2011.",
        "[10] Bureau of Indian Standards, IS 10500:2012 Drinking Water Specification, New Delhi, 2012.",
        "[11] World Health Organization, Guidelines for Drinking-water Quality, 4th ed., Geneva, 2017.",
        "[12] Government of India, Lok Sabha Starred Question No. 77, Ministry of Earth Sciences, 8 July 2009.",
        "[13] 'Green and self-powered desalination plant in Lakshadweep,' Drishti IAS, 17 March 2023.",
    ]
    for r in refs:
        st.markdown(f"- {r}")

# ─────────────────────────────────────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="footer">
  PRJ-195 &nbsp;|&nbsp; Low-Cost Desalination Technology for Lakshadweep and Inland Saline Water Sources<br>
  CSE7102 Mini Project &nbsp;|&nbsp; Presidency University, Bangalore &nbsp;|&nbsp; 2026<br><br>
  <em>All results are model estimates for screening purposes only.
  Not for plant design, investment decisions or regulatory submissions.</em>
</div>
""", unsafe_allow_html=True)
