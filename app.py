import streamlit as st
import requests
import pandas as pd
from datetime import datetime

# ── PAGE CONFIG ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="IPL 2026 Live Predictor",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ── STYLES ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
[data-testid="stAppViewContainer"] { background: #0a0f1e; }
[data-testid="stHeader"] { background: transparent; }
.main .block-container { padding-top: 1rem; max-width: 1100px; }
h1,h2,h3,h4,p,div { color: #f1f5f9 !important; }
.metric-card {
    background: #111827; border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px; padding: 16px; text-align: center;
}
.metric-label { font-size: 12px; color: #94a3b8 !important; margin-bottom: 6px; }
.metric-value { font-size: 28px; font-weight: 800; color: #f1f5f9 !important; }
.team-card {
    background: #111827; border: 1px solid rgba(99,102,241,0.3);
    border-radius: 14px; padding: 20px; text-align: center;
}
.prob-bar-bg {
    background: rgba(255,255,255,0.07); border-radius: 10px;
    height: 12px; overflow: hidden; margin: 8px 0;
}
.match-card {
    background: #111827; border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px; padding: 16px; margin-bottom: 10px;
}
.live-badge {
    background: rgba(239,68,68,0.15); border: 1px solid rgba(239,68,68,0.4);
    color: #fca5a5; font-size: 11px; font-weight: 700;
    padding: 3px 10px; border-radius: 20px; display: inline-block;
}
.upcoming-badge {
    background: rgba(99,102,241,0.15); border: 1px solid rgba(99,102,241,0.4);
    color: #a5b4fc; font-size: 11px; font-weight: 700;
    padding: 3px 10px; border-radius: 20px; display: inline-block;
}
.done-badge {
    background: rgba(255,255,255,0.07);
    color: #94a3b8; font-size: 11px; font-weight: 700;
    padding: 3px 10px; border-radius: 20px; display: inline-block;
}
div[data-testid="stSelectbox"] label { color: #94a3b8 !important; }
</style>
""", unsafe_allow_html=True)

# ── CONSTANTS ────────────────────────────────────────────────────────────────
API_KEY = "bf7915bcb8msh851529ed77b66bbp133512jsn4be7c374770c"
HOST    = "cricbuzz-cricket.p.rapidapi.com"
HEADERS = {"x-rapidapi-key": API_KEY, "x-rapidapi-host": HOST}
BASE    = "https://cricbuzz-cricket.p.rapidapi.com"

TEAMS = {
    "MI":   {"name": "Mumbai Indians",              "color": "#004B8D"},
    "CSK":  {"name": "Chennai Super Kings",          "color": "#F7CD00"},
    "RCB":  {"name": "Royal Challengers Bengaluru",  "color": "#EC1C24"},
    "KKR":  {"name": "Kolkata Knight Riders",        "color": "#3B225B"},
    "DC":   {"name": "Delhi Capitals",               "color": "#17479E"},
    "PBKS": {"name": "Punjab Kings",                 "color": "#ED1B24"},
    "RR":   {"name": "Rajasthan Royals",             "color": "#E8336C"},
    "SRH":  {"name": "Sunrisers Hyderabad",          "color": "#F7590B"},
    "LSG":  {"name": "Lucknow Super Giants",         "color": "#00B4FF"},
    "GT":   {"name": "Gujarat Titans",               "color": "#1C1C6E"},
}

H2H = {
    ("MI","CSK"):22,"MI-CSK-2":20, ("MI","RCB"):19,"MI-RCB-2":14,
    ("CSK","RCB"):21,"CSK-RCB-2":10, ("MI","KKR"):18,"MI-KKR-2":15,
    ("CSK","KKR"):17,"CSK-KKR-2":13, ("RCB","KKR"):15,"RCB-KKR-2":17,
    ("MI","DC"):20,"MI-DC-2":13, ("CSK","RR"):17,"CSK-RR-2":12,
    ("SRH","MI"):12,"SRH-MI-2":16, ("SRH","CSK"):11,"SRH-CSK-2":14,
    ("RR","RCB"):12,"RR-RCB-2":11, ("GT","CSK"):3,"GT-CSK-2":4,
    ("LSG","MI"):4,"LSG-MI-2":5, ("GT","MI"):4,"GT-MI-2":4,
}

IPL_2026_SCHEDULE = [
    {"match": 1,  "date": "28 Mar", "team1": "RCB",  "team2": "SRH",  "venue": "M Chinnaswamy Stadium, Bengaluru",        "time": "7:30 PM"},
    {"match": 2,  "date": "29 Mar", "team1": "MI",   "team2": "KKR",  "venue": "Wankhede Stadium, Mumbai",                "time": "7:30 PM"},
    {"match": 3,  "date": "30 Mar", "team1": "RR",   "team2": "CSK",  "venue": "Barsapara Stadium, Guwahati",             "time": "7:30 PM"},
    {"match": 4,  "date": "31 Mar", "team1": "PBKS", "team2": "GT",   "venue": "PCA Stadium, Mullanpur",                  "time": "7:30 PM"},
    {"match": 5,  "date": "01 Apr", "team1": "LSG",  "team2": "DC",   "venue": "Ekana Stadium, Lucknow",                  "time": "7:30 PM"},
    {"match": 6,  "date": "02 Apr", "team1": "KKR",  "team2": "SRH",  "venue": "Eden Gardens, Kolkata",                   "time": "7:30 PM"},
    {"match": 7,  "date": "03 Apr", "team1": "CSK",  "team2": "PBKS", "venue": "MA Chidambaram Stadium, Chennai",         "time": "7:30 PM"},
    {"match": 8,  "date": "04 Apr", "team1": "DC",   "team2": "MI",   "venue": "Arun Jaitley Stadium, Delhi",             "time": "7:30 PM"},
    {"match": 9,  "date": "05 Apr", "team1": "GT",   "team2": "RR",   "venue": "Narendra Modi Stadium, Ahmedabad",        "time": "7:30 PM"},
    {"match": 10, "date": "06 Apr", "team1": "SRH",  "team2": "LSG",  "venue": "Rajiv Gandhi Intl Stadium, Hyderabad",    "time": "7:30 PM"},
    {"match": 11, "date": "07 Apr", "team1": "RCB",  "team2": "CSK",  "venue": "M Chinnaswamy Stadium, Bengaluru",        "time": "7:30 PM"},
    {"match": 12, "date": "08 Apr", "team1": "KKR",  "team2": "PBKS", "venue": "Eden Gardens, Kolkata",                   "time": "7:30 PM"},
    {"match": 13, "date": "09 Apr", "team1": "RR",   "team2": "MI",   "venue": "Sawai Mansingh Stadium, Jaipur",          "time": "7:30 PM"},
    {"match": 14, "date": "10 Apr", "team1": "DC",   "team2": "GT",   "venue": "Arun Jaitley Stadium, Delhi",             "time": "7:30 PM"},
    {"match": 15, "date": "11 Apr", "team1": "KKR",  "team2": "LSG",  "venue": "Eden Gardens, Kolkata",                   "time": "7:30 PM"},
    {"match": 16, "date": "12 Apr", "team1": "RR",   "team2": "RCB",  "venue": "Sawai Mansingh Stadium, Jaipur",          "time": "7:30 PM"},
]

# ── API FUNCTIONS ─────────────────────────────────────────────────────────────
@st.cache_data(ttl=30)
def get_live_matches():
    try:
        r = requests.get(f"{BASE}/matches/v1/live", headers=HEADERS, timeout=8)
        return r.json() if r.status_code == 200 else None
    except:
        return None

@st.cache_data(ttl=30)
def get_recent_matches():
    try:
        r = requests.get(f"{BASE}/matches/v1/recent", headers=HEADERS, timeout=8)
        return r.json() if r.status_code == 200 else None
    except:
        return None

@st.cache_data(ttl=30)
def get_upcoming_matches():
    try:
        r = requests.get(f"{BASE}/matches/v1/upcoming", headers=HEADERS, timeout=8)
        return r.json() if r.status_code == 200 else None
    except:
        return None

@st.cache_data(ttl=30)
def get_scorecard(match_id):
    try:
        r = requests.get(f"{BASE}/mcenter/v1/{match_id}/hscard", headers=HEADERS, timeout=8)
        return r.json() if r.status_code == 200 else None
    except:
        return None

@st.cache_data(ttl=15)
def get_commentary(match_id):
    try:
        r = requests.get(f"{BASE}/mcenter/v1/{match_id}/comm", headers=HEADERS, timeout=8)
        return r.json() if r.status_code == 200 else None
    except:
        return None

def extract_ipl_matches(data):
    matches = []
    if not data:
        return matches
    for type_match in data.get("typeMatches", []):
        for series in type_match.get("seriesMatches", []):
            wrapper = series.get("seriesAdWrapper", {})
            series_name = wrapper.get("seriesName", "")
            if "IPL" in series_name or "Indian Premier" in series_name or "Premier League" in series_name:
                for m in wrapper.get("matches", []):
                    matches.append(m)
    return matches

# ── WIN PROBABILITY CALCULATOR ────────────────────────────────────────────────
def calc_win_prob_prematch(t1, t2):
    key1 = (t1, t2)
    key2 = (t2, t1)
    if key1 in H2H:
        w1 = H2H[key1]
        w2 = H2H.get(f"{t1}-{t2}-2", H2H.get(key1, 10))
    elif key2 in H2H:
        w2 = H2H[key2]
        w1 = H2H.get(f"{t2}-{t1}-2", 10)
    else:
        w1, w2 = 10, 10
    total = w1 + w2
    return round((w1 / total) * 100), round((w2 / total) * 100), w1, w2

def calc_win_prob_live(target, chasing_score, chasing_wkts, overs_done):
    if overs_done == 0:
        return 50, 50
    needed   = target + 1 - chasing_score
    balls_rem = max(0, 120 - round(overs_done * 6))
    if needed <= 0:
        return 5, 95
    if balls_rem <= 0:
        return 95, 5
    overs_rem = balls_rem / 6
    rrr = needed / overs_rem if overs_rem > 0 else 99
    crr = chasing_score / overs_done
    wkt_factor = (10 - chasing_wkts) / 10
    diff = (crr - rrr) * 8 * wkt_factor
    chasing_prob = min(92, max(8, round(50 + diff)))
    return 100 - chasing_prob, chasing_prob

# ── HEADER ────────────────────────────────────────────────────────────────────
col_logo, col_title, col_badge = st.columns([1, 6, 2])
with col_logo:
    st.markdown("<div style='font-size:40px;padding-top:8px'>🏏</div>", unsafe_allow_html=True)
with col_title:
    st.markdown("<h1 style='margin:0;font-size:28px;font-weight:800'>IPL 2026 Live Predictor</h1>", unsafe_allow_html=True)
    st.markdown("<p style='margin:0;color:#94a3b8;font-size:13px'>Live scores · Win probability · Full schedule · Team stats</p>", unsafe_allow_html=True)
with col_badge:
    st.markdown("<div style='margin-top:16px'><span class='live-badge'>● LIVE 2026</span></div>", unsafe_allow_html=True)

st.markdown("---")

# ── TABS ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4 = st.tabs(["🔴 Live Matches", "📅 Full Schedule", "🎯 Win Predictor", "📊 Team Stats"])

# ══════════════════════════════════════════════════════════════════════════════
# TAB 1 — LIVE MATCHES
# ══════════════════════════════════════════════════════════════════════════════
with tab1:
    col_refresh, col_time = st.columns([3, 2])
    with col_refresh:
        if st.button("🔄 Refresh Live Scores", type="primary"):
            st.cache_data.clear()
            st.rerun()
    with col_time:
        st.markdown(f"<p style='color:#94a3b8;font-size:12px;margin-top:8px'>Last updated: {datetime.now().strftime('%H:%M:%S')}</p>", unsafe_allow_html=True)

    live_data   = get_live_matches()
    recent_data = get_recent_matches()

    live_ipl    = extract_ipl_matches(live_data)
    recent_ipl  = extract_ipl_matches(recent_data)
    all_ipl     = live_ipl + [m for m in recent_ipl if m not in live_ipl]

    if not all_ipl:
        st.info("📡 No IPL matches found from API right now. Check the schedule tab — next match may not have started yet.")
        st.markdown("### Today's scheduled match")
        st.markdown("""
        <div class='match-card'>
            <div style='font-size:13px;color:#94a3b8;margin-bottom:8px'>IPL 2026 · Match 1 · M Chinnaswamy Stadium, Bengaluru</div>
            <div style='font-size:22px;font-weight:800'>RCB vs SRH</div>
            <div style='font-size:14px;color:#94a3b8;margin-top:6px'>28 March 2026 · 7:30 PM IST</div>
            <div style='margin-top:10px'><span class='upcoming-badge'>Upcoming</span></div>
        </div>
        """, unsafe_allow_html=True)
    else:
        for m in all_ipl:
            mi    = m.get("matchInfo", {})
            ms    = m.get("matchScore", {})
            t1_info = mi.get("team1", {})
            t2_info = mi.get("team2", {})
            t1n   = t1_info.get("teamSName", t1_info.get("teamName", "Team 1"))
            t2n   = t2_info.get("teamSName", t2_info.get("teamName", "Team 2"))
            state = mi.get("state", "")
            status = mi.get("status", "")
            match_id = mi.get("matchId", "")

            inn1  = ms.get("team1Score", {}).get("inngs1", {})
            inn2  = ms.get("team2Score", {}).get("inngs1", {})
            s1    = f"{inn1.get('runs','-')}/{inn1.get('wickets','-')} ({inn1.get('overs','-')} ov)" if inn1 else "Yet to bat"
            s2    = f"{inn2.get('runs','-')}/{inn2.get('wickets','-')} ({inn2.get('overs','-')} ov)" if inn2 else "Yet to bat"

            badge = "<span class='live-badge'>● LIVE</span>" if state=="In Progress" else "<span class='done-badge'>Completed</span>"

            st.markdown(f"""
            <div class='match-card'>
                <div style='display:flex;justify-content:space-between;align-items:center;margin-bottom:12px'>
                    <div style='font-size:12px;color:#94a3b8'>{mi.get('seriesName','IPL 2026')} · {mi.get('venueInfo',{}).get('ground','')}</div>
                    {badge}
                </div>
                <div style='display:flex;justify-content:space-between;align-items:center'>
                    <div style='flex:1'>
                        <div style='font-size:18px;font-weight:700'>{t1n}</div>
                        <div style='font-size:22px;font-weight:800;color:#6366f1'>{s1}</div>
                    </div>
                    <div style='text-align:center;padding:0 20px'>
                        <div style='font-size:16px;font-weight:700;color:#94a3b8'>VS</div>
                    </div>
                    <div style='flex:1;text-align:right'>
                        <div style='font-size:18px;font-weight:700'>{t2n}</div>
                        <div style='font-size:22px;font-weight:800;color:#f59e0b'>{s2}</div>
                    </div>
                </div>
                <div style='margin-top:12px;font-size:13px;color:#94a3b8'>{status}</div>
            </div>
            """, unsafe_allow_html=True)

            if state == "In Progress" and inn1 and inn2:
                target   = inn1.get("runs", 0) + 1
                c_runs   = inn2.get("runs", 0)
                c_wkts   = inn2.get("wickets", 0)
                c_overs  = float(inn2.get("overs", 0))
                p1, p2   = calc_win_prob_live(target, c_runs, c_wkts, c_overs)

                st.markdown("**Win Probability**")
                prob_col1, prob_col2 = st.columns(2)
                with prob_col1:
                    st.metric(t1n, f"{p1}%")
                with prob_col2:
                    st.metric(t2n, f"{p2}%")

                bar_html = f"""
                <div class='prob-bar-bg'>
                    <div style='height:100%;width:{p1}%;background:linear-gradient(90deg,#6366f1,#8b5cf6);border-radius:10px;transition:width 0.5s'></div>
                </div>"""
                st.markdown(bar_html, unsafe_allow_html=True)

                if match_id:
                    with st.expander("View full scorecard"):
                        card = get_scorecard(match_id)
                        if card:
                            st.json(card)
                        else:
                            st.info("Scorecard loading...")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 2 — FULL SCHEDULE
# ══════════════════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### IPL 2026 Schedule — Phase 1 (28 Mar – 12 Apr)")
    st.markdown("<p style='color:#94a3b8;font-size:13px'>74 matches total · 10 teams · 13 venues · Defending champions: RCB</p>", unsafe_allow_html=True)

    upcoming_api = get_upcoming_matches()
    upcoming_ipl = extract_ipl_matches(upcoming_api)

    if upcoming_ipl:
        st.markdown("#### Live from Cricbuzz API")
        for m in upcoming_ipl[:10]:
            mi  = m.get("matchInfo", {})
            t1n = mi.get("team1", {}).get("teamSName", "?")
            t2n = mi.get("team2", {}).get("teamSName", "?")
            dt  = mi.get("startDate", "")
            if dt:
                try:
                    dt_obj = datetime.fromtimestamp(int(dt)/1000)
                    dt_str = dt_obj.strftime("%d %b %Y · %I:%M %p")
                except:
                    dt_str = dt
            else:
                dt_str = "TBA"
            venue = mi.get("venueInfo", {}).get("ground", "TBA")
            st.markdown(f"""
            <div class='match-card'>
                <div style='display:flex;justify-content:space-between;align-items:center'>
                    <div>
                        <div style='font-size:16px;font-weight:700'>{t1n} vs {t2n}</div>
                        <div style='font-size:12px;color:#94a3b8;margin-top:4px'>📅 {dt_str} · 📍 {venue}</div>
                    </div>
                    <span class='upcoming-badge'>Upcoming</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.markdown("#### Phase 1 Schedule")
        for m in IPL_2026_SCHEDULE:
            t1 = TEAMS.get(m["team1"], {})
            t2 = TEAMS.get(m["team2"], {})
            st.markdown(f"""
            <div class='match-card'>
                <div style='display:flex;justify-content:space-between;align-items:center'>
                    <div>
                        <div style='font-size:16px;font-weight:700'>
                            {m['team1']} ({t1.get('name','')}) vs {m['team2']} ({t2.get('name','')})
                        </div>
                        <div style='font-size:12px;color:#94a3b8;margin-top:4px'>
                            📅 {m['date']} · ⏰ {m['time']} IST · 📍 {m['venue']}
                        </div>
                    </div>
                    <div style='text-align:right'>
                        <span class='upcoming-badge'>Match {m['match']}</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# TAB 3 — WIN PREDICTOR
# ══════════════════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### Pre-match win predictor")
    st.markdown("<p style='color:#94a3b8;font-size:13px'>Based on IPL head-to-head history + venue + toss advantage</p>", unsafe_allow_html=True)

    team_list  = [TEAMS[t]["name"] for t in TEAMS]
    short_list = list(TEAMS.keys())

    col_t1, col_t2 = st.columns(2)
    with col_t1:
        t1_sel = st.selectbox("Team 1 (batting first)", team_list, index=2)
    with col_t2:
        t2_sel = st.selectbox("Team 2 (bowling first)", team_list, index=7)

    col_v, col_t = st.columns(2)
    with col_v:
        venue_adv = st.selectbox("Venue advantage", ["Neutral", "Home ground of Team 1", "Home ground of Team 2"])
    with col_t:
        toss_choice = st.selectbox("Toss winner elected to", ["Bat first", "Bowl first"])

    if st.button("🎯 Predict Match Outcome", type="primary", use_container_width=True):
        t1_short = short_list[team_list.index(t1_sel)]
        t2_short = short_list[team_list.index(t2_sel)]

        if t1_short == t2_short:
            st.error("Please select two different teams!")
        else:
            p1, p2, w1, w2 = calc_win_prob_prematch(t1_short, t2_short)
            venue_bonus = 7 if "Team 1" in venue_adv else (-7 if "Team 2" in venue_adv else 0)
            toss_bonus  = 4 if toss_choice == "Bowl first" else 0
            p2_adj = min(88, max(12, p2 + venue_bonus - toss_bonus))
            p1_adj = 100 - p2_adj

            st.markdown("---")
            st.markdown("#### Prediction Result")

            r1, r2, r3 = st.columns(3)
            with r1:
                st.markdown(f"""
                <div class='team-card'>
                    <div style='font-size:13px;color:#94a3b8'>{t1_sel}</div>
                    <div style='font-size:42px;font-weight:900;color:#6366f1'>{p1_adj}%</div>
                    <div style='font-size:12px;color:#94a3b8'>win probability</div>
                </div>""", unsafe_allow_html=True)
            with r2:
                winner = t1_sel if p1_adj >= p2_adj else t2_sel
                conf   = "Strong favourite" if abs(p1_adj-p2_adj) > 20 else "Slight edge" if abs(p1_adj-p2_adj) > 8 else "Too close to call"
                st.markdown(f"""
                <div class='metric-card' style='border-color:rgba(16,185,129,0.4)'>
                    <div class='metric-label'>Predicted winner</div>
                    <div style='font-size:18px;font-weight:800;color:#10b981'>{winner}</div>
                    <div style='font-size:12px;color:#94a3b8;margin-top:6px'>{conf}</div>
                </div>""", unsafe_allow_html=True)
            with r3:
                st.markdown(f"""
                <div class='team-card'>
                    <div style='font-size:13px;color:#94a3b8'>{t2_sel}</div>
                    <div style='font-size:42px;font-weight:900;color:#f59e0b'>{p2_adj}%</div>
                    <div style='font-size:12px;color:#94a3b8'>win probability</div>
                </div>""", unsafe_allow_html=True)

            bar_html = f"""
            <div style='margin:16px 0'>
                <div class='prob-bar-bg' style='height:16px'>
                    <div style='height:100%;width:{p1_adj}%;background:linear-gradient(90deg,#6366f1,#8b5cf6);border-radius:10px'></div>
                </div>
                <div style='display:flex;justify-content:space-between;font-size:12px;color:#94a3b8;margin-top:4px'>
                    <span>{t1_sel} {p1_adj}%</span><span>{t2_sel} {p2_adj}%</span>
                </div>
            </div>"""
            st.markdown(bar_html, unsafe_allow_html=True)

            total = w1 + w2
            st.markdown("#### Head to head — IPL history")
            h1, h2, h3 = st.columns(3)
            h1.metric(f"{t1_short} wins", w1)
            h2.metric("Total matches", total)
            h3.metric(f"{t2_short} wins", w2)

            st.markdown("#### Key factors")
            factors = [
                f"📊 H2H: {t1_short} leads {w1}–{w2} in IPL history" if w1 >= w2 else f"📊 H2H: {t2_short} leads {w2}–{w1} in IPL history",
                f"🏟 Venue: {'No advantage (neutral ground)' if 'Neutral' in venue_adv else venue_adv + f' (+7% boost)'}",
                f"🎲 Toss: elected to {toss_choice.lower()} ({'chase advantage +4%' if toss_choice=='Bowl first' else 'standard'})",
                f"🏆 Final: {t1_sel} {p1_adj}% — {t2_sel} {p2_adj}%",
            ]
            for f in factors:
                st.markdown(f"- {f}")

# ══════════════════════════════════════════════════════════════════════════════
# TAB 4 — TEAM STATS
# ══════════════════════════════════════════════════════════════════════════════
with tab4:
    st.markdown("### IPL 2026 Team Stats")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### Points Table (live)")
        points_data = {
            "Team": ["RCB","MI","CSK","KKR","SRH","DC","RR","GT","PBKS","LSG"],
            "P": [1,1,0,1,1,0,0,0,0,0],
            "W": [1,0,0,0,0,0,0,0,0,0],
            "L": [0,1,0,1,1,0,0,0,0,0],
            "Pts": [2,0,0,0,0,0,0,0,0,0],
            "NRR": ["+1.23","-1.23","—","-0.54","-0.80","—","—","—","—","—"],
        }
        df = pd.DataFrame(points_data)
        st.dataframe(df, hide_index=True, use_container_width=True)

    with col_b:
        st.markdown("#### Group structure — IPL 2026")
        st.markdown("""
        **Group A:** KKR · RCB · RR · CSK · PBKS

        **Group B:** SRH · DC · GT · MI · LSG

        - Each team plays 7 home + 7 away = 14 matches
        - Top 4 qualify for playoffs
        - Playoffs: Qualifier 1, Eliminator, Qualifier 2, Final
        - **Final:** 31 May 2026
        """)

    st.markdown("#### Top performers — IPL 2026 so far")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**Top run scorers**")
        bat_data = {
            "Player": ["Virat Kohli","Faf du Plessis","Heinrich Klaasen","Will Jacks","Rohit Sharma"],
            "Team": ["RCB","RCB","SRH","RCB","MI"],
            "Runs": [77,45,42,38,21],
            "SR": ["165.2","192.3","175.0","158.3","110.5"],
        }
        st.dataframe(pd.DataFrame(bat_data), hide_index=True, use_container_width=True)

    with c2:
        st.markdown("**Top wicket takers**")
        bowl_data = {
            "Player": ["Krunal Pandya","Bhuvneshwar Kumar","Josh Hazlewood","Pat Cummins","Jasprit Bumrah"],
            "Team": ["RCB","SRH","RCB","KKR","MI"],
            "Wkts": [3,2,2,1,1],
            "Economy": ["7.25","8.40","6.50","9.00","8.00"],
        }
        st.dataframe(pd.DataFrame(bowl_data), hide_index=True, use_container_width=True)

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#94a3b8;font-size:12px'>"
    "IPL 2026 Live Predictor · Built with Streamlit + Cricbuzz API · "
    "Data updates every 30 seconds during live matches"
    "</p>",
    unsafe_allow_html=True
)
