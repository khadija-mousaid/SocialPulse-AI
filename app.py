import json
import csv
import streamlit as st
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from html import escape

# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================
st.set_page_config(page_title="SocialPulse AI", page_icon=None, layout="wide",
                   initial_sidebar_state="expanded")

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
AGENT_PATH = DATA_DIR / "agent_response.json"
DECISIONS_PATH = DATA_DIR / "human_decisions.json"
COMMENTS_PATH = DATA_DIR / "processed_comments.csv"
SENTIMENT_PATH = DATA_DIR / "sentiment_results.csv"

# ==================================================
# 2. DESIGN SYSTEM — SOCIALPULSE AI (DARK NEO-GLASS)
# ==================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@500;600;700&display=swap');

:root {
    --bg-deep:    #0B132B;
    --bg-surface: #1C2541;
    --bg-mid:     #3A506B;
    --cyan:       #5BC0DE;
    --sand:       #F4D6B0;
    --amber:      #D97706;
    --bg:         #070B18;
    --glass:      rgba(28, 37, 65, 0.55);
    --glass-hi:   rgba(58, 80, 107, 0.35);
    --border:     rgba(91, 192, 222, 0.14);
    --border-hi:  rgba(91, 192, 222, 0.38);
    --text:       #F4F7FC;
    --muted:      #8FA3C0;
    --green:      #34D399;
    --red:        #FB7185;
    --orange:     #F4D6B0;
    --blue:       #5BC0DE;
    --purple:     #7C6CF8;
}

.stApp {
    background:
        radial-gradient(900px 500px at 12% -5%, rgba(91, 192, 222, 0.16), transparent 60%),
        radial-gradient(800px 480px at 95% 5%, rgba(124, 108, 248, 0.14), transparent 55%),
        radial-gradient(700px 500px at 50% 110%, rgba(217, 119, 6, 0.08), transparent 60%),
        var(--bg);
    color: var(--text);
    font-family: 'Plus Jakarta Sans', sans-serif;
}
html, body, [class*="css"] { font-family: 'Plus Jakarta Sans', sans-serif; -webkit-font-smoothing: antialiased; }
.block-container { max-width: 1450px; padding: 2.2rem 2.8rem 2rem; }
#MainMenu, footer, .stDeployButton { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }

