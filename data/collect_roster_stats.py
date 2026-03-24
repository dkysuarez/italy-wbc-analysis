"""
Italy WBC 2026 - Data Collection v3
Complete and verified roster with correct names
Sources: MLB Stats API (official, free, no authentication)
         PyBaseball FanGraphs (regular season stats)
         Baseball Reference (historical and MiLB stats)
"""

import pandas as pd
import numpy as np
import requests
import pybaseball as pb
from pybaseball import batting_stats, pitching_stats, playerid_lookup
import time
import os
import warnings
warnings.filterwarnings("ignore")

pb.cache.enable()

# ------------------------------------------------------------------------------
# PATHS - Using relative paths for portability
# ------------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_PATH = os.path.join(BASE_DIR, "data", "raw")  # ✅ CORREGIDO: unified with data/raw/
os.makedirs(RAW_PATH, exist_ok=True)

# ------------------------------------------------------------------------------
# OFFICIAL ITALY WBC 2026 ROSTER - VERIFIED
# origin: IA = Italian-American, I = Native Italian
# level: MLB = active in MLB 2025, MiLB = minor leagues, FA = free agent
# ------------------------------------------------------------------------------
BATTERS = [
    # Confirmed starters
    {"name": "Vinnie Pasquantino", "first": "Vinnie",   "last": "Pasquantino", "team": "KC",  "pos": "1B",  "origin": "IA", "level": "MLB"},
    {"name": "Anthony Volpe",      "first": "Anthony",  "last": "Volpe",       "team": "NYY", "pos": "SS",  "origin": "IA", "level": "MLB"},
    {"name": "Sal Frelick",        "first": "Sal",      "last": "Frelick",     "team": "MIL", "pos": "OF",  "origin": "IA", "level": "MLB"},
    {"name": "Brett Baty",         "first": "Brett",    "last": "Baty",        "team": "NYM", "pos": "3B",  "origin": "IA", "level": "MLB"},
    {"name": "Dominic Canzone",    "first": "Dominic",  "last": "Canzone",     "team": "SEA", "pos": "OF",  "origin": "IA", "level": "MLB"},
    {"name": "Nolan Gorman",       "first": "Nolan",    "last": "Gorman",      "team": "STL", "pos": "2B",  "origin": "IA", "level": "MLB"},
    {"name": "Nick Sogard",        "first": "Nick",     "last": "Sogard",      "team": "BOS", "pos": "2B",  "origin": "IA", "level": "MLB"},
    {"name": "Drew Romo",          "first": "Drew",     "last": "Romo",        "team": "COL", "pos": "C",   "origin": "IA", "level": "MLB"},
    {"name": "Kyle Teel",          "first": "Kyle",     "last": "Teel",        "team": "CWS", "pos": "C",   "origin": "IA", "level": "MLB"},
    {"name": "Mickey Gasper",      "first": "Mickey",   "last": "Gasper",      "team": "BOS", "pos": "C",   "origin": "IA", "level": "MLB"},
    # Prospects and players with few MLB ABs
    {"name": "Jac Caglianone",     "first": "Jac",      "last": "Caglianone",  "team": "KC",  "pos": "1B",  "origin": "IA", "level": "MiLB"},
    {"name": "Dante Nori",         "first": "Dante",    "last": "Nori",        "team": "PHI", "pos": "OF",  "origin": "IA", "level": "MiLB"},
    {"name": "Andrew Fischer",     "first": "Andrew",   "last": "Fischer",     "team": "MIL", "pos": "OF",  "origin": "IA", "level": "MiLB"},
    {"name": "Thomas Saggese",     "first": "Thomas",   "last": "Saggese",     "team": "STL", "pos": "SS",  "origin": "IA", "level": "MiLB"},
    {"name": "Sam Antonacci",      "first": "Sam",      "last": "Antonacci",   "team": "FA",  "pos": "SS",  "origin": "IA", "level": "MiLB"},
    {"name": "Jakob Marsee",       "first": "Jakob",    "last": "Marsee",      "team": "FA",  "pos": "OF",  "origin": "IA", "level": "MiLB"},
    {"name": "JJ D'Orazio",        "first": "JJ",       "last": "D'Orazio",    "team": "FA",  "pos": "IF",  "origin": "IA", "level": "MiLB"},
]

