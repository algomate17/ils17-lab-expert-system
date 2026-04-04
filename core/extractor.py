import re
import pdfplumber
from pathlib import Path
from core.models import LabFinding

# ── LAB NAME SYNONYM MAP ──────────────────────────────────────────────────────
# maps common abbreviations and alternate names → canonical test name
# canonical name must match exactly what's in lab_rules.csv

SYNONYMS = {
    # haematology
    "hb":                   "hemoglobin",
    "hgb":                  "hemoglobin",
    "haemoglobin":          "hemoglobin",
    "rbc count":            "rbc",
    "red blood cells":      "rbc",
    "red blood cell count": "rbc",
    "wbc count":            "wbc",
    "white blood cells":    "wbc",
    "white blood count":    "wbc",
    "leukocytes":           "wbc",
    "plt":                  "platelets",
    "thrombocytes":         "platelets",
    "platelet count":       "platelets",
    "haematocrit":          "hematocrit",
    "hct":                  "hematocrit",
    "pcv":                  "hematocrit",
    "mean corpuscular volume": "mcv",
    "mean corpuscular hemoglobin": "mch",
    "mean corpuscular hemoglobin concentration": "mchc",
    "neutrophil":           "neutrophils",
    "neutrophil count":     "neutrophils",
    "lymphocyte":           "lymphocytes",
    "lymphocyte count":     "lymphocytes",

    # kidney
    "serum creatinine":     "creatinine",
    "s.creatinine":         "creatinine",
    "blood urea nitrogen":  "bun",
    "glomerular filtration rate": "egfr",
    "estimated gfr":        "egfr",
    "gfr":                  "egfr",
    "blood urea":           "urea",
    "serum urea":           "urea",

    # glucose / diabetes
    "fasting glucose":      "glucose",
    "blood glucose":        "glucose",
    "fbs":                  "glucose",
    "rbs":                  "glucose",
    "glycated hemoglobin":  "hba1c",
    "glycosylated hemoglobin": "hba1c",
    "a1c":                  "hba1c",

    # electrolytes
    "na":                   "sodium",
    "na+":                  "sodium",
    "serum sodium":         "sodium",
    "k":                    "potassium",
    "k+":                   "potassium",
    "serum potassium":      "potassium",
    "cl":                   "chloride",
    "cl-":                  "chloride",
    "serum chloride":       "chloride",
    "serum calcium":        "calcium",
    "ca":                   "calcium",
    "ca2+":                 "calcium",
    "serum magnesium":      "magnesium",
    "mg":                   "magnesium",
    "serum phosphorus":     "phosphorus",
    "phosphate":            "phosphorus",
    "hco3":                 "bicarbonate",
    "hco3-":                "bicarbonate",
    "serum bicarbonate":    "bicarbonate",

    # liver
    "alanine aminotransferase":   "alt",
    "alanine transaminase":       "alt",
    "sgpt":                       "alt",
    "aspartate aminotransferase": "ast",
    "aspartate transaminase":     "ast",
    "sgot":                       "ast",
    "alkaline phosphatase":       "alk_phos",
    "alp":                        "alk_phos",
    "total bilirubin":            "bilirubin",
    "serum bilirubin":            "bilirubin",
    "tbil":                       "bilirubin",
    "gamma glutamyl transferase": "ggt",
    "gamma gt":                   "ggt",
    "serum albumin":              "albumin",
    "total protein":              "total_protein",

    # cardiac
    "troponin i":           "troponin",
    "troponin t":           "troponin",
    "cardiac troponin":     "troponin",
    "ck-mb":                "ckmb",
    "creatine kinase mb":   "ckmb",
    "b-type natriuretic peptide": "bnp",
    "brain natriuretic peptide":  "bnp",
    "total cholesterol":    "cholesterol",
    "serum cholesterol":    "cholesterol",
    "low density lipoprotein":  "ldl",
    "ldl cholesterol":          "ldl",
    "high density lipoprotein": "hdl",
    "hdl cholesterol":          "hdl",
    "serum triglycerides":  "triglycerides",
    "tg":                   "triglycerides",

    # respiratory / abg
    "oxygen saturation":    "spo2",
    "o2 saturation":        "spo2",
    "o2 sat":               "spo2",
    "carbon dioxide":       "co2",
    "pco2":                 "co2",
    "arterial ph":          "ph",
    "blood ph":             "ph",

    # coagulation
    "prothrombin time":     "pt",
    "partial thromboplastin time": "aptt",
    "activated partial thromboplastin time": "aptt",
    "ptt":                  "aptt",
    "international normalised ratio": "inr",
    "d dimer":              "d_dimer",
    "d-dimer":              "d_dimer",

    # metabolic / inflammatory
    "uric acid":            "uric_acid",
    "serum urate":          "uric_acid",
    "blood lactate":        "lactate",
    "serum lactate":        "lactate",
    "c-reactive protein":   "crp",
    "c reactive protein":   "crp",
    "erythrocyte sedimentation rate": "esr",
    "procalcitonin":        "procalcitonin",
    "pct":                  "procalcitonin",
    "lactic dehydrogenase": "ldh",
    "lactate dehydrogenase": "ldh",
    "creatine kinase":      "ck",
    "creatine phosphokinase": "ck",
    "cpk":                  "ck",

    # thyroid
    "thyroid stimulating hormone": "tsh",
    "thyrotropin":          "tsh",
    "thyroxine":            "t4",
    "free t4":              "t4",
    "triiodothyronine":     "t3",
    "free t3":              "t3",

    # vitamins / minerals
    "25-hydroxyvitamin d":  "vitamin_d",
    "25-oh vitamin d":      "vitamin_d",
    "vit d":                "vitamin_d",
    "cobalamin":            "vitamin_b12",
    "vit b12":              "vitamin_b12",
    "folic acid":           "folate",
    "serum folate":         "folate",
    "serum ferritin":       "ferritin",
    "serum iron":           "iron",
    "total iron binding capacity": "tibc",

    # pancreas / other
    "serum amylase":        "amylase",
    "serum lipase":         "lipase",
    "prostate specific antigen": "psa",
    "morning cortisol":     "cortisol",
    "serum cortisol":       "cortisol",
}