/* SIDEBAR */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0B132B 0%, #070B18 100%);
    border-right: 1px solid rgba(91, 192, 222, 0.10);
}
section[data-testid="stSidebar"] > div { padding: 1.6rem 1.1rem; }
section[data-testid="stSidebar"] * { color: var(--muted); }
.sidebar-brand { padding: 14px 12px 22px; margin-bottom: 22px; border-bottom: 1px solid rgba(91, 192, 222, 0.12); }
.sidebar-brand h2 { color: #FFFFFF; font-family: 'Space Grotesk', sans-serif; font-size: 22px; font-weight: 700; letter-spacing: -0.8px; margin: 0; }
.sidebar-brand h2::before {
    content: ""; display: inline-block; width: 8px; height: 22px; margin-right: 10px;
    vertical-align: -3px; border-radius: 6px;
    background: linear-gradient(180deg, var(--cyan), var(--purple));
    box-shadow: 0 0 16px rgba(91, 192, 222, 0.65);
}
.sidebar-brand p { color: var(--muted); font-size: 9.5px; font-weight: 700; letter-spacing: 1.6px; margin: 8px 0 0 18px; }
section[data-testid="stSidebar"] [role="radiogroup"] { gap: 8px; width: 100%; }
section[data-testid="stSidebar"] [role="radiogroup"] label {
    width: 100%; margin: 0; padding: 12px 14px; border-radius: 999px;
    border: 1px solid transparent; transition: all .22s ease;
}
section[data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-child { display: none; }
section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(91, 192, 222, 0.08); border-color: rgba(91, 192, 222, 0.25); transform: translateX(3px);
}
section[data-testid="stSidebar"] label:has(input:checked) {
    background: linear-gradient(100deg, rgba(91, 192, 222, 0.22), rgba(124, 108, 248, 0.20));
    border-color: rgba(91, 192, 222, 0.45);
    box-shadow: 0 0 24px rgba(91, 192, 222, 0.22);
}
section[data-testid="stSidebar"] label:has(input:checked) * { color: #FFFFFF; font-weight: 700; }
section[data-testid="stSidebar"] label:has(input:focus-visible) { outline: 2px solid var(--cyan); }

/* HEADINGS */
.page-eyebrow { display: block; color: var(--cyan); font-size: 10px; font-weight: 800; letter-spacing: 2px; text-transform: uppercase; margin-bottom: 10px; }
.page-heading { color: #FFFFFF; font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700; letter-spacing: -1.4px; line-height: 1.15; text-shadow: 0 0 30px rgba(91, 192, 222, 0.18); }
.page-subtitle { color: var(--muted); font-size: 14px; line-height: 1.7; margin: 8px 0 28px; }
.section-heading { color: #FFFFFF; font-family: 'Space Grotesk', sans-serif; font-size: 19px; font-weight: 700; letter-spacing: -0.4px; margin-top: 18px; }
.section-subtitle { color: var(--muted); font-size: 12px; margin: 5px 0 15px; }

/* KPI CARDS */
.metric-card {
    position: relative; overflow: hidden;
    background: linear-gradient(155deg, rgba(28, 37, 65, 0.85) 0%, rgba(11, 19, 43, 0.92) 100%);
    border: 1px solid var(--border); border-radius: 20px;
    padding: 22px; min-height: 150px; margin-bottom: 12px;
    backdrop-filter: blur(14px);
    box-shadow: 0 8px 30px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.05);
    transition: transform .22s ease, box-shadow .22s ease, border-color .22s ease;
}
.metric-card::before {
    content: ""; position: absolute; top: 0; left: 0; width: 100%; height: 3px;
    background: linear-gradient(90deg, var(--accent), transparent);
    box-shadow: 0 0 18px var(--accent);
}
.metric-card::after {
    content: ""; position: absolute; right: -40px; top: -40px;
    width: 130px; height: 130px; border-radius: 50%;
    background: radial-gradient(circle, color-mix(in srgb, var(--accent) 35%, transparent), transparent 70%);
    opacity: 0.55; pointer-events: none;
}
.metric-card:hover {
    transform: translateY(-4px); border-color: var(--border-hi);
    box-shadow: 0 14px 42px rgba(0, 0, 0, 0.55), 0 0 26px color-mix(in srgb, var(--accent) 28%, transparent);
}
.metric-label { color: var(--muted); font-size: 10px; font-weight: 800; letter-spacing: 1.3px; line-height: 1.5; position: relative; z-index: 1; }
.metric-value {
    color: #FFFFFF; font-family: 'Space Grotesk', sans-serif; font-size: 36px; font-weight: 700;
    line-height: 1.35; font-variant-numeric: tabular-nums; position: relative; z-index: 1;
    text-shadow: 0 0 22px color-mix(in srgb, var(--accent) 45%, transparent);
}
.metric-caption { color: var(--muted); font-size: 11px; line-height: 1.5; position: relative; z-index: 1; }

/* PANELS */
.custom-panel {
    background: linear-gradient(160deg, rgba(28, 37, 65, 0.75), rgba(11, 19, 43, 0.85));
    border: 1px solid var(--border); border-radius: 20px; padding: 24px;
    backdrop-filter: blur(12px);
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.40), inset 0 1px 0 rgba(255, 255, 255, 0.04);
}
.summary-panel {
    background:
        radial-gradient(520px 220px at 0% 0%, rgba(91, 192, 222, 0.22), transparent 65%),
        radial-gradient(420px 200px at 100% 100%, rgba(124, 108, 248, 0.18), transparent 65%),
        linear-gradient(135deg, #1C2541 0%, #0B132B 100%);
    border: 1px solid rgba(91, 192, 222, 0.25); border-radius: 20px;
    color: #E8F0FA; font-size: 15px; line-height: 1.9; padding: 28px 32px;
    box-shadow: 0 12px 40px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255, 255, 255, 0.06);
}

/* EXPANDERS */
div[data-testid="stExpander"] { margin-bottom: 12px; }
div[data-testid="stExpander"] details {
    background: linear-gradient(160deg, rgba(28, 37, 65, 0.70), rgba(11, 19, 43, 0.85));
    border: 1px solid var(--border); border-radius: 16px; overflow: hidden;
    backdrop-filter: blur(12px); box-shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
    transition: border-color .22s ease, box-shadow .22s ease;
}
div[data-testid="stExpander"] details:hover {
    border-color: var(--border-hi);
    box-shadow: 0 10px 32px rgba(0, 0, 0, 0.45), 0 0 22px rgba(91, 192, 222, 0.15);
}
div[data-testid="stExpander"] summary {
    padding: 17px 20px; font-weight: 700; font-size: 13.5px; color: var(--text);
    transition: color .18s ease, background .18s ease;
}
div[data-testid="stExpander"] summary:hover { color: var(--cyan); background: rgba(91, 192, 222, 0.06); }

/* CONTAINERS & FORMS */
div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: var(--border); border-radius: 16px;
    background: rgba(28, 37, 65, 0.40); backdrop-filter: blur(8px);
}
[data-testid="stForm"] {
    background: linear-gradient(160deg, rgba(28, 37, 65, 0.75), rgba(11, 19, 43, 0.85));
    border: 1px solid rgba(91, 192, 222, 0.20); border-radius: 18px; padding: 24px;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.38);
}

