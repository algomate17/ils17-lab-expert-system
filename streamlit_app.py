import streamlit as st
import tempfile
import os
import sys
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from io import BytesIO
from app import analyze
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

st.set_page_config(
    page_title="ILS17 — Intelligent Lab System",
    page_icon="🧬",
    layout="wide",
)

# ── STYLES ────────────────────────────────────────────────────────────────────

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Syne:wght@700;800&display=swap');

/* ── GLOBAL ───────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    font-size: 17px;
    color: #e5e7eb;
}

.main {
    background: #0b0f14;
}

/* ── HEADER ───────────────── */
.ils-title {
    font-family: 'Syne', sans-serif;
    font-size: 46px;
    font-weight: 800;
    color: #22d3ee;
}

.ils-sub {
    font-size: 14px;
    color: #94a3b8;
    margin-top: 4px;
}

/* ── SECTION HEADERS ───────────────── */
h3 {
    font-size: 22px !important;
    font-weight: 600;
    margin-top: 10px;
}

h4 {
    font-size: 20px !important;
    font-weight: 600;
}

/* ── SUMMARY ───────────────── */
.summary-box {
    background: #111827;
    border-left: 4px solid #22d3ee;
    padding: 22px;
    border-radius: 10px;
    font-size: 17px;
    line-height: 1.9;
}

/* ── METRICS ───────────────── */
div[data-testid="metric-container"] {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 16px;
}

/* ── FINDINGS ───────────────── */
.finding-row {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 18px;
    margin-bottom: 12px;
    font-size: 16px;
    line-height: 1.8;
}

