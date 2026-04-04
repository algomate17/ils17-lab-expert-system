import pandas as pd
from pathlib import Path
from core.models import LabFinding, RuleResult, CompoundRisk

DATA_PATH = Path("data/drug_interactions.csv")

# ── LOAD INTERACTIONS ONCE AT IMPORT TIME ─────────────────────────────────────

def _load_interactions() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    df.columns = df.columns.str.strip().str.lower()

    # required base fields (exist in your CSV)
    df["drug1"] = df["drug1"].astype(str).str.strip().str.lower()
    df["drug2"] = df["drug2"].astype(str).str.strip().str.lower()

   
    df["severity"] = (
        df["severity"]
        .astype(str)
        .str.strip()
        .str.lower()
        .replace({
            "moderate": "medium",
            "severe": "high",
            "mild": "low",
        })
    )

    df["mechanism"] = df["mechanism"].astype(str).str.strip().str.lower()

    # ── FIX: map raw_description → effect ──
    if "effect" not in df.columns:
        if "raw_description" in df.columns:
            df["effect"] = df["raw_description"]
        else:
            df["effect"] = ""

    # ── FIX: add missing columns ──
    if "clinical_action" not in df.columns:
        df["clinical_action"] = "monitor_closely"  

    if "source" not in df.columns:
        df["source"] = "drug_interactions.csv"

    # clean new fields
    df["effect"] = df["effect"].astype(str).str.strip().str.lower()
    df["clinical_action"] = df["clinical_action"].astype(str).str.strip().str.lower()
    df["source"] = df["source"].astype(str).str.strip()

    return df

INTERACTIONS = _load_interactions()

# ── DRUG–LAB INTERACTION RULES ────────────────────────────────────────────────
# These are not in the CSV — they are hardcoded clinical rules
# Format: (drug, test, direction, threshold, severity, effect, action)
# direction: "high" = value >= threshold triggers, "low" = value <= threshold

DRUG_LAB_RULES = [
    # metformin contraindicated with poor kidney function
    ("metformin",     "creatinine", "high", 1.5,  "high",   "lactic_acidosis_risk",       "avoid_combination"),
    ("metformin",     "egfr",       "low",  45,   "high",   "lactic_acidosis_risk",       "avoid_combination"),

    # NSAIDs worsen kidney function
    ("ibuprofen",     "creatinine", "high", 1.5,  "high",   "nephrotoxicity",             "avoid_combination"),
    ("naproxen",      "creatinine", "high", 1.5,  "medium", "nephrotoxicity",             "monitor_closely"),
    ("diclofenac",    "creatinine", "high", 1.5,  "medium", "nephrotoxicity",             "monitor_closely"),

    # warfarin + abnormal INR
    ("warfarin",      "inr",        "high", 3.0,  "high",   "critical_bleeding_risk",     "adjust_dose"),
    ("warfarin",      "inr",        "low",  1.5,  "medium", "subtherapeutic_anticoag",    "adjust_dose"),

    # statins + elevated CK (rhabdomyolysis risk)
    ("atorvastatin",  "ck",         "high", 500,  "high",   "rhabdomyolysis_risk",        "avoid_combination"),
    ("simvastatin",   "ck",         "high", 500,  "high",   "rhabdomyolysis_risk",        "avoid_combination"),
    ("rosuvastatin",  "ck",         "high", 500,  "high",   "rhabdomyolysis_risk",        "avoid_combination"),

    # ACE inhibitors + high potassium
    ("lisinopril",    "potassium",  "high", 5.5,  "high",   "hyperkalemia_worsening",     "avoid_combination"),
    ("enalapril",     "potassium",  "high", 5.5,  "high",   "hyperkalemia_worsening",     "avoid_combination"),
    ("ramipril",      "potassium",  "high", 5.5,  "high",   "hyperkalemia_worsening",     "avoid_combination"),

    # digoxin + low potassium (toxicity risk)
    ("digoxin",       "potassium",  "low",  3.5,  "high",   "digoxin_toxicity_risk",      "monitor_closely"),
    ("digoxin",       "potassium",  "low",  3.0,  "high",   "digoxin_toxicity_risk",      "avoid_combination"),

    # aminoglycosides + kidney impairment
    ("gentamicin",    "creatinine", "high", 1.2,  "high",   "nephrotoxicity",             "adjust_dose"),
    ("tobramycin",    "creatinine", "high", 1.2,  "high",   "nephrotoxicity",             "adjust_dose"),
    ("amikacin",      "creatinine", "high", 1.2,  "high",   "nephrotoxicity",             "adjust_dose"),

    # insulin + very low glucose
    ("insulin",       "glucose",    "low",  70,   "high",   "severe_hypoglycemia_risk",   "adjust_dose"),

    # sulfonylureas + low glucose
    ("glibenclamide", "glucose",    "low",  70,   "high",   "hypoglycemia_risk",          "adjust_dose"),
    ("glipizide",     "glucose",    "low",  70,   "medium", "hypoglycemia_risk",          "monitor_closely"),
    ("gliclazide",    "glucose",    "low",  70,   "medium", "hypoglycemia_risk",          "monitor_closely"),

    # diuretics + electrolyte imbalance
    ("furosemide",    "potassium",  "low",  3.5,  "high",   "hypokalemia_worsening",      "monitor_closely"),
    ("furosemide",    "sodium",     "low",  130,  "high",   "hyponatremia_worsening",     "monitor_closely"),
    ("hydrochlorothiazide", "potassium", "low", 3.5, "medium", "hypokalemia_risk",        "monitor_closely"),

    # lithium + kidney impairment
    ("lithium",       "creatinine", "high", 1.5,  "high",   "lithium_toxicity_risk",      "adjust_dose"),
    ("lithium",       "egfr",       "low",  60,   "high",   "lithium_toxicity_risk",      "adjust_dose"),

    # hepatotoxic drugs + elevated liver enzymes
    ("isoniazid",     "alt",        "high", 120,  "high",   "hepatotoxicity",             "avoid_combination"),
    ("rifampicin",    "alt",        "high", 120,  "high",   "hepatotoxicity",             "avoid_combination"),
    ("paracetamol",   "alt",        "high", 168,  "high",   "hepatotoxicity",             "avoid_combination"),
    ("acetaminophen", "alt",        "high", 168,  "high",   "hepatotoxicity",             "avoid_combination"),

    # anticoagulants + low platelets
    ("warfarin",      "platelets",  "low",  50000,  "high", "critical_bleeding_risk",     "avoid_combination"),
    ("heparin",       "platelets",  "low",  50000,  "high", "critical_bleeding_risk",     "avoid_combination"),
    ("rivaroxaban",   "platelets",  "low",  50000,  "high", "bleeding_risk",              "monitor_closely"),

    # contrast dye + kidney impairment
    ("contrast_dye",  "creatinine", "high", 1.5,  "high",   "contrast_nephropathy",       "avoid_combination"),
    ("contrast_dye",  "egfr",       "low",  45,   "high",   "contrast_nephropathy",       "avoid_combination"),

    # antipsychotics + prolonged QT (via low potassium)
    ("haloperidol",   "potassium",  "low",  3.5,  "high",   "qt_prolongation_risk",       "monitor_closely"),
    ("quetiapine",    "potassium",  "low",  3.5,  "medium", "qt_prolongation_risk",       "monitor_closely"),

    # corticosteroids + high glucose
    ("prednisolone",  "glucose",    "high", 126,  "medium", "steroid_induced_diabetes",   "monitor_closely"),
    ("dexamethasone", "glucose",    "high", 126,  "medium", "steroid_induced_diabetes",   "monitor_closely"),

    # allopurinol + kidney impairment
    ("allopurinol",   "egfr",       "low",  30,   "high",   "allopurinol_toxicity",       "adjust_dose"),

    # spironolactone + high potassium
    ("spironolactone","potassium",  "high", 5.0,  "high",   "hyperkalemia_risk",          "avoid_combination"),
]


