# Italy WBC 2026 — Data Analysis

End-to-end data analysis project exploring why Italy achieved its best-ever result at the World Baseball Classic 2026, reaching the semifinals for the first time.

---

## The Question

Italy finished with a 5-1 record at the WBC 2026, defeating the United States, Mexico, and Puerto Rico. With an average age of **23.8 years** (the youngest among the top 8 teams), they outscored opponents **42-21** across six games. What actually drove that performance?

This project answers with data.

---

## Key Findings

- **Run differential**: +21 in 6 games – Italy scored twice as many runs as their opponents.
- **Young roster**: 23.8 years average, more than 2 years younger than the rest of the top 8.
- **Combined WAR**: 15.8 WAR in the 2025 MLB season – modest individually, but decisive in a short tournament format.
- **Historical evolution**: Roster WAR grew from 8.2 in 2006 to 31.2 in 2026 – the success was the result of two decades of growth.
- **Cultural milestone**: Sam Aldegheri became the first pitcher born and raised in Italy to reach Major League Baseball (MLB), symbolizing the program's maturity.

---

## Project Structure

```
italy-wbc-analysis/
│
├── collect_roster_stats.py       # Data collection script
├── eda_visualizations.py         # Static chart generation
├── app.py                        # Main Streamlit application
│
├── data/
│   └── raw/                      # Raw datasets (CSV)
│
├── assets/                       # Generated charts (HTML, PNG)
│
├── requirements.txt
└── README.md
```

---

## Data Sources

| Source | Usage |
|--------|-------|
| FanGraphs (via PyBaseball) | 2025 MLB batting and pitching stats |
| MLB Stats API | Prospect and minor league data |
| Baseball Reference | Historical WBC results |
| Manual compilation | WBC 2026 roster and game results |

---

## Setup and Usage

```bash
git clone https://github.com/dkysuarez/italy-wbc-analysis.git
cd italy-wbc-analysis
pip install -r requirements.txt
python collect_roster_stats.py
streamlit run app.py
```

To generate static charts for articles:

```bash
pip install kaleido
python eda_visualizations.py
```

---

## Interactive Application

The app is built with **Streamlit** and **Plotly**. It includes:

| Section | Description |
|---------|-------------|
| Hero header | Animated KPIs with Italian flag bar |
| Game scoreboard | Results and run differential for all 6 games |
| Historical timeline | Italy's WBC evolution (2006–2026) |
| Player cards | 2025 MLB stats + OPS for each batter |
| Momentum chart | Cumulative run differential |
| OPS chart | Comparison with MLB average |
| WAR chart | Combined roster WAR (batters + pitchers) |
| Pitching chart | ERA vs FIP vs WHIP |
| Age vs wins | Italy positioned among the top 8 teams |

---

## Technologies

- **Python 3.10+** – data collection, processing, and analysis
- **PyBaseball / MLB Stats API** – data access
- **Pandas / NumPy** – data manipulation
- **Plotly** – interactive visualizations
- **Streamlit** – web application framework
- **React (via st.components)** – custom UI components

---

## Author

**Ali Suárez** – [GitHub](https://github.com/dkysuarez)

---

## License

MIT – free to use and adapt with attribution.
onsistente. Puedes proceder con la publicación. ¿Quieres que revise o ajuste algo más?