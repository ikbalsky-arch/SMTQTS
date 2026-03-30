"""
Ma'had Tahfizhul Qur'an Tarbiyah Sunnah
School Management System
Main entry point
"""

import streamlit as st
from database import init_db
from auth import login_page, logout
from dashboards import (
    super_admin_dashboard,
    piket_dashboard,
    pengajar_dashboard,
    tahfizh_dashboard,
    wali_kelas_dashboard,
    wali_santri_dashboard,
)

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Ma'had Tarbiyah Sunnah",
    page_icon="🕌",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;600;700&family=DM+Sans:wght@300;400;500;600&display=swap');

/* ─── Root Variables ─── */
:root {
    --emerald:       #1a6b4a;
    --emerald-dark:  #134d36;
    --emerald-light: #2d8f63;
    --emerald-pale:  #e8f5ee;
    --emerald-soft:  #c8e6d6;
    --gold:          #c9a227;
    --gold-light:    #f0d98a;
    --charcoal:      #1c1c1e;
    --ink:           #3a3a3c;
    --muted:         #6b7280;
    --border:        #e2e8f0;
    --surface:       #ffffff;
    --bg:            #f7f9f7;
    --shadow-sm:     0 1px 3px rgba(26,107,74,.08), 0 1px 2px rgba(26,107,74,.06);
    --shadow-md:     0 4px 16px rgba(26,107,74,.12), 0 2px 8px rgba(26,107,74,.08);
    --shadow-lg:     0 10px 40px rgba(26,107,74,.15);
    --radius:        14px;
    --radius-sm:     8px;
}

/* ─── Global Reset ─── */
html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    color: var(--ink) !important;
}

.stApp {
    background: var(--bg) !important;
}

/* ─── Streamlit Component Overrides ─── */
.block-container {
    padding: 1.5rem 2.5rem !important;
    max-width: 1400px !important;
}

/* Header */
h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: var(--emerald-dark) !important;
    letter-spacing: -0.02em !important;
}

/* ─── Card Component ─── */
.card {
    background: var(--surface);
    border-radius: var(--radius);
    padding: 1.5rem;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--border);
    transition: box-shadow .2s ease;
}
.card:hover { box-shadow: var(--shadow-md); }

/* ─── Metric Cards ─── */
.metric-card {
    background: linear-gradient(135deg, var(--emerald) 0%, var(--emerald-light) 100%);
    border-radius: var(--radius);
    padding: 1.4rem 1.6rem;
    color: white !important;
    box-shadow: var(--shadow-md);
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: -30px; right: -30px;
    width: 100px; height: 100px;
    background: rgba(255,255,255,.08);
    border-radius: 50%;
}
.metric-card .metric-value {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 700;
    line-height: 1;
    color: white !important;
}
.metric-card .metric-label {
    font-size: .8rem;
    font-weight: 500;
    opacity: .85;
    text-transform: uppercase;
    letter-spacing: .07em;
    margin-top: .3rem;
    color: white !important;
}
.metric-card .metric-icon {
    font-size: 1.8rem;
    margin-bottom: .5rem;
}