.critical-row { border-left: 4px solid #ef4444 !important; }
.abnormal-row { border-left: 4px solid #f59e0b !important; }
.borderline-row { border-left: 4px solid #38bdf8 !important; }

/* ── BADGES ───────────────── */
.badge-critical {
    background:#7f1d1d33;
    color:#f87171;
    padding:5px 12px;
    border-radius:6px;
    font-size:13px;
    font-weight:700;
}

.badge-abnormal {
    background:#78350f33;
    color:#fbbf24;
    padding:5px 12px;
    border-radius:6px;
    font-size:13px;
    font-weight:700;
}

.badge-borderline {
    background:#0c4a6e33;
    color:#38bdf8;
    padding:5px 12px;
    border-radius:6px;
    font-size:13px;
    font-weight:700;
}

/* FORCE BIGGER TABLE TEXT */
[data-testid="stDataFrame"] * {
    font-size: 18px !important;
}
            
/* ── INTERACTIONS ───────────────── */
.int-card {
    background: #111827;
    border: 1px solid #1f2937;
    border-radius: 10px;
    padding: 20px;
    margin-bottom: 14px;
    font-size: 25px;
}

.int-high   { border-left: 4px solid #ef4444 !important; }
.int-medium { border-left: 4px solid #f59e0b !important; }
.int-low    { border-left: 4px solid #64748b !important; }

/* ── DISCLAIMER ───────────────── */
.disc-box {
    background: #1e293b;
    border: 1px solid #334155;
    border-radius: 10px;
    padding: 16px;
    font-size: 14px;
    color: #94a3b8;
    line-height: 1.7;
    margin-top: 24px;
}

/* ── BUTTON ───────────────── */
.stButton button {
    font-size: 16px;
    padding: 10px;
    border-radius: 8px;
}

/* ── TABS ───────────────── */
.stTabs [data-baseweb="tab"] {
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)


# ── HEADER ────────────────────────────────────────────────────────────────────

col_title, col_dot = st.columns([10, 1])
with col_title:
    st.markdown('<div class="ils-title">ILS<span style="color:#5a7080;font-weight:400">17</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="ils-sub">Intelligent Lab System · Clinical Report Analyzer</div>', unsafe_allow_html=True)
with col_dot:
    st.markdown('<div style="margin-top:16px;text-align:right"><span style="color:#00e676;font-size:20px">●</span></div>', unsafe_allow_html=True)

st.markdown("---")


# ── INPUT SECTION ─────────────────────────────────────────────────────────────

tab_text, tab_pdf = st.tabs(["⌨  Paste Text", "⬆  Upload PDF"])

text_input = None
pdf_path   = None

with tab_text:
    text_input = st.text_area(
        "Lab report text",
        height=220,
        placeholder=(
            "Paste lab report text here...\n\n"
            "Example:\n"
            "Hemoglobin: 7.5 g/dL\n"
            "Creatinine: 2.8 mg/dL\n"
            "Glucose: 210 mg/dL\n"
            "Potassium: 6.2 mEq/L\n"
            "Troponin: 1.2 ng/mL"
        ),
        label_visibility="collapsed",
    )

with tab_pdf:
    uploaded = st.file_uploader(
        "Upload PDF",
        type=["pdf"],
        label_visibility="collapsed",
    )
    if uploaded:
        st.success(f"✓ {uploaded.name} ({uploaded.size / 1024:.1f} KB)")

drugs_input = st.text_input(
    "Drugs (comma-separated)",
    placeholder="warfarin, aspirin, metformin  — leave blank if none",
    label_visibility="visible",
)

run = st.button("▶  Analyze", type="primary", use_container_width=True)

st.markdown("")


# ── PIPELINE ──────────────────────────────────────────────────────────────────

def run_pipeline(source, input_type, drugs):
    return analyze(source, drugs)


def generate_pdf(result):
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
    from reportlab.lib import colors
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.pagesizes import A4
    from io import BytesIO

    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    content = []

    # ── TITLE ─────────────────
    content.append(Paragraph("<b>ILS17 Clinical Analysis Report</b>", styles["Title"]))
    content.append(Spacer(1, 12))

    # ── SUMMARY TABLE ─────────────────
    summary_data = [
        ["Input Type", result["input_type"]],
        ["Tests Found", str(result["findings_count"])],
        ["Abnormal", str(result["abnormal_count"])],
        ["Interactions", str(result["interactions_count"])],
    ]

    table = Table(summary_data, colWidths=[150, 250])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.grey),
        ("BOX", (0, 0), (-1, -1), 1, colors.black),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    content.append(table)
    content.append(Spacer(1, 16))

    # ── SUMMARY TEXT ─────────────────
    content.append(Paragraph("<b>Summary</b>", styles["Heading2"]))
    content.append(Spacer(1, 6))
    content.append(Paragraph(result["report"].summary, styles["Normal"]))
    content.append(Spacer(1, 14))

    # ── CRITICAL FINDINGS ─────────────────
    if result["report"].critical_flags:
        content.append(Paragraph("<b>Critical Findings</b>", styles["Heading2"]))
        content.append(Spacer(1, 6))
        for f in result["report"].critical_flags:
            content.append(Paragraph(f"• {f}", styles["Normal"]))
        content.append(Spacer(1, 14))

    # ── ABNORMAL FINDINGS ─────────────────
    if result["report"].abnormal_findings:
        content.append(Paragraph("<b>Abnormal Findings</b>", styles["Heading2"]))
        content.append(Spacer(1, 6))
        for f in result["report"].abnormal_findings:
            content.append(Paragraph(f"• {f}", styles["Normal"]))
        content.append(Spacer(1, 14))

    # ── DRUG INTERACTIONS TABLE ─────────────────
    if result["interactions"]:
        content.append(Paragraph("<b>Drug Interactions</b>", styles["Heading2"]))
        content.append(Spacer(1, 8))

        interaction_data = [["Drugs", "Severity", "Effect", "Action"]]

        for i in result["interactions"]:
            interaction_data.append([
                Paragraph(f"{i['drug1']} + {i['drug2']}", styles["Normal"]),
                Paragraph(i["severity"], styles["Normal"]),
                Paragraph(i["effect"], styles["Normal"]),
                Paragraph(i["clinical_action"], styles["Normal"]),
            ])

        table = Table(interaction_data, colWidths=[120, 70, 150, 100])
        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("BOX", (0, 0), (-1, -1), 1, colors.black),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ]))

        content.append(table)
        content.append(Spacer(1, 16))

    # ── DISCLAIMER ─────────────────
    content.append(Paragraph("<b>Disclaimer</b>", styles["Heading3"]))
    content.append(Spacer(1, 6))
    content.append(Paragraph(
        "This report is generated by an AI system and should not replace professional medical judgment.",
        styles["Normal"]
    ))

    # ── BUILD PDF ─────────────────
    doc.build(content)
    buffer.seek(0)
    return buffer

# ── RUN ───────────────────────────────────────────────────────────────────────

if run:
    drugs = [d.strip().lower() for d in drugs_input.split(",") if d.strip()]

    # validate input
    active_input = None
    active_type  = None

    if uploaded is not None:
        active_type = "pdf"
    elif text_input and text_input.strip():
        active_type = "text"
    else:
        st.error("⚠  Please paste lab text or upload a PDF first.")
        st.stop()

    with st.spinner("Running pipeline..."):
        try:
            if active_type == "pdf":
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    tmp.write(uploaded.read())
                    tmp_path = tmp.name
                result = run_pipeline(tmp_path, "pdf", drugs)
                os.unlink(tmp_path)
            else:
                result = run_pipeline(text_input.strip(), "text", drugs)

        except Exception as e:
            st.error(f"Pipeline error: {e}")
            st.stop()

    if result["status"] == "no_findings":
        st.warning(result["message"])
        st.stop()

    # ── METRICS ROW ───────────────────────────────────────────────────────────

    st.markdown("### Analysis Report")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Tests Found",    result["findings_count"])
    m2.metric("Abnormal",       result["abnormal_count"])
    m3.metric("Interactions",   result["interactions_count"])
    m4.metric("Input Type",     result["input_type"].upper())

    st.markdown("")

    # ── SUMMARY ───────────────────────────────────────────────────────────────

    st.markdown(
        f'<div class="summary-box">{result["report"].summary}</div>',
        unsafe_allow_html=True,
    )

    st.markdown("")

    # ── CRITICAL FLAGS ────────────────────────────────────────────────────────

    critical_flags = result["report"].critical_flags
    if critical_flags:
        st.markdown("#### ⚠ Critical Values")
        for f in critical_flags:
            st.markdown(
                f'<div class="finding-row critical-row">'
                f'<span class="badge-critical">CRITICAL</span>&nbsp;&nbsp;{f}'
                f'</div>',
                unsafe_allow_html=True,
            )
        st.markdown("")

    # ── ABNORMAL FINDINGS ─────────────────────────────────────────────────────

    abnormal = result["report"].abnormal_findings
    if abnormal:
        st.markdown("#### Abnormal &amp; Borderline")
        for f in abnormal:
            is_border = f.startswith("Borderline")
            badge     = "badge-borderline" if is_border else "badge-abnormal"
            label     = "BORDERLINE" if is_border else "ABNORMAL"
            css       = "borderline-row" if is_border else "abnormal-row"
            st.markdown(
                f'<div class="finding-row {css}">'
                f'<span class="{badge}">{label}</span>&nbsp;&nbsp;{f}'
                f'</div>',
                unsafe_allow_html=True,
            )
        st.markdown("")

    # ── FULL LAB TABLE ────────────────────────────────────────────────────────

    st.markdown("#### All Lab Findings")

    import pandas as pd

    rows = result.get("rule_results", [])
    if rows:
        df = pd.DataFrame([{
            "Test":      r["test"],
            "Value":     r["value"],
            "Unit":      r["unit"],
            "Reference": r["reference_range_display"],
            "Status":    r["severity"].upper(),
            "Condition": r["condition"].replace("_", " "),
        } for r in rows])

        def color_status(val):
            colors = {
                "CRITICAL":   "color:#ff3d3d;font-weight:700",
                "ABNORMAL":   "color:#ffab00;font-weight:700",
                "BORDERLINE": "color:#00d4ff",
                "NORMAL":     "color:#00e676",
            }
            return colors.get(val, "")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Test":      st.column_config.TextColumn("Test",      width="medium"),
                "Value":     st.column_config.NumberColumn("Value",   width="small",  format="%.2f"),
                "Unit":      st.column_config.TextColumn("Unit",      width="small"),
                "Reference": st.column_config.TextColumn("Reference", width="medium"),
                "Status":    st.column_config.TextColumn("Status",    width="small"),
                "Condition": st.column_config.TextColumn("Condition", width="large"),
            },
        )

    st.markdown("")

    # ── DRUG INTERACTIONS ─────────────────────────────────────────────────────
     
    st.markdown("#### Drug Interactions")
    interactions = result.get("interactions", [])

    if interactions:
        for i in interactions:
            sev_css = f"int-{i['severity']}"
            d2 = i["drug2"]
            if d2.startswith("[lab]"):
                d2_display = f'<span style="color:#5a7080;font-size:18px">{d2}</span>'
            else:
                d2_display = d2
                

            st.markdown(f"""
            <div class="int-card {sev_css}">
              <div style="font-family:'Syne',sans-serif;font-size:20px;font-weight:700;margin-bottom:8px">
                {i['drug1']} <span style="color:#5a7080">+</span> {d2_display}
                &nbsp;<span class="badge-{'critical' if i['severity']=='high' else 'abnormal' if i['severity']=='medium' else 'borderline'}">{i['severity'].upper()}</span>
              </div>
              <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:6px;font-size:20px;color:#5a7080">
                <div>mechanism: <span style="color:#e2e8f0">{i['mechanism'].replace('_',' ')}</span></div>
                <div>effect: <span style="color:#e2e8f0">{i['effect'].replace('_',' ')}</span></div>
                <div>action: <span style="color:#e2e8f0">{i['clinical_action'].replace('_',' ')}</span></div>
                <div>source: <span style="color:#e2e8f0">{i['source']}</span></div>
              </div>
            </div>
            """, unsafe_allow_html=True)
    else:
        st.info("No drug interactions detected.")

    # ── DISCLAIMER ────────────────────────────────────────────────────────────

    st.markdown(
        f'<div class="disc-box">⚠ &nbsp;{result["report"].disclaimer}</div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    pdf_buffer = generate_pdf(result)

    st.download_button(
        label="📄 Download Full Report (PDF)",
        data=pdf_buffer,
        file_name="ILS17_Report.pdf",
        mime="application/pdf",
)