/* EVIDENCE */
.evidence-box {
    background: rgba(28, 37, 65, 0.55); border: 1px solid var(--border);
    border-left: 3px solid var(--cyan); border-radius: 12px;
    padding: 14px 17px; margin: 10px 0;
    transition: background .18s ease, border-color .18s ease;
}
.evidence-box:hover { background: rgba(91, 192, 222, 0.10); border-color: var(--border-hi); }
.evidence-reference { color: var(--cyan); font-size: 10px; font-weight: 800; letter-spacing: .6px; margin-bottom: 6px; }
.evidence-text { color: #C9D6E8; font-size: 13px; line-height: 1.7; }

/* STATUS BADGES */
.status-label { display: inline-block; padding: 5px 12px; border-radius: 20px; font-size: 10px; font-weight: 800; letter-spacing: .5px; }
.status-approved { background: rgba(52, 211, 153, 0.16); color: #34D399; box-shadow: inset 0 0 0 1px rgba(52, 211, 153, 0.35), 0 0 14px rgba(52, 211, 153, 0.15); }
.status-rejected { background: rgba(251, 113, 133, 0.16); color: #FB7185; box-shadow: inset 0 0 0 1px rgba(251, 113, 133, 0.35), 0 0 14px rgba(251, 113, 133, 0.15); }
.status-edited { background: rgba(124, 108, 248, 0.18); color: #A79BFF; box-shadow: inset 0 0 0 1px rgba(124, 108, 248, 0.38), 0 0 14px rgba(124, 108, 248, 0.15); }
.status-pending { background: rgba(244, 214, 176, 0.16); color: #F4D6B0; box-shadow: inset 0 0 0 1px rgba(244, 214, 176, 0.35), 0 0 14px rgba(244, 214, 176, 0.15); }

/* REVIEW NOTICE */
.review-notice {
    background: linear-gradient(100deg, rgba(91, 192, 222, 0.12), rgba(124, 108, 248, 0.12));
    border: 1px solid rgba(91, 192, 222, 0.28); border-left: 4px solid var(--cyan);
    border-radius: 14px; padding: 16px 20px; margin: 8px 0 22px;
    color: #BFE6F2; font-size: 13px; line-height: 1.8;
    box-shadow: 0 4px 18px rgba(91, 192, 222, 0.10);
}

/* BUTTONS */
.stFormSubmitButton button {
    background: linear-gradient(110deg, #5BC0DE 0%, #7C6CF8 100%);
    color: #FFFFFF; border: none; border-radius: 12px; min-height: 44px;
    font-weight: 700; padding: 0 24px;
    box-shadow: 0 6px 22px rgba(91, 192, 222, 0.35), 0 0 0 1px rgba(255, 255, 255, 0.08) inset;
    transition: all .22s ease;
}
.stFormSubmitButton button:hover {
    background: linear-gradient(110deg, #4AAFD0 0%, #6A5AE8 100%);
    box-shadow: 0 10px 30px rgba(91, 192, 222, 0.50); transform: translateY(-2px);
}
.stFormSubmitButton button:active { transform: translateY(0); }
.stFormSubmitButton button * { color: #FFFFFF; }

/* INPUTS */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div {
    background: rgba(11, 19, 43, 0.75) !important; color: var(--text) !important;
    border-radius: 12px; border: 1px solid var(--border) !important;
    transition: border-color .18s ease, box-shadow .18s ease;
}
.stTextInput input:focus, .stTextArea textarea:focus,
.stSelectbox div[data-baseweb="select"] > div:focus-within {
    border-color: var(--cyan) !important;
    box-shadow: 0 0 0 3px rgba(91, 192, 222, 0.18) !important;
}
.stSelectbox div[data-baseweb="select"] span { color: var(--text) !important; }

/* CHARTS (transparent, intégré à la carte) */
div[data-testid="stVegaLiteChart"],
div[data-testid="stVegaLiteChart"] > div,
div[data-testid="stVegaLiteChart"] canvas,
div[data-testid="stVegaLiteChart"] svg {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
}
div[data-testid="stVegaLiteChart"] { padding: 0 !important; }
div[data-testid="stVerticalBlockBorderWrapper"]:has(div[data-testid="stVegaLiteChart"]) {
    background: linear-gradient(160deg, rgba(28, 37, 65, 0.70), rgba(11, 19, 43, 0.85));
    border: 1px solid rgba(91, 192, 222, 0.18) !important;
    border-radius: 18px !important;
    padding: 14px !important;
    box-shadow: 0 8px 28px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.04);
    backdrop-filter: blur(12px);
}

/* METRICS */
div[data-testid="stMetric"] {
    background: linear-gradient(160deg, rgba(28, 37, 65, 0.70), rgba(11, 19, 43, 0.85));
    border: 1px solid var(--border); border-radius: 14px; padding: 14px 16px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.32);
    transition: box-shadow .2s ease, transform .2s ease, border-color .2s ease;
}
div[data-testid="stMetric"]:hover {
    border-color: var(--border-hi);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.42), 0 0 20px rgba(91, 192, 222, 0.15);
    transform: translateY(-2px);
}
div[data-testid="stMetricLabel"] { color: var(--muted); font-size: 11px; font-weight: 700; }
div[data-testid="stMetricValue"] { color: #FFFFFF; font-family: 'Space Grotesk', sans-serif; font-weight: 700; text-shadow: 0 0 18px rgba(91, 192, 222, 0.25); }

/* ALERTS */
div[data-testid="stAlert"] { background: rgba(28, 37, 65, 0.75); border: 1px solid var(--border); border-radius: 14px; color: var(--text); }

/* FOOTER & HR */
hr { border-color: rgba(91, 192, 222, 0.12); margin: 28px 0; }
.dashboard-footer { text-align: center; color: var(--muted); font-size: 10px; font-weight: 700; letter-spacing: 1.4px; padding: 22px 0; }

/* SCROLLBAR */
::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(91, 192, 222, 0.30); border-radius: 10px; border: 2px solid var(--bg); }
::-webkit-scrollbar-thumb:hover { background: rgba(91, 192, 222, 0.55); }

/* RESPONSIVE */
@media (max-width: 900px) {
    .block-container { padding: 2rem 1.5rem; }
    .page-heading { font-size: 30px; }
    .metric-card { padding: 18px; }
    .metric-value { font-size: 30px; }
}
@media (max-width: 600px) {
    .block-container { padding: 1.5rem .8rem 1rem; }
    .page-heading { font-size: 26px; letter-spacing: -.7px; }
    .page-subtitle { font-size: 12px; margin-bottom: 20px; }
    .section-heading { font-size: 16px; }
    .metric-card { min-height: 120px; padding: 16px; }
    .metric-value { font-size: 26px; }
    .custom-panel { padding: 18px; }
    .summary-panel { font-size: 13px; padding: 20px; }
    .stFormSubmitButton button { width: 100%; }
    [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
    [data-testid="stColumn"] { min-width: min(100%, 145px) !important; }
}
@media (prefers-reduced-motion: reduce) {
    * { transition: none !important; animation: none !important; }
}
</style>""", unsafe_allow_html=True)

# ==================================================
# 3. LOAD DATA
# ==================================================
if not AGENT_PATH.exists():
    st.error("Agent results file not found.")
    st.stop()

with open(AGENT_PATH, "r", encoding="utf-8") as file:
    agent_data = json.load(file)

def load_decisions():
    if DECISIONS_PATH.exists():
        with open(DECISIONS_PATH, "r", encoding="utf-8") as file:
            return json.load(file)
    return {}

human_decisions = load_decisions()

def get_feedback_count():
    if not COMMENTS_PATH.exists():
        return None
    with open(COMMENTS_PATH, "r", encoding="utf-8-sig") as file:
        return sum(1 for _ in csv.DictReader(file))

def get_sentiment_distribution():
    if not SENTIMENT_PATH.exists():
        return None
    with open(SENTIMENT_PATH, "r", encoding="utf-8-sig") as file:
        rows = list(csv.DictReader(file))
    if not rows:
        return None
    possible_columns = ["sentiment", "predicted_sentiment", "label", "prediction"]
    column_names = rows[0].keys()
    sentiment_column = next((c for c in possible_columns if c in column_names), None)
    if sentiment_column is None:
        return None
    return Counter(row[sentiment_column].strip().lower() for row in rows if row.get(sentiment_column))

# ==================================================
# 4. SAVE HUMAN DECISIONS
# ==================================================
def save_decision(recommendation_id, decision, comment, edited_action):
    human_decisions[recommendation_id] = {
        "decision": decision,
        "review_comment": comment,
        "edited_action": edited_action if decision == "edited" else None,
        "reviewed_at": datetime.now(timezone.utc).isoformat()
    }
    with open(DECISIONS_PATH, "w", encoding="utf-8") as file:
        json.dump(human_decisions, file, ensure_ascii=False, indent=4)

# ==================================================
# 5. SHARED UI FUNCTIONS
# ==================================================
def bar_panel(data, horizontal=False):
    colors = {
        "Positive": "#34D399", "Neutral": "#8FA3C0", "Negative": "#FB7185",
        "Approved": "#34D399", "Rejected": "#FB7185",
        "Edited": "#7C6CF8", "Pending": "#D97706"
    }
    values = [{"name": k, "count": v} for k, v in data.items()]
    max_val = max([v for v in data.values()] + [1])

    base_config = {
        "background": "transparent",
        "view": {"stroke": None},
        "axis": {
            "labelFont": "Plus Jakarta Sans",
            "labelFontSize": 11,
            "labelColor": "#8FA3C0",
            "titleColor": "#8FA3C0",
            "domainColor": "rgba(91,192,222,0.15)",
            "tickColor": "rgba(91,192,222,0.15)",
            "gridColor": "rgba(91,192,222,0.08)",
            "gridDash": [3, 3],
        },
        "style": {"cell": {"stroke": None}},
    }

    name_axis = {
        "field": "name", "type": "nominal", "title": None, "sort": None,
        "axis": {"labelAngle": 0, "labelPadding": 10}
    }
    count_axis = {
        "field": "count", "type": "quantitative", "title": None,
        "scale": {"domain": [0, max_val * 1.15]},
        "axis": {"tickMinStep": 1, "format": "d"}
    }

    with st.container(border=True):
        st.vega_lite_chart({
            "data": {"values": values},
            "height": 260,
            "config": base_config,
            "layer": [
                {
                    "mark": {
                        "type": "bar",
                        "cornerRadiusEnd": 8,
                        "cornerRadius": 8,
                        "size": 34 if not horizontal else 22,
                        "opacity": 0.92
                    },
                    "encoding": {
                        "x": count_axis if horizontal else name_axis,
                        "y": name_axis if horizontal else count_axis,
                        "color": {
                            "field": "name", "legend": None,
                            "scale": {
                                "domain": list(data),
                                "range": [colors.get(k, "#5BC0DE") for k in data]
                            }
                        },
                        "tooltip": [{"field": "name"}, {"field": "count"}]
                    }
                },
                {
                    "mark": {
                        "type": "text",
                        "align": "left" if horizontal else "center",
                        "baseline": "middle" if horizontal else "bottom",
                        "dx": 8 if horizontal else 0,
                        "dy": 0 if horizontal else -8,
                        "font": "Space Grotesk",
                        "fontWeight": 700,
                        "fontSize": 12,
                        "color": "#F4F7FC"
                    },
                    "encoding": {
                        "x": count_axis if horizontal else name_axis,
                        "y": name_axis if horizontal else count_axis,
                        "text": {"field": "count", "type": "quantitative", "format": "d"}
                    }
                }
            ]
        }, use_container_width=True)

def page_header(eyebrow, title, subtitle):
    for css, text in (("page-eyebrow", eyebrow), ("page-heading", title), ("page-subtitle", subtitle)):
        st.markdown(f'<div class="{css}">{escape(str(text))}</div>', unsafe_allow_html=True)

def section_header(title, subtitle=None):
    st.markdown(f'<div class="section-heading">{escape(str(title))}</div>', unsafe_allow_html=True)
    if subtitle:
        st.markdown(f'<div class="section-subtitle">{escape(str(subtitle))}</div>', unsafe_allow_html=True)

def metric_card(title, value, caption="", accent="#5BC0DE"):
    st.markdown(
        f'<div class="metric-card" style="--accent:{accent}">'
        f'<div class="metric-label">{escape(str(title))}</div>'
        f'<div class="metric-value">{escape(str(value))}</div>'
        f'<div class="metric-caption">{escape(str(caption))}</div></div>',
        unsafe_allow_html=True)

def status_label(status):
    status = status.lower()
    css_class = {"approved": "status-approved", "rejected": "status-rejected",
                 "edited": "status-edited", "pending": "status-pending"}.get(status, "status-pending")
    st.markdown(f'<span class="status-label {css_class}">{escape(status.upper())}</span>', unsafe_allow_html=True)

def show_evidence(evidence):
    for item in evidence:
        st.markdown(
            f'<div class="evidence-box">'
            f'<div class="evidence-reference">{escape(str(item["comment_id"]))}</div>'
            f'<div class="evidence-text">{escape(str(item["comment_text"]))}</div></div>',
            unsafe_allow_html=True)

# ==================================================
# 6. SIDEBAR NAVIGATION
# ==================================================
with st.sidebar:
    st.markdown("""<div class="sidebar-brand"><h2>SocialPulse AI</h2>
<p>CUSTOMER INTELLIGENCE PLATFORM</p></div>""", unsafe_allow_html=True)
    st.markdown("WORKSPACE")
    selected_page = st.radio(
        "Navigation",
        ["Overview", "Customer Insights", "Business Opportunities", "AI Recommendations", "Human Review"],
        label_visibility="collapsed",
        format_func=lambda p: {
            "Overview": ":material/dashboard:",
            "Customer Insights": ":material/insights:",
            "Business Opportunities": ":material/lightbulb:",
            "AI Recommendations": ":material/auto_awesome:",
            "Human Review": ":material/fact_check:"
        }[p] + "  " + p)
    st.markdown("---")
    st.markdown("AI-powered feedback analysis")
    st.caption("Human oversight required")

# ==================================================
# 7. CALCULATE REVIEW STATISTICS
# ==================================================
recommendations = agent_data.get("recommendations", [])
total = len(recommendations)

def count_status(status):
    return sum(1 for rec in recommendations
               if human_decisions.get(rec["recommendation_id"], {}).get("decision") == status)

approved = count_status("approved")
rejected = count_status("rejected")
edited = count_status("edited")
pending = total - approved - rejected - edited

# ==================================================
# 8. OVERVIEW PAGE
# ==================================================
if selected_page == "Overview":
    page_header("WORKSPACE / OVERVIEW", "Customer Intelligence",
                "A strategic overview of customer feedback, insights and AI recommendations.")
    feedback_count = get_feedback_count()
    sentiment_data = get_sentiment_distribution()

    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    with kpi1:
        metric_card("TOTAL FEEDBACK", feedback_count if feedback_count is not None else "N/A",
                    "Analyzed customer comments", "#5BC0DE")
    with kpi2:
        metric_card("AI INSIGHTS", len(agent_data.get("key_insights", [])),
                    "Identified customer patterns", "#34D399")
    with kpi3:
        metric_card("BUSINESS OPPORTUNITIES", len(agent_data.get("opportunities", [])),
                    "Potential growth areas", "#D97706")
    with kpi4:
        metric_card("AI RECOMMENDATIONS", total, "Actions proposed by the agent", "#7C6CF8")

    st.markdown("---")
    section_header("Executive Summary", "The main findings extracted from customer feedback.")
    st.markdown(f'<div class="custom-panel summary-panel">{escape(str(agent_data["executive_summary"]))}</div>',
                unsafe_allow_html=True)

    left, right = st.columns([1.1, 0.9])
    with left:
        section_header("Customer Sentiment", "Distribution of the analyzed feedback.")
        if sentiment_data:
            sentiment_names = {"positive": "Positive", "negative": "Negative", "neutral": "Neutral"}
            chart_data = {sentiment_names.get(key, key.title()): value for key, value in sentiment_data.items()}
            bar_panel(chart_data)
            sentiment_total = sum(sentiment_data.values())
            if sentiment_total:
                cols = st.columns(3)
                for index, sentiment in enumerate(["positive", "neutral", "negative"]):
                    value = sentiment_data.get(sentiment, 0)
                    percentage = value / sentiment_total * 100
                    cols[index].metric(sentiment.title(), f"{percentage:.1f}%")
        else:
            st.info("Sentiment distribution is not available. Check sentiment_results.csv and its sentiment column.")
    with right:
        section_header("Recommendation Status", "Current founder review progress.")
        review_data = {"Approved": approved, "Rejected": rejected, "Edited": edited, "Pending": pending}
        bar_panel(review_data, horizontal=True)
        st.metric("Reviewed Recommendations", approved + rejected + edited, f"Out of {total}")

    st.markdown("---")
    section_header("Priority Insights", "A selection of the most relevant AI-generated findings.")
    for insight in agent_data.get("key_insights", [])[:3]:
        with st.expander(insight["title"]):
            st.write(insight["observation"])
            with st.container(border=True):
                st.markdown("**Business Impact**")
                st.write(insight["business_impact"])

# ==================================================
# 9. CUSTOMER INSIGHTS PAGE
# ==================================================
elif selected_page == "Customer Insights":
    page_header("ANALYTICS / CUSTOMER INSIGHTS", "Customer Insights",
                "Explore customer observations, interpretations and supporting evidence.")
    insights = agent_data.get("key_insights", [])
    insight_col1, insight_col2 = st.columns(2)
    with insight_col1:
        metric_card("TOTAL INSIGHTS", len(insights), "Identified customer patterns", "#5BC0DE")
    with insight_col2:
        metric_card("INSIGHTS WITH EVIDENCE", sum(1 for item in insights if item.get("evidence")),
                    "Supported by customer comments", "#34D399")
    for index, insight in enumerate(insights, start=1):
        with st.expander(f'{index:02d}  |  {insight["title"]}', expanded=(index == 1)):
            with st.container(border=True):
                st.markdown("**Observation**")
                st.write(insight["observation"])
            with st.container(border=True):
                st.markdown("**Interpretation**")
                st.write(insight["interpretation"])
            with st.container(border=True):
                st.markdown("**Business Impact**")
                st.write(insight["business_impact"])
            with st.container(border=True):
                st.markdown("**Confidence**")
                st.write(insight["confidence"].upper())
            st.markdown("**Supporting Evidence**")
            show_evidence(insight.get("evidence", []))

# ==================================================
# 10. BUSINESS OPPORTUNITIES PAGE
# ==================================================
elif selected_page == "Business Opportunities":
    page_header("STRATEGY / OPPORTUNITIES", "Business Opportunities",
                "Explore potential growth opportunities identified from customer feedback.")
    opportunities = agent_data.get("opportunities", [])
    metric_card("POTENTIAL OPPORTUNITIES", len(opportunities),
                "Growth areas identified by the AI agent", "#D97706")
    for index, opportunity in enumerate(opportunities, start=1):
        with st.container(border=True):
            st.markdown(f"**{index:02d}  |  {opportunity['title']}**")
            st.write(opportunity["description"])
            st.markdown("**Supporting Comment References**")
            references = opportunity.get("supporting_evidence", [])
            st.write(", ".join(references) if references else "No references available.")

# ==================================================
# 11. AI RECOMMENDATIONS PAGE
# ==================================================
elif selected_page == "AI Recommendations":
    page_header("AI AGENT / RECOMMENDATIONS", "AI Recommendations",
                "Review the actions proposed by the AI agent before making business decisions.")
    st.markdown("""<div class="review-notice">
These recommendations are AI-generated suggestions.
They are not executed automatically and require founder evaluation.
</div>""", unsafe_allow_html=True)
    for rec in recommendations:
        recommendation_id = rec["recommendation_id"]
        current_review = human_decisions.get(recommendation_id, {})
        current_status = current_review.get("decision", "pending")
        with st.expander(f'{recommendation_id}  |  {rec["title"]}  |  {current_status.title()}'):
            with st.container(border=True):
                st.markdown("**Proposed Action**")
                st.write(rec["action"])
            with st.container(border=True):
                st.markdown("**Reasoning**")
                st.write(rec["reason"])
            with st.container(border=True):
                st.markdown("**Priority**")
                st.write(rec["priority"].upper())
            with st.container(border=True):
                st.markdown("**Expected Benefit**")
                st.write(rec["expected_benefit"])
            st.markdown("**Founder Review Status**")
            status_label(current_status)

# ==================================================
# 12. HUMAN REVIEW PAGE
# ==================================================
elif selected_page == "Human Review":
    page_header("GOVERNANCE / HUMAN OVERSIGHT", "Human Review Center",
                "Evaluate, approve, reject or modify AI-generated recommendations.")
    st.markdown("""<div class="review-notice">
<strong>Human oversight is mandatory.</strong><br>
Every recommendation requires a founder decision.
No commercial action is performed automatically.
</div>""", unsafe_allow_html=True)

    review_col1, review_col2, review_col3, review_col4, review_col5 = st.columns(5)
    with review_col1:
        metric_card("TOTAL", total, "All recommendations", "#5BC0DE")
    with review_col2:
        metric_card("APPROVED", approved, "Accepted actions", "#34D399")
    with review_col3:
        metric_card("REJECTED", rejected, "Declined actions", "#FB7185")
    with review_col4:
        metric_card("EDITED", edited, "Modified actions", "#7C6CF8")
    with review_col5:
        metric_card("PENDING", pending, "Awaiting review", "#D97706")

    st.markdown("---")
    section_header("Review Recommendations",
                   "Open a recommendation to inspect and record your decision.")
    for rec in recommendations:
        recommendation_id = rec["recommendation_id"]
        current_review = human_decisions.get(recommendation_id, {})
        current_decision = current_review.get("decision", "pending")

        status_label(current_decision)
        with st.expander(f'{recommendation_id}  |  {rec["title"]}'):
            with st.container(border=True):
                st.markdown("**AI Proposed Action**")
                st.write(rec["action"])
            with st.container(border=True):
                st.markdown("**Reasoning**")
                st.write(rec["reason"])
            with st.container(border=True):
                st.markdown("**Priority**")
                st.write(rec["priority"].upper())
            with st.container(border=True):
                st.markdown("**Expected Benefit**")
                st.write(rec["expected_benefit"])
            if current_review:
                st.markdown("---")
                st.markdown("**Previous Human Review**")
                status_label(current_decision)
                if current_review.get("review_comment"):
                    st.write(current_review["review_comment"])
                if current_review.get("edited_action"):
                    st.markdown("**Founder Modified Action**")
                    st.info(current_review["edited_action"], icon=None)
            st.markdown("---")
            st.markdown("**Record Founder Decision**")
            with st.form(key=f"review_form_{recommendation_id}"):
                decision = st.selectbox(
                    "Decision",
                    options=["pending", "approved", "rejected", "edited"],
                    index=["pending", "approved", "rejected", "edited"].index(current_decision),
                    key=f"decision_{recommendation_id}")
                review_comment = st.text_area(
                    "Review Comment",
                    value=current_review.get("review_comment", ""),
                    key=f"comment_{recommendation_id}")
                edited_action = st.text_area(
                    "Modified Action (required if Edited)",
                    value=(current_review.get("edited_action") or rec["action"]),
                    key=f"action_{recommendation_id}")
                submitted = st.form_submit_button("Save Decision")
                if submitted:
                    if decision == "edited" and not edited_action.strip():
                        st.error("Please provide a modified action.")
                    else:
                        save_decision(recommendation_id, decision, review_comment,
                                      edited_action.strip())
                        st.success("Human review saved successfully.")
                        st.rerun()

# ==================================================
# 13. FOOTER
# ==================================================
st.markdown("---")
st.markdown("""<div class="dashboard-footer">
SOCIALPULSE AI &nbsp; | &nbsp; CUSTOMER FEEDBACK INTELLIGENCE
</div>""", unsafe_allow_html=True)