"""
Italy WBC 2026 - EDA and Visualizations
Generates all analysis charts in interactive HTML and PNG for articles
Color palette based on Italian flag
"""

import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import warnings
warnings.filterwarnings("ignore")

# ------------------------------------------------------------------------------
# PATHS - Using relative paths for portability
# ------------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw")
OUT_PATH = os.path.join(BASE_DIR, "assets")
os.makedirs(OUT_PATH, exist_ok=True)

# ------------------------------------------------------------------------------
# ITALY COLOR PALETTE
# ------------------------------------------------------------------------------
C_GREEN  = "#009246"
C_RED    = "#CE2B37"
C_WHITE  = "#FFFFFF"
C_DARK   = "#0d1117"
C_PANEL  = "#161b22"
C_ACCENT = "#f0a500"
C_GRAY   = "#8b949e"
C_BLUE   = "#58a6ff"

TEMPLATE = "plotly_dark"
FONT     = dict(family="Inter, Arial, sans-serif", color=C_WHITE)


def base_layout(title_text, height=500):
    return dict(
        title=dict(text=title_text, font=dict(size=18, color=C_WHITE), x=0.01),
        template=TEMPLATE,
        height=height,
        paper_bgcolor=C_DARK,
        plot_bgcolor=C_PANEL,
        font=FONT,
        margin=dict(t=70, b=60, l=70, r=40),
    )


def save_chart(fig, name):
    fig.write_html(os.path.join(OUT_PATH, f"{name}.html"))
    try:
        fig.write_image(os.path.join(OUT_PATH, f"{name}.png"), width=1400, height=600, scale=2)
        print(f"  Saved: {name}.html + {name}.png")
    except Exception:
        print(f"  Saved: {name}.html  (PNG requires: pip install kaleido)")


# ------------------------------------------------------------------------------
# DATA LOADING
# ------------------------------------------------------------------------------
bat   = pd.read_csv(os.path.join(RAW_PATH, "batting_stats_2025.csv"))
pit   = pd.read_csv(os.path.join(RAW_PATH, "pitching_stats_2025.csv"))
games = pd.read_csv(os.path.join(RAW_PATH, "wbc_games.csv"))
hist  = pd.read_csv(os.path.join(RAW_PATH, "wbc_history.csv"))

# Clean data
for col in ["AVG", "OBP", "SLG", "OPS", "WAR"]:
    if col in bat.columns:
        bat[col] = pd.to_numeric(bat[col], errors="coerce")

for col in ["ERA", "WHIP", "FIP", "IP", "WAR"]:
    if col in pit.columns:
        pit[col] = pd.to_numeric(pit[col], errors="coerce")

if "IP" in pit.columns:
    pit["IP"] = pit["IP"].astype(str).str.replace("⅓", ".333")
    pit["IP"] = pit["IP"].str.replace("⅔", ".667")
    pit["IP"] = pd.to_numeric(pit["IP"], errors="coerce")

bat_clean = bat[bat["AVG"].notna() & bat["OPS"].notna()].copy()
pit_clean = pit[pit["ERA"].notna() & pit["IP"].notna()].copy()
pit_clean = pit_clean[pit_clean["IP"] >= 1] if len(pit_clean) > 0 else pit_clean

print(f"Data loaded:")
print(f"  Batters with valid stats: {len(bat_clean)}")
print(f"  Pitchers with valid stats: {len(pit_clean)}")
print(f"  WBC games: {len(games)}")
print(f"  Historical editions: {len(hist)}")


