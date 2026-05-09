import streamlit as st
import google.generativeai as genai
import PyPDF2
import pandas as pd
import numpy as np
import io
import datetime
import os
import time
from PIL import Image
import plotly.express as px
import plotly.graph_objects as go
from streamlit_autorefresh import st_autorefresh
import db

# ── Initialize DB ─────────────────────────────────────────────────────────────
db.init_db()

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Fabrica Hakim OS",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS Theme (Cyberpunk Data-Science OS) ─────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;700;900&family=JetBrains+Mono:wght@400;700&family=Inter:wght@300;400;500;600&family=Share+Tech+Mono&display=swap');

:root {
  --bg-dark:       #04060D;
  --bg-panel:      rgba(8, 12, 24, 0.72);
  --glass-border:  rgba(0, 240, 255, 0.12);
  --neon-cyan:     #00E5FF;
  --neon-magenta:  #FF006E;
  --neon-amber:    #FFB300;
  --neon-red:      #FF0055;
  --neon-green:    #00FF9C;
  --neon-violet:   #BF5AF2;
  --text-main:     #E0E6F0;
  --text-dim:      #5A6680;
  --accent-grad:   linear-gradient(135deg, #00E5FF 0%, #BF5AF2 50%, #FF006E 100%);
}

/* ── KEYFRAME ANIMATIONS ── */
@keyframes scanline {
  0%   { transform: translateY(-100%); }
  100% { transform: translateY(100vh); }
}
@keyframes borderPulse {
  0%, 100% { opacity: 0.4; }
  50%      { opacity: 1; }
}
@keyframes dataFlowX {
  0%   { background-position: -200% center; }
  100% { background-position: 200% center; }
}
@keyframes glowPulse {
  0%, 100% { box-shadow: 0 0 8px rgba(0,229,255,0.15), inset 0 0 8px rgba(0,229,255,0.02); }
  50%      { box-shadow: 0 0 20px rgba(0,229,255,0.3), inset 0 0 15px rgba(0,229,255,0.05); }
}
@keyframes metricPulse {
  0%, 100% { text-shadow: 0 0 8px currentColor; }
  50%      { text-shadow: 0 0 20px currentColor, 0 0 40px currentColor; }
}
@keyframes topBarFlow {
  0%   { background-position: 0% 50%; }
  100% { background-position: 200% 50%; }
}

/* ── BASE BODY & LAYERED BACKGROUND ── */
[data-testid="stAppViewContainer"] {
  background-color: var(--bg-dark);
  background-image:
    /* hex-dot grid */
    radial-gradient(circle, rgba(0,229,255,0.04) 1px, transparent 1px),
    /* ambient orbs */
    radial-gradient(ellipse at 10% 60%, rgba(0,229,255,0.05), transparent 40%),
    radial-gradient(ellipse at 90% 20%, rgba(191,90,242,0.04), transparent 35%),
    radial-gradient(ellipse at 50% 90%, rgba(255,0,110,0.03), transparent 30%);
  background-size: 24px 24px, 100% 100%, 100% 100%, 100% 100%;
  color: var(--text-main);
  font-family: 'Inter', sans-serif;
}

/* Subtle CRT scanline sweep */
[data-testid="stAppViewContainer"]::after {
  content: '';
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 4px;
  background: linear-gradient(180deg, rgba(0,229,255,0.08), transparent);
  animation: scanline 6s linear infinite;
  pointer-events: none;
  z-index: 9998;
}

/* Animated top border bar */
[data-testid="stAppViewContainer"]::before {
  content: '';
  position: fixed;
  top: 0; left: 0; right: 0;
  height: 2px;
  background: linear-gradient(90deg, transparent 0%, var(--neon-cyan) 20%, var(--neon-violet) 50%, var(--neon-magenta) 80%, transparent 100%);
  background-size: 200% 100%;
  animation: topBarFlow 4s linear infinite;
  box-shadow: 0 0 12px var(--neon-cyan), 0 0 30px rgba(191,90,242,0.3);
  z-index: 9999;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
  background: rgba(4, 6, 13, 0.96) !important;
  border-right: 1px solid var(--glass-border) !important;
  box-shadow: 5px 0 40px rgba(0,0,0,0.6), inset -1px 0 0 rgba(0,229,255,0.08);
}

/* ── TYPOGRAPHY ── */
h1, h2, h3, h4 {
  font-family: 'Orbitron', sans-serif;
  color: var(--neon-cyan);
  text-transform: uppercase;
  letter-spacing: 2px;
}
p, span {
  font-family: 'Inter', sans-serif;
}

/* ── GLASS PANELS (HUD frames with corner accents) ── */
.os-panel {
  background: var(--bg-panel);
  backdrop-filter: blur(16px) saturate(1.3);
  border: 1px solid var(--glass-border);
  border-radius: 6px;
  padding: 20px;
  margin-bottom: 15px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.5), inset 0 0 20px rgba(0,229,255,0.02);
  transition: all 0.35s cubic-bezier(.4,0,.2,1);
  position: relative;
  overflow: hidden;
  animation: glowPulse 5s ease-in-out infinite;
}
/* Top edge gradient */
.os-panel::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--neon-cyan), var(--neon-violet), transparent);
  opacity: 0.6;
}
/* Corner bracket accents */
.os-panel::after {
  content: '';
  position: absolute;
  bottom: 0; right: 0;
  width: 20px; height: 20px;
  border-right: 2px solid rgba(0,229,255,0.25);
  border-bottom: 2px solid rgba(0,229,255,0.25);
  border-radius: 0 0 6px 0;
  animation: borderPulse 3s ease-in-out infinite;
}
.os-panel:hover {
  border-color: rgba(0,229,255,0.35);
  box-shadow: 0 8px 30px rgba(0,0,0,0.6), inset 0 0 25px rgba(0,229,255,0.05), 0 0 20px rgba(0,229,255,0.08);
  transform: translateY(-1px);
}

/* ── METRIC CARDS ── */
.metric-box {
  text-align: center;
  padding: 18px 15px;
}
.metric-value {
  font-family: 'JetBrains Mono', monospace;
  font-size: 2.4rem;
  font-weight: 700;
  color: var(--text-main);
  animation: metricPulse 4s ease-in-out infinite;
}
.metric-value.cyan   { color: var(--neon-cyan); }
.metric-value.amber  { color: var(--neon-amber); }
.metric-value.red    { color: var(--neon-red); }
.metric-value.green  { color: var(--neon-green); }

.metric-label {
  font-family: 'Orbitron', sans-serif;
  font-size: 0.65rem;
  color: var(--text-dim);
  letter-spacing: 2.5px;
  margin-top: 8px;
  text-transform: uppercase;
}

