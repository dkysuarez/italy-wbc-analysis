"""
Italy WBC 2026 - Streamlit App
Modern design with visual effects and full functionality
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import os

st.set_page_config(
    page_title="Italy WBC 2026 — Data Analysis",
    page_icon="🇮🇹",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ------------------------------------------------------------------------------
# GLOBAL STYLES
# ------------------------------------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }

    html, body {
        font-family: 'Inter', sans-serif;
        background: #0d1117;
        color: #e6edf3;
        overflow-x: hidden;
    }

    .main .block-container {
        padding: 0 !important;
        max-width: 100% !important;
        background: transparent;
    }

    section[data-testid="stSidebar"] { display: none; }
    header[data-testid="stHeader"] { display: none; }
    footer { display: none; }

    .stApp {
        background: #0d1117;
        min-height: 100vh;
    }

    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #161b22;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #009246, #CE2B37);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #00b35a, #ff3b47);
    }

    .section-divider {
        border: none;
        height: 1px;
        background: linear-gradient(90deg, transparent, #30363d, #009246, #CE2B37, #30363d, transparent);
        margin: 48px 0;
    }

    .section-label {
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: #009246;
        margin-bottom: 12px;
        display: inline-block;
        position: relative;
    }

    .section-label::after {
        content: '';
        position: absolute;
        bottom: -4px;
        left: 0;
        width: 40px;
        height: 2px;
        background: linear-gradient(90deg, #009246, #CE2B37);
    }

    .section-title {
        font-size: 32px;
        font-weight: 700;
        background: linear-gradient(135deg, #e6edf3 0%, #c9d1d9 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        margin-bottom: 12px;
        line-height: 1.3;
    }

    .section-desc {
        font-size: 15px;
        color: #8b949e;
        line-height: 1.7;
        max-width: 680px;
        margin-bottom: 32px;
    }

    .content-wrap {
        max-width: 1200px;
        margin: 0 auto;
        padding: 0 32px 48px 32px;
    }

    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    @keyframes slideInLeft {
        from {
            opacity: 0;
            transform: translateX(-30px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }

    .plotly-graph-div {
        animation: fadeInUp 0.5s ease-out;
    }

    iframe {
        background: transparent !important;
    }

    .intro-block {
        background: linear-gradient(135deg, #161b22, #0d1117);
        padding: 32px;
        border-radius: 20px;
        margin: 0 32px 32px 32px;
        border-left: 4px solid #009246;
    }

    .intro-text {
        font-size: 15px;
        line-height: 1.7;
        color: #c9d1d9;
        margin: 0;
    }

    .github-link {
        display: inline-block;
        background: #161b22;
        border: 1px solid #30363d;
        border-radius: 40px;
        padding: 10px 24px;
        color: #e6edf3;
        text-decoration: none;
        font-size: 13px;
        font-weight: 500;
        transition: all 0.3s ease;
    }

    .github-link:hover {
        border-color: #009246;
    }

    .prospect-table-container {
        background: #161b22;
        border-radius: 16px;
        border: 1px solid #21262d;
        overflow: hidden;
        margin: 16px 0;
    }

    .prospect-insight {
        margin-top: 16px;
        padding: 12px 16px;
        background: rgba(0, 146, 70, 0.1);
        border-radius: 8px;
        border-left: 3px solid #009246;
    }

    .prospect-insight p {
        font-size: 12px;
        color: #8b949e;
        margin: 0;
    }

    .prospect-insight strong {
        color: #009246;
    }
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------------------
# DATA LOADING
# ------------------------------------------------------------------------------
@st.cache_data
def load_data():
    base = "data/raw"
    bat = pd.read_csv(f"{base}/batting_stats_2025.csv")
    pit = pd.read_csv(f"{base}/pitching_stats_2025.csv")
    games = pd.read_csv(f"{base}/wbc_games.csv")
    hist = pd.read_csv(f"{base}/wbc_history.csv")
    roster = pd.read_csv(f"{base}/roster.csv")
    return bat, pit, games, hist, roster


bat, pit, games, hist, roster = load_data()

# ==============================================================================
# DATA VALIDATION - Check if data was loaded correctly
# ==============================================================================
if bat.empty:
    st.error("❌ No batting data found. Please run 'collect_roster_stats.py' first.")
    st.stop()

if pit.empty:
    st.error("❌ No pitching data found. Please run 'collect_roster_stats.py' first.")
    st.stop()

if games.empty:
    st.error("❌ No WBC games data found.")
    st.stop()

if hist.empty:
    st.warning("⚠️ Historical WBC data is empty. Timeline chart may not display correctly.")

# Clean batting data - keep all rows, convert numeric columns
for col in ["AVG", "OBP", "SLG", "OPS", "WAR", "G", "AB", "HR", "RBI"]:
    if col in bat.columns:
        bat[col] = pd.to_numeric(bat[col], errors="coerce")

bat_clean = bat[bat["AVG"].notna() & bat["OPS"].notna()].copy()

# Clean pitching data
for col in ["ERA", "WHIP", "FIP", "IP", "WAR", "G", "GS", "SO", "BB"]:
    if col in pit.columns:
        pit[col] = pd.to_numeric(pit[col], errors="coerce")

if "IP" in pit.columns:
    pit["IP"] = pit["IP"].astype(str).str.replace("⅓", ".333")
    pit["IP"] = pit["IP"].str.replace("⅔", ".667")
    pit["IP"] = pd.to_numeric(pit["IP"], errors="coerce")

pit_clean = pit[pit["ERA"].notna() & pit["IP"].notna()].copy()
pit_clean = pit_clean[pit_clean["IP"] >= 1] if len(pit_clean) > 0 else pit_clean

# Ensure run_diff_cumsum exists for charts
if "run_diff_cumsum" not in games.columns:
    if "run_diff" in games.columns:
        games["run_diff_cumsum"] = games["run_diff"].cumsum()
    else:
        games["run_diff_cumsum"] = 0

# Colors
C_GREEN = "#009246"
C_RED = "#CE2B37"
C_ACCENT = "#f0a500"
C_GRAY = "#8b949e"
C_BLUE = "#58a6ff"
C_DARK = "#0d1117"
C_PANEL = "#161b22"


# ==============================================================================
# SECTION 1 — HERO HEADER
# ==============================================================================
def render_hero():
    wins = int(games[games["result"] == "W"].shape[0])
    losses = int(games[games["result"] == "L"].shape[0])
    runs_f = int(games["R_ITA"].sum())
    runs_c = int(games["R_OPP"].sum())
    run_diff = runs_f - runs_c

    hero_html = f"""
    <style>
        .hero-section {{
            padding: 60px 0 80px;
            background: linear-gradient(135deg, #0a0c10 0%, #0d1117 100%);
            position: relative;
        }}

        .hero-flag-bar {{
            display: flex;
            height: 4px;
            width: 100%;
            margin-bottom: 40px;
        }}
        .hero-flag-bar span {{
            flex: 1;
            transition: all 0.3s ease;
        }}
        .hero-flag-bar span:hover {{
            transform: scaleY(2);
        }}

        .hero-inner {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 32px;
        }}

        .hero-eyebrow {{
            font-size: 11px;
            font-weight: 600;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #009246;
            margin-bottom: 16px;
            animation: slideInLeft 0.6s ease-out;
        }}

        .hero-title {{
            font-size: clamp(32px, 5vw, 56px);
            font-weight: 800;
            color: #e6edf3;
            line-height: 1.15;
            margin-bottom: 16px;
            animation: fadeInUp 0.8s ease-out;
        }}
        .hero-title span {{
            background: linear-gradient(135deg, #009246, #CE2B37);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .hero-sub {{
            font-size: 17px;
            color: #8b949e;
            line-height: 1.7;
            max-width: 600px;
            margin-bottom: 48px;
            animation: fadeInUp 0.8s ease-out 0.1s both;
        }}

        .hero-kpis {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 20px;
            max-width: 900px;
        }}
        @media (max-width: 700px) {{
            .hero-kpis {{ grid-template-columns: repeat(2, 1fr); }}
        }}

        .kpi {{
            background: rgba(22, 27, 34, 0.8);
            border: 1px solid #21262d;
            border-radius: 16px;
            padding: 24px 16px;
            text-align: center;
            transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            cursor: pointer;
            animation: fadeInUp 0.6s ease-out;
            animation-fill-mode: both;
        }}

        .kpi:nth-child(1) {{ animation-delay: 0.1s; }}
        .kpi:nth-child(2) {{ animation-delay: 0.2s; }}
        .kpi:nth-child(3) {{ animation-delay: 0.3s; }}
        .kpi:nth-child(4) {{ animation-delay: 0.4s; }}
        .kpi:nth-child(5) {{ animation-delay: 0.5s; }}

        .kpi:hover {{
            transform: translateY(-4px);
            border-color: #009246;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
        }}

        .kpi-val {{
            font-size: 36px;
            font-weight: 800;
            line-height: 1;
            font-family: 'Inter', sans-serif;
            color: #e6edf3;
            opacity: 0;
            transform: translateY(20px);
            transition: opacity 0.6s cubic-bezier(0.4, 0, 0.2, 1),
                        transform 0.6s cubic-bezier(0.4, 0, 0.2, 1);
        }}
        .kpi-val.visible {{
            opacity: 1;
            transform: translateY(0);
        }}
        .kpi-label {{
            font-size: 11px;
            font-weight: 500;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #8b949e;
            margin-top: 8px;
        }}
        .kpi-accent {{
            color: #009246 !important;
        }}
        .kpi-blue {{
            color: #58a6ff !important;
        }}
        .kpi-amber {{
            color: #f0a500 !important;
        }}
        @keyframes pulse-glow {{
            0%   {{ box-shadow: 0 0 0 0 rgba(0,146,70,0); }}
            50%  {{ box-shadow: 0 0 16px 4px rgba(0,146,70,0.18); }}
            100% {{ box-shadow: 0 0 0 0 rgba(0,146,70,0); }}
        }}
        .kpi.visible-card {{
            animation: pulse-glow 2s ease-in-out 0.8s 1;
        }}

        @keyframes fadeInUp {{
            from {{
                opacity: 0;
                transform: translateY(20px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        @keyframes slideInLeft {{
            from {{
                opacity: 0;
                transform: translateX(-30px);
            }}
            to {{
                opacity: 1;
                transform: translateX(0);
            }}
        }}
    </style>

    <div class="hero-section">
        <div class="hero-flag-bar">
            <span style="background:#009246;"></span>
            <span style="background:#ffffff;"></span>
            <span style="background:#CE2B37;"></span>
        </div>

        <div class="hero-inner">
            <p class="hero-eyebrow">Data Analysis — World Baseball Classic 2026</p>
            <h1 class="hero-title">
                Why <span>Italy</span> reached<br>further than ever before
            </h1>
            <p class="hero-sub">
                A team with an average age of 23.8 years defeated the United States,
                Mexico, and Puerto Rico in the same tournament. The data tells the story.
            </p>

            <div class="hero-kpis">
                <div class="kpi">
                    <div class="kpi-val kpi-accent" data-target="{wins}-{losses}" data-type="text">{wins}-{losses}</div>
                    <div class="kpi-label">WBC Record</div>
                </div>
                <div class="kpi">
                    <div class="kpi-val kpi-accent" data-target="{runs_f}" data-type="count">0</div>
                    <div class="kpi-label">Runs Scored</div>
                </div>
                <div class="kpi">
                    <div class="kpi-val" data-target="{runs_c}" data-type="count">0</div>
                    <div class="kpi-label">Runs Allowed</div>
                </div>
                <div class="kpi">
                    <div class="kpi-val kpi-amber" data-target="+{run_diff}" data-type="text">+{run_diff}</div>
                    <div class="kpi-label">Run Differential</div>
                </div>
                <div class="kpi">
                    <div class="kpi-val kpi-blue" data-target="23.8" data-type="decimal">0</div>
                    <div class="kpi-label">Average Age</div>
                </div>
            </div>
        </div>
    </div>

    <script>
        function animateCount(el, target, type) {{
            el.classList.add('visible');
            el.closest('.kpi').classList.add('visible-card');
            if (type === 'text') return;

            const isDecimal = type === 'decimal';
            const end = parseFloat(target.replace('+',''));
            const duration = 1500;
            const start = performance.now();

            function update(now) {{
                const t = Math.min((now - start) / duration, 1);
                const ease = 1 - Math.pow(1 - t, 3);
                const val = end * ease;
                el.textContent = isDecimal ? val.toFixed(1) : Math.round(val);
                if (t < 1) requestAnimationFrame(update);
                else el.textContent = isDecimal ? end.toFixed(1) : Math.floor(end);
            }}
            requestAnimationFrame(update);
        }}

        const observer = new IntersectionObserver((entries) => {{
            entries.forEach(e => {{
                if (e.isIntersecting) {{
                    const el = e.target;
                    animateCount(el, el.dataset.target, el.dataset.type);
                    observer.unobserve(el);
                }}
            }});
        }}, {{ threshold: 0.2 }});

        document.querySelectorAll('.kpi-val').forEach(el => observer.observe(el));
    </script>
    """
    st.components.v1.html(hero_html, height=580, scrolling=False)


# ==============================================================================
# SECTION 2 — NARRATIVE INTRODUCTION
# ==============================================================================
def render_intro():
    st.markdown("""
    <div class="intro-block">
        <p class="intro-text">
            Italy reached the semifinals for the first time in its baseball history with the 
            <strong style="color:#009246;">youngest roster among the top 8 teams (23.8 years)</strong> 
            and a <strong style="color:#009246;">+21 run differential</strong> across 6 games.
            This analysis combines <strong>three layers of data</strong>: who these players were before the tournament 
            (2025 MLB regular season), what happened in each game, and how the program evolved from 2006 to 2026.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# SECTION 3 — SCOREBOARD
# ==============================================================================
def render_scoreboard():
    rows_html = ""
    for idx, row in games.iterrows():
        is_win = row["result"] == "W"
        result_c = "#009246" if is_win else "#CE2B37"
        result_t = "WIN" if is_win else "LOSS"
        rdiff = int(row["run_diff"])
        diff_str = f"+{rdiff}" if rdiff > 0 else str(rdiff)
        diff_c = "#009246" if rdiff > 0 else "#CE2B37"

        rows_html += f"""
        <div class="score-row">
            <div class="score-round">
                <span class="round-badge">{row['round']}</span>
            </div>
            <div class="score-teams">
                <div class="team-info">
                    <span class="team-flag">🇮🇹</span>
                    <span class="score-ita">Italy</span>
                </div>
                <div class="score-nums">
                    <span class="ita-score">{int(row['R_ITA'])}</span>
                    <span class="vs">vs</span>
                    <span class="opp-score">{int(row['R_OPP'])}</span>
                </div>
                <div class="team-info">
                    <span class="score-opp">{row['opponent']}</span>
                </div>
            </div>
            <div class="score-meta">
                <span class="run-diff" style="color:{diff_c};">{diff_str}</span>
                <span class="score-venue">{row['venue']}</span>
                <span class="result-badge" style="background:{result_c}20; color:{result_c};">{result_t}</span>
            </div>
        </div>
        """

    scoreboard_html = f"""
    <style>
        .score-board {{
            display: flex;
            flex-direction: column;
            gap: 12px;
        }}
        .score-row {{
            display: grid;
            grid-template-columns: 100px 1fr 160px;
            align-items: center;
            padding: 18px 24px;
            background: #161b22;
            border-radius: 12px;
            border: 1px solid #21262d;
            gap: 16px;
            transition: all 0.3s ease;
        }}
        .score-row:hover {{
            transform: translateX(8px);
            border-color: #009246;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
        }}
        .round-badge {{
            font-size: 11px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            color: #58a6ff;
            background: rgba(88,166,255,0.1);
            padding: 4px 8px;
            border-radius: 6px;
        }}
        .score-teams {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 24px;
        }}
        .team-info {{
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .team-flag {{
            font-size: 20px;
        }}
        .score-ita {{
            font-size: 14px;
            font-weight: 600;
            color: #009246;
        }}
        .score-opp {{
            font-size: 14px;
            color: #e6edf3;
        }}
        .score-nums {{
            display: flex;
            align-items: center;
            gap: 12px;
            font-weight: 700;
        }}
        .ita-score {{
            font-size: 24px;
            color: #009246;
        }}
        .opp-score {{
            font-size: 24px;
            color: #e6edf3;
        }}
        .vs {{
            font-size: 12px;
            color: #8b949e;
        }}
        .score-meta {{
            display: flex;
            align-items: center;
            justify-content: flex-end;
            gap: 16px;
            font-size: 13px;
        }}
        .run-diff {{
            font-weight: 700;
            font-size: 14px;
        }}
        .score-venue {{
            font-size: 11px;
            color: #8b949e;
        }}
        .result-badge {{
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.08em;
            padding: 4px 12px;
            border-radius: 20px;
        }}
        @media (max-width: 600px) {{
            .score-row {{ grid-template-columns: 1fr; text-align: center; gap: 12px; }}
            .score-teams {{ flex-direction: column; gap: 12px; }}
            .score-meta {{ justify-content: center; flex-wrap: wrap; }}
        }}
    </style>
    <div class="score-board">{rows_html}</div>
    """
    st.components.v1.html(scoreboard_html, height=500, scrolling=False)


# ==============================================================================
# SECTION 4 — TIMELINE
# ==============================================================================
def render_timeline():
    items_html = ""
    for idx, row in hist.iterrows():
        year = int(row["year"])
        wins = int(row["wins"])
        losses = int(row["losses"])
        war = row["roster_war_est"]
        ronda = row["round_reached"]
        is_peak = year == 2026

        if wins >= 4:
            dot_c = "#009246"
        elif wins >= 2:
            dot_c = "#f0a500"
        else:
            dot_c = "#CE2B37"

        items_html += f"""
        <div class="tl-item {'tl-peak' if is_peak else ''}">
            <div class="tl-dot" style="background:{dot_c};"></div>
            <div class="tl-card {'tl-card-peak' if is_peak else ''}">
                <div class="tl-year">{year}</div>
                <div class="tl-record">{wins}W — {losses}L</div>
                <div class="tl-round">{ronda}</div>
                <div class="tl-war">
                    <span style="color:#8b949e;font-size:11px;">WAR: </span>
                    <span style="color:#f0a500;font-weight:700;">{war:.1f}</span>
                </div>
            </div>
        </div>
        """

    timeline_html = f"""
    <style>
        .tl-wrap {{
            position: relative;
            display: flex;
            align-items: flex-start;
            gap: 0;
            padding: 30px 0 20px;
            overflow-x: auto;
        }}
        .tl-line {{
            position: absolute;
            top: 48px;
            left: 24px;
            right: 24px;
            height: 2px;
            background: linear-gradient(90deg, transparent, #30363d, #009246, #CE2B37, #30363d, transparent);
            z-index: 0;
        }}
        .tl-item {{
            flex: 1;
            min-width: 140px;
            display: flex;
            flex-direction: column;
            align-items: center;
            gap: 12px;
            position: relative;
            z-index: 1;
        }}
        .tl-dot {{
            width: 14px;
            height: 14px;
            border-radius: 50%;
            border: 2px solid #0d1117;
            flex-shrink: 0;
            transition: all 0.3s ease;
            cursor: pointer;
        }}
        .tl-dot:hover {{
            transform: scale(1.3);
        }}
        .tl-card {{
            background: #161b22;
            border: 1px solid #21262d;
            border-radius: 12px;
            padding: 14px 12px;
            text-align: center;
            width: 100%;
            transition: all 0.3s ease;
        }}
        .tl-card:hover {{
            transform: translateY(-4px);
            border-color: #009246;
            box-shadow: 0 8px 20px rgba(0,0,0,0.3);
        }}
        .tl-card-peak {{
            border-color: #009246;
            background: rgba(0,146,70,0.1);
        }}
        .tl-year {{
            font-size: 20px;
            font-weight: 800;
            margin-bottom: 4px;
            background: linear-gradient(135deg, #e6edf3, #c9d1d9);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}
        .tl-record {{
            font-size: 13px;
            color: #e6edf3;
            font-weight: 600;
            margin-bottom: 4px;
        }}
        .tl-round {{
            font-size: 11px;
            color: #8b949e;
            margin-bottom: 8px;
        }}
        .tl-war {{
            font-size: 12px;
        }}
        @media (max-width: 768px) {{
            .tl-wrap {{ flex-direction: column; gap: 16px; }}
            .tl-line {{ display: none; }}
            .tl-dot {{ display: inline-block; margin: 0 16px 0 0; }}
            .tl-item {{ flex-direction: row; min-width: auto; }}
            .tl-card {{ width: auto; flex: 1; }}
        }}
    </style>
    <div class="tl-wrap">
        <div class="tl-line"></div>
        {items_html}
    </div>
    """
    st.components.v1.html(timeline_html, height=280, scrolling=False)


# ==============================================================================
# SECTION 5 — PLAYER CARDS (All batters, no AB filter)
# ==============================================================================
def render_player_cards():
    cards_html = ""
    bat_display = bat_clean.copy()

    for idx, row in bat_display.iterrows():
        # Safe value extraction with fallbacks
        ops = row.get("OPS", 0)
        if pd.isna(ops):
            ops = 0

        avg = row.get("AVG", 0)
        if pd.isna(avg):
            avg = 0

        hr = row.get("HR", 0)
        if pd.isna(hr):
            hr = 0

        rbi = row.get("RBI", 0)
        if pd.isna(rbi):
            rbi = 0

        war = row.get("WAR", 0)
        if pd.isna(war):
            war = 0

        team = row.get("Team", "")
        if pd.isna(team):
            team = ""

        level = row.get("level", "MLB")
        if pd.isna(level):
            level = "MLB"

        name = row["Name"]

        if ops >= 0.800:
            ops_c = "#009246"
            ops_gradient = "linear-gradient(90deg, #009246, #58a6ff)"
        elif ops >= 0.700:
            ops_c = "#f0a500"
            ops_gradient = "linear-gradient(90deg, #f0a500, #f4c542)"
        else:
            ops_c = "#CE2B37"
            ops_gradient = "linear-gradient(90deg, #CE2B37, #ff6b6b)"

        level_c = "#009246" if level == "MLB" else "#58a6ff"
        level_bg = "rgba(0,146,70,0.15)" if level == "MLB" else "rgba(88,166,255,0.15)"

        cards_html += f"""
        <div class="p-card">
            <div class="p-header">
                <div>
                    <div class="p-name">{name}</div>
                    <div class="p-team">{team}</div>
                </div>
                <span class="p-level" style="color:{level_c};background:{level_bg};">{level}</span>
            </div>
            <div class="p-stats">
                <div class="p-stat">
                    <div class="p-val">{avg:.3f}</div>
                    <div class="p-lbl">AVG</div>
                </div>
                <div class="p-stat">
                    <div class="p-val" style="color:{ops_c};">{ops:.3f}</div>
                    <div class="p-lbl">OPS</div>
                </div>
                <div class="p-stat">
                    <div class="p-val">{int(hr)}</div>
                    <div class="p-lbl">HR</div>
                </div>
                <div class="p-stat">
                    <div class="p-val">{int(rbi) if rbi else '—'}</div>
                    <div class="p-lbl">RBI</div>
                </div>
                <div class="p-stat">
                    <div class="p-val">{war:.1f}</div>
                    <div class="p-lbl">WAR</div>
                </div>
            </div>
            <div class="p-ops-bar">
                <div class="p-ops-fill" style="width:{min(ops / 1.0 * 100, 100):.0f}%;background:{ops_gradient};"></div>
            </div>
        </div>
        """

    cards_html_full = f"""
    <style>
        .cards-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
            gap: 16px;
        }}
        .p-card {{
            background: #161b22;
            border: 1px solid #21262d;
            border-radius: 14px;
            padding: 18px;
            transition: all 0.3s ease;
            cursor: pointer;
        }}
        .p-card:hover {{
            border-color: #009246;
            transform: translateY(-4px);
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.3);
        }}
        .p-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 16px;
        }}
        .p-name {{
            font-size: 15px;
            font-weight: 700;
            color: #e6edf3;
            margin-bottom: 4px;
        }}
        .p-team {{
            font-size: 11px;
            color: #8b949e;
        }}
        .p-level {{
            font-size: 10px;
            font-weight: 600;
            padding: 3px 8px;
            border-radius: 20px;
            letter-spacing: 0.05em;
        }}
        .p-stats {{
            display: grid;
            grid-template-columns: repeat(5, 1fr);
            gap: 6px;
            margin-bottom: 14px;
        }}
        .p-stat {{
            text-align: center;
        }}
        .p-val {{
            font-size: 14px;
            font-weight: 700;
            color: #e6edf3;
        }}
        .p-lbl {{
            font-size: 9px;
            color: #8b949e;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            margin-top: 3px;
        }}
        .p-ops-bar {{
            height: 3px;
            background: #21262d;
            border-radius: 2px;
            overflow: hidden;
        }}
        .p-ops-fill {{
            height: 100%;
            border-radius: 2px;
            transition: width 1s ease;
        }}
    </style>
    <div class="cards-grid">{cards_html}</div>
    """
    st.components.v1.html(cards_html_full, height=700, scrolling=True)


# ==============================================================================
# SECTION 6 — PROSPECT HIGHLIGHT (Reads from CSV)
# ==============================================================================
def render_prospect_highlight():
    st.markdown('<h3 class="section-title">The prospects the data anticipated</h3>', unsafe_allow_html=True)
    st.markdown(
        '<p class="section-desc">Three players arrived with elite minor league numbers and minimal 2025 workload. Fresh legs and hunger mattered in a short tournament.</p>',
        unsafe_allow_html=True)

    prospect_names = ["Andrew Fischer", "Sam Antonacci", "Jakob Marsee"]

    # Check if bat_clean has data
    if bat_clean.empty:
        st.info("No batting data available to display prospects.")
        return

    prospect_data = bat_clean[bat_clean["Name"].isin(prospect_names)].copy()

    if not prospect_data.empty:
        prospect_data = prospect_data.set_index("Name").reindex(prospect_names).reset_index()

        display_df = prospect_data[["Name", "AVG", "OPS", "HR", "RBI", "WAR", "level"]].copy()
        display_df.columns = ["Name", "AVG", "OPS", "HR", "RBI", "WAR", "Level"]

        def format_war(x):
            if pd.isna(x) or x == 0:
                return "—"
            return f"{x:.1f}"

        def format_hr(x):
            if pd.isna(x):
                return "—"
            return f"{int(x)}"

        st.markdown('<div class="prospect-table-container">', unsafe_allow_html=True)
        st.dataframe(
            display_df.style.format({
                "AVG": "{:.3f}",
                "OPS": "{:.3f}",
                "HR": format_hr,
                "RBI": format_hr,
                "WAR": format_war
            }).background_gradient(subset=["OPS"], cmap="RdYlGn", low=0.7, high=0.9),
            use_container_width=True,
            hide_index=True
        )
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("""
        <div class="prospect-insight">
            <p><strong>Key insight:</strong> All three posted elite OPS numbers while arriving with minimal 2025 game load. Fischer and Antonacci came from MiLB with less than 50 games each, while Marsee delivered 2.2 WAR in just 55 MLB games. Fresh legs and maximum hunger gave Italy a hidden advantage in the short tournament format.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.info("Prospect data will appear here after running the data collection script.")


# ==============================================================================
# PLOTLY CHARTS
# ==============================================================================
def plotly_layout(title, height=480):
    return dict(
        title=dict(
            text=title,
            font=dict(size=18, color="#e6edf3"),
            x=0.01,
            xanchor="left"
        ),
        template="plotly_dark",
        height=height,
        paper_bgcolor="#0d1117",
        plot_bgcolor="#161b22",
        font=dict(family="Inter, sans-serif", color="#e6edf3"),
        margin=dict(t=70, b=50, l=60, r=30),
        hovermode="x unified",
        hoverlabel=dict(
            bgcolor="#161b22",
            font_size=12,
            font_family="Inter"
        )
    )


def chart_momentum():
    mc = [C_GREEN if r == "W" else C_RED for r in games["result"]]
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=games["opponent"], y=games["run_diff_cumsum"],
        mode="lines+markers",
        line=dict(color=C_GREEN, width=3),
        marker=dict(size=14, color=mc, line=dict(color="#0d1117", width=2)),
        fill="tozeroy", fillcolor="rgba(0,146,70,0.1)",
        name="Run Differential"
    ))
    for _, row in games.iterrows():
        fig.add_annotation(
            x=row["opponent"], y=row["run_diff_cumsum"] + 1.5,
            text=f"{int(row['R_ITA'])}-{int(row['R_OPP'])}",
            showarrow=False,
            font=dict(size=11, color=C_GREEN if row["result"] == "W" else C_RED)
        )
    fig.add_hline(y=0, line_dash="dash", line_color=C_GRAY, opacity=0.5)
    fig.update_layout(**plotly_layout("Cumulative run differential game by game"))
    return fig


def chart_ops():
    df = bat_clean.sort_values("OPS", ascending=True).copy()
    df["color"] = df["OPS"].apply(
        lambda x: C_GREEN if x >= 0.800 else C_ACCENT if x >= 0.700 else C_RED
    )
    fig = go.Figure(go.Bar(
        x=df["OPS"], y=df["Name"], orientation="h",
        marker_color=df["color"],
        text=[f"{o:.3f}" for o in df["OPS"]],
        textposition="outside",
        textfont=dict(color="#e6edf3", size=11)
    ))
    fig.add_vline(x=0.720, line_dash="dash", line_color=C_GRAY, opacity=0.7,
                  annotation_text="MLB Average", annotation_font_color=C_GRAY)
    fig.update_layout(**plotly_layout("OPS in 2025 MLB Regular Season", height=520))
    fig.update_layout(margin=dict(t=70, b=50, l=185, r=80), xaxis=dict(range=[0.3, 1.0]))
    return fig


def chart_war():
    bw = bat_clean[["Name", "WAR"]].copy() if "WAR" in bat_clean.columns else pd.DataFrame()
    bw["tipo"] = "Batter"
    pw = pit_clean[["Name", "WAR"]].copy() if "WAR" in pit_clean.columns else pd.DataFrame()
    pw["tipo"] = "Pitcher"
    df = pd.concat([bw, pw]).dropna(subset=["WAR"]).sort_values("WAR", ascending=True)

    if df.empty:
        fig = go.Figure()
        fig.update_layout(**plotly_layout("No WAR data available", height=560))
        return fig

    df["color"] = df.apply(
        lambda r: C_BLUE if r["tipo"] == "Pitcher"
        else (C_GREEN if r["WAR"] >= 2 else C_ACCENT if r["WAR"] >= 0.5 else C_RED), axis=1
    )
    fig = go.Figure(go.Bar(
        x=df["WAR"], y=df["Name"], orientation="h",
        marker_color=df["color"],
        text=[f"{w:.1f}" for w in df["WAR"]],
        textposition="outside",
        textfont=dict(color="#e6edf3", size=11)
    ))
    total = df["WAR"].sum()
    fig.update_layout(**plotly_layout(f"2025 Regular Season WAR — Roster Total: {total:.1f}", height=560))
    fig.update_layout(margin=dict(t=70, b=50, l=175, r=80))
    return fig


def chart_pitching():
    if pit_clean.empty:
        fig = go.Figure()
        fig.update_layout(**plotly_layout("No pitching data available", height=500))
        return fig

    df = pit_clean[pit_clean["IP"] >= 1].sort_values("ERA")
    fig = make_subplots(rows=1, cols=2,
                        subplot_titles=["ERA vs FIP", "WHIP by Pitcher"],
                        horizontal_spacing=0.14)
    fig.add_trace(go.Bar(x=df["Name"], y=df["ERA"], name="ERA",
                         marker_color=C_RED, text=[f"{e:.2f}" for e in df["ERA"]],
                         textposition="outside", textfont=dict(color=C_RED, size=10)),
                  row=1, col=1)
    fig.add_trace(go.Bar(x=df["Name"], y=df["FIP"], name="FIP",
                         marker_color=C_ACCENT, text=[f"{f:.2f}" for f in df["FIP"]],
                         textposition="outside", textfont=dict(color=C_ACCENT, size=10)),
                  row=1, col=1)
    fig.add_trace(go.Scatter(
        x=df["Name"], y=df["WHIP"], mode="markers+text",
        marker=dict(size=14, color=df["WHIP"],
                    colorscale=[[0, C_GREEN], [0.5, C_ACCENT], [1, C_RED]],
                    showscale=True, colorbar=dict(title="WHIP", x=1.02)),
        text=[f"{w:.2f}" for w in df["WHIP"]],
        textposition="top center", textfont=dict(color="#e6edf3", size=10),
        name="WHIP"), row=1, col=2)
    fig.add_hline(y=4.20, line_dash="dash", line_color=C_GRAY, opacity=0.5,
                  row=1, col=1, annotation_text="MLB ERA Avg", annotation_font_color=C_GRAY)

    layout = plotly_layout("Roster Pitchers — 2025 MLB Performance", height=500)
    layout.update(barmode="group",
                  xaxis=dict(tickangle=-25), xaxis2=dict(tickangle=-25),
                  legend=dict(
                      bgcolor="#161b22",
                      bordercolor="#30363d",
                      borderwidth=1,
                      font=dict(color="#e6edf3", size=12),
                      orientation="h",
                      yanchor="bottom",
                      y=1.02
                  ))
    fig.update_layout(**layout)
    return fig


def chart_edad():
    teams = pd.DataFrame([
        {"country": "Venezuela", "avg_age": 27.2, "wins": 6, "result": "Champion"},
        {"country": "Dominican Rep.", "avg_age": 26.8, "wins": 5, "result": "Finalist"},
        {"country": "Italy", "avg_age": 23.8, "wins": 5, "result": "Semifinalist"},
        {"country": "Puerto Rico", "avg_age": 26.1, "wins": 4, "result": "Semifinalist"},
        {"country": "Japan", "avg_age": 27.5, "wins": 3, "result": "Quarterfinalist"},
        {"country": "Mexico", "avg_age": 28.3, "wins": 2, "result": "Quarterfinalist"},
        {"country": "USA", "avg_age": 26.5, "wins": 2, "result": "Quarterfinalist"},
        {"country": "Cuba", "avg_age": 25.9, "wins": 1, "result": "Quarterfinalist"},
    ])
    cmap = {"Champion": C_ACCENT, "Finalist": C_BLUE, "Semifinalist": C_GREEN, "Quarterfinalist": C_GRAY}
    fig = go.Figure()
    for _, row in teams.iterrows():
        is_ita = row["country"] == "Italy"
        fig.add_trace(go.Scatter(
            x=[row["avg_age"]], y=[row["wins"]],
            mode="markers+text",
            marker=dict(size=24 if is_ita else 16, color=cmap[row["result"]],
                        symbol="star" if is_ita else "circle",
                        line=dict(color="#e6edf3", width=2 if is_ita else 1)),
            text=[row["country"]], textposition="top center",
            textfont=dict(color="#e6edf3", size=12 if is_ita else 10)
        ))
    for res, col in cmap.items():
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers",
                                 marker=dict(size=10, color=col), name=res, showlegend=True))
    layout = plotly_layout("Average Age vs Wins — Top 8 Teams WBC 2026", height=480)
    layout.update(xaxis=dict(title="Average Age", range=[22.5, 29.5]),
                  yaxis=dict(title="Wins", range=[0, 7]),
                  legend=dict(
                      bgcolor="#161b22",
                      bordercolor="#30363d",
                      borderwidth=1,
                      font=dict(color="#e6edf3", size=12),
                      orientation="h",
                      yanchor="bottom",
                      y=1.02,
                      xanchor="left",
                      x=0
                  ))
    fig.update_layout(**layout)
    return fig


# ==============================================================================
# SECTION — FOOTER WITH GITHUB CTA
# ==============================================================================
def render_footer():
    st.markdown("""
    <div style="text-align:center;padding:40px 0 60px;">
        <div style="display:flex;justify-content:center;gap:32px;margin-bottom:24px;flex-wrap:wrap;">
            <span style="color:#8b949e;font-size:12px;">Baseball Reference</span>
            <span style="color:#8b949e;font-size:12px;">FanGraphs</span>
            <span style="color:#8b949e;font-size:12px;">MLB Stats API</span>
            <span style="color:#8b949e;font-size:12px;">PyBaseball</span>
        </div>
        <div style="margin: 24px 0;">
            <a href="https://github.com/dkysuarez/italy-wbc-analysis" target="_blank" class="github-link">
                View full source code on GitHub
            </a>
        </div>
        <p style="font-size:12px;color:#6e7681;">
            Data: 2025 MLB Regular Season · WBC 2026 Results
        </p>
        <p style="font-size:11px;color:#484f58;margin-top:16px;">
            Italy WBC 2026 — Data Analysis
        </p>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# MAIN APP RENDER
# ==============================================================================
render_hero()

render_intro()

st.markdown('<div class="content-wrap">', unsafe_allow_html=True)

# Scoreboard
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">TOURNAMENT RESULTS</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">Game by game journey</h2>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-desc">5 consecutive wins before falling in the semifinals against Venezuela. Italy remained undefeated until the final game of the tournament.</p>',
    unsafe_allow_html=True)
render_scoreboard()

st.markdown("""
<div style="margin-top:20px;padding:18px 24px;background:#161b22;border:1px solid rgba(0,146,70,0.3);border-left:3px solid #009246;border-radius:12px;max-width:720px;">
    <p style="font-size:13px;color:#8b949e;line-height:1.7;margin:0;">
        The <strong style="color:#009246;">+21 run differential</strong> across 6 games is the most telling metric.
        Italy didn't just win — they dominated offensively, scoring twice as many runs as their opponents.
    </p>
</div>
""", unsafe_allow_html=True)

# Momentum
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">TOURNAMENT ANALYSIS</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">Tournament momentum</h2>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-desc">The cumulative run differential shows how Italy built a sustained advantage throughout the tournament.</p>',
    unsafe_allow_html=True)
st.plotly_chart(chart_momentum(), use_container_width=True, config={'displayModeBar': False})

# Historical Timeline
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">HISTORICAL CONTEXT</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">Italy\'s WBC evolution</h2>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-desc">From 2006 to 2026, Italy\'s cumulative roster WAR grew from 8.2 to 31.2. The 2026 success wasn\'t a surprise — it was the result of 20 years of deliberate building.</p>',
    unsafe_allow_html=True)
render_timeline()

# Player Cards
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">THE ROSTER</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">Who these players were</h2>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-desc">2025 MLB regular season stats for roster batters. The color bar reflects OPS level: green elite, yellow average, red below.</p>',
    unsafe_allow_html=True)
render_player_cards()

# Prospect Highlight
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
render_prospect_highlight()

# Offensive Analysis
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">OFFENSIVE ANALYSIS</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">The offense that kept producing</h2>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.plotly_chart(chart_ops(), use_container_width=True, config={'displayModeBar': False})
with col2:
    st.plotly_chart(chart_war(), use_container_width=True, config={'displayModeBar': False})

# Pitching Analysis
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">PITCHING ANALYSIS</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">The quiet pitching behind the success</h2>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-desc">The 4.14 regular season ERA average doesn\'t reflect WBC performance. Cervelli\'s bullpen management was a key factor in the tournament.</p>',
    unsafe_allow_html=True)
st.plotly_chart(chart_pitching(), use_container_width=True, config={'displayModeBar': False})

# Comparative Context
st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
st.markdown('<p class="section-label">COMPARATIVE CONTEXT</p>', unsafe_allow_html=True)
st.markdown('<h2 class="section-title">The youngest team among the top 8</h2>', unsafe_allow_html=True)
st.markdown(
    '<p class="section-desc">At 23.8 years average age, Italy had the youngest roster among the eight teams that reached the quarterfinals or beyond. In short tournaments, youth and hunger matter as much as talent.</p>',
    unsafe_allow_html=True)
st.plotly_chart(chart_edad(), use_container_width=True, config={'displayModeBar': False})

st.markdown('</div>', unsafe_allow_html=True)

# Footer with GitHub CTA
render_footer()