# ── DRUG–DRUG LOOKUP ──────────────────────────────────────────────────────────

def _get_drug_drug_interactions(drugs: list[str]) -> list[CompoundRisk]:
    if len(drugs) < 2:
        return []

    found = []
    checked_pairs = set()

    for i in range(len(drugs)):
        for j in range(i + 1, len(drugs)):
            a, b = drugs[i], drugs[j]
            pair = tuple(sorted([a, b]))

            if pair in checked_pairs:
                continue
            checked_pairs.add(pair)

            # bidirectional lookup
            match = INTERACTIONS[
                ((INTERACTIONS["drug1"] == a) & (INTERACTIONS["drug2"] == b)) |
                ((INTERACTIONS["drug1"] == b) & (INTERACTIONS["drug2"] == a))
       ]

            for _, row in match.iterrows():
                found.append(CompoundRisk(
                    drug1=a,
                    drug2=b,
                    severity=row.get("severity", ""),
                    mechanism=row.get("mechanism", ""),
                    effect=row.get("effect", ""),
                    clinical_action=row.get("clinical_action", "consult physician"),
                    source=row.get("source", "drug_interactions.csv"),
                ))

    # sort: high → medium → low
    severity_rank = {"high": 3, "medium": 2, "low": 1}
    found.sort(key=lambda r: severity_rank.get(r.severity, 0), reverse=True)

    return found


# ── DRUG–LAB LOOKUP ───────────────────────────────────────────────────────────

def _get_drug_lab_interactions(
    drugs: list[str],
    findings: list[LabFinding],
) -> list[CompoundRisk]:

    if not drugs or not findings:
        return []

    # build a quick lookup dict: test_name → value
    lab_values = {f.test: f.value for f in findings}
    found = []

    for drug in drugs:
        for rule in DRUG_LAB_RULES:
            r_drug, r_test, r_dir, r_thresh, r_sev, r_effect, r_action = rule

            if drug != r_drug:
                continue
            if r_test not in lab_values:
                continue

            value  = lab_values[r_test]
            fired  = (r_dir == "high" and value >= r_thresh) or \
                     (r_dir == "low"  and value <= r_thresh)

            if fired:
                found.append(CompoundRisk(
                    drug1=drug,
                    drug2=f"[lab] {r_test}={value}",
                    severity=r_sev,
                    mechanism="drug_lab_interaction",
                    effect=r_effect,
                    clinical_action=r_action,
                    source="clinical_rules",
                ))

    severity_rank = {"high": 3, "medium": 2, "low": 1}
    found.sort(key=lambda r: severity_rank.get(r.severity, 0), reverse=True)

    return found


# ── PUBLIC INTERFACE ──────────────────────────────────────────────────────────

def combine_risks(
    findings: list[LabFinding],
    drugs: list[str],
) -> list[CompoundRisk]:
    """
    Entry point called by app.py.
    Combines drug–drug and drug–lab interactions
    into a single sorted list of CompoundRisk objects.
    """
    drugs = [d.strip().lower() for d in drugs]

    ddi  = _get_drug_drug_interactions(drugs)
    dli  = _get_drug_lab_interactions(drugs, findings)
    all_risks = ddi + dli

    # final sort across both lists combined
    severity_rank = {"high": 3, "medium": 2, "low": 1}
    all_risks.sort(key=lambda r: severity_rank.get(r.severity, 0), reverse=True)

    return all_risks