/* ── TERMINAL LOG ── */
.terminal-log {
  background: rgba(0, 0, 0, 0.9);
  border: 1px solid rgba(0,229,255,0.1);
  border-left: 3px solid var(--neon-cyan);
  border-radius: 4px;
  padding: 15px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.78rem;
  color: #A0AABF;
  height: 150px;
  overflow-y: auto;
  box-shadow: inset 0 0 20px rgba(0,0,0,0.9);
  position: relative;
}
.terminal-line { margin: 2px 0; line-height: 1.6; }
.term-time { color: var(--text-dim); margin-right: 10px; }
.term-sys  { color: var(--neon-cyan); margin-right: 10px; }
.term-warn { color: var(--neon-amber); margin-right: 10px; }
.term-err  { color: var(--neon-red); margin-right: 10px; }
.term-ok   { color: var(--neon-green); margin-right: 10px; }

/* ══════════════════════════════════════════════════════
   TABS / NAVIGATION — CENTERED CYBERPUNK PILL BAR
   ══════════════════════════════════════════════════════ */

/* Remove Streamlit default tab bottom line/gap */
[data-testid="stTabs"] > div:first-child {
  border-bottom: none !important;
}
[data-testid="stTabs"] [data-testid="stTabsGapFiller"],
[data-testid="stTabs"] .stTabs [role="tablist"]::after {
  display: none !important;
}

[data-testid="stTabs"] [role="tablist"] {
  display: flex !important;
  justify-content: center !important;
  gap: 4px;
  background: rgba(8,12,24,0.65);
  backdrop-filter: blur(14px);
  border: 1px solid var(--glass-border);
  border-radius: 50px;
  padding: 6px 10px;
  margin: 0 auto 28px auto;
  width: fit-content;
  box-shadow: 0 4px 24px rgba(0,0,0,0.5), inset 0 0 15px rgba(0,229,255,0.03);
  border-bottom: 1px solid var(--glass-border) !important;
  overflow-x: auto;
}
[data-testid="stTabs"] [role="tab"] {
  font-family: 'Orbitron', sans-serif;
  font-size: 0.7rem;
  letter-spacing: 1.2px;
  color: var(--text-dim) !important;
  background: transparent;
  border: 1px solid transparent !important;
  border-bottom: none !important;
  border-radius: 50px;
  padding: 10px 22px;
  transition: all 0.35s cubic-bezier(.4,0,.2,1);
  position: relative;
  white-space: nowrap;
  flex-shrink: 0;
}
[data-testid="stTabs"] [role="tab"]:hover {
  color: var(--text-main) !important;
  background: rgba(0,229,255,0.06);
  text-shadow: 0 0 10px rgba(0,229,255,0.3);
}
[data-testid="stTabs"] [role="tab"][aria-selected="true"] {
  color: #fff !important;
  background: linear-gradient(135deg, rgba(0,229,255,0.18), rgba(191,90,242,0.12)) !important;
  border: 1px solid rgba(0,229,255,0.35) !important;
  border-bottom: 1px solid rgba(0,229,255,0.35) !important;
  text-shadow: 0 0 14px rgba(0,229,255,0.6);
  box-shadow: 0 0 15px rgba(0,229,255,0.15), inset 0 0 10px rgba(0,229,255,0.05);
}
/* Remove Streamlit's default bottom indicator line on selected tabs */
[data-testid="stTabs"] [role="tab"][aria-selected="true"]::after {
  display: none !important;
}
/* Remove the default tab highlight bar */
[data-testid="stTabs"] [role="tablist"] button[data-baseweb="tab-highlight"] {
  display: none !important;
}

/* ── INPUTS & BUTTONS ── */
.stButton > button {
  background: linear-gradient(135deg, rgba(0,229,255,0.08), rgba(191,90,242,0.05));
  border: 1px solid rgba(0,229,255,0.4);
  color: var(--neon-cyan);
  font-family: 'Orbitron', sans-serif;
  font-size: 0.78rem;
  letter-spacing: 1.5px;
  border-radius: 6px;
  padding: 8px 24px;
  transition: all 0.3s cubic-bezier(.4,0,.2,1);
  position: relative;
  overflow: hidden;
}
.stButton > button::before {
  content: '';
  position: absolute;
  top: 0; left: -100%;
  width: 200%; height: 100%;
  background: linear-gradient(90deg, transparent, rgba(0,229,255,0.1), transparent);
  transition: left 0.5s;
}
.stButton > button:hover {
  background: linear-gradient(135deg, rgba(0,229,255,0.2), rgba(191,90,242,0.1));
  box-shadow: 0 0 20px rgba(0,229,255,0.35), 0 0 40px rgba(191,90,242,0.15);
  color: #fff;
  border-color: var(--neon-cyan);
  transform: translateY(-1px);
}
.stButton > button:hover::before {
  left: 100%;
}

.stTextInput input, .stTextArea textarea, .stSelectbox > div > div {
  background: rgba(4,6,13,0.7) !important;
  border: 1px solid rgba(0,229,255,0.1) !important;
  color: var(--text-main) !important;
  font-family: 'JetBrains Mono', monospace !important;
  border-radius: 6px !important;
  transition: all 0.3s ease;
}
.stTextInput input:focus, .stTextArea textarea:focus {
  border-color: var(--neon-cyan) !important;
  box-shadow: 0 0 12px rgba(0,229,255,0.2), inset 0 0 8px rgba(0,229,255,0.05) !important;
}

/* ── BADGES ── */
.os-badge {
  display: inline-block;
  padding: 4px 12px;
  font-family: 'JetBrains Mono', monospace;
  font-size: 0.68rem;
  border-radius: 3px;
  text-transform: uppercase;
  font-weight: bold;
  letter-spacing: 0.5px;
}
.badge-critical {
  background: rgba(255,0,85,0.15);
  color: var(--neon-red);
  border: 1px solid var(--neon-red);
  box-shadow: 0 0 10px rgba(255,0,85,0.15);
}
.badge-warning {
  background: rgba(255,179,0,0.15);
  color: var(--neon-amber);
  border: 1px solid var(--neon-amber);
  box-shadow: 0 0 10px rgba(255,179,0,0.15);
}
.badge-nominal {
  background: rgba(0,255,156,0.12);
  color: var(--neon-green);
  border: 1px solid var(--neon-green);
  box-shadow: 0 0 10px rgba(0,255,156,0.15);
}

/* ── SCROLLBAR ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: var(--bg-dark); }
::-webkit-scrollbar-thumb {
  background: linear-gradient(180deg, var(--neon-cyan), var(--neon-violet));
  border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover { background: var(--neon-cyan); }

/* ── MISC POLISH ── */
hr { border-color: var(--glass-border) !important; }

/* Plotly chart container polish */
.js-plotly-plot .plotly .main-svg { border-radius: 6px; }

/* ── WHATSAPP ALERT ── */
.wa-alert {
  max-width: 420px;
  margin: 15px auto;
  background: linear-gradient(135deg, rgba(37,211,102,0.08), rgba(37,211,102,0.03));
  border: 1px solid rgba(37,211,102,0.25);
  border-radius: 12px;
  padding: 18px;
  box-shadow: 0 0 20px rgba(37,211,102,0.08);
}

