import io
import math
from datetime import date

import matplotlib.patches as patches
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="OpakYou | Project Management",
    page_icon=":material/monitoring:",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT = [
    ("A", "Identifikasi kebutuhan produk", "-", 2, 1, 2, 3),
    ("B", "Riset pasar dan konsumen", "A", 3, 2, 3, 4),
    ("C", "Penentuan empat varian rasa", "B", 2, 1, 2, 3),
    ("D", "Seleksi pemasok bahan baku", "A", 3, 2, 3, 4),
    ("E", "Pengembangan formulasi empat varian rasa", "C,D", 4, 3, 4, 5),
    ("F", "Uji coba produksi empat varian", "E", 4, 3, 4, 7),
    ("G", "Evaluasi rasa dan revisi resep", "F", 3, 2, 3, 4),
    ("H", "Desain identitas merek Opakyou", "C", 3, 2, 3, 4),
    ("I", "Desain kemasan dan label", "G,H", 4, 3, 4, 6),
    ("J", "Pemeriksaan persyaratan label dan izin", "I", 2, 1, 2, 3),
    ("K", "Pengadaan bahan baku dan kemasan", "D,G,I", 3, 2, 3, 5),
    ("L", "Persiapan alat dan proses produksi", "G", 2, 1, 2, 3),
    ("M", "Produksi batch percobaan", "J,K,L", 3, 2, 3, 5),
    ("N", "Pengujian kualitas produk", "M", 4, 2, 4, 6),
    ("O", "Persiapan pemasaran dan foto produk", "G,I", 2, 1, 2, 3),
    ("P", "Evaluasi akhir, peluncuran, dan awal penjualan", "N,O", 2, 1, 2, 3),
]

# ---------- Styles ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@500;600;700;800&family=DM+Sans:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
h1,h2,h3,.hero-title,.section-title,.metric-value,.brand-name { font-family: 'Manrope', sans-serif; }

:root {
  --bg: #f6f8f6;
  --surface: #ffffff;
  --surface-alt: #f2f6f3;
  --ink: #17261d;
  --muted: #6b7c72;
  --line: #e3e9e5;
  --brand: #1f6a45;
  --brand-dark: #164d33;
  --brand-soft: #e9f3ee;
  --warn: #d97706;
  --danger: #dc4a3d;
  --radius: 16px;
  --shadow: 0 8px 24px rgba(23, 38, 29, 0.06);
}

.stApp { background: var(--bg); color: var(--ink); }
.block-container { max-width: 1360px; padding: 1.25rem 1.5rem 5.5rem 1.5rem; }
header[data-testid="stHeader"] { background: transparent; }

