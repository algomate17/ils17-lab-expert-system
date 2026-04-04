import pandas as pd
from pathlib import Path
from core.models import LabFinding, RuleResult

DATA_PATH = Path("data/lab_rules.csv")

# ── LOAD RULES ONCE AT IMPORT TIME ───────────────────────────────────────────
def _load_rules() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df.columns = df.columns.str.strip().str.lower()

    # ensure required columns exist
    required_cols = {
        "test": "",
        "direction": "high",
        "severity": "normal",
        "condition": "",
        "unit": "",
        "threshold": None,
    }

    for col, default in required_cols.items():
        if col not in df.columns:
            df[col] = default

    # clean safely
    df["test"]      = df["test"].astype(str).str.strip().str.lower()
    df["direction"] = df["direction"].astype(str).str.strip().str.lower()
    df["severity"]  = df["severity"].astype(str).str.strip().str.lower()
    df["condition"] = df["condition"].astype(str).str.strip().str.lower()
    df["unit"]      = df["unit"].astype(str).str.strip()

    # numeric handling
    df["threshold"] = pd.to_numeric(df["threshold"], errors="coerce")

    # drop invalid thresholds
    df = df.dropna(subset=["threshold"])

    return df

RULES = _load_rules()

# ── SEVERITY RANKING ──────────────────────────────────────────────────────────
# used to pick the worst matching rule when multiple rules fire for one finding

SEVERITY_RANK = {
    "normal":     0,
    "borderline": 1,
    "abnormal":   2,
    "medium":     2,
    "high":       3,
    "critical":   4,
}

SEVERITY_MAP = {
    "low":    "borderline",
    "medium": "abnormal",
    "high":   "critical",
}


def _map_severity(raw: str) -> str:
    """
    Converts lab_rules.csv severity vocabulary
    (low / medium / high) → model vocabulary
    (borderline / abnormal / critical).
    """
    return SEVERITY_MAP.get(raw.strip().lower(), "abnormal")


# ── CORE MATCHING LOGIC ───────────────────────────────────────────────────────

def _match_finding(finding: LabFinding) -> RuleResult:
    """
    Finds all rules that apply to a single LabFinding and returns
    a RuleResult reflecting the worst (highest severity) match.
    If no rule matches, returns a normal RuleResult.
    """
    test_rules = RULES[RULES["test"] == finding.test]

    if test_rules.empty:
        # test exists in report but not in our rules CSV — return as normal
        return RuleResult(
            test=finding.test,
            value=finding.value,
            unit=finding.unit,
            severity="normal",
            condition="unknown_test",
            reference_range_display="not in database",
            source=finding.source,
        )

    matched_severity  = "normal"
    matched_condition = "normal"
    matched_ref_range = test_rules.iloc[0]["reference_range_display"]

    for _, rule in test_rules.iterrows():
        direction = rule["direction"]
        threshold = rule["threshold"]
        fired     = False

        if direction == "low"  and finding.value <= threshold:
            fired = True
        elif direction == "high" and finding.value >= threshold:
            fired = True

        if fired:
            mapped = _map_severity(rule["severity"])
            if SEVERITY_RANK.get(mapped, 0) > SEVERITY_RANK.get(matched_severity, 0):
                matched_severity  = mapped
                matched_condition = rule["condition"]
                matched_ref_range = rule["reference_range_display"]

    return RuleResult(
        test=finding.test,
        value=finding.value,
        unit=finding.unit,
        severity=matched_severity,
        condition=matched_condition,
        reference_range_display=matched_ref_range,
        source=finding.source,
    )


# ── BORDERLINE DETECTION ──────────────────────────────────────────────────────

def _check_borderline(finding: LabFinding) -> bool:
    """
    Returns True if the finding is within 10% of any threshold
    but did not cross it — used to upgrade normal → borderline.
    """
    test_rules = RULES[RULES["test"] == finding.test]

    for _, rule in test_rules.iterrows():
        threshold = rule["threshold"]
        direction = rule["direction"]
        margin    = threshold * 0.10

        if direction == "low"  and threshold < finding.value <= threshold + margin:
            return True
        if direction == "high" and threshold - margin <= finding.value < threshold:
            return True

    return False


# ── PUBLIC INTERFACE ──────────────────────────────────────────────────────────

def run_rules(findings: list[LabFinding]) -> list[RuleResult]:
    """
    Entry point called by app.py.
    Takes the full list of LabFindings from the extractor
    and returns a RuleResult for every finding.
    """
    results = []

    for finding in findings:
        result = _match_finding(finding)

        # upgrade normal → borderline if value is close to a threshold
        if result.severity == "normal" and _check_borderline(finding):
            result.severity  = "borderline"
            result.condition = "approaching_threshold"

        results.append(result)

    # sort output: critical first, then abnormal, borderline, normal
    results.sort(
        key=lambda r: SEVERITY_RANK.get(r.severity, 0),
        reverse=True,
    )

    return results