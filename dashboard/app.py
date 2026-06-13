"""
Streamlit Dashboard for Waste Volume Prediction System
Interactive web application for waste volume forecasting and analysis
"""
import sys
from pathlib import Path
import base64

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
from textwrap import dedent
import plotly.express as px
import plotly.graph_objects as go

# Import custom modules
try:
    from predict import WasteVolumePredictor
    PREDICTOR_AVAILABLE = True
except:
    PREDICTOR_AVAILABLE = False


# Page configuration
st.set_page_config(
    page_title="Dashboard Prediksi Sampah",
    page_icon="♻️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    :root {
        --green-900: #013d32;
        --green-800: #04493d;
        --green-700: #0b6b3a;
        --green-600: #159947;
        --green-500: #22ad53;
        --green-100: #e9f7ee;
        --ink-900: #111827;
        --ink-700: #374151;
        --ink-500: #6b7280;
        --line: #e5e7eb;
        --surface: #ffffff;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background:
            radial-gradient(circle at top right, rgba(34, 173, 83, 0.08), transparent 32rem),
            linear-gradient(180deg, #ffffff 0%, #fbfcfb 100%);
        color: var(--ink-900);
    }

    .block-container {
        padding-top: 1.35rem;
        padding-bottom: 1.5rem;
        max-width: 1500px;
    }

    section[data-testid="stSidebar"] {
        background:
            radial-gradient(circle at 85% 10%, rgba(34, 173, 83, 0.18), transparent 12rem),
            linear-gradient(180deg, rgba(1, 61, 50, 0.99) 0%, rgba(0, 43, 37, 0.99) 100%);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    section[data-testid="stSidebar"] > div {
        padding: 1.25rem 1rem 1rem;
    }

    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] label {
        color: #eefdf4 !important;
    }

    .custom-nav {
        display: flex;
        flex-direction: column;
        gap: 0.42rem;
        margin: 0.2rem 0 1rem;
    }

    .custom-nav a,
    .custom-nav a:visited {
        min-height: 48px;
        display: flex;
        align-items: center;
        gap: 0.82rem;
        padding: 0.64rem 0.82rem;
        border-radius: 8px;
        border: 1px solid transparent;
        color: rgba(238, 253, 244, 0.9) !important;
        text-decoration: none !important;
        font-size: 0.98rem;
        font-weight: 650;
        line-height: 1.2;
        transition: all 160ms ease;
    }

    .custom-nav a:hover {
        color: #ffffff !important;
        background: rgba(255, 255, 255, 0.10);
        border-color: rgba(255, 255, 255, 0.10);
        transform: translateX(2px);
        text-decoration: none !important;
    }

    .custom-nav a.active {
        color: #ffffff !important;
        background: linear-gradient(90deg, #22ad53 0%, #16813e 100%);
        border-color: rgba(255, 255, 255, 0.16);
        box-shadow: 0 10px 22px rgba(0, 0, 0, 0.22);
        font-weight: 800;
    }

    .custom-nav .nav-icon {
        width: 24px;
        flex: 0 0 24px;
        display: inline-grid;
        place-items: center;
        font-size: 1.05rem;
        opacity: 0.98;
    }

    div[data-testid="stMetricValue"] {
        color: var(--ink-900);
        font-weight: 800;
        letter-spacing: 0;
    }

    div[data-testid="stMetricDelta"] {
        color: var(--green-600);
        font-weight: 600;
    }

    div[data-testid="stAlert"] {
        border-radius: 10px;
        border: 1px solid rgba(34, 173, 83, 0.18);
        background: #dcfce7;
        color: #14532d;
    }

    div[data-testid="stAlert"] * {
        color: #14532d !important;
    }

    label,
    .stSlider label,
    .stSelectbox label,
    .stNumberInput label,
    .stDateInput label {
        color: var(--ink-700) !important;
        font-weight: 700 !important;
    }

    .stSlider [data-baseweb="slider"] > div:nth-child(1) {
        background: #e5e7eb !important;
    }

    .stSlider [data-baseweb="slider"] div[role="slider"] {
        background-color: var(--green-600) !important;
        border-color: var(--green-600) !important;
        box-shadow: 0 0 0 4px rgba(21, 153, 71, 0.14) !important;
    }

    .stSlider [data-baseweb="slider"] div[role="slider"]::before,
    .stSlider [data-baseweb="slider"] div[role="slider"]::after {
        color: var(--green-700) !important;
    }

    .stDateInput input,
    .stNumberInput input,
    .stTextInput input,
    .stSelectbox div[data-baseweb="select"] > div {
        background: #ffffff !important;
        color: var(--ink-900) !important;
        border: 1px solid #d9e2dd !important;
        border-radius: 8px !important;
        box-shadow: 0 8px 20px rgba(15, 23, 42, 0.03) !important;
    }

    .stDateInput input:focus,
    .stNumberInput input:focus,
    .stTextInput input:focus,
    .stSelectbox div[data-baseweb="select"] > div:focus-within {
        border-color: var(--green-500) !important;
        box-shadow: 0 0 0 3px rgba(34, 173, 83, 0.14) !important;
    }

    .stSelectbox div[data-baseweb="select"] span,
    .stNumberInput button,
    .stNumberInput button svg {
        color: var(--ink-900) !important;
    }

    .stNumberInput button {
        background: #f4faf6 !important;
        border-color: #d9e2dd !important;
    }

    .stButton > button[kind="primary"],
    .stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(90deg, var(--green-600), var(--green-700)) !important;
        border: 1px solid var(--green-600) !important;
        color: #ffffff !important;
        border-radius: 8px !important;
        font-weight: 800 !important;
        box-shadow: 0 12px 24px rgba(21, 153, 71, 0.18) !important;
    }

    .stButton > button[kind="primary"]:hover,
    .stButton > button[data-testid="baseButton-primary"]:hover {
        background: linear-gradient(90deg, #1dad50, #0b6b3a) !important;
        border-color: var(--green-700) !important;
    }

    .stButton > button[kind="secondary"],
    .stButton > button[data-testid="baseButton-secondary"] {
        border-radius: 8px !important;
        border-color: #d9e2dd !important;
        color: var(--ink-700) !important;
        background: #ffffff !important;
    }

    .app-title {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 1rem;
        margin-bottom: 1.3rem;
    }

    .app-title h1 {
        margin: 0;
        color: var(--ink-900);
        font-size: clamp(1.7rem, 3vw, 2.25rem);
        font-weight: 800;
        letter-spacing: 0;
    }

    .app-title p {
        margin: 0.35rem 0 0;
        color: var(--ink-500);
        font-size: 0.98rem;
    }

    .status-row {
        display: flex;
        gap: 1rem;
        flex-wrap: wrap;
        justify-content: flex-end;
    }

    .status-pill {
        min-width: 170px;
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding: 0.75rem 0.95rem;
        border: 1px solid var(--line);
        border-radius: 14px;
        background: rgba(255, 255, 255, 0.86);
        box-shadow: 0 12px 28px rgba(15, 23, 42, 0.04);
    }

    .status-icon,
    .card-icon {
        width: 46px;
        height: 46px;
        display: grid;
        place-items: center;
        border-radius: 50%;
        background: var(--green-100);
        color: var(--green-700);
        font-size: 1.35rem;
        font-weight: 800;
    }

    .status-label,
    .card-label,
    .muted {
        color: var(--ink-500);
        font-size: 0.86rem;
    }

    .status-value {
        color: var(--ink-900);
        font-weight: 800;
        font-size: 1rem;
    }

    .metric-shell,
    .panel {
        border: 1px solid var(--line);
        background: rgba(255, 255, 255, 0.9);
        border-radius: 16px;
        box-shadow: 0 14px 32px rgba(15, 23, 42, 0.04);
    }

    .metric-shell {
        padding: 1.05rem 1.15rem 0.8rem;
        min-height: 170px;
    }

    .metric-top {
        display: flex;
        justify-content: space-between;
        gap: 1rem;
        align-items: flex-start;
    }

    .metric-value {
        margin-top: 0.35rem;
        color: var(--ink-900);
        font-size: 2rem;
        font-weight: 800;
        line-height: 1;
    }

    .metric-unit {
        color: var(--ink-500);
        font-size: 0.95rem;
        font-weight: 500;
    }

    .metric-delta {
        margin-top: 0.65rem;
        color: var(--green-700);
        font-weight: 600;
        font-size: 0.88rem;
    }

    .panel {
        padding: 1.15rem 1.25rem;
    }

    .panel-title {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.9rem;
        gap: 1rem;
    }

    .panel-title h3 {
        margin: 0;
        font-size: 1.08rem;
        font-weight: 800;
        color: var(--ink-900);
    }

    .small-button {
        border: 1px solid #d7dde2;
        border-radius: 8px;
        padding: 0.45rem 0.7rem;
        color: var(--ink-700);
        background: #ffffff;
        font-size: 0.85rem;
        white-space: nowrap;
    }

    .factor-item,
    .history-row,
    .model-row {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 0.85rem;
        border: 1px solid var(--line);
        border-radius: 10px;
        padding: 0.72rem;
        margin-bottom: 0.7rem;
        background: linear-gradient(90deg, rgba(245, 251, 247, 0.9), rgba(255, 255, 255, 0.9));
    }

    .factor-main,
    .model-main {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        min-width: 0;
    }

    .factor-icon {
        width: 42px;
        height: 42px;
        display: grid;
        place-items: center;
        border-radius: 9px;
        font-size: 1.15rem;
        background: #eef7ff;
    }

    .factor-name,
    .model-name {
        font-weight: 800;
        color: var(--ink-900);
        font-size: 0.95rem;
    }

    .factor-detail,
    .model-detail {
        color: var(--ink-500);
        font-size: 0.82rem;
        margin-top: 0.1rem;
    }

    .badge {
        border-radius: 7px;
        padding: 0.28rem 0.55rem;
        font-size: 0.78rem;
        font-weight: 700;
        white-space: nowrap;
    }

    .badge-green { background: #dcfce7; color: #16803b; }
    .badge-yellow { background: #fef3c7; color: #b45309; }
    .badge-red { background: #ffedd5; color: #ea580c; }

    .outline-link {
        width: 100%;
        border: 1px solid var(--green-500);
        color: var(--green-700);
        background: #ffffff;
        border-radius: 8px;
        padding: 0.62rem 0.75rem;
        text-align: center;
        font-weight: 800;
        margin-top: 0.1rem;
    }

    .history-row {
        border-width: 0 0 1px 0;
        border-radius: 0;
        padding: 0.55rem 0;
        background: transparent;
    }

    .history-date {
        color: var(--ink-500);
        font-size: 0.86rem;
    }

    .history-value {
        color: var(--ink-900);
        font-weight: 700;
    }

    .positive { color: var(--green-600); font-weight: 700; }
    .negative { color: #ef4444; font-weight: 700; }

    .sidebar-brand {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin: 0.2rem 0 1.65rem;
    }

    .brand-mark {
        width: 46px;
        height: 46px;
        border-radius: 10px;
        display: grid;
        place-items: center;
        background: linear-gradient(135deg, #45d16f, #177a3a);
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.18);
        color: #ffffff;
        font-size: 1.35rem;
        font-weight: 900;
    }

    .brand-title {
        font-weight: 800;
        font-size: 1rem;
        line-height: 1.25;
        color: #ffffff;
    }

    .sidebar-version {
        margin: -0.85rem 0 1rem;
        padding: 0.35rem 0.55rem;
        width: fit-content;
        border-radius: 999px;
        color: #bdf8ce;
        background: rgba(34, 173, 83, 0.16);
        border: 1px solid rgba(189, 248, 206, 0.18);
        font-size: 0.72rem;
        font-weight: 800;
        letter-spacing: 0;
    }

    .sidebar-promo {
        margin-top: 1.7rem;
        padding: 1rem;
        border-radius: 14px;
        background:
            linear-gradient(180deg, rgba(34, 173, 83, 0.22), rgba(255, 255, 255, 0.06));
        color: #e9fff1;
        border: 1px solid rgba(255, 255, 255, 0.08);
    }

    .sidebar-admin {
        margin-top: 1rem;
        padding: 0.85rem;
        border-radius: 12px;
        background: rgba(255, 255, 255, 0.08);
        color: #ffffff;
    }

    .main-header {
        font-size: 2rem;
        font-weight: bold;
        color: var(--ink-900);
        text-align: left;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: var(--ink-500);
        text-align: left;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #ffffff;
        padding: 1rem;
        border-radius: 12px;
        border: 1px solid var(--line);
    }
    .success-box {
        background-color: #e9f7ee;
        padding: 1rem;
        border-radius: 12px;
        border-left: 4px solid var(--green-600);
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 12px;
        border-left: 4px solid #ffc107;
    }

    @media (max-width: 900px) {
        .app-title {
            display: block;
        }
        .status-row {
            margin-top: 1rem;
            justify-content: flex-start;
        }
        .metric-value {
            font-size: 1.65rem;
        }
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_dataset():
    """Load dataset from CSV"""
    project_root = Path(__file__).parent.parent
    data_path = project_root / "data" / "raw" / "waste_dataset.csv"
    
    if data_path.exists():
        df = pd.read_csv(data_path)
        df['date'] = pd.to_datetime(df['date'])
        return df
    return None


@st.cache_resource
def load_predictor():
    """Load predictor model"""
    if PREDICTOR_AVAILABLE:
        try:
            predictor = WasteVolumePredictor()
            return predictor
        except FileNotFoundError:
            return None
    return None


def format_ton(value, decimals=1):
    """Format numbers with Indonesian decimal comma."""
    formatted = f"{value:,.{decimals}f}"
    return formatted.replace(",", "_").replace(".", ",").replace("_", ".")


def html(markup):
    """Render custom HTML without Markdown turning indentation into code blocks."""
    st.markdown(dedent(markup).strip(), unsafe_allow_html=True)


def clean_html(markup):
    """Return custom HTML without leading indentation."""
    return dedent(markup).strip()


def image_data_uri(image_path):
    """Embed a local image as a browser-safe data URI."""
    image_path = Path(image_path)
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def format_date_id(date_value):
    """Format a date using short Indonesian month names."""
    month_names = [
        "Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
        "Jul", "Agu", "Sep", "Okt", "Nov", "Des"
    ]
    if isinstance(date_value, str):
        date_value = pd.to_datetime(date_value)
    return f"{date_value.day} {month_names[date_value.month - 1]} {date_value.year}"


def make_sparkline(values):
    """Create a compact inline SVG sparkline for dashboard cards."""
    series = pd.Series(values).astype(float).tail(18)
    if series.empty:
        return ""

    min_v = float(series.min())
    max_v = float(series.max())
    span = max(max_v - min_v, 1)
    width = 320
    height = 58
    pad = 4
    points = []

    for idx, value in enumerate(series):
        x = pad + idx * ((width - pad * 2) / max(len(series) - 1, 1))
        y = height - pad - ((float(value) - min_v) / span) * (height - pad * 2)
        points.append(f"{x:.1f},{y:.1f}")

    first_x = points[0].split(",")[0]
    last_x = points[-1].split(",")[0]
    area_points = f"{points[0]} {' '.join(points)} {last_x},{height - pad} {first_x},{height - pad}"
    return clean_html(f"""
        <svg viewBox="0 0 {width} {height}" width="100%" height="58" preserveAspectRatio="none" aria-hidden="true">
            <defs>
                <linearGradient id="sparkFill" x1="0" x2="0" y1="0" y2="1">
                    <stop offset="0%" stop-color="#22ad53" stop-opacity="0.22"/>
                    <stop offset="100%" stop-color="#22ad53" stop-opacity="0"/>
                </linearGradient>
            </defs>
            <polygon points="{area_points}" fill="url(#sparkFill)"></polygon>
            <polyline points="{' '.join(points)}" fill="none" stroke="#159947" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"></polyline>
        </svg>
    """)


def metric_card(title, value, unit, delta, values, icon="&#128197;"):
    """Render a metric card that matches the dashboard visual style."""
    sparkline = make_sparkline(values)
    return clean_html(f"""
    <div class="metric-shell">
        <div class="metric-top">
            <div>
                <div class="card-label">{title}</div>
                <div class="metric-value">{value} <span class="metric-unit">{unit}</span></div>
                <div class="metric-delta">&#8593; {delta}</div>
            </div>
            <div class="card-icon">{icon}</div>
        </div>
        <div style="margin-top:0.65rem;">{sparkline}</div>
    </div>
    """)


def factor_item(icon, name, detail, badge, badge_class="badge-green", icon_bg="#eef7ff"):
    """Render one influence-factor row."""
    return clean_html(f"""
    <div class="factor-item">
        <div class="factor-main">
            <div class="factor-icon" style="background:{icon_bg};">{icon}</div>
            <div>
                <div class="factor-name">{name}</div>
                <div class="factor-detail">{detail}</div>
            </div>
        </div>
        <div class="badge {badge_class}">{badge}</div>
    </div>
    """)


def set_active_page(page_key):
    """Persist the selected sidebar page."""
    st.session_state["active_page"] = page_key


def page_dashboard_legacy():
    """Main Dashboard Page"""
    st.markdown('<div class="main-header">♻️ Sistem Prediksi Volume Sampah Kota</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Optimasi Pengangkutan Sampah dengan Machine Learning</div>', unsafe_allow_html=True)
    
    # Load data
    df = load_dataset()
    predictor = load_predictor()
    
    if df is None:
        st.error("❌ Dataset tidak ditemukan. Jalankan `python src/train_model.py` terlebih dahulu.")
        return
    
    if predictor is None:
        st.warning("⚠️ Model belum tersedia. Jalankan `python src/train_model.py` untuk melatih model.")
        return
    
    # Key Metrics
    st.subheader("📊 Statistik Utama")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_waste = df['waste_volume'].mean()
        st.metric("Rata-rata Volume Harian", f"{avg_waste:.2f} ton")
    
    with col2:
        total_days = len(df)
        st.metric("Total Data Harian", f"{total_days:,} hari")
    
    with col3:
        max_waste = df['waste_volume'].max()
        st.metric("Volume Maksimum", f"{max_waste:.2f} ton")
    
    with col4:
        min_waste = df['waste_volume'].min()
        st.metric("Volume Minimum", f"{min_waste:.2f} ton")
    
    st.markdown("---")
    
    # Quick predictions
    st.subheader("🔮 Prediksi Cepat")
    
    # Use latest data point for prediction
    latest_data = df.iloc[-1]
    
    sample_input = {
        'date': datetime.now().strftime("%Y-%m-%d"),
        'temperature': float(latest_data['temperature']),
        'rainfall': float(latest_data['rainfall']),
        'humidity': float(latest_data['humidity']),
        'holiday': int(latest_data['holiday']),
        'weekend': int(latest_data['weekend']),
        'population_density': float(latest_data['population_density']),
        'event_level': int(latest_data['event_level'])
    }
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        daily_pred = predictor.predict_daily(sample_input)
        st.metric("Prediksi Hari Ini", f"{daily_pred:.2f} ton", delta=f"{daily_pred - avg_waste:.2f}")
    
    with col2:
        weekly_pred = predictor.predict_weekly(sample_input)
        st.metric("Prediksi Mingguan", f"{weekly_pred['total_volume']:.2f} ton")
    
    with col3:
        monthly_pred = predictor.predict_monthly(sample_input)
        st.metric("Prediksi Bulanan", f"{monthly_pred['total_volume']:.2f} ton")
    
    # Fleet recommendation
    fleet = predictor.calculate_fleet_recommendation(daily_pred)
    st.info(f"🚛 **Rekomendasi Armada Hari Ini**: {fleet['trucks_needed']} truk (kapasitas {fleet['truck_capacity']} ton/truk, utilisasi {fleet['utilization_rate']}%)")
    
    st.markdown("---")
    
    # Trend visualization
    st.subheader("📈 Tren Volume Sampah")
    
    # Last 90 days
    df_recent = df.tail(90).copy()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_recent['date'],
        y=df_recent['waste_volume'],
        mode='lines',
        name='Volume Sampah',
        line=dict(color='steelblue', width=2)
    ))
    
    fig.update_layout(
        title="Volume Sampah 90 Hari Terakhir",
        xaxis_title="Tanggal",
        yaxis_title="Volume Sampah (ton)",
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def page_dashboard():
    """Main dashboard page styled after the provided reference."""
    df = load_dataset()
    predictor = load_predictor()

    if df is None:
        st.error("Dataset tidak ditemukan. Jalankan `python src/train_model.py` terlebih dahulu.")
        return

    if predictor is None:
        st.warning("Model belum tersedia. Jalankan `python src/train_model.py` untuk melatih model.")
        return

    latest_data = df.iloc[-1]
    today = datetime.now()
    avg_waste = float(df['waste_volume'].mean())

    sample_input = {
        'date': today.strftime("%Y-%m-%d"),
        'temperature': float(latest_data['temperature']),
        'rainfall': float(latest_data['rainfall']),
        'humidity': float(latest_data['humidity']),
        'holiday': 0,
        'weekend': 1 if today.weekday() >= 5 else 0,
        'population_density': float(latest_data['population_density']),
        'event_level': int(latest_data['event_level'])
    }

    daily_pred = predictor.predict_daily(sample_input)
    weekly_pred = predictor.predict_weekly(sample_input)
    monthly_pred = predictor.predict_monthly(sample_input)
    trend_values = df['waste_volume'].tail(18).tolist()

    html(
        f"""
        <div class="app-title">
            <div>
                <h1>Dashboard Prediksi Volume Sampah</h1>
                <p>Ringkasan prediksi volume sampah berdasarkan periode waktu</p>
            </div>
            <div class="status-row">
                <div class="status-pill">
                    <div class="status-icon">&#128197;</div>
                    <div>
                        <div class="status-label">Tanggal</div>
                        <div class="status-value">{format_date_id(today)}</div>
                    </div>
                </div>
                <div class="status-pill">
                    <div class="status-icon">&#9729;</div>
                    <div>
                        <div class="status-label">Cuaca</div>
                        <div class="status-value">{sample_input['temperature']:.0f}°C&nbsp;&nbsp;<span class="muted">Berawan</span></div>
                    </div>
                </div>
            </div>
        </div>
        """
    )

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            metric_card(
                "Prediksi Hari Ini",
                format_ton(daily_pred),
                "Ton",
                f"{abs(daily_pred - avg_waste) / avg_waste * 100:.1f}% dari rata-rata",
                trend_values[:-1] + [daily_pred]
            ),
            unsafe_allow_html=True
        )

    with col2:
        weekly_baseline = avg_waste * 7
        st.markdown(
            metric_card(
                "Prediksi Minggu Ini",
                format_ton(weekly_pred['total_volume']),
                "Ton",
                f"{abs(weekly_pred['total_volume'] - weekly_baseline) / weekly_baseline * 100:.1f}% dari rata-rata",
                trend_values[-12:] + [x['predicted_volume'] for x in weekly_pred['daily_predictions']]
            ),
            unsafe_allow_html=True
        )

    with col3:
        monthly_baseline = avg_waste * 30
        st.markdown(
            metric_card(
                "Prediksi Bulan Ini",
                format_ton(monthly_pred['total_volume']),
                "Ton",
                f"{abs(monthly_pred['total_volume'] - monthly_baseline) / monthly_baseline * 100:.1f}% dari rata-rata",
                trend_values + [monthly_pred['average_daily']]
            ),
            unsafe_allow_html=True
        )

    st.write("")

    actual_recent = df.tail(7).copy()
    actual_recent['label'] = actual_recent['date'].apply(format_date_id)
    future_df = pd.DataFrame(weekly_pred['daily_predictions'])
    future_df['date'] = pd.to_datetime(future_df['date'])
    future_df['label'] = future_df['date'].apply(format_date_id)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=actual_recent['label'],
        y=actual_recent['waste_volume'],
        mode='lines+markers',
        name='Volume Aktual',
        line=dict(color='#22ad53', width=3),
        marker=dict(color='#22ad53', size=7)
    ))
    fig.add_trace(go.Scatter(
        x=future_df['label'],
        y=future_df['predicted_volume'],
        mode='lines+markers',
        name='Prediksi',
        line=dict(color='#22ad53', width=3, dash='dash'),
        marker=dict(color='#22ad53', size=7)
    ))
    fig.add_vline(x=future_df['label'].iloc[0], line_color='rgba(21,153,71,0.20)', line_width=2)
    fig.add_annotation(
        x=future_df['label'].iloc[0],
        y=daily_pred,
        text=f"{format_ton(daily_pred)} Ton",
        showarrow=False,
        yshift=24,
        font=dict(color='#159947', size=13, family='Inter')
    )
    fig.update_layout(
        height=315,
        margin=dict(l=8, r=8, t=8, b=8),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        legend=dict(orientation='h', y=1.12, x=0, font=dict(color='#4b5563')),
        hovermode='x unified',
        xaxis=dict(showgrid=False, tickfont=dict(color='#4b5563'), title=None),
        yaxis=dict(
            title='Ton',
            titlefont=dict(color='#4b5563'),
            tickfont=dict(color='#4b5563'),
            gridcolor='rgba(107,114,128,0.18)',
            rangemode='tozero'
        )
    )

    left, right = st.columns([2.25, 1])
    with left:
        html(
            """
            <div class="panel">
                <div class="panel-title">
                    <h3>Prediksi Volume Sampah Harian</h3>
                    <div class="small-button">7 Hari ke Depan &#8964;</div>
                </div>
            """
        )
        st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
        html("</div>")

    with right:
        density_level = "Tinggi" if sample_input['population_density'] >= 9000 else "Normal"
        event_level = "Rendah" if sample_input['event_level'] <= 1 else "Sedang"
        density_detail = f"{sample_input['population_density']:,.0f} jiwa/km2".replace(",", ".")
        html(
            f"""
            <div class="panel">
                <div class="panel-title"><h3>Faktor yang Mempengaruhi</h3></div>
                {factor_item('&#9925;', 'Cuaca', f"Berawan, {sample_input['temperature']:.0f}°C", 'Normal', 'badge-green', '#e8f3ff')}
                {factor_item('&#128197;', 'Hari', 'Akhir pekan' if sample_input['weekend'] else 'Hari kerja', 'Sedang' if sample_input['weekend'] else 'Normal', 'badge-yellow' if sample_input['weekend'] else 'badge-green', '#eaf3ff')}
                {factor_item('&#127970;', 'Kepadatan Penduduk', density_detail, density_level, 'badge-red' if density_level == 'Tinggi' else 'badge-green', '#fff5df')}
                {factor_item('&#128205;', 'Event / Acara', f"Level {sample_input['event_level']}", event_level, 'badge-green' if event_level == 'Rendah' else 'badge-yellow', '#eaf8ee')}
                <div class="outline-link">Lihat Analisis Lengkap &#8594;</div>
            </div>
            """
        )

    st.write("")

    region_values = pd.Series({
        'Kecamatan A': daily_pred * 0.23,
        'Kecamatan B': daily_pred * 0.19,
        'Kecamatan C': daily_pred * 0.16,
        'Kecamatan D': daily_pred * 0.14,
        'Kecamatan E': daily_pred * 0.12,
        'Lainnya': daily_pred * 0.16,
    })
    donut = go.Figure(data=[go.Pie(
        labels=region_values.index,
        values=region_values.values,
        hole=0.62,
        marker=dict(colors=['#20a957', '#60c978', '#e7d955', '#f78b49', '#f2b72f', '#8c6bc7']),
        textinfo='none',
        sort=False
    )])
    donut.add_annotation(
        text=f"<b>{format_ton(daily_pred)}</b><br>Ton",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=17, color='#111827')
    )
    donut.update_layout(
        height=230,
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=True,
        legend=dict(orientation='v', x=0.78, y=0.5, font=dict(size=11, color='#4b5563'))
    )

    bottom_left, bottom_mid, bottom_right = st.columns([1.08, 1.2, 1])
    with bottom_left:
        html(
            """
            <div class="panel">
                <div class="panel-title"><h3>Distribusi Volume per Wilayah (Hari Ini)</h3></div>
            """
        )
        st.plotly_chart(donut, use_container_width=True, config={'displayModeBar': False})
        html("</div>")

    with bottom_mid:
        html(
            """
            <div class="panel">
                <div class="panel-title"><h3>Performa Model</h3></div>
                <div class="model-row">
                    <div class="model-main">
                        <div class="factor-icon" style="background:#eaf8ee;color:#16803b;">RF</div>
                        <div>
                            <div class="model-name">Random Forest</div>
                            <div class="model-detail">R2 Score&nbsp;&nbsp;<b style="color:#111827;">0.64</b></div>
                        </div>
                    </div>
                    <div class="model-detail">MAE<br><b style="color:#111827;">6.13</b></div>
                    <div class="model-detail">RMSE<br><b style="color:#111827;">7.82</b></div>
                </div>
                <div class="model-row">
                    <div class="model-main">
                        <div class="factor-icon" style="background:#159947;color:#ffffff;font-weight:900;">XG</div>
                        <div>
                            <div class="model-name">XGBoost</div>
                            <div class="model-detail">R2 Score&nbsp;&nbsp;<b style="color:#111827;">0.66</b></div>
                        </div>
                    </div>
                    <div class="model-detail">MAE<br><b style="color:#111827;">5.99</b></div>
                    <div class="model-detail">RMSE<br><b style="color:#111827;">7.56</b></div>
                </div>
                <div style="text-align:center;color:#0b6b3a;font-weight:800;margin-top:0.25rem;">Model terbaik: XGBoost</div>
            </div>
            """
        )

    with bottom_right:
        history_rows = []
        hist = actual_recent.tail(5).sort_values('date', ascending=False).reset_index(drop=True)
        for idx, row in hist.iterrows():
            if idx < len(hist) - 1:
                previous = hist.loc[idx + 1, 'waste_volume']
                change = (row['waste_volume'] - previous) / previous * 100
            else:
                change = 0.0
            change_class = "positive" if change >= 0 else "negative"
            sign = "+" if change >= 0 else ""
            history_rows.append(clean_html(
                f"""
                <div class="history-row">
                    <div class="history-date">{format_date_id(row['date'])}</div>
                    <div class="history-value">{format_ton(row['waste_volume'])} Ton</div>
                    <div class="{change_class}">{sign}{change:.1f}%</div>
                </div>
                """
            ))
        html(
            f"""
            <div class="panel">
                <div class="panel-title"><h3>Riwayat Prediksi Terbaru</h3></div>
                {''.join(history_rows)}
            </div>
            """
        )


def page_data_analysis():
    """Data Analysis Page"""
    html("""
    <div class="app-title">
        <div>
            <h1>Analisis Data Historis</h1>
            <p>Eksplorasi dataset, statistik, dan grafik pola volume sampah berdasarkan data historis.</p>
        </div>
    </div>
    """)
    
    df = load_dataset()
    
    if df is None:
        st.error("❌ Dataset tidak ditemukan. Jalankan `python src/train_model.py` terlebih dahulu.")
        return

    df = df.copy()
    
    html("""
    <div class="panel">
        <div class="panel-title"><h3>Tabel Data Historis Sampah</h3></div>
    """)
    st.dataframe(df.head(20), use_container_width=True)
    html("</div>")

    st.write("")
    
    html("""
    <div class="panel">
        <div class="panel-title"><h3>Tabel Statistik Deskriptif Dataset</h3></div>
    """)
    st.dataframe(df.describe(include=[np.number]), use_container_width=True)
    html("</div>")

    st.write("")
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Grafik Distribusi Volume Sampah</h3></div>
        """)
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(df['waste_volume'], bins=50, color='#159947', edgecolor='#0b6b3a', alpha=0.85)
        ax.set_xlabel('Volume Sampah (ton)', fontweight='bold')
        ax.set_ylabel('Frekuensi', fontweight='bold')
        ax.set_title('Grafik Distribusi Volume Sampah Harian', fontweight='bold')
        ax.grid(True, alpha=0.25)
        ax.set_facecolor('#fbfcfb')
        fig.patch.set_facecolor('white')
        st.pyplot(fig)
        html("</div>")
    
    with col2:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Grafik Rata-rata Volume per Hari</h3></div>
        """)
        day_names = ['Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu', 'Minggu']
        df['day_name'] = df['date'].dt.dayofweek.map(lambda x: day_names[x])
        daily_avg = df.groupby('day_name')['waste_volume'].mean().reindex(day_names)
        
        fig, ax = plt.subplots(figsize=(8, 5))
        daily_avg.plot(kind='bar', ax=ax, color='#22ad53', edgecolor='#0b6b3a')
        ax.set_xlabel('Hari', fontweight='bold')
        ax.set_ylabel('Rata-rata Volume (ton)', fontweight='bold')
        ax.set_title('Grafik Rata-rata Volume Sampah Berdasarkan Hari', fontweight='bold')
        ax.set_xticklabels(day_names, rotation=45)
        ax.grid(True, alpha=0.3, axis='y')
        ax.set_facecolor('#fbfcfb')
        fig.patch.set_facecolor('white')
        st.pyplot(fig)
        html("</div>")
    
    st.write("")
    
    # Monthly trends
    html("""
    <div class="panel">
        <div class="panel-title"><h3>Grafik Tren Rata-rata Volume Bulanan</h3></div>
    """)
    df['year_month'] = df['date'].dt.to_period('M').astype(str)
    monthly_avg = df.groupby('year_month')['waste_volume'].mean()
    
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=monthly_avg.index,
        y=monthly_avg.values,
        mode='lines+markers',
        name='Rata-rata Bulanan',
        line=dict(color='#159947', width=3),
        marker=dict(size=6, color='#22ad53')
    ))
    
    fig.update_layout(
        title="Grafik Tren Rata-rata Volume Sampah Bulanan",
        xaxis_title="Bulan",
        yaxis_title="Volume Sampah (ton)",
        height=400,
        hovermode='x unified',
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color='#374151'),
        yaxis=dict(gridcolor='rgba(107,114,128,0.18)')
    )
    
    st.plotly_chart(fig, use_container_width=True, config={'displayModeBar': False})
    html("</div>")

    st.write("")
    
    # Correlation heatmap
    html("""
    <div class="panel">
        <div class="panel-title"><h3>Grafik Heatmap Korelasi Antar Variabel</h3></div>
    """)
    
    correlation_cols = ['temperature', 'rainfall', 'humidity', 'holiday', 
                       'weekend', 'population_density', 'event_level', 'waste_volume']
    corr_matrix = df[correlation_cols].corr()
    
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr_matrix, annot=True, fmt='.2f', cmap='coolwarm', 
                center=0, square=True, ax=ax, cbar_kws={'label': 'Korelasi'})
    ax.set_title('Grafik Heatmap Korelasi Faktor terhadap Volume Sampah', fontweight='bold', fontsize=14)
    fig.patch.set_facecolor('white')
    st.pyplot(fig)
    html("</div>")