/* Sidebar (desktop) */
section[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #173e2b 0%, #24563a 100%);
  border-right: 1px solid #1f4a36;
}
section[data-testid="stSidebar"] > div { padding-top: 1rem; }
[data-testid="stSidebarCollapsedControl"] { color: #1f6a45; }

/* Top app bar */
.app-bar {
  display: flex; align-items: center; justify-content: space-between;
  gap: 16px; padding: 14px 20px; background: var(--surface);
  border: 1px solid var(--line); border-radius: 18px; box-shadow: var(--shadow);
  margin-bottom: 14px;
}
.brand { display: flex; align-items: center; gap: 12px; }
.brand-mark {
  width: 42px; height: 42px; border-radius: 12px; background: linear-gradient(135deg, #1f6a45, #2f8a5f);
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 800; font-size: 18px; letter-spacing: 0.5px;
}
.brand-name { font-size: 20px; font-weight: 800; color: var(--ink); line-height: 1.1; margin: 0; }
.brand-sub { font-size: 12px; color: var(--muted); margin-top: 2px; letter-spacing: 0.2px; }
.app-bar-right { display: flex; align-items: center; gap: 10px; }
.status-pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px;
  background: var(--brand-soft); color: var(--brand); border-radius: 999px;
  font-size: 12px; font-weight: 700;
}
.status-dot { width: 8px; height: 8px; border-radius: 50%; background: #22a06a; display: inline-block; }

/* Hero */
.hero {
  background: linear-gradient(120deg, #163f2d 0%, #245f43 55%, #2e7a56 100%);
  color: #fff; padding: 28px 30px; border-radius: 20px; margin: 6px 0 20px 0;
  box-shadow: 0 12px 30px rgba(22, 63, 45, 0.18);
}
.hero-kicker {
  font-size: 11px; font-weight: 800; letter-spacing: 1.6px; text-transform: uppercase;
  color: #cfe6d9; margin-bottom: 8px;
}
.hero-title { font-size: 30px; font-weight: 800; margin: 0; line-height: 1.2; color: #fff; }
.hero-desc { margin: 10px 0 0 0; color: #e4efe8; font-size: 15px; max-width: 820px; line-height: 1.6; }

/* Section */
.section-title { font-size: 20px; font-weight: 800; color: var(--ink); margin: 8px 0 12px 0; }
.section-caption { color: var(--muted); font-size: 14px; margin-top: -4px; margin-bottom: 14px; line-height: 1.6; }

/* Metric cards */
.metric-card {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 18px 20px; box-shadow: var(--shadow); min-height: 112px;
}
.metric-label { font-size: 12px; font-weight: 700; color: var(--muted); text-transform: uppercase; letter-spacing: 0.6px; }
.metric-value { font-size: 30px; font-weight: 800; color: var(--ink); margin-top: 8px; line-height: 1.1; }
.metric-sub { font-size: 12px; color: #7a8a81; margin-top: 8px; line-height: 1.5; }

/* Panel */
.panel {
  background: var(--surface); border: 1px solid var(--line); border-radius: var(--radius);
  padding: 20px; box-shadow: var(--shadow); margin-bottom: 16px;
}
.panel-title { font-size: 15px; font-weight: 800; color: var(--ink); margin-bottom: 8px; }
.panel p, .muted { color: var(--muted); font-size: 14px; line-height: 1.7; margin: 0; }

/* Sidebar brand */
.sidebar-brand {
  padding: 18px 16px; margin: 4px 0 18px 0;
  border: 1px solid rgba(255,255,255,0.16); border-radius: 14px;
  background: rgba(255,255,255,0.06);
}
.sidebar-brand .sb-name {
  font-family: 'Manrope', sans-serif; font-size: 24px; font-weight: 800;
  color: #ffffff; letter-spacing: 0.4px; line-height: 1.1;
}
.sidebar-brand .sb-sub {
  margin-top: 6px; font-size: 10px; font-weight: 700; letter-spacing: 1.4px;
  color: #d7e7dc; text-transform: uppercase;
}

/* Navigation (sidebar radio on desktop) */
section[data-testid="stSidebar"] div[data-testid="stRadio"] > label {
  display: block !important; color: #dce9df !important; font-size: 11px !important;
  font-weight: 800 !important; letter-spacing: 1.2px !important; text-transform: uppercase;
  margin: 0 0 10px 4px !important;
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] {
  display: flex; flex-direction: column; gap: 6px;
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label {
  margin: 0 !important; padding: 11px 12px !important; border-radius: 10px;
  border: 1px solid rgba(255,255,255,0.12); background: rgba(255,255,255,0.04);
  display: flex; align-items: center; gap: 10px; cursor: pointer; transition: all .18s ease;
  min-height: 46px;
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:hover {
  background: rgba(255,255,255,0.12); border-color: rgba(255,255,255,0.28);
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label p {
  font-size: 14px; font-weight: 650; color: #f2f7f3 !important; margin: 0;
  display: flex; align-items: center; gap: 10px;
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
  background: #f0c45a; border-color: #f0c45a; box-shadow: 0 4px 10px rgba(0,0,0,0.12);
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p {
  color: #173e2b !important; font-weight: 800;
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] input { display: none; }

/* Icon before nav labels (clean, no emoji) */
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label p::before {
  content: ""; display: inline-block; width: 18px; height: 18px; flex: 0 0 18px;
  background-color: currentColor;
  -webkit-mask-size: contain; mask-size: contain; -webkit-mask-repeat: no-repeat; mask-repeat: no-repeat;
  -webkit-mask-position: center; mask-position: center;
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(1) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3 13h8V3H3v10zm0 8h8v-6H3v6zm10 0h8V11h-8v10zm0-18v6h8V3h-8z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(2) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3 5h18v2H3V5zm0 6h18v2H3v-2zm0 6h18v2H3v-2z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M3 5h18v2H3V5zm0 6h18v2H3v-2zm0 6h18v2H3v-2z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(3) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M4 4h6v6H4V4zm10 0h6v6h-6V4zM4 14h6v6H4v-6zm11 1h-2v-2h2v-2h2v2h2v2h-2v2h-2v-2zm-5-7h4v2H10V8zM7 10h2v4H7v-4z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M4 4h6v6H4V4zm10 0h6v6h-6V4zM4 14h6v6H4v-6zm11 1h-2v-2h2v-2h2v2h2v2h-2v2h-2v-2zm-5-7h4v2H10V8zM7 10h2v4H7v-4z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(4) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M19 3H5a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2V5a2 2 0 00-2-2zm-9 14l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M19 3H5a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2V5a2 2 0 00-2-2zm-9 14l-5-5 1.41-1.41L10 14.17l7.59-7.59L19 8l-9 9z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(5) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M16 6l2.29 2.29-4.88 4.88-4-4L2 16.59 3.41 18l6-6 4 4 6.3-6.29L22 12V6h-6z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M16 6l2.29 2.29-4.88 4.88-4-4L2 16.59 3.41 18l6-6 4 4 6.3-6.29L22 12V6h-6z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(6) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M10 2h4v2h-4V2zM7 7h10v2H7V7zm-2 4h14v2H5v-2zm2 4h10v2H7v-2zm3 4h4v2h-4v-2z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M10 2h4v2h-4V2zM7 7h10v2H7V7zm-2 4h14v2H5v-2zm2 4h10v2H7v-2zm3 4h4v2h-4v-2z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(7) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M4 5h16v2H4V5zm2 4h8v2H6V9zm0 4h12v2H6v-2zm0 4h6v2H6v-2z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M4 5h16v2H4V5zm2 4h8v2H6V9zm0 4h12v2H6v-2zm0 4h6v2H6v-2z'/%3E%3C/svg%3E");
}
section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:nth-child(8) p::before {
  -webkit-mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6zm1 7V3.5L18.5 9H15zM8 13h8v2H8v-2zm0 4h8v2H8v-2zm0-8h4v2H8V9z'/%3E%3C/svg%3E");
  mask-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath d='M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8l-6-6zm1 7V3.5L18.5 9H15zM8 13h8v2H8v-2zm0 4h8v2H8v-2zm0-8h4v2H8V9z'/%3E%3C/svg%3E");
}

/* Buttons */
.stButton > button, .stDownloadButton > button {
  border-radius: 10px !important; font-weight: 700 !important;
  min-height: 44px; border: 1px solid var(--brand) !important;
}
.stButton > button {
  background: var(--brand) !important; color: #fff !important;
}
.stButton > button:hover { background: var(--brand-dark) !important; border-color: var(--brand-dark) !important; }
.stDownloadButton > button {
  background: #fff !important; color: var(--brand) !important;
}
.stDownloadButton > button:hover { background: var(--brand-soft) !important; }

/* Inputs */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
  border-radius: 10px !important;
}

/* Dataframe */
[data-testid="stDataFrame"] { border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }

/* Mobile: sidebar becomes bottom app bar */
@media (max-width: 768px) {
  .block-container { padding: 0.8rem 0.9rem 7.2rem 0.9rem; }
  .app-bar { padding: 12px 14px; border-radius: 14px; margin-bottom: 10px; }
  .brand-mark { width: 38px; height: 38px; font-size: 16px; }
  .brand-name { font-size: 18px; }
  .brand-sub { font-size: 11px; }
  .status-pill { display: none; }
  .hero { padding: 20px 18px; border-radius: 16px; margin-bottom: 16px; }
  .hero-title { font-size: 24px; }
  .hero-desc { font-size: 14px; }
  .metric-card { padding: 14px; min-height: 96px; }
  .metric-value { font-size: 24px; }

  [data-testid="stSidebarCollapsedControl"], [data-testid="stSidebarCollapseButton"] { display: none !important; }
  section[data-testid="stSidebar"] {
    position: fixed !important; left: 0 !important; right: 0 !important; bottom: 0 !important; top: auto !important;
    width: 100% !important; min-width: 100% !important; height: auto !important; min-height: 0 !important;
    transform: none !important; z-index: 999 !important;
    border-right: 0 !important; border-top: 1px solid #dfe7e2 !important;
    background: rgba(255,255,255,0.97) !important; box-shadow: 0 -6px 20px rgba(23,38,29,0.08);
    padding-bottom: env(safe-area-inset-bottom);
  }
  section[data-testid="stSidebar"] > div { padding: 8px 10px !important; height: auto !important; overflow: visible !important; }
  section[data-testid="stSidebar"] .sidebar-brand, section[data-testid="stSidebar"] .sidebar-note,
  section[data-testid="stSidebar"] div[data-testid="stRadio"] > label { display: none !important; }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] {
    display: grid !important; grid-template-columns: repeat(4, 1fr); gap: 4px;
  }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label {
    min-width: 0 !important; min-height: 0 !important; padding: 8px 2px !important; flex-direction: column; gap: 4px;
    border-radius: 10px; border: 1px solid transparent !important; background: transparent !important; justify-content: center;
  }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label p {
    font-size: 10px !important; line-height: 1.2; text-align: center; white-space: normal;
    color: #5f7067 !important; font-weight: 700 !important; display: flex; flex-direction: column; align-items: center; gap: 4px;
  }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label p::before {
    width: 20px; height: 20px; flex: 0 0 20px; background-color: #5f7067;
  }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) {
    background: #eaf4ee !important; border-color: #cfe3d8 !important; box-shadow: none !important;
  }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p { color: #1f6a45 !important; font-weight: 800 !important; }
  section[data-testid="stSidebar"] div[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p::before { background-color: #1f6a45; }
}

/* Very small phones: 4 cols x 2 rows still fits; tighten */
@media (max-width: 420px) {
  .hero-title { font-size: 22px; }
  div[data-testid="stRadio"] div[role="radiogroup"] label p { font-size: 9px; }
}
</style>
""",
    unsafe_allow_html=True,
)

# ---------- Session state ----------
if "activities" not in st.session_state:
    st.session_state.activities = pd.DataFrame(
        DEFAULT, columns=["Kode", "Aktivitas", "Pendahulu", "Durasi", "a", "m", "b"]
    )
if "project_name" not in st.session_state:
    st.session_state.project_name = "Pengembangan Produk Kerupuk Opak OpakYou"
if "sim_delays" not in st.session_state:
    st.session_state.sim_delays = {}
if "sim_selected" not in st.session_state:
    st.session_state.sim_selected = []


# ---------- Logic ----------
def calculate(df, use_pert=True, overrides=None, delays=None):
    d = df.copy().reset_index(drop=True)
    d["Kode"] = d.Kode.astype(str).str.strip().str.upper()
    codes = list(d.Kode)
    if len(codes) != len(set(codes)):
        raise ValueError("Kode aktivitas tidak boleh duplikat.")
    G = nx.DiGraph()
    G.add_nodes_from(codes)
    for _, r in d.iterrows():
        preds = (
            []
            if str(r.Pendahulu).strip() in ("", "-", "nan", "None")
            else [x.strip().upper() for x in str(r.Pendahulu).split(",")]
        )
        for p in preds:
            if p not in codes:
                raise ValueError(f"Pendahulu {p} pada aktivitas {r.Kode} tidak ditemukan.")
            G.add_edge(p, r.Kode)
    if not nx.is_directed_acyclic_graph(G):
        raise ValueError("Hubungan aktivitas membentuk siklus. Periksa data pendahulu.")
    durations = {}
    for _, r in d.iterrows():
        dur = float(r.Durasi) if not use_pert else (float(r.a) + 4 * float(r.m) + float(r.b)) / 6
        if overrides and r.Kode in overrides:
            dur = float(overrides[r.Kode])
        durations[r.Kode] = dur
    ES = {}
    EF = {}
    for n in nx.topological_sort(G):
        base = max([EF[p] for p in G.predecessors(n)] or [0])
        delay = float(delays.get(n, 0)) if delays else 0
        ES[n] = base + delay
        EF[n] = ES[n] + durations[n]
    project = max(EF.values()) if EF else 0
    LF = {}
    LS = {}
    for n in reversed(list(nx.topological_sort(G))):
        LF[n] = min([LS[s] for s in G.successors(n)] or [project])
        LS[n] = LF[n] - durations[n]
    rows = []
    for _, r in d.iterrows():
        n = r.Kode
        slack = LS[n] - ES[n]
        delay = float(delays.get(n, 0)) if delays else 0
        rows.append(
            {
                "Kode": n,
                "Aktivitas": r.Aktivitas,
                "Pendahulu": r.Pendahulu,
                "Durasi": durations[n],
                "Tunda": delay,
                "ES": ES[n],
                "EF": EF[n],
                "LS": LS[n],
                "LF": LF[n],
                "Slack": slack,
                "Kritis": "Ya" if abs(slack) < 1e-7 else "Tidak",
            }
        )
    return G, pd.DataFrame(rows), project


def make_aon(G, result):
    """Buat diagram AON bergaya node kuadran."""
    from matplotlib.patches import Circle, FancyArrowPatch, Patch, Wedge

    topo = list(nx.topological_sort(G))
    level = {}
    for n in topo:
        level[n] = 0 if G.in_degree(n) == 0 else 1 + max(level[p] for p in G.predecessors(n))
    layers = {}
    for n in topo:
        layers.setdefault(level[n], []).append(n)
    order = {n: i for i, n in enumerate(topo)}
    for _ in range(3):
        for lev in sorted(layers):
            if lev == 0:
                continue
            layers[lev].sort(key=lambda n: sum(order[p] for p in G.predecessors(n)) / max(1, G.in_degree(n)))
            order.update({n: i for i, n in enumerate(layers[lev])})

    max_count = max((len(v) for v in layers.values()), default=1)
    x_gap = 2.35
    y_gap = 1.65
    pos = {}
    for lev, nodes in layers.items():
        height = (len(nodes) - 1) * y_gap
        for i, n in enumerate(nodes):
            pos[n] = (lev * x_gap, height / 2 - i * y_gap)

    lookup = result.set_index("Kode")
    fig_w = max(13, (max(layers.keys(), default=0) + 1) * 2.45 + 1.5)
    fig_h = max(7, max_count * 1.85 + 2.0)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.set_facecolor("#fbfcfa")

    for u, v in G.edges:
        x1, y1 = pos[u]
        x2, y2 = pos[v]
        arrow = FancyArrowPatch(
            (x1 + 0.49, y1),
            (x2 - 0.49, y2),
            arrowstyle="-|>",
            mutation_scale=15,
            linewidth=1.65,
            color="#718277",
            connectionstyle="arc3,rad=0.06",
            zorder=1,
            shrinkA=2,
            shrinkB=2,
        )
        ax.add_patch(arrow)

    radius = 0.48
    for n, (x, y) in pos.items():
        r = lookup.loc[n]
        critical = r.Kritis == "Ya"
        colors = ["#62b6df", "#e7a51d", "#aeb6bd", "#48b99b"]
        wedges = [(90, 180), (0, 90), (180, 270), (270, 360)]
        for (a1, a2), color in zip(wedges, colors):
            ax.add_patch(Wedge((x, y), radius, a1, a2, facecolor=color, edgecolor="white", linewidth=1.35, zorder=3))
        ax.add_patch(Circle((x, y), radius, facecolor="none", edgecolor="#d62828" if critical else "#285c35", linewidth=3.0, zorder=5))
        ax.plot([x, x], [y - radius, y + radius], color="white", linewidth=1.5, zorder=5)
        ax.plot([x - radius, x + radius], [y, y], color="white", linewidth=1.5, zorder=5)
        ax.add_patch(
            patches.Rectangle(
                (x - 0.145, y - radius * 0.91),
                0.29,
                radius * 1.82,
                facecolor="#f8d77c",
                edgecolor="white",
                linewidth=1.1,
                zorder=6,
            )
        )
        fmt = lambda value: f"{value:.1f}".rstrip("0").rstrip(".")
        qstyle = dict(ha="center", va="center", fontsize=9.2, fontweight="bold", color="white", zorder=7)
        ax.text(x - 0.29, y + 0.22, fmt(r.ES), **qstyle)
        ax.text(x + 0.29, y + 0.22, fmt(r.EF), **qstyle)
        ax.text(x - 0.29, y - 0.22, fmt(r.LS), **qstyle)
        ax.text(x + 0.29, y - 0.22, fmt(r.LF), **qstyle)
        ax.text(x, y + 0.105, n, ha="center", va="center", fontsize=10.5, fontweight="800", color="#173e2b", zorder=8)
        ax.text(x, y - 0.13, f"{r.Durasi:g}", ha="center", va="center", fontsize=9, fontweight="bold", color="#173e2b", zorder=8)
        ax.text(
            x,
            y - radius - 0.20,
            f"Slack = {fmt(r.Slack)}",
            ha="center",
            va="top",
            fontsize=8.5,
            color="#c62828" if critical else "#42614b",
            fontweight="bold",
            zorder=8,
        )

    ax.text(
        0.01,
        1.025,
        "KIRI ATAS: ES     KANAN ATAS: EF     KIRI BAWAH: LS     KANAN BAWAH: LF",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=9,
        color="#52665a",
        fontweight="bold",
    )
    ax.legend(
        handles=[
            Patch(facecolor="#d62828", label="Aktivitas kritis (Slack = 0)"),
            Patch(facecolor="#285c35", label="Aktivitas nonkritis"),
        ],
        loc="upper right",
        frameon=False,
        ncol=2,
        fontsize=9,
        bbox_to_anchor=(1, 1.075),
    )
    ax.set_title(
        "DIAGRAM JARINGAN AON - PROYEK PENGEMBANGAN PRODUK OPAKYOU",
        fontsize=15,
        fontweight="bold",
        color="#173e2b",
        pad=27,
    )
    xs = [p[0] for p in pos.values()]
    ys = [p[1] for p in pos.values()]
    ax.set_xlim(min(xs) - 1.0, max(xs) + 1.0)
    ax.set_ylim(min(ys) - 1.0, max(ys) + 1.05)
    ax.axis("off")
    fig.tight_layout(pad=1.8)
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=240, bbox_inches="tight", facecolor="#fbfcfa")
    plt.close(fig)
    out.seek(0)
    return out


def make_gantt(result):
    """Gantt chart lebar dengan label rapi dan skala waktu jelas."""
    from matplotlib.patches import Patch

    r = result.sort_values(["ES", "Kode"], ascending=[True, True]).reset_index(drop=True)
    n = len(r)
    fig_h = max(7.5, n * 0.52 + 2.2)
    fig, ax = plt.subplots(figsize=(16, fig_h))
    fig.patch.set_facecolor("#fbfcfa")
    ax.set_facecolor("#fbfcfa")
    for i, row in r.iterrows():
        color = "#d64b3c" if row.Kritis == "Ya" else "#4d8a5d"
        ax.barh(i, row.Durasi, left=row.ES, height=0.62, color=color, edgecolor="white", linewidth=1.2, zorder=3)
        dur_label = f"{row.Durasi:.1f}".rstrip("0").rstrip(".")
        label = f"{row.Kode}  |  {dur_label} hari"
        if row.Durasi >= 1.4:
            ax.text(row.ES + row.Durasi / 2, i, label, ha="center", va="center", color="white", fontsize=8.2, fontweight="bold", zorder=4)
        else:
            ax.text(row.EF + 0.12, i, label, ha="left", va="center", color="#26382c", fontsize=8, zorder=4)
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{row.Kode}  -  {row.Aktivitas}" for _, row in r.iterrows()], fontsize=8.5)
    ax.invert_yaxis()
    xmax = max(1, math.ceil(float(r.EF.max())))
    ax.set_xlim(0, xmax + 1)
    ax.set_xticks(range(0, xmax + 1))
    ax.set_xlabel("Waktu pelaksanaan (hari)", fontsize=10, fontweight="bold", labelpad=10)
    ax.set_title("GANTT CHART - JADWAL PROYEK OPAKYOU", fontsize=16, fontweight="bold", color="#173e2b", pad=18)
    ax.grid(axis="x", linestyle="--", linewidth=0.8, alpha=0.28, zorder=0)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#cbd5cc")
    ax.legend(
        handles=[Patch(color="#d64b3c", label="Aktivitas kritis"), Patch(color="#4d8a5d", label="Aktivitas nonkritis")],
        loc="upper right",
        frameon=True,
        facecolor="white",
        edgecolor="#e2e9e2",
        fontsize=9,
    )
    fig.tight_layout(pad=2)
    out = io.BytesIO()
    fig.savefig(out, format="png", dpi=240, bbox_inches="tight", facecolor="#fbfcfa")
    plt.close(fig)
    out.seek(0)
    return out


# ---------- UI helpers ----------
def hero(kicker, title, desc):
    st.markdown(
        f"""
<div class="hero">
  <div class="hero-kicker">{kicker}</div>
  <h1 class="hero-title">{title}</h1>
  <p class="hero-desc">{desc}</p>
</div>
""",
        unsafe_allow_html=True,
    )


def metric_card(col, label, value, sub=""):
    col.markdown(
        f"""
<div class="metric-card">
  <div class="metric-label">{label}</div>
  <div class="metric-value">{value}</div>
  <div class="metric-sub">{sub}</div>
</div>
""",
        unsafe_allow_html=True,
    )


def section_title(text, caption=""):
    st.markdown(f'<div class="section-title">{text}</div>', unsafe_allow_html=True)
    if caption:
        st.markdown(f'<div class="section-caption">{caption}</div>', unsafe_allow_html=True)


def simulation_controls(df, key_prefix="sim"):
    valid_codes = df["Kode"].astype(str).tolist()
    default_selected = [c for c in st.session_state.sim_selected if c in valid_codes]
    chosen = st.multiselect(
        "Aktivitas yang ditunda (mulai lebih lambat)",
        valid_codes,
        default=default_selected,
        key=f"{key_prefix}_selected",
        placeholder="Pilih satu atau lebih aktivitas",
    )
    st.session_state.sim_selected = chosen
    delays = {}
    if chosen:
        cols = st.columns(2)
        for i, code in enumerate(chosen):
            prev = float(st.session_state.sim_delays.get(code, 0.0))
            with cols[i % 2]:
                delays[code] = st.number_input(
                    f"Tunda mulai aktivitas {code} (hari)",
                    min_value=0.0,
                    max_value=365.0,
                    value=prev,
                    step=0.5,
                    key=f"{key_prefix}_delay_{code}",
                )
    # keep only selected
    st.session_state.sim_delays = {k: float(v) for k, v in delays.items() if float(v) > 0 or k in chosen}
    return {k: float(v) for k, v in delays.items()}


def get_sim_delays():
    # clean invalid
    return {k: float(v) for k, v in st.session_state.get("sim_delays", {}).items() if float(v) != 0}


def get_delay_inputs(df, key_prefix="delay"):
    """Input penundaan mulai (hari) per aktivitas. Default 0, tidak boleh negatif."""
    st.session_state.setdefault("delay_days", {})
    codes = df["Kode"].astype(str).tolist()
    labels = {row["Kode"]: f"{row['Kode']} - {row['Aktivitas']}" for _, row in df.iterrows()}
    selected = st.multiselect(
        "Pilih aktivitas yang ditunda",
        codes,
        default=[c for c in st.session_state.get("delay_selected", []) if c in codes],
        format_func=lambda x: labels.get(x, x),
        key=f"{key_prefix}_selected",
        placeholder="Pilih aktivitas (opsional)",
    )
    st.session_state["delay_selected"] = selected
    delays = {}
    if selected:
        cols = st.columns(min(3, len(selected)))
        for i, code in enumerate(selected):
            prev = float(st.session_state.get("delay_days", {}).get(code, 0.0))
            with cols[i % len(cols)]:
                delays[code] = st.number_input(
                    f"Tunda mulai {code} (hari)",
                    min_value=0.0,
                    max_value=365.0,
                    value=prev,
                    step=0.5,
                    key=f"{key_prefix}_val_{code}",
                )
    # simpan semua nilai yang dipilih (termasuk 0) agar konsisten, tapi hanya >0 yang dipakai hitung
    new_store = {k: float(v) for k, v in delays.items()}
    st.session_state["delay_days"] = new_store
    # juga sinkronkan ke sim_delays agar halaman Diagram AON lama/CPM/PERT lain bisa pakai
    st.session_state["sim_delays"] = {k: v for k, v in new_store.items() if v > 0}
    return {k: v for k, v in new_store.items() if v > 0}


def get_current_delays():
    return {k: float(v) for k, v in st.session_state.get("delay_days", {}).items() if float(v) > 0}


def get_latest_scenario():
    """Ambil skenario terakhir agar semua halaman analisis memakai simulasi yang sama."""
    history = st.session_state.get("scenario_history", [])
    return history[0] if history else None


def get_latest_overrides():
    """Kembalikan perubahan durasi aktivitas dari simulasi terakhir."""
    latest = get_latest_scenario()
    if not latest:
        return {}
    return {str(latest["Aktivitas"]): float(latest["Durasi Baru"])}


# ---------- Header & navigation ----------
st.markdown(
    """
<div class="app-bar">
  <div class="brand">
    <div class="brand-mark">OY</div>
    <div>
      <div class="brand-name">OpakYou</div>
      <div class="brand-sub">Project management workspace</div>
    </div>
  </div>
  <div class="app-bar-right">
    <div class="status-pill"><span class="status-dot"></span>Perencanaan aktif</div>
  </div>
</div>
""",
    unsafe_allow_html=True,
)

nav_items = ["Dashboard", "Proyek", "Data Aktivitas", "Diagram AON", "CPM", "PERT", "Simulasi Skenario", "Gantt Chart", "Laporan"]
with st.sidebar:
    st.markdown(
        """
<div class="sidebar-brand">
  <div class="sb-name">OPAKYOU</div>
  <div class="sb-sub">Project Management System</div>
</div>
""",
        unsafe_allow_html=True,
    )
    page = st.radio("Menu utama", nav_items, label_visibility="visible")
    st.markdown(
        '<div class="sidebar-note" style="margin-top:18px;padding:12px 4px;border-top:1px solid rgba(255,255,255,0.18);color:#d7e7dc;font-size:11px;line-height:1.6;">Workspace perencanaan proyek<br>OpakYou</div>',
        unsafe_allow_html=True,
    )

# ---------- Data ----------
try:
    df = st.session_state.activities.copy()
    G, res, total = calculate(df)
except Exception as e:
    st.error(str(e))
    st.stop()

# ---------- Pages ----------
if page == "Dashboard":
    hero(
        "Ringkasan proyek",
        "OpakYou project management",
        "Pantau perencanaan, jadwal, dan analisis jaringan proyek pengembangan produk kerupuk OpakYou dalam satu tampilan yang rapi.",
    )
    a, b, c, d = st.columns(4)
    metric_card(a, "Total aktivitas", len(df), "Aktivitas terdaftar")
    metric_card(b, "Durasi proyek", f"{total:g} hari", "Estimasi PERT")
    metric_card(c, "Aktivitas kritis", int((res.Kritis == "Ya").sum()), "Slack = 0")
    metric_card(d, "Varian produk", 4, "Pedas, bawang, daun bawang, daun jeruk")

    section_title("Ringkasan proyek")
    x, y = st.columns([1.2, 1], gap="large")
    with x:
        st.markdown(
            """
<div class="panel">
  <div class="panel-title">Tujuan proyek</div>
  <p>Mengelola tahapan pengembangan produk kerupuk OpakYou mulai dari identifikasi kebutuhan, riset, formulasi, produksi percobaan, pengujian kualitas, hingga peluncuran.</p>
</div>
""",
            unsafe_allow_html=True,
        )
        section_title("Aktivitas terbaru", "Daftar ringkas aktivitas beserta waktu mulai/selesai paling awal.")
        st.dataframe(
            res[["Kode", "Aktivitas", "Durasi", "ES", "EF", "Slack", "Kritis"]],
            hide_index=True,
            width="stretch",
        )
    with y:
        section_title("Komposisi durasi", "Perbandingan durasi tiap aktivitas (hari).")
        st.bar_chart(res.set_index("Kode")[["Durasi"]], height=320)
        st.markdown(
            """
<div class="panel">
  <div class="panel-title">Cara menggunakan</div>
  <p>Gunakan menu navigasi untuk mengelola data aktivitas, melihat analisis CPM/PERT, menjalankan simulasi penundaan, serta mengunduh diagram dan laporan.</p>
</div>
""",
            unsafe_allow_html=True,
        )

elif page == "Proyek":
    hero("Informasi proyek", "Proyek OpakYou", "Informasi dasar proyek pengembangan produk kerupuk OpakYou.")
    total_activities = len(df)
    project_start = date(2026, 1, 1)
    project_target = 60
    details = [
        ("Kode Proyek", "OPK-001"),
        ("Nama Proyek", "Pengembangan Produk Kerupuk OpakYou"),
        ("Deskripsi", "Proyek pengembangan produk kerupuk OpakYou yang mencakup riset pasar, penentuan varian rasa, formulasi, pengadaan bahan, produksi percobaan, pengujian kualitas, persiapan pemasaran, hingga peluncuran."),
        ("Tanggal Mulai", "01 Januari 2026"),
        ("Target Penyelesaian", f"{project_target} hari kerja"),
        ("Jumlah Aktivitas", f"{total_activities} aktivitas"),
        ("Varian Produk", "Pedas, bawang, daun bawang, dan daun jeruk"),
    ]
    for label, value in details:
        left, right = st.columns([1, 2])
        with left:
            st.markdown(f"**{label}**")
        with right:
            st.write(value)
        st.divider()
    st.caption("Seluruh informasi dan aktivitas pada halaman ini menggunakan data proyek OpakYou.")

elif page == "Data Aktivitas":
    hero("Data proyek", "Data aktivitas", "Kelola daftar aktivitas, durasi, estimasi PERT, dan hubungan pendahulu dengan mudah.")
    section_title("Daftar aktivitas", "Periksa dan perbarui data dasar yang digunakan untuk seluruh perhitungan.")
    st.dataframe(df, width="stretch", hide_index=True)

    section_title("Tambah aktivitas")
    with st.form("add_activity", clear_on_submit=True):
        c1, c2 = st.columns(2)
        code = c1.text_input("Kode aktivitas", placeholder="Contoh: Q")
        name = c2.text_input("Nama aktivitas", placeholder="Nama kegiatan")
        pred = c1.text_input("Pendahulu (pisahkan koma, atau -)", value="-")
        dur = c2.number_input("Durasi (hari)", min_value=1, max_value=365, value=2)
        aa, mm, bb = st.columns(3)
        av = aa.number_input("Optimistis (a)", min_value=1, max_value=365, value=1)
        mv = mm.number_input("Paling mungkin (m)", min_value=1, max_value=365, value=2)
        bv = bb.number_input("Pesimistis (b)", min_value=1, max_value=365, value=3)
        submitted = st.form_submit_button("Tambahkan aktivitas", width="stretch", icon=":material/add:")
        if submitted:
            if not code.strip() or not name.strip():
                st.error("Kode dan nama aktivitas wajib diisi.")
            elif code.upper() in df.Kode.astype(str).str.upper().tolist():
                st.error("Kode aktivitas sudah digunakan.")
            elif not (av <= mv <= bv):
                st.error("Urutan estimasi harus a <= m <= b.")
            else:
                st.session_state.activities = pd.concat(
                    [
                        df,
                        pd.DataFrame(
                            [[code.upper(), name, pred or "-", dur, av, mv, bv]],
                            columns=df.columns,
                        ),
                    ],
                    ignore_index=True,
                )
                st.success("Aktivitas berhasil ditambahkan.")
                st.rerun()

    section_title("Ubah atau hapus aktivitas")
    selected = st.selectbox("Pilih kode aktivitas", df.Kode.tolist())
    row = df[df.Kode == selected].iloc[0]
    with st.form("edit_activity"):
        c1, c2 = st.columns(2)
        nm = c1.text_input("Nama aktivitas", row.Aktivitas)
        pr = c2.text_input("Pendahulu", row.Pendahulu)
        du = c1.number_input("Durasi (hari)", min_value=1, max_value=365, value=int(row.Durasi))
        ea, em, eb = st.columns(3)
        av2 = ea.number_input("Optimistis (a)", min_value=1, max_value=365, value=int(row.a))
        mv2 = em.number_input("Paling mungkin (m)", min_value=1, max_value=365, value=int(row.m))
        bv2 = eb.number_input("Pesimistis (b)", min_value=1, max_value=365, value=int(row.b))
        save = st.form_submit_button("Simpan perubahan", width="stretch", icon=":material/save:")
        if save:
            if not (av2 <= mv2 <= bv2):
                st.error("Pastikan a <= m <= b.")
            else:
                idx = st.session_state.activities.index[st.session_state.activities.Kode == selected][0]
                for col, val in [
                    ("Aktivitas", nm),
                    ("Pendahulu", pr),
                    ("Durasi", du),
                    ("a", av2),
                    ("m", mv2),
                    ("b", bv2),
                ]:
                    st.session_state.activities.loc[idx, col] = val
                st.success("Perubahan berhasil disimpan.")
                st.rerun()
    if st.button("Hapus aktivitas terpilih", type="secondary", icon=":material/delete:"):
        st.session_state.activities = st.session_state.activities[
            st.session_state.activities.Kode != selected
        ].reset_index(drop=True)
        st.rerun()

elif page == "Diagram AON":
    hero("Jaringan proyek", "Diagram AON", "Diagram mengikuti penundaan mulai pada simulasi skenario terbaru, durasi aktivitas tetap sama seperti durasi awal.")
    delays = get_current_delays()

    G, res, total = calculate(df, use_pert=True)
    G_sim, res_sim, total_sim = calculate(df, use_pert=True, delays=delays)

    section_title("Sebelum simulasi", "Diagram AON berdasarkan durasi PERT awal.")
    img = make_aon(G, res)
    st.image(img, width="stretch")
    st.download_button("Unduh diagram AON sebelum simulasi (PNG)", img.getvalue(), "diagram_aon_sebelum_simulasi.png", "image/png", icon=":material/download:")

    section_title("Sesudah simulasi", "Diagram AON setelah penundaan mulai diterapkan (durasi tetap).")
    img_sim = make_aon(G_sim, res_sim)
    st.image(img_sim, width="stretch")
    st.download_button("Unduh diagram AON sesudah simulasi (PNG)", img_sim.getvalue(), "diagram_aon_sesudah_simulasi.png", "image/png", icon=":material/download:")

    if delays:
        st.success("Diagram menggunakan simulasi penundaan: " + ", ".join([f"{k} ditunda {v:g} hari" for k, v in delays.items()]) + f". Durasi proyek PERT: {total:g} menjadi {total_sim:g} hari.")
    else:
        st.info("Belum ada simulasi penundaan. Atur di halaman CPM/PERT/Simulasi Skenario untuk melihat diagram sesudah simulasi.")

elif page == "CPM":
    hero("Analisis jadwal", "Analisis CPM", "Hitung jadwal proyek dengan metode Critical Path Method berdasarkan durasi tetap setiap aktivitas.")
    G_cpm_base, res_cpm, total_cpm = calculate(df, use_pert=False)

    section_title("Sebelum simulasi", "Hasil CPM dasar tanpa penundaan.")
    a, b, c = st.columns(3)
    metric_card(a, "Estimasi durasi", f"{total_cpm:g} hari", "Berdasarkan durasi awal")
    metric_card(b, "Jalur kritis", " - ".join(res_cpm.loc[res_cpm.Kritis == "Ya", "Kode"].tolist()), "Aktivitas dengan slack nol")
    metric_card(c, "Aktivitas nonkritis", int((res_cpm.Kritis == "Tidak").sum()), "Memiliki slack")
    st.dataframe(res_cpm[["Kode", "Aktivitas", "Pendahulu", "Durasi", "ES", "EF", "LS", "LF", "Slack", "Kritis"]], width="stretch", hide_index=True)

    section_title("Diagram AON CPM", "Diagram jaringan AON berdasarkan hasil perhitungan CPM dasar.")
    aon_cpm_img = make_aon(G_cpm_base, res_cpm)
    st.image(aon_cpm_img, width="stretch")
    st.caption("Merah = aktivitas kritis (slack = 0). Hijau = aktivitas nonkritis.")

    section_title("Pengaturan simulasi penundaan mulai", "Masukkan lama penundaan mulai aktivitas (hari). Nilai 0 berarti tidak ditunda.")
    delays = get_delay_inputs(df, key_prefix="cpm")
    st.info("Simulasi ini menunda waktu mulai aktivitas. Durasi aktivitas tetap sama seperti durasi awal.")

    G_cpm_sim, res_cpm_sim, total_cpm_sim = calculate(df, use_pert=False, delays=delays)

    section_title("Sesudah simulasi", "Hasil CPM setelah penundaan mulai diterapkan (durasi tetap).")
    a, b, c = st.columns(3)
    metric_card(a, "Durasi proyek", f"{total_cpm_sim:g} hari", "Setelah simulasi")
    metric_card(b, "Perubahan", f"{total_cpm_sim-total_cpm:+g} hari", "Dibanding jadwal awal")
    metric_card(c, "Jalur kritis", " - ".join(res_cpm_sim.loc[res_cpm_sim.Kritis == "Ya", "Kode"].tolist()), "Setelah simulasi")

    st.markdown("**Diagram AON CPM sesudah simulasi**")
    aon_cpm_sim_img = make_aon(G_cpm_sim, res_cpm_sim)
    st.image(aon_cpm_sim_img, width="stretch")
    st.download_button("Unduh diagram AON CPM sesudah simulasi (PNG)", aon_cpm_sim_img.getvalue(), "diagram_aon_cpm_sesudah_simulasi.png", "image/png", icon=":material/download:")
    st.caption("Merah = aktivitas kritis (slack = 0). Hijau = aktivitas nonkritis.")

    st.dataframe(res_cpm_sim[["Kode", "Aktivitas", "Pendahulu", "Durasi", "Tunda", "ES", "EF", "LS", "LF", "Slack", "Kritis"]], width="stretch", hide_index=True)

    if delays:
        st.success("Simulasi penundaan aktif: " + ", ".join([f"{k} ditunda {v:g} hari" for k, v in delays.items()]) + ".")
    else:
        st.info("Belum ada penundaan (semua tunda = 0). Hasil sesudah simulasi sama dengan sebelum simulasi.")

    st.download_button("Unduh hasil CPM (sebelum simulasi)", res_cpm.to_csv(index=False).encode("utf-8-sig"), "hasil_cpm_sebelum_simulasi.csv", "text/csv", icon=":material/download:")
    st.download_button("Unduh hasil CPM (sesudah simulasi)", res_cpm_sim.to_csv(index=False).encode("utf-8-sig"), "hasil_cpm_sesudah_simulasi.csv", "text/csv", icon=":material/download:")

elif page == "PERT":
    hero("Analisis jadwal", "Analisis PERT", "Hitung estimasi durasi proyek dengan metode PERT berdasarkan nilai optimistis, paling mungkin, dan pesimistis.")
    G_pert_base, res_pert, total_pert = calculate(df, use_pert=True)

    section_title("Sebelum simulasi", "Hasil PERT dasar tanpa penundaan.")
    a, b, c = st.columns(3)
    metric_card(a, "Estimasi durasi", f"{total_pert:g} hari", "Durasi harapan PERT")
    metric_card(b, "Jalur kritis", " - ".join(res_pert.loc[res_pert.Kritis == "Ya", "Kode"].tolist()), "Aktivitas dengan slack nol")
    metric_card(c, "Aktivitas nonkritis", int((res_pert.Kritis == "Tidak").sum()), "Memiliki slack")
    show = res_pert.merge(df[["Kode", "a", "m", "b"]], on="Kode", how="left")[["Kode", "Aktivitas", "Pendahulu", "a", "m", "b", "Durasi", "ES", "EF", "LS", "LF", "Slack", "Kritis"]]
    st.dataframe(show, width="stretch", hide_index=True)

    section_title("Diagram AON PERT", "Diagram jaringan AON berdasarkan hasil perhitungan PERT dasar (durasi harapan TE).")
    aon_pert_img = make_aon(G_pert_base, res_pert)
    st.image(aon_pert_img, width="stretch")
    st.caption("Merah = aktivitas kritis (slack = 0). Hijau = aktivitas nonkritis.")

    section_title("Pengaturan simulasi penundaan mulai", "Masukkan lama penundaan mulai aktivitas (hari). Nilai 0 berarti tidak ditunda.")
    delays = get_delay_inputs(df, key_prefix="pert")
    st.info("Simulasi ini menunda waktu mulai aktivitas. Durasi aktivitas tetap sama seperti durasi awal.")

    G_pert_sim, res_pert_sim, total_pert_sim = calculate(df, use_pert=True, delays=delays)

    section_title("Sesudah simulasi", "Hasil PERT setelah penundaan mulai diterapkan (durasi TE tetap).")
    a, b, c = st.columns(3)
    metric_card(a, "Durasi proyek", f"{total_pert_sim:g} hari", "Setelah simulasi")
    metric_card(b, "Perubahan", f"{total_pert_sim-total_pert:+g} hari", "Dibanding jadwal awal")
    metric_card(c, "Jalur kritis", " - ".join(res_pert_sim.loc[res_pert_sim.Kritis == "Ya", "Kode"].tolist()), "Setelah simulasi")

    st.markdown("**Diagram AON PERT sesudah simulasi**")
    aon_pert_sim_img = make_aon(G_pert_sim, res_pert_sim)
    st.image(aon_pert_sim_img, width="stretch")
    st.download_button("Unduh diagram AON PERT sesudah simulasi (PNG)", aon_pert_sim_img.getvalue(), "diagram_aon_pert_sesudah_simulasi.png", "image/png", icon=":material/download:")
    st.caption("Merah = aktivitas kritis (slack = 0). Hijau = aktivitas nonkritis.")

    show_sim = res_pert_sim.merge(df[["Kode", "a", "m", "b"]], on="Kode", how="left")[["Kode", "Aktivitas", "Pendahulu", "a", "m", "b", "Durasi", "Tunda", "ES", "EF", "LS", "LF", "Slack", "Kritis"]]
    st.dataframe(show_sim, width="stretch", hide_index=True)

    if delays:
        st.success("Simulasi penundaan aktif: " + ", ".join([f"{k} ditunda {v:g} hari" for k, v in delays.items()]) + ".")
    else:
        st.info("Belum ada penundaan (semua tunda = 0). Hasil sesudah simulasi sama dengan sebelum simulasi.")

    st.download_button("Unduh hasil PERT (sebelum simulasi)", show.to_csv(index=False).encode("utf-8-sig"), "hasil_pert_sebelum_simulasi.csv", "text/csv", icon=":material/download:")
    st.download_button("Unduh hasil PERT (sesudah simulasi)", show_sim.to_csv(index=False).encode("utf-8-sig"), "hasil_pert_sesudah_simulasi.csv", "text/csv", icon=":material/download:")

elif page == "Simulasi Skenario":
    hero("Analisis what-if", "Simulasi skenario", "Simulasikan penundaan mulai aktivitas. Hasil simulasi akan otomatis digunakan oleh CPM, PERT, Diagram AON, dan Gantt Chart.")
    section_title("Pengaturan simulasi penundaan mulai", "Pilih aktivitas, tentukan lama penundaan mulai (hari), lalu jalankan perhitungan.")
    activity_options = df["Kode"].astype(str).tolist()
    labels = {row["Kode"]: f"{row['Kode']} - {row['Aktivitas']}" for _, row in df.iterrows()}
    chosen_code = st.selectbox("Aktivitas yang akan disimulasikan", activity_options, format_func=lambda x: labels[x])
    original_row = df[df["Kode"] == chosen_code].iloc[0]
    original_duration = float(original_row["Durasi"])
    delay_days = st.number_input("Lama penundaan mulai (hari)", min_value=0.0, max_value=365.0, value=0.0, step=0.5, key="scenario_delay_days")
    description = st.text_input("Keterangan skenario", placeholder="Contoh: aktivitas ditunda karena kendala bahan")

    if st.button("Jalankan simulasi", width="stretch", icon=":material/play_arrow:"):
        try:
            delays = {chosen_code: float(delay_days)} if float(delay_days) > 0 else {}
            _, base_cpm, base_cpm_total = calculate(df, use_pert=False)
            _, changed_cpm, changed_cpm_total = calculate(df, use_pert=False, delays=delays)
            _, base_pert, base_pert_total = calculate(df, use_pert=True)
            _, changed_pert, changed_pert_total = calculate(df, use_pert=True, delays=delays)
            changed_path_cpm = changed_cpm.loc[changed_cpm["Kritis"] == "Ya", "Kode"].tolist()
            changed_path_pert = changed_pert.loc[changed_pert["Kritis"] == "Ya", "Kode"].tolist()
            scenario = {
                "Aktivitas": chosen_code,
                "Nama Aktivitas": str(original_row["Aktivitas"]),
                "Durasi Awal": original_duration,
                "Tunda Mulai (hari)": float(delay_days),
                "Durasi Proyek Awal": float(base_cpm_total),
                "Durasi Proyek Simulasi": float(changed_cpm_total),
                "Perubahan": float(changed_cpm_total - base_cpm_total),
                "Durasi PERT Awal": float(base_pert_total),
                "Durasi PERT Simulasi": float(changed_pert_total),
                "Perubahan PERT": float(changed_pert_total - base_pert_total),
                "Jalur Kritis": " - ".join(changed_path_cpm),
                "Jalur Kritis PERT": " - ".join(changed_path_pert),
                "Keterangan": description.strip() or "Simulasi penundaan mulai aktivitas",
            }
            st.session_state.setdefault("scenario_history", [])
            st.session_state["scenario_history"].insert(0, scenario)
            st.session_state["delay_days"] = {chosen_code: float(delay_days)}
            st.session_state["delay_selected"] = [chosen_code] if float(delay_days) > 0 else []
            st.session_state["sim_delays"] = delays.copy()
            st.success("Simulasi berhasil! CPM, PERT, Diagram AON, dan Gantt Chart sekarang menggunakan penundaan mulai ini.")
            st.rerun()
        except Exception as e:
            st.error(f"Simulasi tidak dapat dihitung: {e}")

    history = st.session_state.get("scenario_history", [])
    if history:
        latest = history[0]
        delta = latest.get("Perubahan", 0)
        a, b, c = st.columns(3)
        metric_card(a, "Durasi CPM awal", f"{latest['Durasi Proyek Awal']:g} hari", "Sebelum simulasi")
        metric_card(b, "Durasi CPM simulasi", f"{latest['Durasi Proyek Simulasi']:g} hari", "Skenario terbaru")
        status = "Lebih cepat" if delta < 0 else ("Lebih lama" if delta > 0 else "Tidak berubah")
        metric_card(c, "Perubahan CPM", f"{delta:+g} hari", status)
        section_title("Hasil skenario terbaru", latest["Keterangan"])
        st.write(f"**Aktivitas:** {latest['Aktivitas']} - {latest['Nama Aktivitas']}")
        st.write(f"**Tunda mulai:** {latest.get('Tunda Mulai (hari)', 0):g} hari (durasi aktivitas tetap {latest['Durasi Awal']:g} hari)")
        st.write(f"**Jalur kritis CPM:** {latest['Jalur Kritis']}")
        st.write(f"**Durasi PERT:** {latest['Durasi PERT Awal']:g} hari menjadi {latest['Durasi PERT Simulasi']:g} hari ({latest['Perubahan PERT']:+g} hari)")
        st.write(f"**Jalur kritis PERT:** {latest['Jalur Kritis PERT']}")
        st.dataframe(pd.DataFrame([latest]), width="stretch", hide_index=True)
        section_title("Riwayat simulasi")
        st.dataframe(pd.DataFrame(history), width="stretch", hide_index=True)
        csv = pd.DataFrame(history).to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh riwayat simulasi (CSV)", csv, "riwayat_simulasi_opakyou.csv", "text/csv", icon=":material/download:")
    else:
        st.info("Belum ada simulasi. Jalankan satu skenario untuk memperbarui semua menu analisis.")
    st.markdown(
        '<div class="panel"><div class="panel-title">Catatan simulasi</div><p>Simulasi ini menunda waktu mulai aktivitas. Durasi aktivitas tetap sama seperti durasi awal.</p></div>',
        unsafe_allow_html=True,
    )

elif page == "Gantt Chart":
    hero("Jadwal proyek", "Gantt chart", "Timeline PERT mengikuti penundaan mulai pada simulasi skenario terbaru, durasi aktivitas tetap sama seperti durasi awal.")
    delays = get_current_delays()
    _, res, total = calculate(df, use_pert=True)
    _, res_sim, total_sim = calculate(df, use_pert=True, delays=delays)

    section_title("Sebelum simulasi", "Timeline berdasarkan jadwal PERT awal.")
    img = make_gantt(res)
    st.image(img, width="stretch")
    st.download_button("Unduh Gantt chart sebelum simulasi (PNG)", img.getvalue(), "gantt_sebelum_simulasi.png", "image/png", icon=":material/download:")

    section_title("Sesudah simulasi", "Timeline setelah penundaan mulai diterapkan (durasi tetap).")
    img_sim = make_gantt(res_sim)
    st.image(img_sim, width="stretch")
    st.download_button("Unduh Gantt chart sesudah simulasi (PNG)", img_sim.getvalue(), "gantt_sesudah_simulasi.png", "image/png", icon=":material/download:")

    a, b, c = st.columns(3)
    metric_card(a, "Durasi PERT awal", f"{total:g} hari", "Sebelum simulasi")
    metric_card(b, "Durasi PERT simulasi", f"{total_sim:g} hari", "Sesudah simulasi")
    metric_card(c, "Perubahan", f"{total_sim-total:+g} hari", "Dampak simulasi")
    if delays:
        st.success("Gantt Chart menggunakan simulasi penundaan: " + ", ".join([f"{k} ditunda {v:g} hari" for k, v in delays.items()]) + ".")
    else:
        st.info("Belum ada simulasi penundaan. Atur di halaman CPM/PERT/Simulasi Skenario untuk memperbarui Gantt Chart.")

elif page == "Laporan":
    hero("Laporan proyek", "Laporan proyek", "Ringkasan hasil analisis proyek yang siap diunduh untuk dokumentasi dan presentasi.")
    section_title("Ringkasan hasil")
    a, b, c = st.columns(3)
    metric_card(a, "Jumlah aktivitas", len(df), "Aktivitas proyek")
    metric_card(b, "Estimasi durasi", f"{total:g} hari", "Berdasarkan PERT")
    metric_card(c, "Aktivitas kritis", int((res.Kritis == "Ya").sum()), "Perlu diprioritaskan")
    st.markdown(
        f"""
<div class="panel">
  <div class="panel-title">Jalur kritis</div>
  <p>{" - ".join(res.loc[res.Kritis == "Ya", "Kode"].tolist())}</p>
</div>
""",
        unsafe_allow_html=True,
    )
    section_title("Detail hasil analisis")
    st.dataframe(res, width="stretch", hide_index=True)
    csv = (
        df.merge(res[["Kode", "ES", "EF", "LS", "LF", "Slack", "Kritis"]], on="Kode", how="left")
        .to_csv(index=False)
        .encode("utf-8-sig")
    )
    st.download_button("Unduh laporan lengkap (CSV)", csv, "laporan_proyek_opakyou.csv", "text/csv", icon=":material/download:")
    section_title("Unduhan visual")
    aon = make_aon(G, res)
    gantt = make_gantt(res)
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Unduh diagram AON (PNG)", aon.getvalue(), "diagram_aon_opakyou.png", "image/png", width="stretch", icon=":material/download:")
    with c2:
        st.download_button("Unduh Gantt chart (PNG)", gantt.getvalue(), "gantt_chart_opakyou.png", "image/png", width="stretch", icon=":material/download:")

st.markdown(
    '<div style="text-align:center;color:#7a8a81;font-size:12px;margin-top:28px;padding:8px 0;">OpakYou Project Management System</div>',
    unsafe_allow_html=True,
)

