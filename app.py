import streamlit as st
import yfinance as yf
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import date, timedelta
import warnings
warnings.filterwarnings("ignore")

# ─── PAGE CONFIG ────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="VaR Calculator – Portefeuille",
    page_icon="📉",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CUSTOM CSS ─────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@300;400;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'IBM Plex Sans', sans-serif;
}

/* Dark navy background */
.stApp {
    background-color: #0a0e1a;
    color: #c8d0e7;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #0d1220;
    border-right: 1px solid #1e2d4a;
}

[data-testid="stSidebar"] .stMarkdown h2 {
    color: #4fc3f7;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.85rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    border-bottom: 1px solid #1e2d4a;
    padding-bottom: 8px;
    margin-top: 1.5rem;
}

/* Main header */
h1 {
    font-family: 'IBM Plex Mono', monospace !important;
    color: #e8f4fd !important;
    font-size: 2rem !important;
    letter-spacing: -0.02em;
}

h2, h3 {
    font-family: 'IBM Plex Sans', sans-serif !important;
    color: #c8d0e7 !important;
}

/* Metric cards */
.metric-card {
    background: linear-gradient(135deg, #0d1628 0%, #111c30 100%);
    border: 1px solid #1e3a5f;
    border-radius: 8px;
    padding: 20px 24px;
    text-align: center;
    transition: border-color 0.2s;
}

.metric-card:hover {
    border-color: #4fc3f7;
}

.metric-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.7rem;
    color: #607ba0;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    margin-bottom: 8px;
}

.metric-value {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 1.8rem;
    font-weight: 600;
    color: #e8f4fd;
    line-height: 1;
}