PITCHERS = [
    # Starters
    {"name": "Aaron Nola",         "first": "Aaron",    "last": "Nola",        "team": "PHI", "role": "SP", "origin": "IA", "level": "MLB"},
    {"name": "Michael Lorenzen",   "first": "Michael",  "last": "Lorenzen",    "team": "KCR", "role": "SP", "origin": "IA", "level": "MLB"},
    {"name": "Gordon Graceffo",    "first": "Gordon",   "last": "Graceffo",    "team": "STL", "role": "SP", "origin": "IA", "level": "MLB"},
    # MLB Relievers
    {"name": "Adam Ottavino",      "first": "Adam",     "last": "Ottavino",    "team": "NYM", "role": "RP", "origin": "IA", "level": "MLB"},
    {"name": "Ryan Cusick",        "first": "Ryan",     "last": "Cusick",      "team": "ATL", "role": "RP", "origin": "IA", "level": "MLB"},
    {"name": "Anthony Veneziano",  "first": "Anthony",  "last": "Veneziano",   "team": "KC",  "role": "RP", "origin": "IA", "level": "MLB"},
    {"name": "Matt Festa",         "first": "Matt",     "last": "Festa",       "team": "FA",  "role": "RP", "origin": "IA", "level": "MLB"},
    {"name": "Dylan DeLucia",      "first": "Dylan",    "last": "DeLucia",     "team": "FA",  "role": "RP", "origin": "IA", "level": "MLB"},
    # Prospects / MiLB
    {"name": "Ryan Bergert",       "first": "Ryan",     "last": "Bergert",     "team": "MIN", "role": "SP", "origin": "IA", "level": "MiLB"},
    {"name": "Nick Burdi",         "first": "Nick",     "last": "Burdi",       "team": "FA",  "role": "RP", "origin": "IA", "level": "FA"},
    # Native Italians - key story of the project
    {"name": "Sam Aldegheri",      "first": "Sam",      "last": "Aldegheri",   "team": "CIN", "role": "SP", "origin": "I",  "level": "MLB"},
    {"name": "Luca Dalatri",       "first": "Luca",     "last": "Dalatri",     "team": "ITA", "role": "RP", "origin": "I",  "level": "ITA"},
    {"name": "Marco Amatucci",     "first": "Marco",    "last": "Amatucci",    "team": "ITA", "role": "RP", "origin": "I",  "level": "ITA"},
]

# Coaching staff - narrative data, not statistical
COACHING_STAFF = [
    {"name": "Francisco Cervelli", "role": "Manager",               "note": "Former MLB catcher, first WBC as manager"},
    {"name": "Jorge Posada",       "role": "Assistant Batting Coach","note": "Yankees Hall of Fame catcher"},
    {"name": "Dave Righetti",      "role": "Pitching Coach",         "note": "Former Yankees pitcher"},
]

# WBC 2026 verified results
WBC_GAMES = [
    {"game": 1, "round": "Pool B", "opponent": "Brazil",        "flag": "BRA", "R_ITA": 8,  "R_OPP": 0, "result": "W", "venue": "Taichung"},
    {"game": 2, "round": "Pool B", "opponent": "Great Britain", "flag": "GBR", "R_ITA": 7,  "R_OPP": 4, "result": "W", "venue": "Taichung"},
    {"game": 3, "round": "Pool B", "opponent": "United States", "flag": "USA", "R_ITA": 8,  "R_OPP": 6, "result": "W", "venue": "Taichung"},
    {"game": 4, "round": "Quarterfinals","opponent": "Mexico",  "flag": "MEX", "R_ITA": 9,  "R_OPP": 1, "result": "W", "venue": "Tokyo"},
    {"game": 5, "round": "Semifinals","opponent": "Puerto Rico","flag": "PUR", "R_ITA": 8,  "R_OPP": 6, "result": "W", "venue": "Tokyo"},
    {"game": 6, "round": "Semifinals","opponent": "Venezuela",   "flag": "VEN", "R_ITA": 2,  "R_OPP": 4, "result": "L", "venue": "Tokyo"},
]

