# ⚙️ Fabrica Hakim (OS v2.0.26)

<p align="center">
  <b>AI-Powered Industrial Maintenance Management System</b><br>
  <i>Empowering emerging markets to diagnose machinery, capture tribal knowledge, and reduce reliance on imported parts.</i>
</p>

---

## 🌍 The Problem
In industrial operations within emerging markets, millions of dollars in productivity are lost each year not just because of hardware failures, but because **institutional knowledge is lost when veteran workers retire**. Furthermore, waiting on imported replacement parts drains foreign currency reserves and extends downtime from days into weeks.

## 💡 The Solution
**Fabrica Hakim** (Factory Doctor) is a futuristic, AI-driven fleet health and diagnostics operating system designed specifically for the realities of industrial manufacturing in emerging markets. Built on **Google's Gemini 2.5 Flash**, the AI doesn't just read technical manuals—it listens to the machines, processes optical data, and understands the veterans who operate them (even in Amharic).

---

## ✨ Hackathon-Winning Features

* **🗣️ Amharic & English Voice Commands**
  Factory workers don't type; they talk. Workers can verbally describe machinery problems in Amharic or English. Gemini transcribes and diagnoses the issue instantly.
* **🧠 Tribal Knowledge Capture (Floor Secrets)**
  Veterans can log "Floor Secrets" (e.g., *"Valve 4 always runs hot at 50Hz"*). When diagnosing a machine, the AI dynamically weights this verified local context *higher* than generic technical manuals.
* **🎧 Project Tizita (The Memory of Machines)**
  Records the "healthy baseline song" of a machine. The Acoustic AI Stethoscope then compares live diagnostic audio against this memory to detect microscopic deviations, grinding, or rhythmic surges before catastrophic failure.
* **📷 Optical AI Diagnostics**
  Instantly identify part wear, misalignment, and leaks by pointing a camera at the machinery or uploading an image. 
* **🛠️ Forex-Free Bridge (Limp-Mode Generation)**
  When critical parts fail, the AI generates a **structured, text-based Limp-Mode Repair Plan**. This instructs technicians on how to safely bridge the machine for 14 days using locally available materials—saving thousands in national forex reserves.
* **📱 WhatsApp Alert Simulation & Safety Lockdown**
  Critical faults instantly trigger a system lockdown and simulate dispatching emergency notifications to Plant Managers and Safety Officers via WhatsApp.
* **📊 Predictive Risk Forecast & Machine Passports**
  Deterministic 7-day failure risk forecasting based on incident history, alongside digital "Passports" for every machine detailing health, forex saved, and past alerts.
* **🌱 ESG & Sustainability Tracking**
  Automatically calculates Energy Waste Avoided, CO2 Prevented (in Tree Equivalents), and generates one-click exportable **Shift Reports**.

---

## 🏗️ Architecture & Tech Stack
* **Frontend/UI:** Streamlit (Custom "Futuristic Industrial OS" CSS Theme with Glassmorphism & Scanlines)
* **AI Engine:** Google Gemini 1.5 Flash (Multimodal: Audio, Vision, Voice, Text)
* **Persistence:** Local SQLite3 (Tracks incidents, telemetry, and tribal knowledge offline)
* **Data Visualization:** Plotly (Interactive charts, incident topology, ESG donuts)
* **Data Processing:** Pandas, NumPy, PyPDF2 (for technical manual RAG)

---

## 🚀 Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/Leul879/Fabrica-Hakim.git
cd Fabrica-Hakim
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure your API Key
Create a `.streamlit` folder and add a `secrets.toml` file with your Gemini API key:
```bash
mkdir .streamlit
echo 'GEMINI_API_KEY = "YOUR_API_KEY_HERE"' > .streamlit/secrets.toml
```

### 4. Run the App
```bash
python -m streamlit run app.py
```

### 5. Enable Demo Mode (For Hackathon Pitch)
Once the app launches, click the **"🔌 INITIATE DEMO LINK"** button in the sidebar. This seeds the SQLite database with 5 veteran tribal secrets and a realistic incident timeline so the Control Center is fully populated for your presentation.

---

## 🛡️ License
Distributed under the MIT License. See `LICENSE` for more information.