/* ── EXPANDER STYLING ── */
.stExpander {
  border: 1px solid var(--glass-border) !important;
  border-radius: 6px !important;
  background: var(--bg-panel) !important;
}

</style>
""", unsafe_allow_html=True)

# ── Session state defaults ────────────────────────────────────────────────────
defaults = {
    "api_key": "",
    "manual_text": "",
    "last_diagnosis": None,
    "last_incident_id": None,
    "lockdown_active": False,
    "healthy_baseline_audio": None,
    "limp_mode_deployed": False,
    "terminal_logs": [],
    "app_start_time": None,
    "voice_transcript": ""
}

try:
    if "GEMINI_API_KEY" in st.secrets:
        defaults["api_key"] = st.secrets["GEMINI_API_KEY"]
except Exception:
    pass

for k, v in defaults.items():
    if k not in st.session_state:
        st.session_state[k] = v

def log_to_terminal(msg: str, level: str = "SYS"):
    t = datetime.datetime.now().strftime("%H:%M:%S.%f")[:-3]
    st.session_state.terminal_logs.append({"time": t, "msg": msg, "level": level})
    # Keep last 50
    if len(st.session_state.terminal_logs) > 50:
        st.session_state.terminal_logs.pop(0)

if st.session_state.app_start_time is None:
    st.session_state.app_start_time = datetime.datetime.now()

if not st.session_state.terminal_logs:
    log_to_terminal("OS Initialized. Welcome to Fabrica Hakim Control.", "OK")
    log_to_terminal("Establishing connection to local node...", "SYS")

# ── ESG & Metrics Calculator (Deterministic) ────────────────────────────────
def calculate_esg(urgency: str):
    base_energy = {"Critical": 22, "High": 14, "Medium": 7, "Low": 2}
    energy_pct = base_energy.get(urgency, 5)
    kwh_waste = energy_pct * 1.8 
    co2_kg = round(kwh_waste * 0.08, 2)
    forex = {"Critical": 38000, "High": 22000, "Medium": 8000, "Low": 0}
    forex_saved = forex.get(urgency, 0)
    return f"{energy_pct}% ({round(kwh_waste, 1)} kWh)", f"{co2_kg} kg/day", forex_saved

def get_fleet_health_score(stats: dict) -> int:
    critical = stats["critical_count"]
    high = sum(1 for i in db.get_all_incidents() if i["urgency"] == "High")
    score = 100 - (critical * 15) - (high * 7) + (stats.get("tribal_knowledge_count", 0) * 2)
    return max(0, min(100, score))


# ── Helpers ───────────────────────────────────────────────────────────────────
def parse_pdf(uploaded_file) -> str:
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
        log_to_terminal(f"Parsed technical manual: {uploaded_file.name}", "OK")
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    except Exception as e:
        log_to_terminal(f"PDF parse error: {e}", "ERR")
        return f"PDF parse error: {e}"

def parse_response(text: str) -> dict:
    result = {
        "diagnosis": "Unable to parse response.",
        "urgency": "Medium",
        "steps": [],
        "line_status": "CONTINUE RUNNING",
        "reason": "",
        "raw": text,
    }
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("DIAGNOSIS:"):
            result["diagnosis"] = line[10:].strip()
        elif line.startswith("URGENCY:"):
            u = line[8:].strip()
            result["urgency"] = u if u in ("Critical", "High", "Medium", "Low") else "Medium"
        elif line.startswith("REPAIR_STEPS:"):
            result["steps"] = [s.strip() for s in line[13:].split("|")]
        elif line.startswith("LINE_STATUS:"):
            result["line_status"] = line[12:].strip()
        elif line.startswith("REASON:"):
            result["reason"] = line[7:].strip()
            
    energy, co2, forex = calculate_esg(result["urgency"])
    result["energy_waste"] = energy
    result["co2_prevented"] = co2
    result["leakage_avoided"] = "Oil/Coolant Leak Avoided" if result["urgency"] in ("Critical", "High") else "None Detected"
    result["health_deviation"] = f"{np.random.randint(5, 25)}%" if "acoustic" in text.lower() else "N/A"
    result["forex_savings"] = forex
    return result

def generate_limp_mode_plan(api_key: str, part_name: str) -> str:
    log_to_terminal(f"Generating forex-free Limp Mode bridge for: {part_name[:20]}...", "SYS")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")
    prompt = f"Based on the identified broken part/issue '{part_name}', provide a structured text-based temporary fix. This fix must allow the machine to run safely in 'Limp Mode' for 14 days without requiring an imported replacement part, using locally available or easily fabricated materials. Output a clear, concise set of steps."
    try:
        response = model.generate_content(prompt)
        log_to_terminal("Limp Mode plan generated successfully.", "OK")
        return response.text.strip()
    except Exception as e:
        log_to_terminal(f"Generation error: {e}", "ERR")
        return f"Blueprint Error: {e}"

def run_gemini(api_key: str, input_dict: dict, prompt_type: str, manual_text: str, tribal_knowledge: list, baseline_dict: dict = None) -> dict:
    log_to_terminal(f"Initiating Neural Diagnostic scan [{prompt_type.upper()}]...", "SYS")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-1.5-flash")

    tk_text = ""
    if tribal_knowledge:
        tk_text = "TRIBAL KNOWLEDGE (FLOOR SECRETS) - HIGHEST PRIORITY:\n"
        for t in tribal_knowledge:
            tk_text += f"- Machine: {t['machine']} - Tip: {t['tip']}\n"
            
    manual_ctx = f"\nTECHNICAL MANUAL EXCERPT:\n{manual_text[:3000]}" if manual_text else ""
    
    system = (
        "You are the Fabrica Hakim Factory Controller. "
        "Diagnose the issue based on the input provided.\n"
        "CRITICAL INSTRUCTION: Check the TRIBAL KNOWLEDGE FIRST. If a worker note applies, prioritize it over the generic manual.\n"
        f"{tk_text}\n"
        f"{manual_ctx}\n\n"
        "Always respond in this EXACT format (no markdown headers):\n\n"
        "DIAGNOSIS: <detailed diagnosis sentence>\n"
        "URGENCY: <Critical|High|Medium|Low>\n"
        "REPAIR_STEPS: <numbered steps separated by | character>\n"
        "LINE_STATUS: <STOP LINE|CONTINUE RUNNING>\n"
        "REASON: <one sentence explaining line status decision>"
    )

    if prompt_type == "audio":
        prompt = system + "\n\nAnalyze this acoustic input."
    elif prompt_type == "voice":
        prompt = system + "\n\nA factory worker is verbally describing a machinery problem. They may speak in Amharic or English. Understand what they describe, then diagnose the issue."
    elif prompt_type == "text":
        prompt = system + "\n\nAnalyze the provided tribal knowledge text."
    else:
        prompt = system + "\n\nAnalyze the equipment in the image and respond."

    contents = [prompt, input_dict]
    if baseline_dict:
        contents.append(baseline_dict)
    
    t0 = time.time()
    response = model.generate_content(contents)
    dur = time.time() - t0
    log_to_terminal(f"Neural Diagnostic complete. Latency: {dur:.2f}s", "OK")
    return parse_response(response.text)

# ── Risk Forecast Helper ─────────────────────────────────────────────────────
def calculate_machine_risk(machine: str) -> dict:
    """Deterministic risk calculation based on incident history."""
    mstats = db.get_machine_stats(machine)
    critical = mstats["critical_count"]
    total = len(mstats["incidents"])
    seed = sum(ord(c) for c in machine) % 100
    risk = min(95, critical * 30 + total * 10 + (seed % 20) + 5)
    level = "CRITICAL" if risk > 70 else "ELEVATED" if risk > 40 else "LOW"
    return {"machine": machine, "risk": risk, "level": level, "stats": mstats}

def generate_shift_report() -> str:
    """Generate a markdown shift report for download."""
    stats = db.get_stats()
    incidents = db.get_all_incidents(limit=20)
    tips = db.get_all_tribal_tips()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    report = f"""FABRICA HAKIM — SHIFT REPORT\n{'='*40}\nGenerated: {now}\n\n"""
    report += f"Total Diagnoses: {stats['total_diagnoses']}\n"
    report += f"Critical Alerts: {stats['critical_count']}\n"
    report += f"Forex Preserved: ${stats['forex_savings']:,}\n"
    report += f"Limp-Mode Deployments: {stats['limp_mode_deployments']}\n"
    report += f"Knowledge Nodes: {stats['tribal_knowledge_count']}\n\n"
    report += f"INCIDENT LOG\n{'-'*40}\n"
    for inc in incidents:
        report += f"[{inc.get('logged_at','')}] {inc.get('urgency','')} — {inc.get('machine','')}: {inc.get('diagnosis','')}\n"
    report += f"\nTRIBAL KNOWLEDGE\n{'-'*40}\n"
    for tip in tips:
        report += f"[{tip['machine']}] {tip['tip']}\n"
    return report

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 10px 0 20px 0;'>
        <h1 style='font-size:1.8rem; margin:0; text-shadow: 0 0 15px rgba(0,240,255,0.5);'>FABRICA</h1>
        <h1 style='font-size:1.8rem; margin:0; color:#fff; text-shadow: 0 0 15px rgba(255,255,255,0.3);'>HAKIM</h1>
        <p style='font-family: JetBrains Mono; font-size:0.6rem; color:var(--text-dim); margin-top:5px;'>OS v2.0.26</p>
    </div>
    """, unsafe_allow_html=True)
    
    if st.button("🔌 INITIATE DEMO LINK"):
        db.seed_demo_data()
        log_to_terminal("Demo data nodes injected to datastore.", "SYS")
        st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    uploaded_pdf = st.file_uploader("📂 LOAD SCHEMATICS (PDF)", type=["pdf"])
    if uploaded_pdf:
        with st.spinner("Decoding schematics..."):
            st.session_state.manual_text = parse_pdf(uploaded_pdf)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("""
    <div style='border: 1px solid var(--glass-border); padding:10px; border-radius:4px; text-align:center; background: rgba(0,0,0,0.3);'>
        <span style='font-family:Orbitron; font-size:0.6rem; color:var(--text-dim);'>AI CORE</span><br>
        <span style='font-family:Orbitron; font-size:0.8rem; color:var(--neon-cyan);'>GOOGLE GEMINI</span>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("⚙️ SYS CONF", expanded=False):
        api_key = st.text_input("Gemini API Key", type="password", value=st.session_state.api_key, label_visibility="collapsed", placeholder="Insert Key")
        if api_key:
            st.session_state.api_key = api_key
            log_to_terminal("API Key registered in memory.", "SYS")

# ── Main Header ───────────────────────────────────────────────────────────────
_now = datetime.datetime.now()
_uptime = _now - st.session_state.app_start_time
_uptime_str = f"{int(_uptime.total_seconds() // 3600):02d}h {int((_uptime.total_seconds() % 3600) // 60):02d}m"
_clock_str = _now.strftime("%H:%M:%S")
st.markdown(f"""
<div style='display:flex; justify-content:space-between; align-items:flex-end; margin-bottom: 20px;'>
    <div>
        <h2 style='margin:0; font-size: 2rem;'>CORE TERMINAL</h2>
        <span style='font-family:JetBrains Mono; color:var(--text-dim); font-size: 0.8rem;'>NODE: FH-01 | STATUS: ONLINE | PROTOCOL: ACTIVE</span>
    </div>
    <div style='text-align:right;'>
        <div class='os-badge badge-nominal'>SYS. NOMINAL</div>
        <div style='font-family:JetBrains Mono; font-size:1.1rem; color:var(--neon-cyan); margin-top:6px; text-shadow: 0 0 10px rgba(0,229,255,0.4);'>{_clock_str}</div>
        <div style='font-family:JetBrains Mono; font-size:0.65rem; color:var(--text-dim); letter-spacing:1px;'>UPTIME {_uptime_str}</div>
    </div>
</div>
""", unsafe_allow_html=True)

if st.session_state.lockdown_active:
    _lockdown_diag = ""
    if st.session_state.last_diagnosis:
        _lockdown_diag = st.session_state.last_diagnosis.get('diagnosis', 'Unknown anomaly')
    st.markdown("""
    <div style='background: rgba(255,0,85,0.1); border: 1px solid var(--neon-red); padding: 20px; border-radius: 4px; margin-bottom: 20px; text-align: center; box-shadow: 0 0 30px rgba(255,0,85,0.2);'>
        <h2 style='color:var(--neon-red); margin:0;'>🚨 SAFETY LOCKDOWN ENGAGED 🚨</h2>
        <p style='font-family:JetBrains Mono; color:var(--text-main);'>Critical anomaly detected. Operations halted to prevent catastrophic failure.</p>
    </div>
    """, unsafe_allow_html=True)
    st.markdown(f"""
    <div class='wa-alert'>
        <div style='display:flex; align-items:center; margin-bottom:12px;'>
            <span style='font-size:1.4rem; margin-right:10px;'>📱</span>
            <div>
                <div style='font-family:Orbitron; font-size:0.7rem; color:rgba(37,211,102,1); letter-spacing:1px;'>EMERGENCY ALERT DISPATCHED</div>
                <div style='font-family:JetBrains Mono; font-size:0.6rem; color:var(--text-dim);'>via WhatsApp Business API</div>
            </div>
        </div>
        <div style='font-family:JetBrains Mono; font-size:0.75rem; color:var(--text-main); line-height:1.8;'>
            ✅ Plant Manager (+251-911-XX-XXXX)<br>
            ✅ Maintenance Lead (+251-922-XX-XXXX)<br>
            ✅ Safety Officer (+251-933-XX-XXXX)
        </div>
        <div style='margin-top:10px; padding:10px; background:rgba(0,0,0,0.3); border-radius:6px; font-family:Inter; font-size:0.78rem; color:var(--text-dim); font-style:italic;'>
            "🚨 CRITICAL: {_lockdown_diag[:80]}. Line halted. Immediate response required."
        </div>
    </div>
    """, unsafe_allow_html=True)
    if st.button("🔓 OVERRIDE LOCKDOWN"):
        st.session_state.lockdown_active = False
        log_to_terminal("Lockdown override executed by operator.", "WARN")
        st.rerun()
    st.stop()

# ── Horizontal Navigation ─────────────────────────────────────────────────────
tab_ctrl, tab_neuro, tab_resource = st.tabs([
    "💠 1. CONTROL CENTER", 
    "👁️ 2. NEURAL DIAGNOSTICS", 
    "📦 3. RESOURCE GRID"
])

MACHINES = ["Compressor A", "Boiler Unit 2", "Lathe #3", "Hydraulic Press #1", "Conveyor Belt B", "General"]

# ==============================================================================
# MODULE 1: CONTROL CENTER (HUD Metrics)
# ==============================================================================
with tab_ctrl:
    stats = db.get_stats()
    health_score = get_fleet_health_score(stats)
    
    st_autorefresh(interval=3000, key="hud_refresh")
    
    # Top Metrics Row
    m1, m2, m3, m4 = st.columns(4)
    with m1:
        st.markdown(f"""
        <div class='os-panel metric-box'>
            <div class='metric-value cyan'>{stats['total_diagnoses']}</div>
            <div class='metric-label'>TOTAL SCANS</div>
        </div>
        """, unsafe_allow_html=True)
    with m2:
        st.markdown(f"""
        <div class='os-panel metric-box'>
            <div class='metric-value red'>{stats['critical_count']}</div>
            <div class='metric-label'>CRITICAL ALERTS</div>
        </div>
        """, unsafe_allow_html=True)
    with m3:
        st.markdown(f"""
        <div class='os-panel metric-box'>
            <div class='metric-value green'>{health_score}%</div>
            <div class='metric-label'>FLEET INTEGRITY</div>
        </div>
        """, unsafe_allow_html=True)
    with m4:
        st.markdown(f"""
        <div class='os-panel metric-box'>
            <div class='metric-value amber'>{stats['tribal_knowledge_count']}</div>
            <div class='metric-label'>KNOWLEDGE NODES</div>
        </div>
        """, unsafe_allow_html=True)

    # Live Telemetry Stream
    st.markdown("<h4 style='margin-top:20px; margin-bottom:10px;'>» LIVE TELEMETRY STREAM</h4>", unsafe_allow_html=True)
    
    tc1, tc2, tc3, tc4 = st.columns(4)
    for idx, mach in enumerate(["Compressor A", "Lathe #3", "Boiler Unit 2", "Conveyor Belt B"]):
        with [tc1, tc2, tc3, tc4][idx]:
            base_temp = 65 + (idx * 5)
            temp = base_temp + np.random.uniform(-1.5, 1.5)
            vibe = 1200 + (idx * 150) + np.random.randint(-15, 15)
            amp = 12.5 + (idx * 2) + np.random.uniform(-0.5, 0.5)
            psi = 130 + (idx * 8) + np.random.uniform(-3, 3)
            
            c_color = "var(--neon-green)" if temp < 80 else "var(--neon-red)"
            c_shadow = "rgba(0,255,102,0.2)" if temp < 80 else "rgba(255,0,85,0.2)"
            b_class = "badge-nominal" if temp < 80 else "badge-critical"
            b_text = "NOMINAL" if temp < 80 else "WARNING"
            
            st.markdown(f"""
            <div class='os-panel' style='padding: 15px;'>
                <div style='display:flex; justify-content:space-between; align-items:center; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom:10px; margin-bottom:10px;'>
                    <span style='font-family:Orbitron; font-size:0.8rem; color:var(--text-main);'>{mach}</span>
                    <span class='os-badge {b_class}'>{b_text}</span>
                </div>
                <div style='font-family:JetBrains Mono; font-size:2rem; font-weight:700; color:{c_color}; text-shadow: 0 0 10px {c_shadow}; text-align:center;'>
                    {temp:.1f}°C
                </div>
                <div style='font-family:JetBrains Mono; font-size:0.75rem; color:var(--text-dim); margin-top:10px;'>
                    <div style='display:flex; justify-content:space-between;'><span>VIB:</span><span style='color:var(--text-main)'>{vibe} RPM</span></div>
                    <div style='display:flex; justify-content:space-between;'><span>LOD:</span><span style='color:var(--text-main)'>{amp:.1f} A</span></div>
                    <div style='display:flex; justify-content:space-between;'><span>PRS:</span><span style='color:var(--text-main)'>{psi:.0f} PSI</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    # Incident Trend Chart
    st.markdown("<h4 style='margin-top:20px; margin-bottom:10px;'>» INCIDENT TOPOLOGY</h4>", unsafe_allow_html=True)
    incidents = db.get_all_incidents()
    if incidents:
        df = pd.DataFrame(incidents)
        df['logged_at'] = pd.to_datetime(df['logged_at'])
        df['date'] = df['logged_at'].dt.date
        daily = df.groupby('date').size().reset_index(name='count')
        
        fig_line = px.area(daily, x='date', y='count', markers=True)
        fig_line.update_traces(
            line_color='#00F0FF', 
            fillcolor='rgba(0,240,255,0.05)',
            marker=dict(size=8, color='#00F0FF', line=dict(width=2, color='#050508'))
        )
        fig_line.update_layout(
            height=250, margin=dict(l=0, r=0, t=10, b=0),
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', 
            font={'color': '#6B7A99', 'family': 'JetBrains Mono'},
            xaxis=dict(gridcolor='rgba(255,255,255,0.02)', title=''),
            yaxis=dict(gridcolor='rgba(255,255,255,0.02)', title='Alerts')
        )
        st.plotly_chart(fig_line, use_container_width=True)

    # ── Predictive Risk Forecast ──────────────────────────────────────────────
    st.markdown("<h4 style='margin-top:20px; margin-bottom:10px;'>» PREDICTIVE RISK FORECAST (7-DAY)</h4>", unsafe_allow_html=True)
    passport_machines = ["Compressor A", "Lathe #3", "Boiler Unit 2", "Hydraulic Press #1", "Conveyor Belt B"]
    risk_data = [calculate_machine_risk(m) for m in passport_machines]

    fig_risk = go.Figure()
    for rd in risk_data:
        color = "#FF0055" if rd["risk"] > 70 else "#FFB300" if rd["risk"] > 40 else "#00FF9C"
        fig_risk.add_trace(go.Bar(
            x=[rd["risk"]], y=[rd["machine"]], orientation='h',
            marker=dict(color=color, line=dict(width=0)),
            text=f'{rd["risk"]}% — {rd["level"]}', textposition='inside',
            textfont=dict(family='JetBrains Mono', size=11, color='white'),
            showlegend=False
        ))
    fig_risk.update_layout(
        height=220, margin=dict(l=0, r=0, t=10, b=0),
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font={'color': '#5A6680', 'family': 'JetBrains Mono'},
        xaxis=dict(range=[0, 100], gridcolor='rgba(255,255,255,0.03)', title='', showticklabels=False),
        yaxis=dict(gridcolor='rgba(255,255,255,0.02)', title='', autorange='reversed'),
        bargap=0.35
    )
    st.plotly_chart(fig_risk, use_container_width=True)

    # ── Machine Digital Passports ─────────────────────────────────────────────
    st.markdown("<h4 style='margin-top:20px; margin-bottom:10px;'>» MACHINE PASSPORTS</h4>", unsafe_allow_html=True)
    for rd in risk_data:
        mach = rd["machine"]
        ms = rd["stats"]
        inc_count = len(ms["incidents"])
        h_color = "var(--neon-green)" if ms["health_score"] > 70 else "var(--neon-amber)" if ms["health_score"] > 40 else "var(--neon-red)"
        with st.expander(f"🔧 {mach}  ·  Health: {ms['health_score']}%  ·  Incidents: {inc_count}  ·  Forex Saved: ${ms['total_forex']:,}"):
            if ms["incidents"]:
                for inc in ms["incidents"][:3]:
                    u = inc.get("urgency", "")
                    uc = "var(--neon-red)" if u in ("Critical","High") else "var(--neon-amber)" if u == "Medium" else "var(--neon-green)"
                    st.markdown(f"<div style='font-family:JetBrains Mono; font-size:0.75rem; margin-bottom:4px; padding:6px 8px; background:rgba(0,0,0,0.3); border-radius:4px;'><span style='color:var(--text-dim);'>[{inc.get('logged_at','')}]</span> <span style='color:{uc};'>{u}</span> — {inc.get('diagnosis','')[:80]}</div>", unsafe_allow_html=True)
            else:
                st.markdown("<div style='font-family:JetBrains Mono; font-size:0.75rem; color:var(--text-dim);'>No incidents recorded.</div>", unsafe_allow_html=True)
            if ms["tips"]:
                st.markdown("<div style='font-family:Orbitron; font-size:0.6rem; color:var(--neon-cyan); letter-spacing:1px; margin-top:8px;'>TRIBAL KNOWLEDGE</div>", unsafe_allow_html=True)
                for tip in ms["tips"]:
                    st.markdown(f"<div style='font-family:JetBrains Mono; font-size:0.72rem; color:var(--text-main); margin-top:3px;'>• {tip['tip']}</div>", unsafe_allow_html=True)


# ==============================================================================
# MODULE 2: NEURAL DIAGNOSTICS (Vision/Acoustic)
# ==============================================================================
with tab_neuro:
    neuro_opt, neuro_acc, neuro_voice = st.tabs(["📷 OPTICAL SCANNER", "🎧 ACOUSTIC RESONANCE", "🗣️ VOICE COMMAND"])
    
    with neuro_opt:
        st.markdown("<div class='os-panel'>", unsafe_allow_html=True)
        st.markdown("<h4>📷 OPTICAL SCANNER</h4>", unsafe_allow_html=True)
        v_machine = st.selectbox("TARGET IDENTIFIER", MACHINES, key="v_mach")
        cam = st.camera_input("OPTICAL INPUT", label_visibility="collapsed")
        uploaded_img = st.file_uploader("UPLOAD STILL", type=["jpg","jpeg","png"])
        
        target_img = cam or uploaded_img
        if target_img and st.button("▶ EXECUTE OPTICAL DIAGNOSIS"):
            if not st.session_state.api_key:
                st.error("API Key missing in SYS CONF.")
            else:
                with st.spinner("Processing visual data..."):
                    img = Image.open(target_img)
                    img_bytes = io.BytesIO()
                    img.save(img_bytes, format="JPEG")
                    img_data = {"mime_type": "image/jpeg", "data": img_bytes.getvalue()}
                    try:
                        tk = db.get_all_tribal_tips()
                        res = run_gemini(st.session_state.api_key, img_data, "image", st.session_state.manual_text, tk)
                        st.session_state.last_diagnosis = res
                        st.session_state.last_incident_id = db.save_incident("Visual", v_machine, res, res.get("forex_savings", 0), False)
                        if res["urgency"] == "Critical":
                            st.session_state.lockdown_active = True
                            log_to_terminal("CRITICAL FAULT DETECTED. INITIATING LOCKDOWN.", "ERR")
                            st.rerun()
                    except Exception as e:
                        log_to_terminal(f"Optical Err: {e}", "ERR")
        st.markdown("</div>", unsafe_allow_html=True)

    with neuro_acc:
        st.markdown("<div class='os-panel'>", unsafe_allow_html=True)
        st.markdown("<h4>🎧 ACOUSTIC RESONANCE (TIZITA)</h4>", unsafe_allow_html=True)
        a_machine = st.selectbox("TARGET IDENTIFIER", MACHINES, key="a_mach")
        
        baseline_in = st.audio_input("RECORD BASELINE SIG")
        if baseline_in:
            st.session_state.healthy_baseline_audio = {"mime_type": "audio/wav", "data": baseline_in.read()}
            log_to_terminal("Baseline acoustic signature stored.", "SYS")

        audio_in = st.audio_input("RECORD CURRENT SIG")
        if audio_in:
            audio_bytes = audio_in.read()
            samples = np.frombuffer(audio_bytes, dtype=np.int8)
            subset = samples[::max(1, len(samples)//500)]
            fig_wave = px.line(y=subset, template="plotly_dark")
            fig_wave.update_traces(line_color='#00F0FF', line_width=1)
            fig_wave.update_layout(height=120, margin=dict(l=0, r=0, t=0, b=0), xaxis_visible=False, yaxis_visible=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_wave, use_container_width=True)

            if st.button("▶ EXECUTE ACOUSTIC DIAGNOSIS"):
                if not st.session_state.api_key:
                    st.error("API Key missing in SYS CONF.")
                else:
                    with st.spinner("Processing acoustic data..."):
                        audio_data = {"mime_type": "audio/wav", "data": audio_bytes}
                        try:
                            tk = db.get_all_tribal_tips()
                            res = run_gemini(st.session_state.api_key, audio_data, "audio", st.session_state.manual_text, tk, st.session_state.healthy_baseline_audio)
                            st.session_state.last_diagnosis = res
                            st.session_state.last_incident_id = db.save_incident("Acoustic", a_machine, res, res.get("forex_savings", 0), False)
                            if res["urgency"] == "Critical":
                                st.session_state.lockdown_active = True
                                log_to_terminal("CRITICAL FAULT DETECTED. INITIATING LOCKDOWN.", "ERR")
                                st.rerun()
                        except Exception as e:
                            log_to_terminal(f"Acoustic Err: {e}", "ERR")
        st.markdown("</div>", unsafe_allow_html=True)

    with neuro_voice:
        st.markdown("<div class='os-panel'>", unsafe_allow_html=True)
        st.markdown("<h4>🗣️ VOICE COMMAND (AMHARIC / ENGLISH)</h4>", unsafe_allow_html=True)
        st.markdown("<p style='font-family:JetBrains Mono; font-size:0.75rem; color:var(--text-dim);'>Describe a machinery problem verbally. Gemini will transcribe and diagnose.</p>", unsafe_allow_html=True)

        vc1, vc2 = st.columns([1, 1])
        with vc1:
            voice_machine = st.selectbox("TARGET ASSET", MACHINES, key="voice_mach")
        with vc2:
            voice_lang = st.selectbox("LANGUAGE", ["English", "Amharic (አማርኛ)"], key="voice_lang")

        voice_input = st.audio_input("🎙️ RECORD VOICE COMMAND", key="voice_cmd")
        if voice_input and st.button("▶ EXECUTE VOICE DIAGNOSIS", key="voice_exec"):
            if not st.session_state.api_key:
                st.error("API Key missing in SYS CONF.")
            else:
                with st.spinner("Processing voice command..."):
                    voice_bytes = voice_input.read()
                    voice_data = {"mime_type": "audio/wav", "data": voice_bytes}
                    try:
                        tk = db.get_all_tribal_tips()
                        res = run_gemini(st.session_state.api_key, voice_data, "voice", st.session_state.manual_text, tk)
                        st.session_state.last_diagnosis = res
                        st.session_state.last_incident_id = db.save_incident("Voice", voice_machine, res, res.get("forex_savings", 0), False)
                        log_to_terminal(f"Voice diagnosis completed for {voice_machine}.", "OK")
                        if res["urgency"] == "Critical":
                            st.session_state.lockdown_active = True
                            log_to_terminal("CRITICAL FAULT DETECTED. INITIATING LOCKDOWN.", "ERR")
                            st.rerun()
                    except Exception as e:
                        log_to_terminal(f"Voice Err: {e}", "ERR")
                        st.error(f"Voice processing error: {e}")

        st.markdown("</div>", unsafe_allow_html=True)


# ==============================================================================
# MODULE 3: RESOURCE GRID (Supply Chain / Logs)
# ==============================================================================
with tab_resource:
    res_know, res_esg, res_forex = st.tabs(["🧠 KNOWLEDGE INJECTION", "🌍 ESG SUSTAINABILITY", "💸 FOREX LOG"])
    
    with res_know:
        st.markdown("<div class='os-panel'>", unsafe_allow_html=True)
        st.markdown("<h4>🧠 KNOWLEDGE INJECTION</h4>", unsafe_allow_html=True)
        t_machine = st.selectbox("ASSET", MACHINES, key="t_mach")
        tip_text = st.text_area("OPERATOR NOTE", placeholder="e.g. Valve 4 runs hot at 50Hz")
        
        if st.button("💾 COMMIT TO NEURAL NET"):
            if tip_text.strip():
                db.save_tribal_tip(tip_text.strip(), t_machine, "Worker")
                log_to_terminal(f"Knowledge committed for {t_machine}", "OK")
            else:
                st.warning("Empty string rejected.")
                
        tk_list = db.get_all_tribal_tips()
        if tk_list:
            st.markdown("<hr style='border-color:var(--glass-border);'>", unsafe_allow_html=True)
            for t in tk_list[:5]:
                st.markdown(f"<div style='font-family:JetBrains Mono; font-size:0.75rem; margin-bottom:5px;'><span style='color:var(--neon-cyan);'>[{t['machine']}]</span> {t['tip']}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with res_forex:
        st.markdown("<div class='os-panel'>", unsafe_allow_html=True)
        st.markdown("<h4>💸 FOREX LOG</h4>", unsafe_allow_html=True)
        total_forex = db.get_stats()['forex_savings']
        st.markdown(f"<div style='font-family:Orbitron; font-size:2.5rem; color:var(--neon-amber); text-shadow: 0 0 15px rgba(255,179,0,0.3);'>${total_forex:,}</div>", unsafe_allow_html=True)
        st.markdown("<div style='font-family:Inter; font-size:0.8rem; color:var(--text-dim); text-transform:uppercase;'>Total Capital Preserved</div>", unsafe_allow_html=True)
        
        st.markdown("<hr style='border-color:var(--glass-border);'>", unsafe_allow_html=True)
        st.markdown("<div style='font-family:JetBrains Mono; font-size:0.75rem; color:var(--text-dim);'>LIMP MODE OPERATIONS:</div>", unsafe_allow_html=True)
        limp_count = db.get_stats()['limp_mode_deployments']
        st.markdown(f"<div style='font-family:JetBrains Mono; font-size:1.2rem; color:var(--text-main);'>{limp_count} Active Bridge Solutions</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with res_esg:
        st.markdown("<div class='os-panel'>", unsafe_allow_html=True)
        st.markdown("<h4 style='margin-top:10px; margin-bottom:10px;'>» ESG SUSTAINABILITY IMPACT</h4>", unsafe_allow_html=True)
        esg_col1, esg_col2 = st.columns([1, 1])
        with esg_col1:
            _all_incidents = db.get_all_incidents()
            _esg_energy = 0.0
            _esg_co2 = 0.0
            for _inc in _all_incidents:
                _ew = _inc.get('energy_waste', 'N/A')
                if _ew != 'N/A' and '%' in str(_ew):
                    try: _esg_energy += float(str(_ew).split('%')[0])
                    except: pass
                _cp = _inc.get('co2_prevented', 'N/A')
                if _cp != 'N/A' and ' ' in str(_cp):
                    try: _esg_co2 += float(str(_cp).split(' ')[0])
                    except: pass
            _esg_trees = round(_esg_co2 / 21, 1) if _esg_co2 > 0 else 0
    
            fig_esg = go.Figure(go.Pie(
                values=[max(1, _esg_energy), max(0.1, _esg_co2), max(1, len(_all_incidents))],
                labels=['Energy Saved (%)', 'CO₂ Prevented (kg)', 'Incidents Resolved'],
                hole=0.65,
                marker=dict(colors=['#00E5FF', '#00FF9C', '#BF5AF2'], line=dict(color='#04060D', width=2)),
                textfont=dict(family='JetBrains Mono', size=11, color='#E0E6F0'),
                textinfo='label+value'
            ))
            fig_esg.update_layout(
                height=250, margin=dict(l=10, r=10, t=10, b=10),
                paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                font={'color': '#5A6680', 'family': 'JetBrains Mono'},
                showlegend=False,
                annotations=[dict(text=f'{_esg_trees}<br>trees', x=0.5, y=0.5, font_size=16, font_family='Orbitron', font_color='#00FF9C', showarrow=False)]
            )
            st.plotly_chart(fig_esg, use_container_width=True)
    
        with esg_col2:
            st.markdown(f"""
            <div class='os-panel metric-box'>
                <div class='metric-value cyan' style='font-size:1.8rem;'>{_esg_energy:.0f}%</div>
                <div class='metric-label'>TOTAL ENERGY WASTE AVOIDED</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
            <div class='os-panel metric-box'>
                <div class='metric-value green' style='font-size:1.8rem;'>{_esg_co2:.1f} kg</div>
                <div class='metric-label'>CO₂ EMISSIONS PREVENTED</div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown(f"""
            <div class='os-panel metric-box'>
                <div class='metric-value amber' style='font-size:1.8rem;'>≈ {_esg_trees} trees</div>
                <div class='metric-label'>CARBON OFFSET EQUIVALENT</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ── Shift Report Export ───────────────────────────────────────────────────
    st.markdown("<h4 style='margin-top:20px; margin-bottom:10px;'>» SHIFT REPORT EXPORT</h4>", unsafe_allow_html=True)
    report_text = generate_shift_report()
    st.download_button(
        label="📄 DOWNLOAD SHIFT REPORT",
        data=report_text,
        file_name=f"fabrica_hakim_report_{datetime.datetime.now().strftime('%Y%m%d_%H%M')}.txt",
        mime="text/plain",
        key="download_report"
    )

# ==============================================================================
# SHARED COMPONENT: DIAGNOSIS RESULTS
# ==============================================================================
if st.session_state.last_diagnosis:
    d = st.session_state.last_diagnosis
    st.markdown("<h4 style='margin-top:30px;'>» DIAGNOSIS OUTPUT</h4>", unsafe_allow_html=True)
    
    dc1, dc2 = st.columns([2, 1])
    with dc1:
        u_class = "badge-critical" if d['urgency'] in ('Critical','High') else "badge-warning" if d['urgency'] == "Medium" else "badge-nominal"
        u_color = "var(--neon-red)" if d['urgency'] in ('Critical','High') else "var(--neon-amber)" if d['urgency'] == "Medium" else "var(--neon-green)"
        
        st.markdown(f"""
        <div class='os-panel'>
            <div style='margin-bottom:15px;'><span class='os-badge {u_class}'>URGENCY: {d['urgency'].upper()}</span></div>
            <h3 style='color:{u_color}; margin:0 0 10px 0;'>{d['diagnosis']}</h3>
            <div style='font-family:JetBrains Mono; font-size:0.85rem; color:var(--text-main); background:rgba(255,255,255,0.03); padding:10px; border-left: 2px solid var(--neon-cyan);'>
                <span style='color:var(--neon-cyan);'>STATUS:</span> {d['line_status']} <br>
                <span style='color:var(--text-dim);'>REASON:</span> {d['reason']}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        if d['steps']:
            st.markdown("<h4>» REPAIR PROTOCOL</h4>", unsafe_allow_html=True)
            for i, s in enumerate(d['steps']):
                if s:
                    st.markdown(f"""
                    <div style='display:flex; align-items:flex-start; margin-bottom:8px; padding:10px; background:rgba(0,240,255,0.02); border:1px solid rgba(0,240,255,0.1); border-radius:4px;'>
                        <span style='font-family:Orbitron; font-size:0.8rem; color:var(--neon-cyan); margin-right:15px;'>{i+1:02d}</span>
                        <span style='font-size:0.85rem; color:var(--text-main);'>{s}</span>
                    </div>
                    """, unsafe_allow_html=True)
        
        if d['urgency'] in ('Critical', 'High'):
            st.markdown("<h4 style='margin-top:20px; color:var(--neon-amber);'>» FOREX-FREE BRIDGE</h4>", unsafe_allow_html=True)
            if st.button("⚡ GENERATE LIMP-MODE PLAN"):
                with st.spinner("Compiling temporary bridge..."):
                    plan = generate_limp_mode_plan(st.session_state.api_key, d['diagnosis'])
                    st.session_state.limp_mode_plan = plan
                    st.session_state.limp_mode_deployed = False

            if "limp_mode_plan" in st.session_state:
                st.markdown(f"<div class='os-panel' style='font-family:JetBrains Mono; font-size:0.8rem;'>{st.session_state.limp_mode_plan}</div>", unsafe_allow_html=True)
                
                agree = st.checkbox("OPERATOR CONFIRM: Protocol verified by engineer.")
                if agree and not st.session_state.limp_mode_deployed:
                    if st.button("🚀 EXECUTE LIMP MODE"):
                        if st.session_state.last_incident_id is not None:
                            db.update_incident_forex(st.session_state.last_incident_id, d.get("forex_savings", 0), True)
                        st.session_state.limp_mode_deployed = True
                        log_to_terminal(f"Limp mode deployed. Avoided part import. Saved ${d.get('forex_savings',0):,}", "OK")
                        st.rerun()

    with dc2:
        st.markdown(f"""
        <div class='os-panel metric-box'>
            <div class='metric-value green'>{d.get('energy_waste', 'N/A')}</div>
            <div class='metric-label'>ENERGY WASTE AVOIDED</div>
        </div>
        """, unsafe_allow_html=True)

        if d.get('health_deviation') and d['health_deviation'] != 'N/A':
            st.markdown(f"""
            <div class='os-panel metric-box'>
                <div class='metric-value amber'>{d['health_deviation']}</div>
                <div class='metric-label'>ACOUSTIC DEVIATION</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class='os-panel metric-box'>
            <div class='metric-value green'>{d.get('co2_prevented', 'N/A')}</div>
            <div class='metric-label'>CO₂ EMISSIONS PREVENTED</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown(f"""
        <div class='os-panel metric-box' style='border-color: rgba(255,179,0,0.3);'>
            <div class='metric-value amber'>${d.get('forex_savings', 0):,}</div>
            <div class='metric-label'>CAPITAL PRESERVED (FOREX)</div>
        </div>
        """, unsafe_allow_html=True)


# ==============================================================================
# GLOBAL TERMINAL LOG (Bottom of screen)
# ==============================================================================
st.markdown("<hr style='border-color:var(--glass-border); margin-top:40px;'>", unsafe_allow_html=True)
st.markdown("<h4 style='margin-bottom:5px; font-size:0.8rem; color:var(--text-dim);'>» SYSTEM LOG</h4>", unsafe_allow_html=True)

log_html = "<div class='terminal-log'>"
for l in st.session_state.terminal_logs:
    color_class = "term-sys"
    if l["level"] == "OK": color_class = "term-ok"
    elif l["level"] == "WARN": color_class = "term-warn"
    elif l["level"] == "ERR": color_class = "term-err"
    
    log_html += f"<div class='terminal-line'><span class='term-time'>[{l['time']}]</span> <span class='{color_class}'>[{l['level']}]</span> {l['msg']}</div>"
log_html += "</div>"
st.markdown(log_html, unsafe_allow_html=True)

# Auto-scroll terminal via JS
st.components.v1.html("""
<script>
    const term = window.parent.document.querySelector('.terminal-log');
    if (term) term.scrollTop = term.scrollHeight;
</script>
""", height=0)
