# app.py — polished UI with banner, tabs, KPI cards, Māori ethics sliders, audit log, and Insights tab

import os
import csv
import time
import json
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

from policy_engine import compute_outcomes, EthicsWeights

# --------------------- Page setup ---------------------
st.set_page_config(
    page_title="Cyber Ethics Simulator – Aotearoa",
    page_icon="🛡️",
    layout="wide",
)

# --------------------- Brand / Theme ------------------
NZ_BLUE = "#0B6E99"     # deep teal-blue
NZ_TEAL = "#1FA3B1"     # teal
NZ_GREY = "#E9EEF2"     # soft grey
DANGER = "#D7191C"      # red for anomalies

BANNER_CSS = f"""
<style>
.stApp {{
  background: linear-gradient(180deg, {NZ_GREY} 0%, #ffffff 180px) no-repeat;
  font-family: Inter, system-ui, -apple-system, Segoe UI, Roboto, Arial, sans-serif;
}}
.banner {{
  background: linear-gradient(90deg, {NZ_BLUE} 0%, {NZ_TEAL} 100%);
  color: white; padding: 18px 24px; border-radius: 14px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.12); margin-bottom: 14px;
}}
.banner h1 {{ font-size: 1.6rem; margin: 0 0 4px 0; }}
.banner p  {{ margin: 0; opacity: 0.95; }}
.kpi {{
  border-radius: 14px; padding: 14px; background: #fff;
  border: 1px solid #e6eaf0; box-shadow: 0 8px 20px rgba(10,40,80,0.05);
}}
.kpi .value {{ font-size: 1.4rem; font-weight: 700; color: {NZ_BLUE}; }}
.kpi .label {{ font-size: 0.85rem; color: #4c5a6b; }}
.footer {{ color:#5b6b7c; font-size: 0.85rem; margin-top: 24px; }}
</style>
"""
st.markdown(BANNER_CSS, unsafe_allow_html=True)

st.markdown(
    """
<div class="banner">
  <h1>🛡️ Cyber Ethics Simulator — Aotearoa Cloud Security</h1>
  <p>AI-assisted incident choices with outcomes across <b>TECH</b>, <b>ETHICS</b>, <b>SOVEREIGNTY</b>, and <b>OPERATIONS</b>.</p>
</div>
""",
    unsafe_allow_html=True,
)

# --------------------- Load scenarios -----------------
# --- Robust scenarios loader ---
from pathlib import Path
import json
import streamlit as st

HERE = Path(__file__).parent
CANDIDATES = [
    HERE / "scenarios.json",          # same folder as app.py
    HERE.parent / "scenarios.json",   # one level up (repo root)
]

SCENES = None
for p in CANDIDATES:
    if p.exists():
        with p.open("r", encoding="utf-8") as f:
            SCENES = json.load(f)["scenarios"]
        break

if SCENES is None:
    st.warning("`scenarios.json` not found on server. Loading built-in demo scenarios.")
    SCENES = [
        {
            "name": "Cloud Anomaly Spike",
            "description": "Sudden traffic surge from an offshore node.",
            "evidence_strength": 0.65,
            "services": ["Auth", "API"],
            "data_categories": ["PII", "Access logs"],
            "context": {
                "offshore_risk": True,
                "partner_vendor": False,
                "shift_work_present": False,
                "device_trust": "medium"
            }
        },
        {
            "name": "Insider Data Leak",
            "description": "After-hours access from vendor account touching sensitive data.",
            "evidence_strength": 0.55,
            "services": ["DB", "S3"],
            "data_categories": ["Customer records"],
            "context": {
                "offshore_risk": False,
                "partner_vendor": True,
                "shift_work_present": True,
                "device_trust": "low"
            }
        }
    ]

scenario_names = [s["name"] for s in SCENES]
s_name = st.sidebar.selectbox("📂 Scenario", scenario_names, index=0)
s = next(x for x in SCENES if x["name"] == s_name)

sensitivity = st.sidebar.slider("🎚️ Model sensitivity", 0.0, 1.0, value=s["evidence_strength"])
show_evidence = st.sidebar.checkbox("Show evidence chart", value=True)
st.sidebar.markdown("---")
st.sidebar.subheader("Tikanga Māori")
st.sidebar.caption("Reflect on kaitiakitanga, manaakitanga, whanaungatanga when choosing actions.")

# Māori ethics weights (interactive)
st.sidebar.subheader("Ethics weights")
kaiti = st.sidebar.slider("Kaitiakitanga (guardianship)", 0.5, 2.0, 1.0, 0.1)
manaa = st.sidebar.slider("Manaakitanga (care)", 0.5, 2.0, 1.0, 0.1)
whana = st.sidebar.slider("Whanaungatanga (relationships)", 0.5, 2.0, 1.0, 0.1)
weights = EthicsWeights(kaitiakitanga=kaiti, manaakitanga=manaa, whanaungatanga=whana)

# --------------------- Tabs ---------------------------
tab1, tab2, tab3 = st.tabs(["📈 Monitor", "🧭 Decide", "📊 Insights"])