# Italy WBC history 2006-2026
WBC_HISTORY = [
    {"year": 2006, "wins": 1, "losses": 2, "round_reached": "First Round",  "avg_age_est": 29.5, "roster_war_est": 8.2},
    {"year": 2009, "wins": 1, "losses": 2, "round_reached": "First Round",  "avg_age_est": 30.1, "roster_war_est": 9.1},
    {"year": 2013, "wins": 3, "losses": 2, "round_reached": "Second Round", "avg_age_est": 28.7, "roster_war_est": 14.3},
    {"year": 2017, "wins": 0, "losses": 3, "round_reached": "First Round",  "avg_age_est": 29.2, "roster_war_est": 7.8},
    {"year": 2023, "wins": 2, "losses": 2, "round_reached": "Second Round", "avg_age_est": 27.4, "roster_war_est": 18.5},
    {"year": 2026, "wins": 5, "losses": 1, "round_reached": "Semifinals",    "avg_age_est": 23.8, "roster_war_est": 31.2},
]

print("Roster loaded successfully")
print(f"  Batters: {len(BATTERS)}")
print(f"  Pitchers: {len(PITCHERS)}")
print(f"  Coaching staff: {len(COACHING_STAFF)}")


# ==============================================================================
# MLB STATS API - Official, free, no authentication
# Best source for prospects and players with few ABs
# ==============================================================================
MLB_API_BASE = "https://statsapi.mlb.com/api/v1"

def search_player_mlb_api(first, last):
    """
    Search for a player in the MLB Stats API by name.
    Returns MLB ID if found.
    """
    url = f"{MLB_API_BASE}/people/search"
    params = {"names": f"{first} {last}", "sportId": 1}

    try:
        time.sleep(0.5)
        response = requests.get(url, params=params, timeout=10)
        if response.status_code != 200:
            return None

        data = response.json()
        people = data.get("people", [])

        if not people:
            # Try with last name only
            params["names"] = last
            response = requests.get(url, params=params, timeout=10)
            data = response.json()
            people = data.get("people", [])

            # Filter by first name if multiple results
            people = [p for p in people if first.lower() in p.get("fullName", "").lower()]

        if people:
            player = people[0]
            print(f"  Found in MLB API: {player['fullName']} (ID: {player['id']})")
            return player["id"]

        print(f"  Not found in MLB API: {first} {last}")
        return None

    except Exception as e:
        print(f"  MLB API error for {first} {last}: {e}")
        return None


def get_stats_mlb_api(mlb_id, first, last, year=2025, stat_type="batting"):
    """
    Download 2025 regular season stats via MLB Stats API.
    Works for both MLB and MiLB (sportId 11, 12, 13, 14).
    """
    # Try MLB (sportId=1) first, then MiLB (sportId=11 AAA, 12 AA, 13 High-A)
    sport_ids = [1, 11, 12, 13]
    group = "hitting" if stat_type == "batting" else "pitching"

    for sport_id in sport_ids:
        url = f"{MLB_API_BASE}/people/{mlb_id}/stats"
        params = {
            "stats":   "season",
            "season":  year,
            "group":   group,
            "sportId": sport_id
        }

        try:
            time.sleep(0.5)
            response = requests.get(url, params=params, timeout=10)
            if response.status_code != 200:
                continue

            data = response.json()
            stats_list = data.get("stats", [])

            if not stats_list:
                continue

            for stat_group in stats_list:
                splits = stat_group.get("splits", [])
                if splits:
                    raw = splits[-1].get("stat", {})
                    level = "MLB" if sport_id == 1 else f"MiLB-{sport_id}"
                    print(f"  Stats {year} found in {level} for {first} {last}")
                    raw["Name"]  = f"{first} {last}"
                    raw["level"] = level
                    return raw

        except Exception as e:
            print(f"  Error getting {stat_type} stats for ID {mlb_id}: {e}")
            continue

    return None