# ── UNIT NORMALISATION ────────────────────────────────────────────────────────
# maps unit variants → canonical unit stored in lab_rules.csv

UNIT_ALIASES = {
    "g/dl":     "g/dL",
    "g/l":      "g/dL",       # will need value ÷ 10
    "mg/dl":    "mg/dL",
    "mg/l":     "mg/dL",      # will need value ÷ 10 for some tests
    "meq/l":    "mEq/L",
    "mmol/l":   "mmol/L",
    "µg/dl":    "µg/dL",
    "ug/dl":    "µg/dL",
    "ng/ml":    "ng/mL",
    "pg/ml":    "pg/mL",
    "iu/l":     "U/L",
    "u/l":      "U/L",
    "mu/l":     "mIU/L",
    "miu/l":    "mIU/L",
    "mm/hr":    "mm/hr",
    "mm/h":     "mm/hr",
    "fl":       "fL",
    "pg":       "pg",
    "%":        "%",
    "ratio":    "ratio",
    "seconds":  "seconds",
    "sec":      "seconds",
    "mmhg":     "mmHg",
    "µg/ml":    "µg/mL",
    "ug/ml":    "µg/mL",
    "µiu/ml":   "µIU/mL",
    "uiu/ml":   "µIU/mL",
    "/µl":      "/µL",
    "/ul":      "/µL",
    "m/µl":     "M/µL",
    "m/ul":     "M/µL",
    "million/µl": "M/µL",
    "10^3/µl":  "/µL",
    "10^6/µl":  "M/µL",
}

# ── REGEX PATTERN ─────────────────────────────────────────────────────────────
# matches:  "Hemoglobin   :   13.5   g/dL"
#           "HbA1c = 7.2%"
#           "Sodium 138 mEq/L"
#           "WBC: 11.2 x10^3/µL"

LAB_PATTERN = re.compile(
    r"([A-Za-z][A-Za-z0-9 _\-\./]*?)"          # test name
    r"\s*[:\-=]?\s*"                             # separator
    r"([\d]+\.?[\d]*)"                           # numeric value
    r"\s*"
    r"(g/dL|g/dL|g/L|mg/dL|mg/L|mEq/L|mmol/L"  # unit group
    r"|µg/dL|ug/dL|ng/mL|pg/mL|µg/mL|ug/mL"
    r"|IU/L|U/L|mIU/L|MIU/L|µIU/mL|uIU/mL"
    r"|mm/hr|mm/h|fL|pg|%|ratio|seconds|sec"
    r"|mmHg|/µL|/uL|M/µL|M/uL|x10\^3/µL"
    r"|million/µL|10\^3/µL|10\^6/µL)?",
    re.IGNORECASE,
)


def normalise_name(raw: str) -> str:
    cleaned = raw.strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return SYNONYMS.get(cleaned, cleaned)


def normalise_unit(raw: str) -> str:
    if not raw:
        return ""
    return UNIT_ALIASES.get(raw.strip().lower(), raw.strip())


def parse_findings(text: str, source: str) -> list[LabFinding]:
    findings = []
    seen = set()

    for match in LAB_PATTERN.finditer(text):
        raw_name  = match.group(1)
        raw_value = match.group(2)
        raw_unit  = match.group(3) or ""

        name  = normalise_name(raw_name)
        value = float(raw_value)
        unit  = normalise_unit(raw_unit)

        # skip if name is too short or purely numeric (false positive)
        if len(name) < 2 or name.isdigit():
            continue

        # deduplicate — keep first occurrence
        if name in seen:
            continue
        seen.add(name)

        findings.append(LabFinding(
            test=name,
            value=value,
            unit=unit,
            source=source,
        ))

    return findings


# ── PUBLIC INTERFACE ──────────────────────────────────────────────────────────

def extract(content: str, input_type: str) -> list[LabFinding]:
    """
    Entry point called by app.py.
    content  : raw text string (input_type='text')
               or file path string (input_type='pdf')
    input_type: 'text' | 'pdf'
    """
    if input_type == "text":
        return _extract_from_text(content)
    elif input_type == "pdf":
        return _extract_from_pdf(content)
    else:
        raise ValueError(f"Unsupported input_type: {input_type}")


def _extract_from_text(text: str) -> list[LabFinding]:
    if not text or len(text.strip()) < 10:
        raise ValueError("Input text is empty or too short to contain lab values.")
    return parse_findings(text, source="text")


def _extract_from_pdf(path: str) -> list[LabFinding]:
    full_text = ""

    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            # try table extraction first — handles structured lab report layouts
            tables = page.extract_tables()
            if tables:
                for table in tables:
                    for row in table:
                        if row:
                            full_text += " ".join(
                                str(cell) for cell in row if cell
                            ) + "\n"
            else:
                # fallback to raw text for non-tabular pages
                page_text = page.extract_text()
                if page_text:
                    full_text += page_text + "\n"

    if not full_text or len(full_text.strip()) < 50:
        raise ValueError(
            "PDF appears to be scanned or image-based — "
            "text extraction returned no content. OCR not yet supported."
        )

    return parse_findings(full_text, source="pdf")