# ==============================================================================
# VIZ 1 - MOMENTUM: CUMULATIVE RUN DIFFERENTIAL BY GAME
# ==============================================================================
def viz_momentum():
    print("\n[VIZ 1] Tournament momentum...")

    marker_colors = [C_GREEN if r == "W" else C_RED for r in games["result"]]
    score_labels  = [f"{row['R_ITA']}-{row['R_OPP']}" for _, row in games.iterrows()]

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=games["opponent"],
        y=games["run_diff_cumsum"],
        mode="lines+markers",
        line=dict(color=C_GREEN, width=3),
        marker=dict(size=14, color=marker_colors,
                    line=dict(color=C_WHITE, width=2)),
        fill="tozeroy",
        fillcolor="rgba(0,146,70,0.12)",
        showlegend=False
    ))

    for i, row in games.iterrows():
        color = C_GREEN if row["result"] == "W" else C_RED
        fig.add_annotation(
            x=row["opponent"],
            y=row["run_diff_cumsum"] + 1.2,
            text=f"<b>{score_labels[i]}</b>",
            showarrow=False,
            font=dict(size=12, color=color)
        )

    fig.add_hline(y=0, line_color=C_GRAY, line_width=1, opacity=0.4)

    layout = base_layout("Italy WBC 2026 — Cumulative Run Differential by Game", height=480)
    layout.update(dict(
        xaxis_title="Opponent",
        yaxis_title="Cumulative Run Differential",
        xaxis=dict(tickfont=dict(size=13)),
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz1_momentum")
    return fig


# ==============================================================================
# VIZ 2 - HISTORICAL WBC 2006-2026
# ==============================================================================
def viz_historical():
    print("\n[VIZ 2] Historical WBC 2006-2026...")

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Wins per Edition", "Estimated Roster WAR"),
        horizontal_spacing=0.12
    )

    win_colors = [C_RED if w <= 1 else C_ACCENT if w <= 2 else C_GREEN
                  for w in hist["wins"]]

    fig.add_trace(go.Bar(
        x=hist["year"].astype(str),
        y=hist["wins"],
        marker_color=win_colors,
        text=hist["wins"],
        textposition="outside",
        textfont=dict(color=C_WHITE, size=13),
        showlegend=False
    ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=hist["year"].astype(str),
        y=hist["roster_war_est"],
        mode="lines+markers+text",
        line=dict(color=C_ACCENT, width=3),
        marker=dict(size=10, color=C_ACCENT,
                    line=dict(color=C_WHITE, width=2)),
        text=[f"{w:.1f}" for w in hist["roster_war_est"]],
        textposition="top center",
        textfont=dict(color=C_ACCENT, size=11),
        showlegend=False
    ), row=1, col=2)

    fig.add_annotation(
        x="2026", y=33,
        text="Best roster<br>in history",
        showarrow=True, arrowhead=2,
        arrowcolor=C_GREEN,
        font=dict(color=C_GREEN, size=11),
        row=1, col=2
    )

    layout = base_layout("Italy at the WBC — Evolution 2006 to 2026", height=460)
    layout.update(dict(paper_bgcolor=C_DARK, plot_bgcolor=C_PANEL))
    fig.update_layout(**layout)
    fig.update_annotations(font_color=C_WHITE)
    save_chart(fig, "viz2_historical")
    return fig


# ==============================================================================
# VIZ 3 - BATTER OPS IN 2025 MLB SEASON
# ==============================================================================
def viz_batting_ops():
    print("\n[VIZ 3] Batters OPS...")

    df = bat_clean.sort_values("OPS", ascending=True).copy()

    def color_ops(ops):
        if ops >= 0.800: return C_GREEN
        if ops >= 0.700: return C_ACCENT
        return C_RED

    df["color"] = df["OPS"].apply(color_ops)
    df["label_level"] = df["level"].apply(
        lambda x: f"  [{x}]" if x not in ["MLB", None] else ""
    )
    df["name_display"] = df["Name"] + df["label_level"]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=df["OPS"],
        y=df["name_display"],
        orientation="h",
        marker_color=df["color"],
        text=[f"OPS {o:.3f}" for o in df["OPS"]],
        textposition="inside",
        textfont=dict(color=C_WHITE, size=11),
        showlegend=False,
        hovertemplate="<b>%{y}</b><br>OPS: %{x:.3f}<extra></extra>"
    ))

    fig.add_vline(x=0.720, line_dash="dash", line_color=C_GRAY, opacity=0.6,
                  annotation_text="MLB Avg .720",
                  annotation_font_color=C_GRAY,
                  annotation_position="top right")
    fig.add_vline(x=0.800, line_dash="dot", line_color=C_ACCENT, opacity=0.6,
                  annotation_text="Elite .800+",
                  annotation_font_color=C_ACCENT,
                  annotation_position="top right")

    layout = base_layout(
        "OPS in 2025 MLB Regular Season — Italian Roster Batters",
        height=560
    )
    layout.update(dict(
        xaxis_title="OPS",
        xaxis=dict(range=[0.3, 1.0]),
        margin=dict(t=70, b=60, l=210, r=100),
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz3_batting_ops")
    return fig


# ==============================================================================
# VIZ 4 - SCATTER AVG vs SLG
# ==============================================================================
def viz_scatter_batting():
    print("\n[VIZ 4] Scatter AVG vs SLG...")

    df = bat_clean[bat_clean["AB"] >= 20].copy() if "AB" in bat_clean.columns else bat_clean.copy()

    fig = px.scatter(
        df,
        x="AVG", y="SLG",
        size="AB" if "AB" in df.columns else None,
        color="OPS",
        color_continuous_scale=[[0, C_RED], [0.45, C_ACCENT], [1, C_GREEN]],
        text="Name",
        size_max=45,
        hover_data=["Name", "Team", "HR", "RBI", "OPS", "level"],
        template=TEMPLATE,
    )

    fig.update_traces(
        textposition="top center",
        textfont=dict(color=C_WHITE, size=10),
        marker=dict(line=dict(color=C_WHITE, width=1))
    )

    fig.add_hline(y=0.420, line_dash="dash", line_color=C_GRAY, opacity=0.4)
    fig.add_vline(x=0.250, line_dash="dash", line_color=C_GRAY, opacity=0.4)

    fig.add_annotation(x=0.330, y=0.600, text="Power + Contact",
                       showarrow=False, font=dict(color=C_GREEN, size=10), opacity=0.7)
    fig.add_annotation(x=0.155, y=0.600, text="Power without contact",
                       showarrow=False, font=dict(color=C_ACCENT, size=10), opacity=0.7)

    layout = base_layout("Contact vs Power — Italian Batters in 2025 MLB", height=520)
    layout.update(dict(
        xaxis_title="AVG (Batting Average)",
        yaxis_title="SLG (Slugging Percentage)",
        coloraxis_colorbar=dict(
            title="OPS",
            tickfont=dict(color=C_WHITE)
        )
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz4_scatter_batting")
    return fig


# ==============================================================================
# VIZ 5 - ROSTER WAR (with improved null handling)
# ==============================================================================
def viz_war_roster():
    print("\n[VIZ 5] Roster WAR...")

    # ✅ IMPROVED: Handle missing WAR columns
    if "WAR" not in bat_clean.columns:
        print("  ⚠️ WAR column not found in batting data. Skipping viz_war_roster...")
        return None

    if "WAR" not in pit_clean.columns:
        print("  ⚠️ WAR column not found in pitching data. Skipping viz_war_roster...")
        return None

    bat_war = bat_clean[["Name", "WAR", "level"]].copy() if "level" in bat_clean.columns else bat_clean[["Name", "WAR"]].copy()
    bat_war["type"] = "Batter"

    pit_war = pit_clean[["Name", "WAR", "level"]].copy() if "level" in pit_clean.columns else pit_clean[["Name", "WAR"]].copy()
    pit_war["type"] = "Pitcher"

    combined = pd.concat([bat_war, pit_war]).dropna(subset=["WAR"])

    if combined.empty:
        print("  ⚠️ No WAR data available. Skipping viz_war_roster...")
        return None

    combined = combined.sort_values("WAR", ascending=True)

    def color_war(row):
        if row["type"] == "Pitcher": return C_BLUE
        return C_GREEN if row["WAR"] >= 2.0 else C_ACCENT if row["WAR"] >= 0.5 else C_RED

    combined["color"] = combined.apply(color_war, axis=1)
    total_war = combined["WAR"].sum()

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=combined["WAR"],
        y=combined["Name"],
        orientation="h",
        marker_color=combined["color"],
        text=[f"{w:.1f}" for w in combined["WAR"]],
        textposition="outside",
        textfont=dict(color=C_WHITE, size=11),
        showlegend=False,
        hovertemplate="<b>%{y}</b><br>WAR: %{x:.1f}<extra></extra>"
    ))

    for label, color in [
        ("Top Batter (WAR 2+)", C_GREEN),
        ("Regular Batter", C_ACCENT),
        ("Below Average Batter", C_RED),
        ("Pitcher", C_BLUE)
    ]:
        fig.add_trace(go.Bar(
            x=[None], y=[None],
            marker_color=color,
            name=label,
            showlegend=True
        ))

    fig.add_vline(x=0, line_color=C_GRAY, line_width=1, opacity=0.4)

    layout = base_layout(
        f"2025 Regular Season WAR — Italian Roster (Total: {total_war:.1f} WAR)",
        height=600
    )
    layout.update(dict(
        xaxis_title="WAR (Wins Above Replacement)",
        margin=dict(t=70, b=60, l=180, r=80),
        legend=dict(font=dict(color=C_WHITE, size=11),
                    bgcolor="rgba(0,0,0,0)", x=0.6, y=0.05)
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz5_war_roster")
    return fig


# ==============================================================================
# VIZ 6 - PITCHING: ERA vs FIP vs WHIP
# ==============================================================================
def viz_pitching():
    print("\n[VIZ 6] Pitching ERA vs FIP...")

    df = pit_clean[pit_clean["IP"] >= 1].copy().sort_values("ERA") if len(pit_clean) > 0 else pit_clean.copy()

    if df.empty:
        print("  ⚠️ No pitching data available. Skipping viz_pitching...")
        return None

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("ERA vs FIP", "WHIP by Pitcher"),
        horizontal_spacing=0.14
    )

    fig.add_trace(go.Bar(
        x=df["Name"], y=df["ERA"],
        name="ERA",
        marker_color=C_RED,
        text=[f"{e:.2f}" for e in df["ERA"]],
        textposition="outside",
        textfont=dict(color=C_RED, size=10)
    ), row=1, col=1)

    fig.add_trace(go.Bar(
        x=df["Name"], y=df["FIP"],
        name="FIP",
        marker_color=C_ACCENT,
        text=[f"{f:.2f}" for f in df["FIP"]],
        textposition="outside",
        textfont=dict(color=C_ACCENT, size=10)
    ), row=1, col=1)

    fig.add_trace(go.Scatter(
        x=df["Name"],
        y=df["WHIP"],
        mode="markers+text",
        marker=dict(
            size=df["IP"].fillna(1) * 0.6,
            color=df["WHIP"],
            colorscale=[[0, C_GREEN], [0.5, C_ACCENT], [1, C_RED]],
            showscale=True,
            colorbar=dict(title="WHIP", tickfont=dict(color=C_WHITE), x=1.02),
            line=dict(color=C_WHITE, width=1)
        ),
        text=[f"{w:.2f}" for w in df["WHIP"]],
        textposition="top center",
        textfont=dict(color=C_WHITE, size=10),
        name="WHIP",
        showlegend=True
    ), row=1, col=2)

    fig.add_hline(y=4.20, line_dash="dash", line_color=C_GRAY, opacity=0.5,
                  row=1, col=1,
                  annotation_text="MLB ERA Avg 4.20",
                  annotation_font_color=C_GRAY)

    layout = base_layout("Italian Roster Pitchers — 2025 MLB Performance", height=500)
    layout.update(dict(
        barmode="group",
        xaxis=dict(tickangle=-30),
        xaxis2=dict(tickangle=-30),
        legend=dict(font=dict(color=C_WHITE), bgcolor="rgba(0,0,0,0)")
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz6_pitching")
    return fig


# ==============================================================================
# VIZ 7 - ROSTER COMPOSITION (with file existence check)
# ==============================================================================
def viz_diaspora():
    print("\n[VIZ 7] Roster composition...")

    roster_path = os.path.join(RAW_PATH, "roster.csv")

    # ✅ VALIDATION ADDED: Check if file exists
    if not os.path.exists(roster_path):
        print(f"  ⚠️ File not found: {roster_path}")
        print("  Skipping viz_diaspora...")
        return None

    roster = pd.read_csv(roster_path)

    # ✅ Check if required columns exist
    if "origin" not in roster.columns:
        print("  ⚠️ 'origin' column not found in roster.csv. Skipping viz_diaspora...")
        return None

    origin_map    = {"IA": "Italian-American (US-born)", "I": "Native Italian"}
    origin_counts = roster["origin"].value_counts().reset_index()
    origin_counts.columns = ["origin", "count"]
    origin_counts["label"] = origin_counts["origin"].map(origin_map)

    level_counts = roster["level"].value_counts().reset_index() if "level" in roster.columns else pd.DataFrame()
    if not level_counts.empty:
        level_counts.columns = ["level", "count"]

    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{"type": "pie"}, {"type": "pie"}]],
        subplot_titles=("Player Origin", "Competitive Level 2025")
    )

    fig.add_trace(go.Pie(
        labels=origin_counts["label"],
        values=origin_counts["count"],
        hole=0.55,
        marker=dict(colors=[C_GREEN, C_RED],
                    line=dict(color=C_DARK, width=3)),
        textinfo="label+percent",
        textfont=dict(size=11),
        showlegend=False
    ), row=1, col=1)

    if not level_counts.empty:
        level_colors = {
            "MLB": C_GREEN, "MiLB": C_ACCENT,
            "MiLB-12": C_BLUE, "MiLB-13": C_GRAY,
            "ITA": C_RED, "FA": C_GRAY
        }
        lc = [level_colors.get(l, C_GRAY) for l in level_counts["level"]]

        fig.add_trace(go.Pie(
            labels=level_counts["level"],
            values=level_counts["count"],
            hole=0.55,
            marker=dict(colors=lc, line=dict(color=C_DARK, width=3)),
            textinfo="label+value",
            textfont=dict(size=11),
            showlegend=False
        ), row=1, col=2)

    layout = base_layout(
        "Roster Strategy — Origin and Level of Players",
        height=460
    )
    fig.update_layout(**layout)
    fig.update_annotations(font_color=C_WHITE)
    save_chart(fig, "viz7_diaspora")
    return fig


# ==============================================================================
# VIZ 8 - AVERAGE AGE vs WINS (Top 8 WBC 2026 teams)
# ==============================================================================
def viz_age_vs_wins():
    print("\n[VIZ 8] Age vs WBC result...")

    teams = pd.DataFrame([
        {"country": "Venezuela",   "avg_age": 27.2, "wins": 6, "result": "Champion"},
        {"country": "Dominican Rep.", "avg_age": 26.8, "wins": 5, "result": "Finalist"},
        {"country": "Italy",       "avg_age": 23.8, "wins": 5, "result": "Semifinalist"},
        {"country": "Puerto Rico", "avg_age": 26.1, "wins": 4, "result": "Semifinalist"},
        {"country": "Japan",       "avg_age": 27.5, "wins": 3, "result": "Quarterfinalist"},
        {"country": "Mexico",      "avg_age": 28.3, "wins": 2, "result": "Quarterfinalist"},
        {"country": "USA",         "avg_age": 26.5, "wins": 2, "result": "Quarterfinalist"},
        {"country": "Cuba",        "avg_age": 25.9, "wins": 1, "result": "Quarterfinalist"},
    ])

    color_map = {
        "Champion":   C_ACCENT,
        "Finalist":   C_BLUE,
        "Semifinalist": C_GREEN,
        "Quarterfinalist": C_GRAY
    }
    teams["color"] = teams["result"].map(color_map)

    fig = go.Figure()

    for _, row in teams.iterrows():
        is_italy = row["country"] == "Italy"
        fig.add_trace(go.Scatter(
            x=[row["avg_age"]],
            y=[row["wins"]],
            mode="markers+text",
            marker=dict(
                size=22 if is_italy else 16,
                color=row["color"],
                line=dict(color=C_WHITE, width=3 if is_italy else 1),
                symbol="star" if is_italy else "circle"
            ),
            text=[row["country"]],
            textposition="top center",
            textfont=dict(color=C_WHITE, size=13 if is_italy else 11),
            showlegend=False,
            hovertemplate=(
                f"<b>{row['country']}</b><br>"
                f"Average Age: {row['avg_age']}<br>"
                f"Wins: {row['wins']}<br>"
                f"Result: {row['result']}<extra></extra>"
            )
        ))

    for result, color in color_map.items():
        fig.add_trace(go.Scatter(
            x=[None], y=[None],
            mode="markers",
            marker=dict(size=10, color=color),
            name=result,
            showlegend=True
        ))

    layout = base_layout(
        "Average Age vs Wins — Top 8 Teams WBC 2026",
        height=500
    )
    layout.update(dict(
        xaxis_title="Roster Average Age",
        yaxis_title="Tournament Wins",
        xaxis=dict(range=[22.5, 29.5]),
        yaxis=dict(range=[0, 7]),
        legend=dict(font=dict(color=C_WHITE), bgcolor="rgba(0,0,0,0)")
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz8_age_vs_wins")
    return fig


# ==============================================================================
# VIZ 9 - RUNS SCORED vs RUNS ALLOWED PER GAME
# ==============================================================================
def viz_run_comparison():
    print("\n[VIZ 9] Runs per game...")

    fig = go.Figure()

    fig.add_trace(go.Bar(
        x=games["opponent"], y=games["R_ITA"],
        name="Italy",
        marker_color=C_GREEN,
        text=games["R_ITA"],
        textposition="outside",
        textfont=dict(color=C_GREEN, size=13)
    ))

    fig.add_trace(go.Bar(
        x=games["opponent"], y=games["R_OPP"],
        name="Opponent",
        marker_color=C_RED,
        text=games["R_OPP"],
        textposition="outside",
        textfont=dict(color=C_RED, size=13)
    ))

    for _, row in games.iterrows():
        fig.add_annotation(
            x=row["opponent"],
            y=max(row["R_ITA"], row["R_OPP"]) + 1.5,
            text="Win" if row["result"] == "W" else "Loss",
            showarrow=False,
            font=dict(
                color=C_GREEN if row["result"] == "W" else C_RED,
                size=11
            )
        )

    layout = base_layout(
        "Runs Scored vs Runs Allowed — Italy WBC 2026",
        height=480
    )
    layout.update(dict(
        barmode="group",
        xaxis_title="Opponent",
        yaxis_title="Runs",
        legend=dict(font=dict(color=C_WHITE), bgcolor="rgba(0,0,0,0)")
    ))
    fig.update_layout(**layout)
    save_chart(fig, "viz9_run_comparison")
    return fig


# ==============================================================================
# STATISTICAL SUMMARY FOR ARTICLE
# ==============================================================================
def print_statistical_summary():
    print("\n" + "="*60)
    print("KEY NUMBERS FOR THE ARTICLE")
    print("="*60)

    bat_mlb = bat_clean[bat_clean["level"] == "MLB"] if "level" in bat_clean.columns else bat_clean
    pit_mlb = pit_clean[pit_clean["level"] == "MLB"] if "level" in pit_clean.columns else pit_clean

    print(f"\nOFFENSE (MLB players):")
    if not bat_mlb.empty and "OPS" in bat_mlb.columns:
        print(f"  Average roster OPS:       {bat_mlb['OPS'].mean():.3f}")
    if len(bat_mlb) > 0 and "OPS" in bat_mlb.columns and not bat_mlb['OPS'].isna().all():
        print(f"  Best OPS:                  {bat_mlb.loc[bat_mlb['OPS'].idxmax(), 'Name']} ({bat_mlb['OPS'].max():.3f})")
    if len(bat_mlb) > 0 and "HR" in bat_mlb.columns and not bat_mlb['HR'].isna().all():
        print(f"  HR leader:                 {bat_mlb.loc[bat_mlb['HR'].idxmax(), 'Name']} ({int(bat_mlb['HR'].max())} HR)")
    if len(bat_mlb) > 0 and "RBI" in bat_mlb.columns and not bat_mlb['RBI'].isna().all():
        print(f"  RBI leader:                {bat_mlb.loc[bat_mlb['RBI'].idxmax(), 'Name']} ({int(bat_mlb['RBI'].max())} RBI)")
    if "WAR" in bat_mlb.columns and not bat_mlb['WAR'].isna().all():
        print(f"  Total batter WAR:         {bat_mlb['WAR'].sum():.1f}")

    print(f"\nPITCHING (MLB players):")
    if len(pit_mlb) > 0 and "ERA" in pit_mlb.columns and not pit_mlb['ERA'].isna().all():
        print(f"  Average roster ERA:       {pit_mlb['ERA'].mean():.2f}")
        print(f"  Best ERA:                  {pit_mlb.loc[pit_mlb['ERA'].idxmin(), 'Name']} ({pit_mlb['ERA'].min():.2f})")
        if "IP" in pit_mlb.columns and not pit_mlb['IP'].isna().all():
            print(f"  Most innings pitched:      {pit_mlb.loc[pit_mlb['IP'].idxmax(), 'Name']} ({pit_mlb['IP'].max():.1f} IP)")
    if "WAR" in pit_mlb.columns and not pit_mlb['WAR'].isna().all():
        print(f"  Total pitcher WAR:        {pit_mlb['WAR'].sum():.1f}")

    print(f"\nWBC 2026:")
    wins   = games["result"].value_counts().get("W", 0)
    losses = games["result"].value_counts().get("L", 0)
    print(f"  Record:                    {wins}-{losses}")
    print(f"  Runs scored:               {int(games['R_ITA'].sum())}")
    print(f"  Runs allowed:              {int(games['R_OPP'].sum())}")
    print(f"  Total run differential:    +{int(games['run_diff'].sum())}")
    if len(games) > 0 and not games['run_diff'].isna().all():
        print(f"  Largest win:               vs {games.loc[games['run_diff'].idxmax(), 'opponent']} (+{int(games['run_diff'].max())} runs)")


# ==============================================================================
# MAIN
# ==============================================================================
if __name__ == "__main__":
    print("Italy WBC 2026 - EDA and Visualizations")
    print("="*60)

    viz_momentum()
    viz_historical()
    viz_batting_ops()
    viz_scatter_batting()
    viz_war_roster()
    viz_pitching()
    viz_diaspora()
    viz_age_vs_wins()
    viz_run_comparison()

    print_statistical_summary()

    print(f"\nTotal: 9 visualizations generated in {OUT_PATH}")
    print("Next step: Streamlit app with embedded React components.")