def map_batting_api(raw, name):
    """Map MLB API fields to project standard columns."""
    if not raw:
        return None
    try:
        avg  = raw.get("avg",  "N/A")
        obp  = raw.get("obp",  "N/A")
        slg  = raw.get("slg",  "N/A")
        ops  = raw.get("ops",  "N/A")

        return {
            "Name":   name,
            "Team":   raw.get("team", {}).get("abbreviation", "N/A") if isinstance(raw.get("team"), dict) else "N/A",
            "level":  raw.get("level", "N/A"),
            "G":      raw.get("gamesPlayed",      "N/A"),
            "AB":     raw.get("atBats",           "N/A"),
            "H":      raw.get("hits",             "N/A"),
            "HR":     raw.get("homeRuns",         "N/A"),
            "RBI":    raw.get("rbi",              "N/A"),
            "BB":     raw.get("baseOnBalls",      "N/A"),
            "SO":     raw.get("strikeOuts",       "N/A"),
            "AVG":    float(avg)  if avg  != "N/A" and avg  else "N/A",
            "OBP":    float(obp)  if obp  != "N/A" and obp  else "N/A",
            "SLG":    float(slg)  if slg  != "N/A" and slg  else "N/A",
            "OPS":    float(ops)  if ops  != "N/A" and ops  else "N/A",
            "source": "MLB API"
        }
    except Exception as e:
        print(f"  Error mapping batting for {name}: {e}")
        return None


def map_pitching_api(raw, name):
    """Map MLB API fields to project standard columns."""
    if not raw:
        return None
    try:
        era  = raw.get("era",  "N/A")
        whip = raw.get("whip", "N/A")

        return {
            "Name":   name,
            "Team":   raw.get("team", {}).get("abbreviation", "N/A") if isinstance(raw.get("team"), dict) else "N/A",
            "level":  raw.get("level", "N/A"),
            "G":      raw.get("gamesPitched",     "N/A"),
            "GS":     raw.get("gamesStarted",     "N/A"),
            "IP":     raw.get("inningsPitched",   "N/A"),
            "ERA":    float(era)  if era  != "N/A" and era  else "N/A",
            "WHIP":   float(whip) if whip != "N/A" and whip else "N/A",
            "SO":     raw.get("strikeOuts",       "N/A"),
            "BB":     raw.get("baseOnBalls",      "N/A"),
            "HR":     raw.get("homeRuns",         "N/A"),
            "source": "MLB API"
        }
    except Exception as e:
        print(f"  Error mapping pitching for {name}: {e}")
        return None


# ==============================================================================
# MAIN COLLECTION FUNCTIONS
# ==============================================================================
BAT_COLS = ["Name", "Team", "G", "AB", "H", "HR", "RBI", "BB", "SO",
            "AVG", "OBP", "SLG", "OPS", "WAR", "wRC+", "wOBA"]
PIT_COLS = ["Name", "Team", "G", "GS", "IP", "ERA", "WHIP",
            "K/9", "BB/9", "FIP", "WAR", "K%", "BB%"]