def page_prediction():
    """Prediction Page"""
    html("""
    <div class="app-title">
        <div>
            <h1>Prediksi Volume Sampah</h1>
            <p>Atur parameter cuaca, kalender, kepadatan, dan event untuk menghitung kebutuhan volume sampah.</p>
        </div>
    </div>
    """)
    
    predictor = load_predictor()
    
    if predictor is None:
        st.error("❌ Model belum tersedia. Jalankan `python src/train_model.py` untuk melatih model terlebih dahulu.")
        st.code("python src/train_model.py", language="bash")
        return
    
    st.success("Model siap digunakan.")
    
    st.markdown("---")
    
    # Input form
    st.subheader("Input Parameter Prediksi")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        input_date = st.date_input(
            "Tanggal",
            value=datetime.now(),
            min_value=datetime(2020, 1, 1),
            max_value=datetime(2030, 12, 31)
        )
        
        temperature = st.slider(
            "Suhu (°C)",
            min_value=24.0,
            max_value=35.0,
            value=29.5,
            step=0.5
        )
        
        rainfall = st.slider(
            "Curah Hujan (mm)",
            min_value=0.0,
            max_value=120.0,
            value=10.0,
            step=1.0
        )
    
    with col2:
        humidity = st.slider(
            "Kelembaban (%)",
            min_value=55.0,
            max_value=95.0,
            value=75.0,
            step=1.0
        )
        
        holiday = st.selectbox(
            "Hari Libur",
            options=["Tidak", "Ya"]
        )
        
        weekend = st.selectbox(
            "Akhir Pekan",
            options=["Tidak", "Ya"]
        )
    
    with col3:
        population_density = st.number_input(
            "Kepadatan Penduduk (jiwa/km²)",
            min_value=3000,
            max_value=15000,
            value=9000,
            step=100
        )
        
        event_level = st.slider(
            "Tingkat Event (0-5)",
            min_value=0,
            max_value=5,
            value=1,
            step=1
        )
    
    st.markdown("---")
    
    # Prediction button
    if st.button("Prediksi Sekarang", type="primary", use_container_width=True):
        # Prepare input
        input_data = {
            'date': input_date.strftime("%Y-%m-%d"),
            'temperature': float(temperature),
            'rainfall': float(rainfall),
            'humidity': float(humidity),
            'holiday': 1 if holiday == "Ya" else 0,
            'weekend': 1 if weekend == "Ya" else 0,
            'population_density': float(population_density),
            'event_level': int(event_level)
        }
        
        # Make predictions
        with st.spinner("Sedang melakukan prediksi..."):
            daily_pred = predictor.predict_daily(input_data)
            weekly_pred = predictor.predict_weekly(input_data)
            monthly_pred = predictor.predict_monthly(input_data)
        
        st.success("Prediksi berhasil.")
        
        st.markdown("---")
        
        # Display results
        st.subheader("Hasil Prediksi")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Prediksi Harian", f"{daily_pred:.2f} ton")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Prediksi Mingguan (7 hari)", f"{weekly_pred['total_volume']:.2f} ton")
            st.caption(f"Rata-rata: {weekly_pred['average_daily']:.2f} ton/hari")
            st.markdown('</div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card">', unsafe_allow_html=True)
            st.metric("Prediksi Bulanan (30 hari)", f"{monthly_pred['total_volume']:.2f} ton")
            st.caption(f"Rata-rata: {monthly_pred['average_daily']:.2f} ton/hari")
            st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Fleet recommendation
        st.subheader("Rekomendasi Armada")
        
        fleet = predictor.calculate_fleet_recommendation(daily_pred)
        
        st.markdown('<div class="success-box">', unsafe_allow_html=True)
        st.markdown(f"""
        **Rekomendasi untuk tanggal {input_date.strftime('%d %B %Y')}:**
        
        - **Jumlah Truk Diperlukan**: {fleet['trucks_needed']} unit
        - **Kapasitas per Truk**: {fleet['truck_capacity']} ton
        - **Total Kapasitas Armada**: {fleet['total_capacity']} ton
        - **Tingkat Utilisasi**: {fleet['utilization_rate']}%
        
        💡 Satu truk dapat mengangkut 8 ton sampah. Dengan prediksi volume {daily_pred:.2f} ton, 
        dibutuhkan {fleet['trucks_needed']} truk untuk mengangkut seluruh sampah.
        """)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Weekly breakdown
        st.subheader("Rincian Prediksi Mingguan")
        
        weekly_df = pd.DataFrame(weekly_pred['daily_predictions'])
        weekly_df['date'] = pd.to_datetime(weekly_df['date'])
        weekly_df['day_name'] = weekly_df['day_name'].str[:3]
        
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=weekly_df['day_name'] + '<br>' + weekly_df['date'].dt.strftime('%d/%m'),
            y=weekly_df['predicted_volume'],
            marker_color='#159947',
            text=weekly_df['predicted_volume'].round(2),
            textposition='outside'
        ))
        
        fig.update_layout(
            title="Prediksi Volume Sampah 7 Hari Ke Depan",
            xaxis_title="Hari",
            yaxis_title="Volume (ton)",
            height=400,
            showlegend=False,
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            font=dict(color='#374151'),
            yaxis=dict(gridcolor='rgba(107,114,128,0.18)')
        )
        
        st.plotly_chart(fig, use_container_width=True)


