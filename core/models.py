from pydantic import BaseModel
from typing import Literal, Optional

# ── STAGE 1 OUTPUT — extractor.py produces these ─────────────────────────────

class LabFinding(BaseModel):
    test: str
    value: float
    unit: str
    source: Literal["text", "pdf"]

# ── STAGE 2 OUTPUT — rule_engine.py produces these ───────────────────────────

class RuleResult(BaseModel):
    test: str
    value: float
    unit: str
    severity: Literal["normal", "borderline", "abnormal", "critical"]
    condition: str
    reference_range_display: str
    source: Literal["text", "pdf"]

# ── STAGE 3 OUTPUT — risk_combiner.py produces these ─────────────────────────

class CompoundRisk(BaseModel):
    drug1: str
    drug2: str
    severity: Literal["high", "medium", "low"]
    mechanism: str
    effect: str
    clinical_action: Literal[
        "contraindicated",
        "avoid_combination",
        "adjust_dose",
        "monitor_closely",
        "separate_timing",
        "use_with_caution",
    ]
    source: str

# ── STAGE 4 OUTPUT — explainer.py produces this ──────────────────────────────

class ReportOutput(BaseModel):
    summary: str
    critical_flags: list[str]
    abnormal_findings: list[str]
    drug_interaction_notes: list[str]
    disclaimer: str