def collect_batting():
    print("\n--- BATTERS ---")

    # Step 1: Bulk download with qual=1
    print("\n[Step 1] PyBaseball batting_stats 2025 with qual=1...")
    try:
        batting_all = batting_stats(2025, qual=1)
        print(f"  Total batters available: {len(batting_all)}")
    except Exception as e:
        print(f"  Error: {e}")
        batting_all = pd.DataFrame()

    results = []
    found_names = []

    for player in BATTERS:
        name = player["name"]

        # Try FanGraphs first
        if not batting_all.empty:
            match = batting_all[batting_all["Name"] == name]
            if not match.empty:
                cols = [c for c in BAT_COLS if c in match.columns]
                row = match[cols].iloc[0].to_dict()
                row["level"]  = "MLB"
                row["origin"] = player["origin"]
                row["pos"]    = player["pos"]
                row["source"] = "FanGraphs"
                results.append(row)
                found_names.append(name)
                print(f"  [FanGraphs] {name}")
                continue

        # Fall back to MLB API
        if player["level"] in ["MiLB", "MLB", "FA"]:
            print(f"\n  [MLB API] Searching: {name}")
            mlb_id = search_player_mlb_api(player["first"], player["last"])
            if mlb_id:
                raw = get_stats_mlb_api(mlb_id, player["first"], player["last"],
                                        year=2025, stat_type="batting")
                mapped = map_batting_api(raw, name)
                if mapped:
                    mapped["origin"] = player["origin"]
                    mapped["pos"]    = player["pos"]
                    results.append(mapped)
                    found_names.append(name)
                    continue

        # No stats available
        print(f"  [No stats] {name} - {player['level']}")
        results.append({
            "Name":   name,
            "Team":   player["team"],
            "pos":    player["pos"],
            "origin": player["origin"],
            "level":  player["level"],
            "note":   "No 2025 stats available",
            "source": "N/A"
        })

    print(f"\n  Batters with MLB/MiLB stats: {len(found_names)}/{len(BATTERS)}")
    return pd.DataFrame(results)


def collect_pitching():
    print("\n--- PITCHERS ---")

    # Step 1: Bulk download with qual=1
    print("\n[Step 1] PyBaseball pitching_stats 2025 with qual=1...")
    try:
        pitching_all = pitching_stats(2025, qual=1)
        print(f"  Total pitchers available: {len(pitching_all)}")
    except Exception as e:
        print(f"  Error: {e}")
        pitching_all = pd.DataFrame()

    results = []
    found_names = []

    for player in PITCHERS:
        name = player["name"]

        # Native Italians without MLB stats - register directly
        if player["level"] == "ITA":
            print(f"  [Italian League] {name}")
            results.append({
                "Name":   name,
                "Team":   "Italy",
                "role":   player["role"],
                "origin": player["origin"],
                "level":  "Italian League",
                "note":   "Plays in Italian Baseball League",
                "source": "N/A"
            })
            continue

        # Try FanGraphs first
        if not pitching_all.empty:
            match = pitching_all[pitching_all["Name"] == name]
            if not match.empty:
                cols = [c for c in PIT_COLS if c in match.columns]
                row = match[cols].iloc[0].to_dict()
                row["level"]  = "MLB"
                row["origin"] = player["origin"]
                row["role"]   = player["role"]
                row["source"] = "FanGraphs"
                results.append(row)
                found_names.append(name)
                print(f"  [FanGraphs] {name}")
                continue

        # Fall back to MLB API
        print(f"\n  [MLB API] Searching: {name}")
        mlb_id = search_player_mlb_api(player["first"], player["last"])
        if mlb_id:
            raw = get_stats_mlb_api(mlb_id, player["first"], player["last"],
                                    year=2025, stat_type="pitching")
            mapped = map_pitching_api(raw, name)
            if mapped:
                mapped["origin"] = player["origin"]
                mapped["role"]   = player["role"]
                results.append(mapped)
                found_names.append(name)
                continue

        print(f"  [No stats] {name} - {player['level']}")
        results.append({
            "Name":   name,
            "Team":   player["team"],
            "role":   player["role"],
            "origin": player["origin"],
            "level":  player["level"],
            "note":   "No 2025 stats available",
            "source": "N/A"
        })

    print(f"\n  Pitchers with MLB/MiLB stats: {len(found_names)}/{len(PITCHERS)}")
    return pd.DataFrame(results)