def page_model_performance():
    """Model Performance Page"""
    html("""
    <div class="app-title">
        <div>
            <h1>Model & Performa</h1>
            <p>Evaluasi model prediksi volume sampah dan faktor yang paling memengaruhi hasil.</p>
        </div>
    </div>
    """)

    project_root = Path(__file__).parent.parent
    feature_importance_path = project_root / "reports" / "feature_importance.png"
    prediction_comparison_path = project_root / "reports" / "prediction_comparison.png"

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        st.markdown(metric_card("Model Terbaik", "XGBoost", "", "RMSE terendah", [64, 66, 70, 74, 78, 82, 86], "XG"), unsafe_allow_html=True)
    with kpi2:
        st.markdown(metric_card("R2 Score", "0,664", "", "66,4% varians", [54, 58, 60, 62, 64, 66], "R2"), unsafe_allow_html=True)
    with kpi3:
        st.markdown(metric_card("MAE", "5,99", "Ton", "rata-rata error", [8.2, 7.4, 6.9, 6.3, 5.99], "MAE"), unsafe_allow_html=True)
    with kpi4:
        st.markdown(metric_card("MAPE", "7,05", "%", "akurasi relatif", [10, 9.4, 8.7, 7.8, 7.05], "%"), unsafe_allow_html=True)

    st.write("")

    left, right = st.columns([1.25, 1])
    with left:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Perbandingan Model</h3></div>
        """)
        comparison = pd.DataFrame([
            {"Model": "Random Forest", "MAE": 6.1334, "RMSE": 7.8186, "R2": 0.6406, "MAPE": "7.22%"},
            {"Model": "XGBoost", "MAE": 5.9872, "RMSE": 7.5594, "R2": 0.6640, "MAPE": "7.05%"},
        ])
        st.dataframe(comparison, use_container_width=True, hide_index=True)
        html('<div style="color:#0b6b3a;font-weight:800;text-align:center;margin-top:0.65rem;">Model terbaik: XGBoost</div></div>')

    with right:
        features = pd.DataFrame([
            ("event_level", 0.4167),
            ("holiday", 0.2124),
            ("weekend", 0.2094),
            ("day_of_week", 0.0327),
            ("year", 0.0264),
        ], columns=["Feature", "Importance"])
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Top Feature Importance</h3></div>
        """)
        for _, row in features.iterrows():
            pct = row["Importance"] / features["Importance"].max() * 100
            html(f"""
            <div style="margin-bottom:0.78rem;">
                <div style="display:flex;justify-content:space-between;font-weight:700;color:#111827;font-size:0.9rem;">
                    <span>{row['Feature']}</span><span>{row['Importance']:.4f}</span>
                </div>
                <div style="height:8px;border-radius:99px;background:#e5e7eb;overflow:hidden;margin-top:0.35rem;">
                    <div style="width:{pct:.1f}%;height:100%;background:linear-gradient(90deg,#22ad53,#0b6b3a);border-radius:99px;"></div>
                </div>
            </div>
            """)
        html("</div>")

    st.write("")

    img_left, img_right = st.columns(2)
    if feature_importance_path.exists():
        with img_left:
            feature_img = image_data_uri(feature_importance_path)
            html(f"""
            <div class="panel">
                <div class="panel-title"><h3>Grafik Feature Importance</h3></div>
                <img src="{feature_img}" alt="Grafik Feature Importance" style="width:100%;height:auto;border-radius:10px;border:1px solid #e5e7eb;">
            </div>
            """)

    if prediction_comparison_path.exists():
        with img_right:
            comparison_img = image_data_uri(prediction_comparison_path)
            html(f"""
            <div class="panel">
                <div class="panel-title"><h3>Aktual vs Prediksi</h3></div>
                <img src="{comparison_img}" alt="Grafik Aktual vs Prediksi" style="width:100%;height:auto;border-radius:10px;border:1px solid #e5e7eb;">
            </div>
            """)