/* ─── Badge ─── */
.badge {
    display: inline-block;
    padding: .2rem .7rem;
    border-radius: 20px;
    font-size: .75rem;
    font-weight: 600;
    letter-spacing: .03em;
}
.badge-green  { background: var(--emerald-pale); color: var(--emerald-dark); }
.badge-gold   { background: #fef9e7; color: #7d6014; }
.badge-red    { background: #fef2f2; color: #b91c1c; }
.badge-gray   { background: #f3f4f6; color: var(--muted); }
.badge-blue   { background: #eff6ff; color: #1d4ed8; }

/* ─── Section Headers ─── */
.section-header {
    display: flex;
    align-items: center;
    gap: .6rem;
    margin-bottom: 1rem;
    padding-bottom: .6rem;
    border-bottom: 2px solid var(--emerald-pale);
}
.section-header h3 { margin: 0 !important; }

/* ─── Navbar ─── */
.navbar {
    background: linear-gradient(90deg, var(--emerald-dark) 0%, var(--emerald) 100%);
    border-radius: var(--radius);
    padding: 1rem 1.6rem;
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1.5rem;
    box-shadow: var(--shadow-lg);
}
.navbar-brand {
    display: flex; align-items: center; gap: .8rem;
}
.navbar-brand .logo { font-size: 1.8rem; }
.navbar-brand .school-name {
    font-family: 'Playfair Display', serif;
    font-size: 1.1rem;
    font-weight: 700;
    color: white !important;
    line-height: 1.1;
}
.navbar-brand .school-sub {
    font-size: .7rem;
    color: rgba(255,255,255,.75) !important;
    text-transform: uppercase;
    letter-spacing: .08em;
}
.navbar-user {
    font-size: .85rem;
    color: rgba(255,255,255,.9) !important;
    text-align: right;
}
.navbar-user strong { color: white !important; display: block; font-size: .95rem; }

/* ─── Tab Styling ─── */
.stTabs [data-baseweb="tab-list"] {
    background: var(--surface);
    border-radius: var(--radius-sm);
    padding: .3rem;
    gap: .2rem;
    box-shadow: var(--shadow-sm);
    border: 1px solid var(--border);
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px !important;
    font-weight: 500 !important;
    font-size: .88rem !important;
    color: var(--muted) !important;
    padding: .5rem 1rem !important;
    transition: all .2s !important;
}
.stTabs [aria-selected="true"] {
    background: var(--emerald) !important;
    color: white !important;
    box-shadow: var(--shadow-sm) !important;
}

/* ─── Button Overrides ─── */
.stButton > button {
    border-radius: var(--radius-sm) !important;
    font-weight: 500 !important;
    font-size: .88rem !important;
    transition: all .2s ease !important;
    border: none !important;
}
.stButton > button[kind="primary"] {
    background: var(--emerald) !important;
    color: white !important;
}
.stButton > button[kind="primary"]:hover {
    background: var(--emerald-dark) !important;
    transform: translateY(-1px);
    box-shadow: var(--shadow-md) !important;
}

/* ─── Input Overrides ─── */
.stTextInput input, .stSelectbox select,
.stTextArea textarea, .stNumberInput input {
    border-radius: var(--radius-sm) !important;
    border: 1.5px solid var(--border) !important;
    font-size: .9rem !important;
    transition: border-color .2s !important;
}
.stTextInput input:focus, .stSelectbox select:focus,
.stTextArea textarea:focus {
    border-color: var(--emerald) !important;
    box-shadow: 0 0 0 3px rgba(26,107,74,.1) !important;
}

/* ─── DataFrame Styling ─── */
.stDataFrame {
    border-radius: var(--radius-sm) !important;
    overflow: hidden !important;
    border: 1px solid var(--border) !important;
}

/* ─── Expander ─── */
.streamlit-expanderHeader {
    background: var(--emerald-pale) !important;
    border-radius: var(--radius-sm) !important;
    font-weight: 500 !important;
    color: var(--emerald-dark) !important;
}

/* ─── Alerts ─── */
.stAlert {
    border-radius: var(--radius-sm) !important;
}

/* ─── Sidebar ─── */
.css-1d391kg { background: var(--emerald-dark) !important; }

/* ─── Login Card ─── */
.login-container {
    max-width: 460px;
    margin: 3rem auto;
    background: white;
    border-radius: 20px;
    padding: 2.5rem;
    box-shadow: var(--shadow-lg);
    border: 1px solid var(--border);
}
.login-header {
    text-align: center;
    margin-bottom: 2rem;
}
.login-logo {
    font-size: 3.5rem;
    display: block;
    margin-bottom: .5rem;
}
.login-title {
    font-family: 'Playfair Display', serif;
    font-size: 1.4rem;
    font-weight: 700;
    color: var(--emerald-dark) !important;
    line-height: 1.2;
}
.login-subtitle {
    font-size: .85rem;
    color: var(--muted) !important;
    margin-top: .3rem;
}
.login-divider {
    height: 2px;
    background: linear-gradient(90deg, transparent, var(--emerald-soft), transparent);
    margin: 1.5rem 0;
}

/* ─── Announcement Card ─── */
.announcement-card {
    background: linear-gradient(135deg, var(--emerald-pale) 0%, white 100%);
    border-left: 4px solid var(--emerald);
    border-radius: var(--radius-sm);
    padding: 1rem 1.2rem;
    margin-bottom: .8rem;
}
.announcement-card .ann-title {
    font-weight: 600;
    color: var(--emerald-dark) !important;
    font-size: .95rem;
}
.announcement-card .ann-date {
    font-size: .75rem;
    color: var(--muted) !important;
    margin-bottom: .3rem;
}
.announcement-card .ann-content {
    font-size: .87rem;
    color: var(--ink) !important;
    line-height: 1.6;
}

/* ─── Progress Bar ─── */
.progress-container {
    background: var(--emerald-pale);
    border-radius: 10px;
    height: 10px;
    overflow: hidden;
    margin-top: .4rem;
}
.progress-bar {
    height: 100%;
    background: linear-gradient(90deg, var(--emerald) 0%, var(--emerald-light) 100%);
    border-radius: 10px;
    transition: width .5s ease;
}

/* ─── Score Chip ─── */
.score-chip {
    display: inline-flex;
    align-items: center;
    gap: .3rem;
    background: var(--emerald-pale);
    color: var(--emerald-dark);
    font-weight: 600;
    font-size: .85rem;
    padding: .25rem .8rem;
    border-radius: 20px;
}

/* ─── Print Styles ─── */
@media print {
    .stButton, .stTabs, nav, .navbar { display: none !important; }
    .card { box-shadow: none !important; border: 1px solid #ddd !important; }
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden !important; }
.viewerBadge_container__1QSob { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ── Init DB ───────────────────────────────────────────────────────────────────
init_db()

# ── Session State Bootstrap ───────────────────────────────────────────────────
defaults = {
    "logged_in": False,
    "user_id": None,
    "username": None,
    "role": None,
    "name": None,
    "assigned_class": None,
}
for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

# ── Routing ───────────────────────────────────────────────────────────────────
if not st.session_state.logged_in:
    login_page()
else:
    role = st.session_state.role
    if role == "super_admin":
        super_admin_dashboard()
    elif role == "piket":
        piket_dashboard()
    elif role == "pengajar":
        pengajar_dashboard()
    elif role == "tahfizh":
        tahfizh_dashboard()
    elif role == "wali_kelas":
        wali_kelas_dashboard()
    elif role == "wali_santri":
        wali_santri_dashboard()
    else:
        st.error("Role tidak dikenali. Silakan hubungi Admin.")
        logout()