.metric-value.danger { color: #f06292; }
.metric-value.safe   { color: #4db6ac; }
.metric-value.info   { color: #4fc3f7; }

/* Tag badge */
.tag {
    display: inline-block;
    background: #162033;
    border: 1px solid #2a4a72;
    border-radius: 4px;
    padding: 2px 8px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem;
    color: #7eb8e8;
    margin: 2px;
}

/* Section divider */
.section-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.75rem;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #4fc3f7;
    padding: 4px 0;
    border-bottom: 1px solid #1e3a5f;
    margin: 16px 0 12px 0;
}

/* Selectbox, inputs */
.stMultiSelect [data-baseweb="tag"] {
    background-color: #1e3a5f !important;
    color: #c8d0e7 !important;
}

/* Expander */
.streamlit-expanderHeader {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.82rem;
    letter-spacing: 0.08em;
    color: #7eb8e8;
}

/* Alert / info box */
.stAlert {
    background-color: #0d1e35 !important;
    border-color: #1e3a5f !important;
}

/* Button */
.stButton > button {
    background: linear-gradient(135deg, #0d47a1, #1565c0);
    color: #e8f4fd;
    border: none;
    border-radius: 6px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.85rem;
    letter-spacing: 0.1em;
    padding: 10px 28px;
    width: 100%;
    transition: all 0.2s;
}

.stButton > button:hover {
    background: linear-gradient(135deg, #1565c0, #1976d2);
    transform: translateY(-1px);
    box-shadow: 0 4px 20px rgba(21, 101, 192, 0.4);
}

/* Number input */
.stNumberInput input, .stTextInput input {
    background-color: #0d1628 !important;
    border-color: #1e3a5f !important;
    color: #c8d0e7 !important;
    font-family: 'IBM Plex Mono', monospace !important;
}

/* Slider */
.stSlider .st-bo { background-color: #1e3a5f; }
.stSlider .st-br { background-color: #4fc3f7; }

/* Table */
.stDataFrame {
    border: 1px solid #1e3a5f !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0e1a; }
::-webkit-scrollbar-thumb { background: #1e3a5f; border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ─── STOCK UNIVERSE ──────────────────────────────────────────────────────────
STOCKS = {
    "🇫🇷 CAC 40": {
        "Air Liquide": "AI.PA", "Airbus": "AIR.PA", "ArcelorMittal": "MT.PA",
        "AXA": "CS.PA", "BNP Paribas": "BNP.PA", "Bouygues": "EN.PA",
        "Capgemini": "CAP.PA", "Crédit Agricole": "ACA.PA", "Danone": "BN.PA",
        "Dassault Systèmes": "DSY.PA", "Engie": "ENGI.PA", "EssilorLuxottica": "EL.PA",
        "Hermès": "RMS.PA", "Kering": "KER.PA", "Legrand": "LR.PA",
        "L'Oréal": "OR.PA", "LVMH": "MC.PA", "Michelin": "ML.PA",
        "Orange": "ORA.PA", "Pernod Ricard": "RI.PA", "Publicis": "PUB.PA",
        "Renault": "RNO.PA", "Safran": "SAF.PA", "Sanofi": "SAN.PA",
        "Schneider Electric": "SU.PA", "Société Générale": "GLE.PA",
        "Stellantis": "STLAM.AS", "STMicroelectronics": "STM.PA",
        "TotalEnergies": "TTE.PA", "Vivendi": "VIV.PA",
    },
    "🇺🇸 S&P 500": {
        "Apple": "AAPL", "Microsoft": "MSFT", "NVIDIA": "NVDA",
        "Amazon": "AMZN", "Alphabet": "GOOGL", "Meta": "META",
        "Tesla": "TSLA", "JPMorgan Chase": "JPM", "Visa": "V",
        "Mastercard": "MA", "Johnson & Johnson": "JNJ", "ExxonMobil": "XOM",
        "Procter & Gamble": "PG", "Home Depot": "HD", "Chevron": "CVX",
        "AbbVie": "ABBV", "Merck": "MRK", "Eli Lilly": "LLY",
        "Coca-Cola": "KO", "PepsiCo": "PEP", "Bank of America": "BAC",
        "Broadcom": "AVGO", "Costco": "COST", "Goldman Sachs": "GS",
        "Netflix": "NFLX",
    },
    "🇪🇺 Eurostoxx 50": {
        "ASML": "ASML.AS", "Philips": "PHIA.AS", "ING Groep": "INGA.AS",
        "Heineken": "HEIA.AS", "Bayer": "BAYN.DE", "BMW": "BMW.DE",
        "Mercedes-Benz": "MBG.DE", "SAP": "SAP.DE", "Siemens": "SIE.DE",
        "Allianz": "ALV.DE", "Munich Re": "MUV2.DE", "Deutsche Telekom": "DTE.DE",
        "Adidas": "ADS.DE", "BASF": "BAS.DE", "Infineon": "IFX.DE",
        "Deutsche Bank": "DBK.DE", "Volkswagen": "VOW3.DE", "Nordea": "NDA-FI.HE",
        "Nokia": "NOKIA.HE", "Banco Santander": "SAN.MC", "BBVA": "BBVA.MC",
        "Inditex": "ITX.MC", "Iberdrola": "IBE.MC",
    },
    "🇫🇷 SBF 120": {
        "Accor": "AC.PA", "Alstom": "ALO.PA", "Arkema": "AKE.PA",
        "Biomerieux": "BIM.PA", "Bureau Veritas": "BVI.PA", "Carrefour": "CA.PA",
        "Eiffage": "FGR.PA", "Elior": "ELIOR.PA", "Eurofins": "ERF.PA",
        "Eurazeo": "RF.PA", "Faurecia": "EO.PA", "Fnac Darty": "FNAC.PA",
        "Gecina": "GFC.PA", "Ipsen": "IPN.PA", "Ipsos": "IPS.PA",
        "Kaufman & Broad": "KOF.PA", "Nexans": "NEX.PA", "Nexity": "NXI.PA",
        "Orpea": "ORP.PA", "Rexel": "RXL.PA", "Sodexo": "SW.PA",
        "Soitec": "SOI.PA", "Teleperformance": "TEP.PA", "Thales": "HO.PA",
        "Valeo": "FR.PA", "Veolia": "VIE.PA", "Wendel": "MF.PA",
    },
}

ALL_STOCKS = {}
for group in STOCKS.values():
    ALL_STOCKS.update(group)

# ─── VaR FUNCTIONS ───────────────────────────────────────────────────────────
@st.cache_data(show_spinner=False)
def fetch_prices(tickers: list[str], start: str, end: str) -> pd.DataFrame:
    raw = yf.download(tickers, start=start, end=end, auto_adjust=True, progress=False)
    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"]
    else:
        prices = raw[["Close"]] if "Close" in raw.columns else raw
    return prices.dropna(how="all")

def compute_var(prices: pd.DataFrame, weights: np.ndarray, amount: float, quantile: float):
    returns = prices.pct_change().dropna()
    portfolio_returns = returns @ weights
    var_pct = np.percentile(portfolio_returns, (1 - quantile) * 100)
    var_amount = -var_pct * amount
    cvar_pct = portfolio_returns[portfolio_returns <= var_pct].mean()
    cvar_amount = -cvar_pct * amount
    return portfolio_returns, var_pct, var_amount, cvar_pct, cvar_amount

# ─── HEADER ──────────────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_title:
    st.markdown("""
    <h1>📉 VaR Historique 1D</h1>
    <p style="color:#607ba0; font-family:'IBM Plex Mono',monospace; font-size:0.8rem; margin-top:-12px; letter-spacing:0.05em;">
    CALCULATEUR DE VALUE AT RISK — PORTEFEUILLE D'ACTIONS
    </p>
    """, unsafe_allow_html=True)

st.markdown("---")

# ─── SIDEBAR ─────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## ⚙️ Paramètres")

    st.markdown('<div class="section-title">1 · Sélection des actions</div>', unsafe_allow_html=True)

    # Groupe filter
    selected_groups = st.multiselect(
        "Indices",
        options=list(STOCKS.keys()),
        default=["🇫🇷 CAC 40"],
    )

    # Stocks dans les groupes sélectionnés
    available = {}
    for g in selected_groups:
        available.update(STOCKS[g])

    selected_names = st.multiselect(
        "Actions (10 – 20)",
        options=sorted(available.keys()),
        default=sorted(available.keys())[:10],
        help="Sélectionnez entre 10 et 20 actions.",
    )

    n = len(selected_names)
    if n < 10:
        st.warning(f"⚠️ Sélectionnez au moins 10 actions ({n}/10)")
    elif n > 20:
        st.warning(f"⚠️ Maximum 20 actions ({n}/20)")

    st.markdown('<div class="section-title">2 · Paramètres financiers</div>', unsafe_allow_html=True)

    amount = st.number_input("Montant investi (€)", min_value=1_000, max_value=100_000_000,
                              value=100_000, step=1_000, format="%d")

    quantile = st.slider("Quantile VaR", min_value=0.90, max_value=0.99,
                          value=0.95, step=0.01,
                          format="%.2f",
                          help="95% = VaR 95 ; 99% = VaR 99")

    st.markdown('<div class="section-title">3 · Période historique</div>', unsafe_allow_html=True)

    col_d1, col_d2 = st.columns(2)
    with col_d1:
        start_date = st.date_input("Début", value=date(2020, 1, 1),
                                    min_value=date(2000, 1, 1), max_value=date.today() - timedelta(days=30))
    with col_d2:
        end_date = st.date_input("Fin", value=date.today(),
                                  min_value=start_date + timedelta(days=30), max_value=date.today())

    st.markdown('<div class="section-title">4 · Pondérations</div>', unsafe_allow_html=True)

    weight_mode = st.radio("Mode", ["Équipondéré", "Personnalisé"], horizontal=True)

    weights_dict = {}
    if weight_mode == "Équipondéré":
        if n > 0:
            for name in selected_names:
                weights_dict[name] = 1.0 / n
    else:
        st.caption("Ajustez les pondérations (somme = 1) :")
        remaining = 1.0
        for i, name in enumerate(selected_names):
            default_w = round(1.0 / n, 4) if n > 0 else 0.0
            if i < n - 1:
                w = st.number_input(f"{name[:22]}", min_value=0.0, max_value=1.0,
                                    value=default_w, step=0.01, key=f"w_{name}",
                                    format="%.4f")
                weights_dict[name] = w
                remaining -= w
            else:
                weights_dict[name] = max(0.0, round(remaining, 4))
                st.number_input(f"{name[:22]} (auto)", value=weights_dict[name],
                                disabled=True, key=f"w_{name}_auto", format="%.4f")

    total_w = sum(weights_dict.values())
    if weights_dict:
        delta = abs(total_w - 1.0)
        if delta < 0.001:
            st.success(f"✅ Somme : {total_w:.4f}")
        else:
            st.error(f"❌ Somme : {total_w:.4f} (écart {delta:.4f})")

    st.markdown("---")
    run = st.button("🚀 Calculer la VaR")

# ─── MAIN CONTENT ────────────────────────────────────────────────────────────
if not run:
    st.markdown("""
    <div style="text-align:center; padding: 60px 20px; color:#607ba0;">
        <div style="font-size:4rem">📊</div>
        <div style="font-family:'IBM Plex Mono',monospace; font-size:1.1rem; color:#4fc3f7; margin-top:16px;">
            Configurez votre portefeuille dans le panneau latéral
        </div>
        <div style="font-size:0.85rem; margin-top:8px;">
            Sélectionnez vos actions, renseignez les paramètres, puis cliquez sur <b>Calculer la VaR</b>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("ℹ️  Qu'est-ce que la VaR historique ?"):
        st.markdown("""
        La **Value at Risk (VaR) historique** est une mesure du risque de marché qui estime 
        la perte maximale d'un portefeuille sur un horizon donné (ici **1 jour**) avec un 
        niveau de confiance spécifié.

        **Méthodologie :**
        1. Téléchargement des prix historiques via *Yahoo Finance*
        2. Calcul des rendements journaliers : $r_t = (P_t - P_{t-1}) / P_{t-1}$
        3. Construction du rendement du portefeuille : $r_{portfolio} = \\sum w_i \\cdot r_i$
        4. La VaR est le percentile $(1-\\alpha)$ de la distribution des rendements

        **Exemple :** Une VaR 95 % de **5 000 €** signifie qu'il y a 5 % de chance de perdre 
        plus de 5 000 € sur la journée suivante.
        """)
    st.stop()

# ─── VALIDATION ─────────────────────────────────────────────────────────────
if n < 10 or n > 20:
    st.error(f"⛔ Veuillez sélectionner entre 10 et 20 actions (actuellement : {n}).")
    st.stop()

if abs(sum(weights_dict.values()) - 1.0) > 0.01:
    st.error("⛔ La somme des pondérations doit être égale à 1.")
    st.stop()

# ─── DATA FETCH ──────────────────────────────────────────────────────────────
tickers = [available[name] for name in selected_names]
name_to_ticker = {name: available[name] for name in selected_names}
ticker_to_name = {v: k for k, v in name_to_ticker.items()}

with st.spinner("⏳ Téléchargement des données Yahoo Finance..."):
    prices = fetch_prices(tickers, str(start_date), str(end_date))

# Map ticker columns back to names
prices.columns = [ticker_to_name.get(c, c) for c in prices.columns]

# Keep only selected names that exist
valid_names = [n for n in selected_names if n in prices.columns]
prices = prices[valid_names].dropna()

if prices.empty or len(prices) < 30:
    st.error("❌ Données insuffisantes pour la période sélectionnée. Vérifiez les tickers ou la période.")
    st.stop()

missing = [n for n in selected_names if n not in prices.columns]
if missing:
    st.warning(f"⚠️ Données indisponibles pour : {', '.join(missing)}. Ces actions sont exclues du calcul.")

# Recompute weights for valid names
w_array = np.array([weights_dict[n] for n in valid_names])
w_array = w_array / w_array.sum()  # renormalize

# ─── COMPUTE VaR ─────────────────────────────────────────────────────────────
portfolio_returns, var_pct, var_amount, cvar_pct, cvar_amount = compute_var(
    prices, w_array, amount, quantile
)

# ─── METRICS ROW ─────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="font-family:'IBM Plex Mono',monospace; font-size:0.7rem; color:#607ba0; 
     text-transform:uppercase; letter-spacing:0.15em; margin-bottom:16px;">
    Résultats — {len(prices)} jours de trading · {len(valid_names)} actions · Quantile {quantile:.0%}
</div>
""", unsafe_allow_html=True)

m1, m2, m3, m4, m5 = st.columns(5)
metrics = [
    (m1, "VaR 1J (€)", f"{var_amount:,.0f} €", "danger"),
    (m2, f"VaR 1J ({quantile:.0%})", f"{abs(var_pct)*100:.2f}%", "danger"),
    (m3, "CVaR (Expected Shortfall)", f"{cvar_amount:,.0f} €", "danger"),
    (m4, "Montant investi", f"{amount:,.0f} €", "info"),
    (m5, "Jours historiques", str(len(prices)), "safe"),
]
for col, label, value, cls in metrics:
    with col:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value {cls}">{value}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─── PLOTS ──────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["📊 Distribution VaR", "📈 Historique portefeuille", "🧩 Composition", "📋 Données"])

COLORS = {
    "bg": "#0a0e1a", "grid": "#1a2540", "text": "#c8d0e7",
    "blue": "#4fc3f7", "red": "#f06292", "green": "#4db6ac",
    "orange": "#ffb74d",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor=COLORS["bg"], plot_bgcolor="#0d1220",
    font=dict(family="IBM Plex Mono", color=COLORS["text"], size=11),
    xaxis=dict(gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"]),
    yaxis=dict(gridcolor=COLORS["grid"], zerolinecolor=COLORS["grid"]),
    margin=dict(l=40, r=20, t=40, b=40),
)

# TAB 1 — Distribution
with tab1:
    fig = go.Figure()

    # Histogram
    fig.add_trace(go.Histogram(
        x=portfolio_returns,
        nbinsx=80,
        name="Rendements",
        marker_color=COLORS["blue"],
        opacity=0.7,
        histnorm="probability density",
    ))

    # VaR line
    fig.add_vline(x=var_pct, line_color=COLORS["red"], line_width=2, line_dash="dash",
                  annotation_text=f"VaR {quantile:.0%} = {var_pct*100:.2f}%",
                  annotation_font_color=COLORS["red"],
                  annotation_position="top left")

    # CVaR line
    fig.add_vline(x=cvar_pct, line_color=COLORS["orange"], line_width=1.5, line_dash="dot",
                  annotation_text=f"CVaR = {cvar_pct*100:.2f}%",
                  annotation_font_color=COLORS["orange"],
                  annotation_position="bottom left")

    # Shade tail
    tail_x = sorted(portfolio_returns[portfolio_returns <= var_pct].values)
    if tail_x:
        fig.add_trace(go.Histogram(
            x=portfolio_returns[portfolio_returns <= var_pct],
            nbinsx=20,
            name=f"Queue ({(1-quantile)*100:.0f}%)",
            marker_color=COLORS["red"],
            opacity=0.5,
            histnorm="probability density",
        ))

    fig.update_layout(**PLOTLY_LAYOUT,
                      title="Distribution des rendements journaliers du portefeuille",
                      xaxis_title="Rendement journalier",
                      yaxis_title="Densité",
                      showlegend=True,
                      legend=dict(bgcolor="#0d1220", bordercolor=COLORS["grid"]),
                      height=420)
    st.plotly_chart(fig, use_container_width=True)

    # Interpretation box
    loss_days = (portfolio_returns < var_pct).sum()
    total_days = len(portfolio_returns)
    st.markdown(f"""
    <div style="background:#0d1628; border:1px solid #1e3a5f; border-radius:8px; padding:16px 20px; margin-top:8px;">
        <span style="font-family:'IBM Plex Mono',monospace; font-size:0.72rem; color:#607ba0; text-transform:uppercase; letter-spacing:0.1em;">Interprétation</span><br><br>
        Avec un quantile de <b style="color:#4fc3f7">{quantile:.0%}</b>, la VaR 1 jour est de 
        <b style="color:#f06292">{var_amount:,.0f} €</b> ({abs(var_pct)*100:.2f}% du portefeuille).<br>
        Il y a <b style="color:#4fc3f7">{(1-quantile)*100:.0f}%</b> de probabilité de perdre plus que ce montant sur une journée.<br>
        Sur l'historique, cette perte a été dépassée <b>{loss_days}</b> fois sur <b>{total_days}</b> jours 
        ({loss_days/total_days*100:.1f}% — théorique : {(1-quantile)*100:.1f}%).<br>
        La <b style="color:#ffb74d">CVaR</b> (perte moyenne au-delà de la VaR) est de 
        <b style="color:#ffb74d">{cvar_amount:,.0f} €</b>.
    </div>
    """, unsafe_allow_html=True)

# TAB 2 — Portfolio historical performance
with tab2:
    cumulative = (1 + portfolio_returns).cumprod()
    portfolio_value = amount * cumulative

    fig2 = make_subplots(rows=2, cols=1, shared_xaxes=True,
                         row_heights=[0.65, 0.35],
                         vertical_spacing=0.05)

    # Value
    fig2.add_trace(go.Scatter(
        x=portfolio_value.index, y=portfolio_value.values,
        name="Valeur portefeuille",
        line=dict(color=COLORS["blue"], width=1.8),
        fill="tozeroy",
        fillcolor="rgba(79,195,247,0.07)",
    ), row=1, col=1)

    # Drawdown
    rolling_max = portfolio_value.cummax()
    drawdown = (portfolio_value - rolling_max) / rolling_max * 100

    fig2.add_trace(go.Scatter(
        x=drawdown.index, y=drawdown.values,
        name="Drawdown (%)",
        line=dict(color=COLORS["red"], width=1.2),
        fill="tozeroy",
        fillcolor="rgba(240,98,146,0.15)",
    ), row=2, col=1)

    fig2.update_layout(**PLOTLY_LAYOUT,
                       height=480,
                       title="Évolution de la valeur du portefeuille",
                       showlegend=True,
                       legend=dict(bgcolor="#0d1220", bordercolor=COLORS["grid"]))
    fig2.update_yaxes(title_text="Valeur (€)", row=1)
    fig2.update_yaxes(title_text="Drawdown (%)", row=2)

    st.plotly_chart(fig2, use_container_width=True)

    # Annual returns
    ann_ret = portfolio_returns.resample("YE").apply(lambda x: (1+x).prod() - 1)
    colors_bar = [COLORS["green"] if v >= 0 else COLORS["red"] for v in ann_ret.values]

    fig3 = go.Figure(go.Bar(
        x=[str(d.year) for d in ann_ret.index],
        y=ann_ret.values * 100,
        marker_color=colors_bar,
        name="Rendement annuel",
    ))
    fig3.update_layout(**PLOTLY_LAYOUT,
                       height=280,
                       title="Rendements annuels (%)",
                       yaxis_title="Rendement (%)")
    st.plotly_chart(fig3, use_container_width=True)

# TAB 3 — Composition
with tab3:
    col_pie, col_contrib = st.columns([1, 1])

    with col_pie:
        fig_pie = go.Figure(go.Pie(
            labels=valid_names,
            values=w_array,
            hole=0.42,
            textinfo="label+percent",
            textfont=dict(family="IBM Plex Mono", size=10, color=COLORS["text"]),
            marker=dict(colors=px.colors.qualitative.G10),
        ))
        fig_pie.update_layout(**PLOTLY_LAYOUT,
                               height=400, title="Pondérations du portefeuille",
                               showlegend=False)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_contrib:
        # Individual VaR contribution (marginal)
        returns_ind = prices[valid_names].pct_change().dropna()
        ind_var = []
        for i, name in enumerate(valid_names):
            r = returns_ind[name]
            contribution = w_array[i] * np.percentile(r, (1 - quantile) * 100)
            ind_var.append(-contribution * amount)

        contrib_df = pd.DataFrame({
            "Action": valid_names,
            "Contribution VaR (€)": ind_var,
            "Poids (%)": w_array * 100,
        }).sort_values("Contribution VaR (€)", ascending=False)

        fig_bar = go.Figure(go.Bar(
            x=contrib_df["Contribution VaR (€)"],
            y=contrib_df["Action"],
            orientation="h",
            marker_color=COLORS["orange"],
            opacity=0.8,
        ))
        fig_bar.update_layout(**PLOTLY_LAYOUT,
                               height=400, title="Contribution individuelle à la VaR (€)",
                               xaxis_title="Contribution (€)")
        st.plotly_chart(fig_bar, use_container_width=True)

    # Correlation heatmap
    corr = returns_ind.corr()
    fig_corr = go.Figure(go.Heatmap(
        z=corr.values,
        x=corr.columns, y=corr.index,
        colorscale=[
            [0, "#f06292"], [0.5, "#0d1628"], [1, "#4db6ac"]
        ],
        zmid=0,
        text=np.round(corr.values, 2),
        texttemplate="%{text}",
        textfont=dict(size=9),
    ))
    fig_corr.update_layout(**PLOTLY_LAYOUT,
                            height=500, title="Matrice de corrélation des rendements",
                            xaxis=dict(tickangle=-45, **PLOTLY_LAYOUT["xaxis"]))
    st.plotly_chart(fig_corr, use_container_width=True)

# TAB 4 — Data table
with tab4:
    st.markdown('<div class="section-title">Récapitulatif du portefeuille</div>', unsafe_allow_html=True)

    returns_stats = prices[valid_names].pct_change().dropna()
    summary = pd.DataFrame({
        "Ticker": [name_to_ticker.get(n, n) for n in valid_names],
        "Poids (%)": [f"{w*100:.2f}%" for w in w_array],
        "Montant investi (€)": [f"{w*amount:,.0f}" for w in w_array],
        "Rend. moyen (/j)": [f"{returns_stats[n].mean()*100:.3f}%" for n in valid_names],
        "Volatilité (/j)": [f"{returns_stats[n].std()*100:.3f}%" for n in valid_names],
        "Rend. annualisé": [f"{((1+returns_stats[n].mean())**252 - 1)*100:.1f}%" for n in valid_names],
        f"VaR indiv. {quantile:.0%}": [f"{-np.percentile(returns_stats[n], (1-quantile)*100)*100:.2f}%" for n in valid_names],
    }, index=valid_names)

    st.dataframe(summary, use_container_width=True, height=400)

    st.markdown('<div class="section-title">Statistiques du portefeuille</div>', unsafe_allow_html=True)
    ann_vol = portfolio_returns.std() * np.sqrt(252)
    ann_ret_val = (1 + portfolio_returns.mean()) ** 252 - 1
    sharpe = ann_ret_val / ann_vol if ann_vol > 0 else 0
    max_dd = (portfolio_value / portfolio_value.cummax() - 1).min()

    stat_cols = st.columns(4)
    stats = [
        ("Volatilité annualisée", f"{ann_vol*100:.2f}%"),
        ("Rendement annualisé", f"{ann_ret_val*100:.2f}%"),
        ("Ratio de Sharpe", f"{sharpe:.2f}"),
        ("Max Drawdown", f"{max_dd*100:.2f}%"),
    ]
    for col, (label, value) in zip(stat_cols, stats):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value info" style="font-size:1.4rem">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    # CSV download
    csv_data = summary.to_csv(index=True).encode("utf-8")
    st.download_button(
        "⬇️  Télécharger le tableau (CSV)",
        data=csv_data,
        file_name=f"var_portefeuille_{date.today()}.csv",
        mime="text/csv",
    )

# ─── FOOTER ─────────────────────────────────────────────────────────────────
st.markdown("""
<hr style="border-color:#1e2d4a; margin-top:40px;">
<div style="text-align:center; font-family:'IBM Plex Mono',monospace; font-size:0.68rem; color:#3a5070; padding:12px 0;">
    Données : Yahoo Finance · Méthode : VaR Historique 1D · Usage académique uniquement
</div>
""", unsafe_allow_html=True)
