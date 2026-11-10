# 🏏 IPL 2026 Live Match Predictor

![IPL 2026](https://img.shields.io/badge/IPL-2026-blue?style=for-the-badge)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10-green?style=for-the-badge&logo=python)
![API](https://img.shields.io/badge/Cricbuzz-API-orange?style=for-the-badge)

A **live IPL 2026 match predictor dashboard** built with Python + Streamlit, powered by the Cricbuzz API. Shows real-time scores, win probability, full schedule, and team stats.

## 🔴 Live Demo
👉 **[Click here to open the live app](https://your-app-name.streamlit.app)**

---

## Features

- 🔴 **Live scores** — real-time IPL 2026 match scores via Cricbuzz API
- 🎯 **Win predictor** — pre-match win probability using H2H history + venue + toss
- 📊 **Live win probability** — updates every 30 seconds during matches using CRR vs RRR
- 📅 **Full schedule** — all 74 IPL 2026 matches with venues and timings
- 📈 **Team stats** — live points table, top batsmen, top bowlers

---

## How it works

```
Cricbuzz API (live data)
        ↓
Python (data processing + win probability algorithm)
        ↓
Streamlit (interactive dashboard)
        ↓
Deployed on Streamlit Cloud (free, public URL)
```

### Win probability algorithm
- **Pre-match:** Based on IPL head-to-head record (2008–2025) + venue advantage (+7%) + toss decision (+4%)
- **Live:** Uses Current Run Rate vs Required Run Rate + wickets in hand formula

---

## Run locally

```bash
# 1. Clone this repo
git clone https://github.com/YOUR_USERNAME/ipl2026-predictor.git
cd ipl2026-predictor

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run
streamlit run app.py
```

---

## Deploy on Streamlit Cloud (free)

1. Push this repo to GitHub
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Click **New app** → select your repo → set `app.py` as main file
4. Click **Deploy** — you get a free public URL in 2 minutes!

---

## Tech stack

| Tool | Purpose |
|---|---|
| Python 3.10 | Core language |
| Streamlit | Dashboard UI |
| Cricbuzz RapidAPI | Live IPL scores |
| Pandas | Data processing |
| Streamlit Cloud | Free deployment |

---

## Dataset used for predictions

- IPL match history 2008–2025 (Kaggle)
- Head-to-head records for all 10 IPL 2026 teams
- Venue win rates across 13 IPL 2026 stadiums

---

## Author

Built by **[Your Name]** as part of my Data Analyst portfolio.

Connect with me on [LinkedIn](https://linkedin.com/in/yourprofile) 🔗

---

*Made with ❤️ for cricket fans and data enthusiasts*