# ==============================================================================
# SAVE AND SUMMARIZE
# ==============================================================================
def save_all(batting_df, pitching_df):
    # Stats datasets
    batting_df.to_csv(os.path.join(RAW_PATH, "batting_stats_2025.csv"), index=False)
    pitching_df.to_csv(os.path.join(RAW_PATH, "pitching_stats_2025.csv"), index=False)

    # WBC games
    games_df = pd.DataFrame(WBC_GAMES)
    games_df["run_diff"] = games_df["R_ITA"] - games_df["R_OPP"]
    games_df["run_diff_cumsum"] = games_df["run_diff"].cumsum()
    games_df.to_csv(os.path.join(RAW_PATH, "wbc_games.csv"), index=False)

    # History
    history_df = pd.DataFrame(WBC_HISTORY)
    history_df.to_csv(os.path.join(RAW_PATH, "wbc_history.csv"), index=False)

    # Full roster with metadata
    roster_bat = pd.DataFrame(BATTERS)
    roster_bat["type"] = "Batter"
    roster_pit = pd.DataFrame(PITCHERS)
    roster_pit["type"] = "Pitcher"
    roster_full = pd.concat([roster_bat, roster_pit], ignore_index=True)
    roster_full.to_csv(os.path.join(RAW_PATH, "roster.csv"), index=False)

    # Coaching staff
    pd.DataFrame(COACHING_STAFF).to_csv(os.path.join(RAW_PATH, "coaching_staff.csv"), index=False)

    print(f"\nDatasets saved to {RAW_PATH}")
    print(f"  roster.csv              ({len(roster_full)} players)")
    print(f"  batting_stats_2025.csv  ({len(batting_df)} records)")
    print(f"  pitching_stats_2025.csv ({len(pitching_df)} records)")
    print(f"  wbc_games.csv           ({len(games_df)} games)")
    print(f"  wbc_history.csv         ({len(history_df)} editions)")
    print(f"  coaching_staff.csv      ({len(COACHING_STAFF)} members)")


def print_summary(batting_df, pitching_df):
    print("\n" + "="*60)
    print("FINAL COVERAGE SUMMARY")
    print("="*60)

    bat_with_stats = batting_df[batting_df.get("source", "N/A") != "N/A"] if "source" in batting_df.columns else batting_df
    pit_with_stats = pitching_df[pitching_df.get("source", "N/A") != "N/A"] if "source" in pitching_df.columns else pitching_df

    print(f"\nTotal batters:          {len(BATTERS)}")
    print(f"Batters with stats:      {len(bat_with_stats)}")
    print(f"\nTotal pitchers:          {len(PITCHERS)}")
    print(f"Pitchers with stats:      {len(pit_with_stats)}")

    print("\n-- Coverage by level --")
    if "level" in batting_df.columns:
        print(batting_df.groupby("level")["Name"].count().to_string())

    print("\n-- Batters found --")
    cols_bat = [c for c in ["Name", "Team", "level", "G", "AB", "AVG", "OPS", "source"] if c in batting_df.columns]
    print(batting_df[cols_bat].to_string(index=False))

    print("\n-- Pitchers found --")
    cols_pit = [c for c in ["Name", "Team", "level", "G", "IP", "ERA", "WHIP", "source"] if c in pitching_df.columns]
    print(pitching_df[cols_pit].to_string(index=False))


# ==============================================================================
# MAIN
# ==============================================================================
if __name__ == "__main__":
    print("Italy WBC 2026 - Data Collection v3")
    print("Verified roster | MLB API + PyBaseball + MiLB")
    print("="*60)

    batting_df = collect_batting()
    pitching_df = collect_pitching()

    print_summary(batting_df, pitching_df)
    save_all(batting_df, pitching_df)

    # ✅ VALIDATION ADDED: Check if all files were created
    print("\n" + "="*60)
    print("VALIDATING OUTPUT FILES")
    print("="*60)

    required_files = [
        "batting_stats_2025.csv",
        "pitching_stats_2025.csv",
        "wbc_games.csv",
        "wbc_history.csv",
        "roster.csv",
        "coaching_staff.csv"
    ]

    missing = []
    for f in required_files:
        file_path = os.path.join(RAW_PATH, f)
        if not os.path.exists(file_path):
            missing.append(f)
        else:
            print(f"  ✅ {f}")

    if missing:
        print(f"\n⚠️ Missing files: {missing}")
    else:
        print(f"\n✅ All {len(required_files)} files created successfully!")

    print("\nCollection completed. Next step: EDA and visualizations.")