def page_about():
    """About System Page"""
    html("""
    <div class="app-title">
        <div>
            <h1>Tentang Sistem</h1>
            <p>Ringkasan tujuan, manfaat, teknologi, dan batasan sistem prediksi volume sampah.</p>
        </div>
    </div>
    """)

    intro_left, intro_right = st.columns([1.35, 1])
    with intro_left:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Latar Belakang</h3></div>
            <p style="color:#374151;line-height:1.75;margin:0;">
                Pengelolaan sampah kota membutuhkan prediksi yang konsisten agar jumlah armada,
                jadwal pengangkutan, dan kapasitas operasional dapat disiapkan lebih tepat.
                Sistem ini memakai machine learning untuk membantu membaca pola harian dari
                cuaca, kalender, kepadatan penduduk, dan event khusus.
            </p>
        </div>
        """)

    with intro_right:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Target Pengguna</h3></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#eaf8ee;">DLH</div><div><div class="factor-name">Dinas Lingkungan Hidup</div><div class="factor-detail">Perencanaan armada harian</div></div></div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#eaf3ff;">SC</div><div><div class="factor-name">Tim Smart City</div><div class="factor-detail">Monitoring dan integrasi data</div></div></div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#fff5df;">OPS</div><div><div class="factor-name">Operator Pengangkutan</div><div class="factor-detail">Eksekusi jadwal lapangan</div></div></div></div>
        </div>
        """)

    st.write("")

    issue_col, solution_col = st.columns(2)
    with issue_col:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Permasalahan Utama</h3></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#fef3c7;">01</div><div><div class="factor-name">Volume fluktuatif</div><div class="factor-detail">Sulit memperkirakan kebutuhan pengangkutan harian.</div></div></div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#fef3c7;">02</div><div><div class="factor-name">Armada tidak optimal</div><div class="factor-detail">Risiko kekurangan atau kelebihan truk operasional.</div></div></div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#fef3c7;">03</div><div><div class="factor-name">Biaya tinggi</div><div class="factor-detail">Keputusan manual dapat meningkatkan biaya operasional.</div></div></div></div>
        </div>
        """)

    with solution_col:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Solusi AI</h3></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#e8f3ff;">☁</div><div><div class="factor-name">Cuaca</div><div class="factor-detail">Suhu, curah hujan, dan kelembaban.</div></div></div><div class="badge badge-green">Aktif</div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#eaf3ff;">Cal</div><div><div class="factor-name">Kalender</div><div class="factor-detail">Hari kerja, akhir pekan, dan hari libur.</div></div></div><div class="badge badge-green">Aktif</div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#fff5df;">Pop</div><div><div class="factor-name">Demografi & event</div><div class="factor-detail">Kepadatan penduduk dan tingkat acara.</div></div></div><div class="badge badge-green">Aktif</div></div>
        </div>
        """)

    st.write("")

    benefit_cols = st.columns(4)
    benefits = [
        ("Efisiensi Operasional", "Optimasi armada berdasarkan prediksi."),
        ("Penghematan Biaya", "Mengurangi perjalanan yang tidak perlu."),
        ("Perencanaan Strategis", "Data pendukung keputusan jangka panjang."),
        ("Lingkungan Bersih", "Mengurangi risiko penumpukan sampah."),
    ]
    for col, (title, detail) in zip(benefit_cols, benefits):
        with col:
            html(f"""
            <div class="metric-shell" style="min-height:135px;">
                <div class="card-icon" style="margin-bottom:0.8rem;">✓</div>
                <div class="factor-name">{title}</div>
                <div class="factor-detail" style="line-height:1.55;margin-top:0.35rem;">{detail}</div>
            </div>
            """)

    st.write("")

    tech_col, metric_col = st.columns(2)
    with tech_col:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Teknologi</h3></div>
        """)
        tech = pd.DataFrame([
            {"Komponen": "Backend ML", "Teknologi": "Python, Scikit-Learn, XGBoost"},
            {"Komponen": "Data Processing", "Teknologi": "Pandas, NumPy"},
            {"Komponen": "Visualization", "Teknologi": "Matplotlib, Seaborn, Plotly"},
            {"Komponen": "Dashboard", "Teknologi": "Streamlit"},
            {"Komponen": "API", "Teknologi": "FastAPI, Uvicorn"},
        ])
        st.dataframe(tech, use_container_width=True, hide_index=True)
        html("</div>")

    with metric_col:
        html("""
        <div class="panel">
            <div class="panel-title"><h3>Metrik & Batasan</h3></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#eaf8ee;">MAE</div><div><div class="factor-name">Mean Absolute Error</div><div class="factor-detail">Rata-rata kesalahan absolut.</div></div></div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#eaf8ee;">RMSE</div><div><div class="factor-name">Root Mean Squared Error</div><div class="factor-detail">Sensitif terhadap error besar.</div></div></div></div>
            <div class="factor-item"><div class="factor-main"><div class="factor-icon" style="background:#eaf8ee;">MAPE</div><div><div class="factor-name">Mean Absolute Percentage Error</div><div class="factor-detail">Kesalahan dalam bentuk persentase.</div></div></div></div>
            <p style="color:#6b7280;line-height:1.6;margin:0.6rem 0 0;">
                Prediksi tetap perlu dipantau dan diretraining berkala saat data lapangan berubah.
            </p>
        </div>
        """)


def main():
    """Main application"""
    nav_items = [
        ("dashboard", "⌂", "Dashboard"),
        ("daily", "▣", "Prediksi Harian"),
        ("weekly", "▣", "Prediksi Mingguan"),
        ("monthly", "▣", "Prediksi Bulanan"),
        ("history", "◷", "Data Historis"),
        ("factors", "▤", "Faktor Influensi"),
        ("model", "⚙", "Model & Performa"),
        ("settings", "⚙", "Pengaturan"),
    ]

    valid_pages = {item[0] for item in nav_items}
    query_page = st.experimental_get_query_params().get("page", ["dashboard"])[0]
    active_page = query_page if query_page in valid_pages else "dashboard"

    st.sidebar.markdown(
        clean_html(
        """
        <div class="sidebar-brand">
            <div class="brand-mark">&#10086;</div>
            <div class="brand-title">Sistem Prediksi<br>Volume Sampah</div>
        </div>
        <div class="sidebar-version">CUSTOM HTML MENU</div>
        """
        ),
        unsafe_allow_html=True
    )

    nav_links = []
    for page_key, icon, label in nav_items:
        active_class = " active" if active_page == page_key else ""
        nav_links.append(clean_html(
            f"""
            <a class="nav-link{active_class}" href="?page={page_key}" target="_self">
                <span class="nav-icon">{icon}</span>
                <span>{label}</span>
            </a>
            """
        ))
    st.sidebar.markdown(
        clean_html(f"""<nav class="custom-nav">{''.join(nav_links)}</nav>"""),
        unsafe_allow_html=True
    )

    st.sidebar.markdown(
        clean_html(
        """
        <div class="sidebar-promo">
            <div style="font-size:3.5rem;line-height:1;">&#9851;</div>
            <div style="font-weight:700;margin-top:0.75rem;">Optimalkan pengangkutan sampah dengan prediksi berbasis AI</div>
        </div>
        <div class="sidebar-admin">
            <div style="font-weight:800;">Admin DLH</div>
            <div style="font-size:0.82rem;opacity:0.85;">Dinas Lingkungan Hidup</div>
        </div>
        """
        ),
        unsafe_allow_html=True
    )

    page = active_page

    if page == "dashboard":
        page_dashboard()
    elif page in {"history", "factors"}:
        page_data_analysis()
    elif page in {"daily", "weekly", "monthly"}:
        page_prediction()
    elif page == "model":
        page_model_performance()
    elif page == "settings":
        page_about()


if __name__ == "__main__":
    main()
