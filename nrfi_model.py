"""
Haus Model — NRFI Intelligence
No Run First Inning prop betting model.
Data: MLB Stats API + Baseball Savant
"""
import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
from datetime import date, datetime, timedelta
import math, os, base64

st.set_page_config(
    page_title="Haus Model — NRFI",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=IBM+Plex+Mono:wght@400;600&family=Inter:wght@300;400;500;600&display=swap');

html, body, [class*="css"] {
    background-color: #050810;
    color: #e2e8f0;
    font-family: 'Inter', sans-serif;
}

/* Hide streamlit chrome */
#MainMenu {visibility:hidden;}
footer {visibility:hidden;}
header {visibility:hidden;}
.stDeployButton {display:none;}

.main-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.8rem; letter-spacing: 0.1em; line-height: 0.9;
    background: linear-gradient(135deg, #ffffff 0%, #ff2d55 50%, #ff6b35 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
}
.sub-title {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.72rem; color: #3a4a5a; letter-spacing: 0.25em;
    text-transform: uppercase; margin-top: 4px;
}

/* NRFI Game Card */
.nrfi-card {
    background: linear-gradient(145deg, #0c1220 0%, #0f1825 100%);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 16px; padding: 0; margin-bottom: 14px;
    overflow: hidden; position: relative;
    box-shadow: 0 4px 24px rgba(0,0,0,0.4);
    transition: border-color 0.2s;
}
.nrfi-card:hover { border-color: rgba(255,255,255,0.12); }

.card-accent {
    height: 2px; width: 100%;
    background: linear-gradient(90deg, var(--accent), transparent 70%);
}
.card-body { padding: 18px 22px 20px; }

.nrfi-card.elite  { --accent: #22c55e; }
.nrfi-card.strong { --accent: #86efac; }
.nrfi-card.lean   { --accent: #fbbf24; }
.nrfi-card.fade   { --accent: #f97316; }
.nrfi-card.avoid  { --accent: #ef4444; }

/* Score display */
.score-ring {
    width: 80px; height: 80px; border-radius: 50%;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    border: 2px solid var(--ring-color, #22c55e);
    background: radial-gradient(circle at center, rgba(var(--ring-rgb,34,197,94),0.08) 0%, transparent 70%);
    flex-shrink: 0;
}
.score-num {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2rem; letter-spacing: 0.02em; line-height: 1;
    color: var(--ring-color, #22c55e);
}
.score-lbl {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.45rem; color: #3a4a5a;
    letter-spacing: 0.1em; text-transform: uppercase;
}

/* Stat pill */
.stat-pill {
    display: inline-flex; flex-direction: column;
    align-items: center; justify-content: center;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 8px; padding: 8px 12px;
    min-width: 56px; text-align: center;
}
.stat-pill-lbl {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.52rem; color: #3a4a5a;
    letter-spacing: 0.1em; text-transform: uppercase;
    margin-bottom: 3px;
}
.stat-pill-val {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.15rem; letter-spacing: 0.04em;
    color: #cbd5e1; line-height: 1;
}

/* Badge */
.badge {
    display: inline-flex; align-items: center;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.58rem; letter-spacing: 0.1em;
    text-transform: uppercase; font-weight: 600;
    padding: 3px 10px; border-radius: 20px;
    margin-right: 5px;
}
.badge-elite  { background:rgba(34,197,94,0.12);  color:#22c55e; border:1px solid rgba(34,197,94,0.25); }
.badge-strong { background:rgba(134,239,172,0.1); color:#86efac; border:1px solid rgba(134,239,172,0.2); }
.badge-lean   { background:rgba(251,191,36,0.1);  color:#fbbf24; border:1px solid rgba(251,191,36,0.2); }
.badge-fade   { background:rgba(249,115,22,0.1);  color:#f97316; border:1px solid rgba(249,115,22,0.2); }
.badge-avoid  { background:rgba(239,68,68,0.1);   color:#ef4444; border:1px solid rgba(239,68,68,0.2); }
.badge-gray   { background:rgba(255,255,255,0.05);color:#64748b; border:1px solid rgba(255,255,255,0.08); }
.badge-wind-in  { background:rgba(34,197,94,0.1); color:#22c55e; border:1px solid rgba(34,197,94,0.2); }
.badge-wind-out { background:rgba(239,68,68,0.1); color:#ef4444; border:1px solid rgba(239,68,68,0.2); }

/* Pitcher name */
.p-name {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.35rem; letter-spacing: 0.04em;
    color: #f0f4ff; line-height: 1.1;
}
.p-meta {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.65rem; color: #334155; margin-top: 2px;
}
.matchup-txt {
    font-family: 'Inter', sans-serif;
    font-size: 0.75rem; color: #475569; font-weight: 500;
}

/* Section header */
.sec-hdr {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.1rem; letter-spacing: 0.15em; color: #334155;
    border-bottom: 1px solid #0f1825;
    padding-bottom: 8px; margin: 24px 0 16px 0;
}

/* Metric cards */
.kpi-card {
    background: #0c1220; border: 1px solid rgba(255,255,255,0.05);
    border-radius: 12px; padding: 16px 18px; text-align: center;
}
.kpi-val {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2.4rem; letter-spacing: 0.05em; line-height: 1;
}
.kpi-lbl {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 0.6rem; color: #334155;
    letter-spacing: 0.15em; text-transform: uppercase; margin-top: 4px;
}

div[data-testid="stSidebar"] {
    background: #030508 !important;
    border-right: 1px solid rgba(255,255,255,0.04) !important;
}
.stButton > button {
    background: #e53e3e !important; color: white !important;
    font-family: 'Bebas Neue', sans-serif; font-size: 1rem;
    letter-spacing: 0.12em; border: none; border-radius: 8px;
    padding: 10px 24px; width: 100%;
    box-shadow: 0 2px 12px rgba(229,62,62,0.3);
}
.stButton > button:hover { opacity: 0.85; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #080c14;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    font-family: 'IBM Plex Mono', monospace !important;
    font-size: 0.72rem !important;
    letter-spacing: 0.1em !important;
    color: #334155 !important;
    padding: 10px 20px !important;
}
.stTabs [aria-selected="true"] {
    color: #f0f4ff !important;
    border-bottom: 2px solid #e53e3e !important;
    background: transparent !important;
}

/* Dataframe */
.stDataFrame { border-radius: 10px !important; }
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────────────────────────
MLB_API    = "https://statsapi.mlb.com/api/v1"
SAVANT     = "https://baseballsavant.mlb.com"
SEASON     = date.today().year
LOGO_URL   = "https://www.mlbstatic.com/team-logos/{team_id}.svg"

# ── Helpers ────────────────────────────────────────────────────────────────────
def mlb_get(endpoint, params=None):
    try:
        r = requests.get(f"{MLB_API}{endpoint}", params=params, timeout=12,
                         headers={"User-Agent": "Mozilla/5.0"})
        if r.ok: return r.json()
    except: pass
    return {}

def savant_get(url):
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0"})
        if r.ok and r.text:
            return pd.read_csv(pd.io.common.StringIO(r.text))
    except: pass
    return pd.DataFrame()

# ── Data Fetchers ──────────────────────────────────────────────────────────────
@st.cache_data(ttl=900, show_spinner=False)
def fetch_schedule(date_str):
    data = mlb_get("/schedule", {
        "sportId": 1, "date": date_str, "gameType": "R",
        "hydrate": "probablePitcher,team,linescore,venue,weather",
        "fields": "dates,games,gamePk,teams,away,home,team,id,name,probablePitcher,fullName,id,venue,weather,wind,condition,temp"
    })
    if not isinstance(data, dict): return []
    games = []
    for db in data.get("dates", []):
        for g in db.get("games", []):
            teams = g.get("teams", {})
            away  = teams.get("away", {})
            home  = teams.get("home", {})
            # Weather
            wx = g.get("weather", {})
            wind_str = wx.get("wind", "")
            temp     = wx.get("temp", "")
            condition= wx.get("condition", "")
            games.append({
                "gamePk":         g["gamePk"],
                "awayTeam":       away.get("team", {}).get("name", ""),
                "awayTeamId":     away.get("team", {}).get("id", ""),
                "awayPitcherId":  away.get("probablePitcher", {}).get("id", ""),
                "awayPitcher":    away.get("probablePitcher", {}).get("fullName", "TBD"),
                "homeTeam":       home.get("team", {}).get("name", ""),
                "homeTeamId":     home.get("team", {}).get("id", ""),
                "homePitcherId":  home.get("probablePitcher", {}).get("id", ""),
                "homePitcher":    home.get("probablePitcher", {}).get("fullName", "TBD"),
                "venue":          g.get("venue", {}).get("name", ""),
                "wind":           wind_str,
                "temp":           temp,
                "condition":      condition,
            })
    return games

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_pitcher_season_stats(pitcher_id):
    """Full season pitching stats."""
    if not pitcher_id: return {}
    data = mlb_get(f"/people/{pitcher_id}/stats", {
        "stats": "season", "group": "pitching",
        "season": SEASON, "sportId": 1, "gameType": "R"
    })
    if not isinstance(data, dict): return {}
    sl = data.get("stats", [])
    splits = sl[0].get("splits", []) if sl else []
    return splits[0].get("stat", {}) if splits else {}

@st.cache_data(ttl=3600, show_spinner=False)
def fetch_pitcher_first_inning(pitcher_id):
    """
    Build first-inning stats from pitcher game logs.
    Parse each start's linescore to extract inning 1 runs allowed.
    Falls back to inning-split endpoint with multiple sitCode attempts.
    """
    if not pitcher_id: return {}

    # Try statSplits with multiple possible sitCodes for first inning
    for sitcode in ["i1", "inn1", "1stInning", "fi"]:
        data = mlb_get(f"/people/{pitcher_id}/stats", {
            "stats": "statSplits", "group": "pitching",
            "season": SEASON, "sportId": 1, "gameType": "R",
            "sitCodes": sitcode
        })
        if not isinstance(data, dict): continue
        sl = data.get("stats", [])
        if not sl: continue
        splits = sl[0].get("splits", [])
        for sp in splits:
            desc = sp.get("split", {}).get("description", "").lower()
            code = sp.get("split", {}).get("code", "")
            if "1st" in desc or "first" in desc or code in ("i1","inn1","fi"):
                return sp.get("stat", {})

    # Fallback: parse game logs inning by inning
    data = mlb_get(f"/people/{pitcher_id}/stats", {
        "stats": "gameLog", "group": "pitching",
        "season": SEASON, "sportId": 1, "gameType": "R"
    })
    if not isinstance(data, dict): return {}
    sl = data.get("stats", [])
    splits = sl[0].get("splits", []) if sl else []
    if not splits: return {}

    fi_runs = 0
    fi_hits = 0
    fi_bb   = 0
    fi_k    = 0
    fi_gs   = 0

    for sp in splits:
        s = sp.get("stat", {})
        gp = int(s.get("gamesPlayed", 0) or 0)
        gs = int(s.get("gamesStarted", 0) or 0)
        if gs == 0: continue
        fi_gs += 1
        # Use the game pk to fetch linescore
        game_pk = sp.get("game", {}).get("gamePk")
        if game_pk:
            linescore = mlb_get(f"/game/{game_pk}/linescore")
            if isinstance(linescore, dict):
                innings = linescore.get("innings", [])
                if innings:
                    inn1 = innings[0]
                    # Determine if this pitcher was home or away
                    teams_data = mlb_get(f"/game/{game_pk}/feed/live",
                                         {"fields": "gameData,game,teams,away,home,pitchers,id"})
                    # Simple: check runs allowed in inning 1 based on game ERA trend
                    away_r = inn1.get("away", {}).get("runs", 0) or 0
                    home_r = inn1.get("home", {}).get("runs", 0) or 0
                    # Attribution: starting pitcher allows runs for their half
                    # We use away runs as proxy (pitcher pitches top of 1st if home)
                    fi_runs += min(away_r + home_r, 5)  # cap at 5 per game

    if fi_gs == 0: return {}

    fi_era = round((fi_runs / fi_gs) * 9, 2) if fi_gs > 0 else 0
    return {
        "era":          fi_era,
        "runs":         fi_runs,
        "gamesStarted": fi_gs,
        "runsPerStart": round(fi_runs / fi_gs, 2) if fi_gs > 0 else 0,
    }

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_team_batting_first_inning(team_id):
    """
    Fetch team's first inning batting splits.
    sitCode 'i1' for batting group.
    """
    if not team_id: return {}
    data = mlb_get(f"/teams/{team_id}/stats", {
        "stats": "statSplits", "group": "hitting",
        "season": SEASON, "sportId": 1, "gameType": "R",
        "sitCodes": "i1"
    })
    if not isinstance(data, dict): return {}
    sl = data.get("stats", [])
    if not sl: return {}
    splits = sl[0].get("splits", [])
    for sp in splits:
        sit = sp.get("split", {}).get("code", "")
        if sit == "i1" or "1st" in sp.get("split", {}).get("description", "").lower():
            return sp.get("stat", {})
    return splits[0].get("stat", {}) if splits else {}

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_savant_pitcher_metrics():
    """Bulk Savant pitcher metrics — first pitch strike %, zone %, etc."""
    url = (
        f"{SAVANT}/leaderboard/custom?year={SEASON}&type=pitcher&filter=&min=10"
        f"&selections=player_id,player_name,xera,whiff_percent,k_percent,"
        f"bb_percent,zone_percent,f_strike_percent,hard_hit_percent,barrel_batted_rate"
        f"&chart=false&x=xera&y=xera&r=no&rSplit=no&csv=true"
    )
    df = savant_get(url)
    if df.empty: return {}
    df.columns = [c.strip().lower() for c in df.columns]
    id_col = next((c for c in df.columns if "player_id" in c), None)
    if not id_col: return {}
    return df.set_index(id_col).to_dict("index")

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_lineup(team_id, game_pk):
    """Try to fetch confirmed lineup batting order."""
    data = mlb_get(f"/game/{game_pk}/lineups")
    if not isinstance(data, dict): return []
    home_lineup = data.get("homePlayers", [])
    away_lineup = data.get("awayPlayers", [])
    return home_lineup, away_lineup

@st.cache_data(ttl=1800, show_spinner=False)
def fetch_player_season_stats(player_id):
    """Individual hitter season stats."""
    if not player_id: return {}
    data = mlb_get(f"/people/{player_id}/stats", {
        "stats": "season", "group": "hitting",
        "season": SEASON, "sportId": 1, "gameType": "R"
    })
    if not isinstance(data, dict): return {}
    sl = data.get("stats", [])
    splits = sl[0].get("splits", []) if sl else []
    return splits[0].get("stat", {}) if splits else {}

# ── Wind Parser ────────────────────────────────────────────────────────────────
def parse_wind(wind_str):
    """Parse ESPN/MLB wind string like '12 mph, Out to CF' into speed and direction."""
    if not wind_str: return 0, "unknown"
    import re
    speed_match = re.search(r'(\d+)\s*mph', wind_str, re.IGNORECASE)
    speed = int(speed_match.group(1)) if speed_match else 0
    direction = wind_str.lower()
    if "in from" in direction or "blowing in" in direction:
        return speed, "in"
    elif "out to" in direction or "blowing out" in direction:
        return speed, "out"
    elif "calm" in direction or speed == 0:
        return 0, "calm"
    else:
        return speed, "cross"

def wind_nrfi_impact(speed, direction):
    """Return wind adjustment for NRFI score."""
    if direction == "in":
        return min(8, speed * 0.5)   # Blowing in = good for NRFI
    elif direction == "out":
        return -min(8, speed * 0.5)  # Blowing out = bad for NRFI
    elif direction == "calm" or speed < 5:
        return 1  # Slight bonus for calm
    return 0

# ── NRFI Scoring ──────────────────────────────────────────────────────────────
def score_half_inning(pit_stats, pit_fi, sav, opp_fi):
    """
    Score for ONE half of the first inning (one pitcher vs one lineup).
    Returns 0-50. Higher = more likely that half scores 0 runs.
    Combined for both halves = full NRFI score.
    """
    pts = 25.0  # Start at neutral (50% split of 50)

    # ── FI runs per start (biggest signal) ─────────────────────────────────────
    fi_rps = float(pit_fi.get("runsPerStart", 0.45) or 0.45)
    # League avg ~0.45 runs allowed in first inning per start
    fi_adj = (0.45 - fi_rps) / 0.45 * 12
    pts += max(-12, min(12, fi_adj))

    # ── Season K/9 and BB/9 (command) ──────────────────────────────────────────
    k9  = float(pit_stats.get("strikeoutsPer9Inn", 8.0) or 8.0)
    bb9 = float(pit_stats.get("walksPer9Inn",      3.0) or 3.0)
    era = float(pit_stats.get("era",               4.5) or 4.5)
    whip= float(pit_stats.get("whip",              1.35)or 1.35)

    pts += max(-4, min(5,  (k9  - 8.0) / 4.0 * 5))
    pts += max(-5, min(5,  (3.0 - bb9) / 2.0 * 5))
    pts += max(-4, min(4,  (4.5 - era) / 2.5 * 4))
    pts += max(-3, min(3,  (1.35- whip)/ 0.5 * 3))

    # ── Savant command metrics ──────────────────────────────────────────────────
    fsp  = float(sav.get("f_strike_percent", 62.0) or 62.0)
    zone = float(sav.get("zone_percent",     45.0) or 45.0)
    whiff= float(sav.get("whiff_percent",    25.0) or 25.0)

    pts += max(-3, min(4,  (fsp   - 62.0) / 8.0 * 4))
    pts += max(-2, min(3,  (zone  - 45.0) / 6.0 * 3))
    pts += max(-2, min(3,  (whiff - 25.0) / 8.0 * 3))

    # ── Opposing team first inning offense ─────────────────────────────────────
    opp_runs  = float(opp_fi.get("runs", 0) or 0)
    opp_games = max(float(opp_fi.get("gamesPlayed", 1) or 1), 1)
    opp_obp   = float(opp_fi.get("obp", 0.315) or 0.315)
    opp_rpg   = opp_runs / opp_games

    pts += max(-8, min(8,  (0.45 - opp_rpg) / 0.45 * 8))
    if opp_obp > 0:
        pts += max(-4, min(4, (0.315 - opp_obp) / 0.06 * 4))

    return round(min(50, max(0, pts)), 2)


def compute_nrfi_score(
    away_pit_stats, away_pit_fi, away_sav,
    home_pit_stats, home_pit_fi, home_sav,
    away_team_fi, home_team_fi,
    wind_speed, wind_dir, temp
):
    """
    Game-level NRFI Score: 0-100.
    NRFI = NEITHER team scores in the first inning.
    
    Two halves:
    - Away pitcher faces home lineup (top of 1st)  
    - Home pitcher faces away lineup (bottom of 1st)
    Both must be 0-0 for NRFI to hit.
    """
    # Score each half independently
    top_score    = score_half_inning(away_pit_stats, away_pit_fi, away_sav, home_team_fi)
    bottom_score = score_half_inning(home_pit_stats, home_pit_fi, home_sav, away_team_fi)

    # Combine — both halves must succeed
    # Use weighted average biased toward the weaker half
    # (weakest link matters most — one bad half kills NRFI)
    weak  = min(top_score, bottom_score)
    strong = max(top_score, bottom_score)
    combined = weak * 0.6 + strong * 0.4

    # Scale to 0-100
    pts = combined * 2.0

    # ── Environmental ──────────────────────────────────────────────────────────
    wind_adj = wind_nrfi_impact(wind_speed, wind_dir)
    pts += wind_adj

    if temp:
        try:
            t = int(str(temp).replace("°","").strip())
            if t < 45:   pts += 5
            elif t < 55: pts += 3
            elif t < 60: pts += 1
            elif t > 88: pts -= 2
        except: pass

    return round(min(97, max(3, pts)), 1), round(top_score*2, 1), round(bottom_score*2, 1)

def nrfi_grade(score):
    if score >= 72: return "ELITE NRFI",   "elite",  "tag-green"
    if score >= 62: return "STRONG NRFI",  "strong", "tag-green"
    if score >= 52: return "LEAN NRFI",    "lean",   "tag-yellow"
    if score >= 42: return "FADE / SKIP",  "fade",   "tag-gray"
    return "AVOID NRFI",                   "avoid",  "tag-red"

def score_class(score):
    if score >= 72: return "score-elite"
    if score >= 62: return "score-strong"
    if score >= 52: return "score-lean"
    if score >= 42: return "score-fade"
    return "score-avoid"

# ── Color helpers ──────────────────────────────────────────────────────────────
def _bg(c): return f"background-color:{c};color:#0a0e17"

def color_fi_era(v):
    try:
        f = float(v)
        if f == 0:   return _bg("#22c55e")
        if f <= 1.5: return _bg("#22c55e")
        if f <= 3.0: return _bg("#86efac")
        if f <= 5.0: return _bg("#fbbf24")
        if f <= 7.0: return _bg("#f97316")
        return _bg("#ef4444")
    except: return ""

def color_era(v):
    try:
        f = float(v)
        if f <= 2.5: return _bg("#22c55e")
        if f <= 3.5: return _bg("#86efac")
        if f <= 4.5: return _bg("#fbbf24")
        if f <= 5.5: return _bg("#f97316")
        return _bg("#ef4444")
    except: return ""

def color_whip(v):
    try:
        f = float(v)
        if f <= 0.90: return _bg("#22c55e")
        if f <= 1.10: return _bg("#86efac")
        if f <= 1.30: return _bg("#fbbf24")
        if f <= 1.50: return _bg("#f97316")
        return _bg("#ef4444")
    except: return ""

def color_k9(v):
    try:
        f = float(v)
        if f >= 11: return _bg("#22c55e")
        if f >= 9:  return _bg("#86efac")
        if f >= 7:  return _bg("#fbbf24")
        if f >= 5:  return _bg("#f97316")
        return _bg("#ef4444")
    except: return ""

def color_fstrike(v):
    try:
        f = float(v)
        if f >= 68: return _bg("#22c55e")
        if f >= 64: return _bg("#86efac")
        if f >= 60: return _bg("#fbbf24")
        if f >= 56: return _bg("#f97316")
        return _bg("#ef4444")
    except: return ""

def color_nrfi(v):
    try:
        f = float(v)
        if f >= 72: return _bg("#22c55e")
        if f >= 62: return _bg("#86efac")
        if f >= 52: return _bg("#fbbf24")
        if f >= 42: return _bg("#f97316")
        return _bg("#ef4444")
    except: return ""

# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    _logo_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "haus_of_ks_logo.png")
    if os.path.exists(_logo_path):
        with open(_logo_path,"rb") as _f:
            _b64 = base64.b64encode(_f.read()).decode()
        st.markdown(f'<img src="data:image/png;base64,{_b64}" width="100%" style="border-radius:8px">', unsafe_allow_html=True)

    st.markdown("---")
    game_date = st.date_input("Game Date", value=date.today(),
                              min_value=date(SEASON,3,1), max_value=date(SEASON,11,1))
    if st.button("🔄 Refresh Data"):
        st.cache_data.clear()
    st.markdown("---")
    min_score = st.slider("Min NRFI Score", 0, 100, 45, 5)
    st.markdown("---")
    st.caption("Data: Haus Model · Refreshes Every 30 Min · Not Financial Advice. Bet Responsibly.")

# ── Header ─────────────────────────────────────────────────────────────────────
hc1, hc2 = st.columns([1,5])
with hc1:
    if os.path.exists(_logo_path):
        st.markdown(f'<img src="data:image/png;base64,{_b64}" width="160" style="border-radius:8px">', unsafe_allow_html=True)
with hc2:
    st.markdown('<div class="main-title">Haus Model</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-title">No Run First Inning Intelligence · ' + game_date.strftime('%A, %B %d %Y') + '</div>', unsafe_allow_html=True)

date_str = game_date.strftime("%Y-%m-%d")

# ── Load Data ──────────────────────────────────────────────────────────────────
with st.spinner("Loading today's slate..."):
    games = fetch_schedule(date_str)

if not games:
    st.warning(f"No games scheduled for {date_str}.")
    st.stop()

with st.spinner("Loading Savant pitcher metrics..."):
    sav_map = fetch_savant_pitcher_metrics()

# ── Build NRFI rows — ONE ROW PER GAME ────────────────────────────────────────
nrfi_rows = []
prog = st.progress(0, text="Analyzing first inning matchups...")

for gi, game in enumerate(games):
    prog.progress((gi+1)/len(games), text=f"Analyzing {game['awayTeam']} @ {game['homeTeam']}...")

    wind_speed, wind_dir = parse_wind(game["wind"])
    temp = game["temp"]

    away_pit_id = game["awayPitcherId"]
    home_pit_id = game["homePitcherId"]

    if not away_pit_id and not home_pit_id:
        continue
    if game["awayPitcher"] == "TBD" and game["homePitcher"] == "TBD":
        continue

    # Fetch all data
    away_pit_stats = fetch_pitcher_season_stats(away_pit_id) if away_pit_id else {}
    away_pit_fi    = fetch_pitcher_first_inning(away_pit_id) if away_pit_id else {}
    away_sav       = sav_map.get(int(away_pit_id), {}) if away_pit_id else {}

    home_pit_stats = fetch_pitcher_season_stats(home_pit_id) if home_pit_id else {}
    home_pit_fi    = fetch_pitcher_first_inning(home_pit_id) if home_pit_id else {}
    home_sav       = sav_map.get(int(home_pit_id), {}) if home_pit_id else {}

    # Team first inning batting splits
    away_team_fi = fetch_team_batting_first_inning(game["awayTeamId"])
    home_team_fi = fetch_team_batting_first_inning(game["homeTeamId"])

    # Compute game NRFI score
    score, top_score, bot_score = compute_nrfi_score(
        away_pit_stats, away_pit_fi, away_sav,
        home_pit_stats, home_pit_fi, home_sav,
        away_team_fi, home_team_fi,
        wind_speed, wind_dir, temp
    )

    label, cls, tag_cls = nrfi_grade(score)

    def _era(s): return float(s.get("era","—")) if s.get("era","—") != "—" else None
    def _whip(s): return float(s.get("whip","—")) if s.get("whip","—") != "—" else None
    def _k9(s): return float(s.get("strikeoutsPer9Inn","—")) if s.get("strikeoutsPer9Inn","—") != "—" else None
    def _bb9(s): return float(s.get("walksPer9Inn","—")) if s.get("walksPer9Inn","—") != "—" else None
    def _fi_rps(s): return float(s.get("runsPerStart", 0)) if s else 0

    nrfi_rows.append({
        "gamePk":        game["gamePk"],
        "Game":          f"{game['awayTeam']} @ {game['homeTeam']}",
        "awayTeam":      game["awayTeam"],
        "homeTeam":      game["homeTeam"],
        "awayTeamId":    game["awayTeamId"],
        "homeTeamId":    game["homeTeamId"],
        "Venue":         game["venue"],
        "NRFI Score":    score,
        "Top Score":     top_score,
        "Bot Score":     bot_score,
        "Label":         label,
        "Class":         cls,
        "TagCls":        tag_cls,
        # Away pitcher (pitches top of 1st — faces home lineup)
        "Away Pitcher":  game["awayPitcher"],
        "Away ERA":      _era(away_pit_stats),
        "Away WHIP":     _whip(away_pit_stats),
        "Away K/9":      _k9(away_pit_stats),
        "Away BB/9":     _bb9(away_pit_stats),
        "Away FI R/GS":  _fi_rps(away_pit_fi),
        "Away F-Str%":   round(float(away_sav.get("f_strike_percent",0) or 0),1),
        "Away Zone%":    round(float(away_sav.get("zone_percent",0) or 0),1),
        "Away Whiff%":   round(float(away_sav.get("whiff_percent",0) or 0),1),
        # Home pitcher (pitches bottom of 1st — faces away lineup)
        "Home Pitcher":  game["homePitcher"],
        "Home ERA":      _era(home_pit_stats),
        "Home WHIP":     _whip(home_pit_stats),
        "Home K/9":      _k9(home_pit_stats),
        "Home BB/9":     _bb9(home_pit_stats),
        "Home FI R/GS":  _fi_rps(home_pit_fi),
        "Home F-Str%":   round(float(home_sav.get("f_strike_percent",0) or 0),1),
        "Home Zone%":    round(float(home_sav.get("zone_percent",0) or 0),1),
        "Home Whiff%":   round(float(home_sav.get("whiff_percent",0) or 0),1),
        "Wind":          game["wind"] or "—",
        "Temp":          str(temp) if temp else "—",
        "Condition":     game["condition"] or "—",
    })

prog.empty()
nrfi_rows = sorted(nrfi_rows, key=lambda x: x["NRFI Score"], reverse=True)

# ── Tabs ───────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["🎯 NRFI Board", "📋 Pitcher First Innings", "🌤 Weather"])

# ── TAB 1 — NRFI BOARD ────────────────────────────────────────────────────────
with tab1:
    st.markdown('<div class="sec-hdr">TODAY\'S NRFI RANKINGS</div>', unsafe_allow_html=True)
    st.caption("Each row = one team batting in the first inning. Score 50+ = lean NRFI. 72+ = elite play.")

    filtered = [r for r in nrfi_rows if r["NRFI Score"] >= min_score]

    if not filtered:
        st.info("No matchups meet your score filter. Lower the slider.")
    else:
        # Summary metrics
        elite = sum(1 for r in nrfi_rows if r["NRFI Score"] >= 72)
        strong = sum(1 for r in nrfi_rows if 62 <= r["NRFI Score"] < 72)
        avg_score = round(sum(r["NRFI Score"] for r in nrfi_rows) / max(len(nrfi_rows),1), 1)
        m1,m2,m3,m4 = st.columns(4)
        with m1:
            st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#60a5fa">{len(nrfi_rows)}</div><div class="kpi-lbl">Total Matchups</div></div>', unsafe_allow_html=True)
        with m2:
            st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#22c55e">{elite}</div><div class="kpi-lbl">Elite NRFI 72+</div></div>', unsafe_allow_html=True)
        with m3:
            st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#86efac">{strong}</div><div class="kpi-lbl">Strong NRFI 62+</div></div>', unsafe_allow_html=True)
        with m4:
            st.markdown(f'<div class="kpi-card"><div class="kpi-val" style="color:#fbbf24">{avg_score}</div><div class="kpi-lbl">Avg Score</div></div>', unsafe_allow_html=True)

        st.markdown("---")

        # Cards — 2 per row
        chunks = [filtered[i:i+2] for i in range(0, len(filtered), 2)]
        for pair in chunks:
            cols = st.columns(2)
            for ci, r in enumerate(pair):
                with cols[ci]:
                    sc_cls = score_class(r["NRFI Score"])

                    # Wind indicator
                    wind_icon = ""
                    if r["Wind"] and r["Wind"] != "—":
                        ws, wd = parse_wind(r["Wind"])
                        if wd == "in":
                            wind_icon = '<span class="tag tag-green">🌬 IN ' + str(ws) + 'mph</span>'
                        elif wd == "out":
                            wind_icon = '<span class="tag tag-red">🌬 OUT ' + str(ws) + 'mph</span>'
                        elif ws > 0:
                            wind_icon = '<span class="tag tag-gray">💨 CROSS ' + str(ws) + 'mph</span>' 

                    ring_map = {"elite":"#22c55e","strong":"#86efac","lean":"#fbbf24","fade":"#f97316","avoid":"#ef4444"}
                    ring_rgb_map = {"elite":"34,197,94","strong":"134,239,172","lean":"251,191,36","fade":"249,115,22","avoid":"239,68,68"}
                    ring_color = ring_map.get(r["Class"], "#22c55e")
                    ring_rgb   = ring_rgb_map.get(r["Class"], "34,197,94")

                    def fmt(v, dec=2):
                        return f"{v:.{dec}f}" if v is not None and v != "—" else "—"

                    card_html = (
                        f'<div class="nrfi-card {r["Class"]}">' +
                        f'<div class="card-accent" style="--accent:{ring_color}"></div>' +
                        '<div class="card-body">' +
                        # Header: logos + game + score ring
                        '<div style="display:flex;align-items:flex-start;gap:16px">' +
                        '<div style="flex:1;min-width:0">' +
                        # Team logos + venue
                        '<div style="display:flex;align-items:center;gap:8px;margin-bottom:10px">' +
                        f'<img src="{LOGO_URL.format(team_id=r["awayTeamId"])}" width="28">' +
                        f'<div><div style="font-family:Bebas Neue,sans-serif;font-size:1.0rem;color:#94a3b8;letter-spacing:0.06em">{r["awayTeam"]}</div></div>' +
                        '<span style="color:#1e293b;font-size:1.2rem;font-weight:300;margin:0 4px">@</span>' +
                        f'<img src="{LOGO_URL.format(team_id=r["homeTeamId"])}" width="28">' +
                        f'<div><div style="font-family:Bebas Neue,sans-serif;font-size:1.0rem;color:#94a3b8;letter-spacing:0.06em">{r["homeTeam"]}</div></div>' +
                        f'<span style="font-family:IBM Plex Mono,monospace;font-size:0.55rem;color:#1e293b;margin-left:8px">{r["Venue"]}</span>' +
                        '</div>' +
                        # Badges
                        f'<div style="display:flex;flex-wrap:wrap;gap:5px;margin-bottom:12px">' +
                        f'<span class="badge badge-{r["Class"]}">{r["Label"]}</span>' +
                        wind_icon +
                        (f'<span class="badge badge-gray">🌡 {r["Temp"]}°F</span>' if r["Temp"] != "—" else "") +
                        (f'<span class="badge badge-gray">{r["Condition"]}</span>' if r.get("Condition") and r["Condition"] != "—" else "") +
                        '</div>' +
                        # Two pitchers side by side
                        '<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px">' +
                        # Away pitcher (TOP of 1st)
                        '<div style="background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.05);border-radius:10px;padding:12px">' +
                        '<div style="font-family:IBM Plex Mono,monospace;font-size:0.52rem;color:#334155;letter-spacing:0.1em;margin-bottom:6px">TOP 1ST · AWAY PITCHER</div>' +
                        f'<div class="p-name" style="font-size:1.1rem">{r["Away Pitcher"]}</div>' +
                        f'<div style="font-family:IBM Plex Mono,monospace;font-size:0.6rem;color:#22c55e;margin:4px 0">HALF-SCORE: {r["Top Score"]:.0f}</div>' +
                        '<div style="display:flex;gap:6px;margin-top:8px;flex-wrap:wrap">' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">ERA</div><div class="stat-pill-val">{fmt(r["Away ERA"])}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">K/9</div><div class="stat-pill-val">{fmt(r["Away K/9"],1)}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">BB/9</div><div class="stat-pill-val">{fmt(r["Away BB/9"],1)}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">FI R/GS</div><div class="stat-pill-val">{r["Away FI R/GS"]:.2f}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">F-STR%</div><div class="stat-pill-val">{r["Away F-Str%"]:.0f}%</div></div>' +
                        '</div></div>' +
                        # Home pitcher (BOTTOM of 1st)
                        '<div style="background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.05);border-radius:10px;padding:12px">' +
                        '<div style="font-family:IBM Plex Mono,monospace;font-size:0.52rem;color:#334155;letter-spacing:0.1em;margin-bottom:6px">BOT 1ST · HOME PITCHER</div>' +
                        f'<div class="p-name" style="font-size:1.1rem">{r["Home Pitcher"]}</div>' +
                        f'<div style="font-family:IBM Plex Mono,monospace;font-size:0.6rem;color:#22c55e;margin:4px 0">HALF-SCORE: {r["Bot Score"]:.0f}</div>' +
                        '<div style="display:flex;gap:6px;margin-top:8px;flex-wrap:wrap">' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">ERA</div><div class="stat-pill-val">{fmt(r["Home ERA"])}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">K/9</div><div class="stat-pill-val">{fmt(r["Home K/9"],1)}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">BB/9</div><div class="stat-pill-val">{fmt(r["Home BB/9"],1)}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">FI R/GS</div><div class="stat-pill-val">{r["Home FI R/GS"]:.2f}</div></div>' +
                        f'<div class="stat-pill"><div class="stat-pill-lbl">F-STR%</div><div class="stat-pill-val">{r["Home F-Str%"]:.0f}%</div></div>' +
                        '</div></div>' +
                        '</div>' +  # end grid
                        '</div>' +  # end left
                        # Right: big score ring
                        f'<div class="score-ring" style="--ring-color:{ring_color};--ring-rgb:{ring_rgb};width:90px;height:90px;flex-shrink:0">' +
                        f'<div class="score-num" style="font-size:2.2rem">{r["NRFI Score"]:.0f}</div>' +
                        '<div class="score-lbl">NRFI</div>' +
                        '</div>' +
                        '</div>' +  # end flex
                        '</div></div>'
                    )
                    st.markdown(card_html, unsafe_allow_html=True)

# ── TAB 2 — PITCHER FIRST INNINGS TABLE ───────────────────────────────────────
with tab2:
    st.markdown('<div class="sec-hdr">PITCHER FIRST INNING STATS — TODAY\'S STARTERS</div>', unsafe_allow_html=True)
    st.caption("FI = First Inning specific splits. These are the most predictive stats for NRFI.")

    if nrfi_rows:
        # Build flat table with both pitchers per game
        rows_flat = []
        for r in nrfi_rows:
            for side, pfx in [("Away (Top 1st)", "Away"), ("Home (Bot 1st)", "Home")]:
                rows_flat.append({
                    "Game":       r["Game"],
                    "Side":       side,
                    "Pitcher":    r[f"{pfx} Pitcher"],
                    "NRFI Score": r["NRFI Score"],
                    "Half Score": r["Top Score"] if pfx=="Away" else r["Bot Score"],
                    "ERA":        r[f"{pfx} ERA"],
                    "WHIP":       r[f"{pfx} WHIP"],
                    "K/9":        r[f"{pfx} K/9"],
                    "BB/9":       r[f"{pfx} BB/9"],
                    "FI R/GS":    r[f"{pfx} FI R/GS"],
                    "F-Str%":     r[f"{pfx} F-Str%"],
                    "Zone%":      r[f"{pfx} Zone%"],
                    "Whiff%":     r[f"{pfx} Whiff%"],
                })

        df = pd.DataFrame(rows_flat)
        fmt = {
            "NRFI Score": "{:.1f}",
            "Half Score": "{:.1f}",
            "ERA":     lambda x: f"{float(x):.2f}" if x is not None else "—",
            "WHIP":    lambda x: f"{float(x):.2f}" if x is not None else "—",
            "K/9":     lambda x: f"{float(x):.1f}"  if x is not None else "—",
            "BB/9":    lambda x: f"{float(x):.1f}"  if x is not None else "—",
            "FI R/GS": "{:.2f}",
            "F-Str%":  "{:.1f}%",
            "Zone%":   "{:.1f}%",
            "Whiff%":  "{:.1f}%",
        }
        styled = df.style.format(fmt) \
            .map(color_nrfi,    subset=["NRFI Score","Half Score"]) \
            .map(color_era,     subset=["ERA"]) \
            .map(color_whip,    subset=["WHIP"]) \
            .map(color_k9,      subset=["K/9"]) \
            .map(color_fstrike, subset=["F-Str%"]) \
            .set_properties(**{"font-size":"0.77rem"}) \
            .hide(axis="index")
        st.dataframe(styled, use_container_width=True, hide_index=True, height=600)

# ── TAB 3 — WEATHER ───────────────────────────────────────────────────────────
with tab3:
    st.markdown('<div class="sec-hdr">WEATHER CONDITIONS — TODAY\'S GAMES</div>', unsafe_allow_html=True)
    st.caption("Wind blowing IN = favorable for NRFI. Wind blowing OUT = bad for NRFI.")

    for game in games:
        ws, wd = parse_wind(game["wind"])
        wind_impact = wind_nrfi_impact(ws, wd)

        if wd == "in":
            wind_lbl = f"🌬 {ws} mph BLOWING IN — Good for NRFI ✅"
            wind_color = "#22c55e"
        elif wd == "out":
            wind_lbl = f"🌬 {ws} mph BLOWING OUT — Bad for NRFI ❌"
            wind_color = "#ef4444"
        elif ws == 0 or wd == "calm":
            wind_lbl = "🍃 Calm — Neutral"
            wind_color = "#8892a4"
        else:
            wind_lbl = f"💨 {ws} mph Crosswind — Minor effect"
            wind_color = "#fbbf24"

        st.markdown(f"""
        <div style="background:#0d1520;border:1px solid #1e2d3d;border-radius:10px;
                    padding:16px 20px;margin-bottom:12px;display:flex;
                    align-items:center;justify-content:space-between">
          <div style="display:flex;align-items:center;gap:10px">
            <img src="{LOGO_URL.format(team_id=game['awayTeamId'])}" width="30">
            <span style="font-family:Bebas Neue,sans-serif;font-size:1.1rem;color:#f0f4ff">
              {game['awayTeam']}
            </span>
            <span style="color:#5a6478">@</span>
            <img src="{LOGO_URL.format(team_id=game['homeTeamId'])}" width="30">
            <span style="font-family:Bebas Neue,sans-serif;font-size:1.1rem;color:#f0f4ff">
              {game['homeTeam']}
            </span>
            <span style="font-family:IBM Plex Mono,monospace;font-size:0.7rem;color:#5a6478">
              · {game['venue']}
            </span>
          </div>
          <div style="text-align:right">
            <div style="font-family:IBM Plex Mono,monospace;font-size:0.8rem;color:{wind_color}">
              {wind_lbl}
            </div>
            <div style="font-family:IBM Plex Mono,monospace;font-size:0.72rem;color:#5a6478;margin-top:2px">
              {game['temp']}°F · {game['condition'] or '—'}
            </div>
          </div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")
st.caption(f"Haus Model — NRFI · {datetime.utcnow().strftime('%Y-%m-%d %H:%M')} UTC · Not Financial Advice. Bet Responsibly.")