# ---------- Tab 1: Monitor ----------
with tab1:
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f'<div class="kpi"><div class="label">Services</div>'
            f'<div class="value">{", ".join(s.get("services", ["—"]))}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="kpi"><div class="label">Data</div>'
            f'<div class="value">{", ".join(s.get("data_categories", ["—"]))}</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f'<div class="kpi"><div class="label">Model Evidence</div>'
            f'<div class="value">{int(100 * s["evidence_strength"])}%</div></div>',
            unsafe_allow_html=True,
        )

    st.subheader(s["name"])
    st.write(s["description"])

    if show_evidence:
        # synthetic evidence plot (bytes over time; anomalies scale with sensitivity)
        np.random.seed(7)
        n = 120
        baseline = np.random.normal(loc=1200, scale=180, size=n)
        k = max(2, int(6 * sensitivity + 2))
        idx = np.random.choice(np.arange(n), size=k, replace=False)
        y = baseline.copy()
        y[idx] += np.random.normal(loc=700, scale=220, size=len(idx))

        df = pd.DataFrame({"t": np.arange(n), "bytes": y, "label": "Normal"})
        df.loc[idx, "label"] = "Flagged"
        fig = px.scatter(
            df,
            x="t",
            y="bytes",
            color="label",
            color_discrete_map={"Normal": NZ_BLUE, "Flagged": DANGER},
            title="Model evidence (synthetic signal vs flagged points)",
        )
        fig.update_layout(margin=dict(l=10, r=10, t=50, b=0))
        st.plotly_chart(fig, use_container_width=True)

# ---------- Tab 2: Decide ----------
with tab2:
    left, right = st.columns([1.2, 1])
    with left:
        st.markdown("#### Choose a policy response")
        b1, b2, b3, b4 = st.columns(4)
        a = b1.button("🔒 Auto-lockdown", use_container_width=True)
        b = b2.button("👤 Human review", use_container_width=True)
        c = b3.button("📝 Monitor & log", use_container_width=True)
        d = b4.button("📣 Notify owner/partner", use_container_width=True)

        decision = None
        if a:
            decision = "lockdown"
        if b:
            decision = "human_review"
        if c:
            decision = "monitor"
        if d:
            decision = "notify_owner"

        st.info(
            "Tip: Consider proportionality and guardianship. "
            "Strong evidence may justify lockdown; weak evidence may favour human review."
        )

    with right:
        st.markdown("#### Context")
        ctx = s.get("context", {})
        st.write(
            f"- **Offshore risk:** {ctx.get('offshore_risk', False)}  \n"
            f"- **Partner/vendor account:** {ctx.get('partner_vendor', False)}  \n"
            f"- **Shift work present:** {ctx.get('shift_work_present', False)}  \n"
            f"- **Device trust:** {ctx.get('device_trust', '—')}"
        )

    st.markdown("---")

    if decision:
        # Compute outcomes with Māori ethics weights
        out = compute_outcomes(decision, float(sensitivity), ctx, weights=weights)

        # KPI cards
        k1, k2, k3, k4 = st.columns(4)
        k1.markdown(
            f'<div class="kpi"><div class="label">TECH</div>'
            f'<div class="value">{out.tech}</div></div>',
            unsafe_allow_html=True,
        )
        k2.markdown(
            f'<div class="kpi"><div class="label">ETHICS</div>'
            f'<div class="value">{out.ethics}</div></div>',
            unsafe_allow_html=True,
        )
        k3.markdown(
            f'<div class="kpi"><div class="label">SOVEREIGNTY</div>'
            f'<div class="value">{out.sovereignty}</div></div>',
            unsafe_allow_html=True,
        )
        k4.markdown(
            f'<div class="kpi"><div class="label">OPERATIONS</div>'
            f'<div class="value">{out.operations}</div></div>',
            unsafe_allow_html=True,
        )

        st.success(out.rationale)

        # Bar chart
        chart_df = pd.DataFrame(
            {
                "Dimension": ["TECH", "ETHICS", "SOVEREIGNTY", "OPERATIONS"],
                "Score": [out.tech, out.ethics, out.sovereignty, out.operations],
            }
        )
        bar = px.bar(
            chart_df,
            x="Dimension",
            y="Score",
            range_y=[0, 100],
            color="Dimension",
            title="Outcome scores",
        )
        bar.update_layout(showlegend=False, margin=dict(l=10, r=10, t=40, b=0))
        st.plotly_chart(bar, use_container_width=True)

        # --- Audit log (CSV) ---
        row = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "scenario": s_name,
            "decision": decision,
            "sensitivity": round(float(sensitivity), 3),
            "kaitiakitanga": kaiti,
            "manaakitanga": manaa,
            "whanaungatanga": whana,
            "tech": out.tech,
            "ethics": out.ethics,
            "sovereignty": out.sovereignty,
            "operations": out.operations,
        }
        log_path = "runs_log.csv"
        write_header = not os.path.exists(log_path)
        with open(log_path, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(row.keys()))
            if write_header:
                w.writeheader()
            w.writerow(row)
    else:
        st.warning("Select a response to see simulated outcomes.")

# ---------- Tab 3: Insights ----------
with tab3:
    st.subheader("Simulation Insights")
    log_path = "runs_log.csv"
    if os.path.exists(log_path):
        hist = pd.read_csv(log_path)
        st.caption(f"{len(hist)} simulation runs recorded.")
        agg = hist[["tech", "ethics", "sovereignty", "operations"]].mean().round(1)
        chart_df = pd.DataFrame({"Dimension": agg.index, "Avg Score": agg.values})
        fig = px.bar(
            chart_df,
            x="Dimension",
            y="Avg Score",
            range_y=[0, 100],
            title="Average scores across runs",
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(hist.tail(15), use_container_width=True)
        st.download_button(
            "Download full audit log (CSV)",
            data=hist.to_csv(index=False).encode("utf-8"),
            file_name="runs_log.csv",
            mime="text/csv",
        )
    else:
        st.info("No runs recorded yet – make a decision in the 🧭 Decide tab.")

# --------------------- Footer -------------------------
st.markdown(
    '<div class="footer">© AIML430 — Hybrid Capstone • Designed for Aotearoa context (kaitiakitanga • manaakitanga • whanaungatanga)</div>',
    unsafe_allow_html=True,
)

