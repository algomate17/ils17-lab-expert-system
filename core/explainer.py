from core.models import RuleResult, CompoundRisk, ReportOutput

# ── CONDITION PLAIN LANGUAGE MAP ──────────────────────────────────────────────
# converts condition codes from lab_rules.csv → readable clinical phrases

CONDITION_LABELS = {
    # haematology
    "severe_anemia":              "severe anemia",
    "anemia":                     "anemia",
    "polycythemia":               "polycythemia (excess red blood cells)",
    "severe_polycythemia":        "severe polycythemia",
    "critical_bleeding":          "critical bleeding risk",
    "bleeding":                   "bleeding risk",
    "clotting":                   "clotting risk",
    "thrombocytosis":             "abnormally high platelet count",
    "leukopenia":                 "low white blood cell count",
    "leukocytosis":               "elevated white blood cell count",
    "severe_infection":           "severe infection or inflammatory response",
    "leukemia_suspected":         "markedly elevated WBC — haematology review needed",
    "severe_immunodeficiency":    "severely compromised immune function",
    "neutropenia":                "low neutrophil count — infection risk",
    "severe_neutropenia":         "critically low neutrophils — high infection risk",
    "neutrophilia":               "elevated neutrophils — possible infection",
    "severe_neutrophilia":        "severely elevated neutrophils",
    "lymphopenia":                "low lymphocyte count",
    "severe_lymphopenia":         "critically low lymphocytes",
    "lymphocytosis":              "elevated lymphocytes",
    "severe_lymphocytosis":       "markedly elevated lymphocytes",
    "microcytic_anemia":          "microcytic anemia — possible iron deficiency",
    "severe_microcytosis":        "severe microcytosis",
    "macrocytic_anemia":          "macrocytic anemia — possible B12 or folate deficiency",
    "severe_macrocytosis":        "severe macrocytosis",
    "hypochromia":                "hypochromia — reduced hemoglobin in red cells",
    "hyperchromia":               "hyperchromia",
    "spherocytosis_risk":         "possible spherocytosis",

    # kidney
    "ckd_risk":                   "early kidney function decline",
    "ckd":                        "chronic kidney disease",
    "ckd_stage3":                 "chronic kidney disease stage 3",
    "ckd_stage4":                 "chronic kidney disease stage 4",
    "severe_ckd":                 "severe chronic kidney disease",
    "renal_failure":              "renal failure",
    "kidney_dysfunction":         "kidney dysfunction",
    "uremia":                     "uremia — toxic waste buildup from kidney failure",
    "severe_uremia":              "severe uremia",

    # glucose / diabetes
    "severe_hypoglycemia":        "severe hypoglycemia — critically low blood sugar",
    "hypoglycemia":               "hypoglycemia — low blood sugar",
    "prediabetes":                "prediabetes",
    "diabetes":                   "diabetes mellitus",
    "uncontrolled_diabetes":      "poorly controlled diabetes",
    "hyperglycemic_crisis":       "hyperglycemic crisis",
    "severe_diabetes":            "severely uncontrolled diabetes",

    # electrolytes
    "severe_hyponatremia":        "severe low sodium — risk of brain swelling",
    "hyponatremia":               "low sodium (hyponatremia)",
    "hypernatremia":              "high sodium (hypernatremia)",
    "severe_hypernatremia":       "severe high sodium",
    "severe_hypokalemia":         "critically low potassium — cardiac risk",
    "hypokalemia":                "low potassium (hypokalemia)",
    "hyperkalemia":               "high potassium (hyperkalemia)",
    "critical_hyperkalemia":      "critically high potassium — cardiac arrest risk",
    "hypochloremia":              "low chloride",
    "severe_hypochloremia":       "severely low chloride",
    "hyperchloremia":             "high chloride",
    "severe_hyperchloremia":      "severely high chloride",
    "severe_hypocalcemia":        "critically low calcium — seizure risk",
    "hypocalcemia":               "low calcium",
    "hypercalcemia":              "high calcium",
    "severe_hypercalcemia":       "severely high calcium",
    "hypomagnesemia":             "low magnesium",
    "severe_hypomagnesemia":      "critically low magnesium",
    "hypermagnesemia":            "high magnesium",
    "severe_hypermagnesemia":     "severely high magnesium",
    "hypophosphatemia":           "low phosphorus",
    "severe_hypophosphatemia":    "critically low phosphorus",
    "hyperphosphatemia":          "high phosphorus",
    "severe_hyperphosphatemia":   "severely high phosphorus",
    "metabolic_acidosis":         "metabolic acidosis",
    "severe_metabolic_acidosis":  "severe metabolic acidosis",
    "metabolic_alkalosis":        "metabolic alkalosis",
    "severe_metabolic_alkalosis": "severe metabolic alkalosis",

    # liver
    "hepatocellular_damage":      "liver cell damage",
    "significant_hepatitis":      "significant liver inflammation",
    "severe_hepatitis":           "severe hepatitis",
    "hyperbilirubinemia":         "elevated bilirubin",
    "jaundice":                   "jaundice",
    "severe_jaundice":            "severe jaundice",
    "hepatic_failure_risk":       "risk of hepatic failure",
    "hypoalbuminemia":            "low albumin — possible liver or nutritional issue",
    "severe_hypoalbuminemia":     "severely low albumin",
    "cholestasis_risk":           "possible bile flow obstruction",
    "cholestasis":                "cholestasis — bile flow obstruction",
    "severe_cholestasis":         "severe cholestasis",
    "liver_stress":               "liver stress",
    "significant_liver_disease":  "significant liver disease",

    # cardiac
    "myocardial_injury":          "myocardial injury — cardiac marker elevated",
    "heart_attack":               "possible heart attack — urgent evaluation needed",
    "massive_mi":                 "possible massive myocardial infarction",
    "myocardial_stress":          "myocardial stress",
    "myocardial_infarction":      "possible myocardial infarction",
    "heart_failure_risk":         "possible heart failure",
    "heart_failure":              "heart failure",
    "severe_heart_failure":       "severe heart failure",
    "dyslipidemia":               "dyslipidemia — abnormal blood fats",
    "high_cholesterol":           "high cholesterol",
    "severe_dyslipidemia":        "severe dyslipidemia",
    "elevated_ldl":               "elevated LDL cholesterol",
    "high_ldl":                   "high LDL cholesterol",
    "very_high_ldl":              "very high LDL — cardiovascular risk",
    "low_hdl":                    "low HDL — reduced cardiovascular protection",
    "critically_low_hdl":         "critically low HDL",
    "hypertriglyceridemia":       "high triglycerides",
    "severe_hypertriglyceridemia":"severely high triglycerides — pancreatitis risk",

    # respiratory
    "hypoxemia":                  "low blood oxygen (hypoxemia)",
    "critical_hypoxemia":         "critically low blood oxygen",
    "hypercapnia":                "elevated CO2 — possible respiratory compromise",
    "respiratory_failure":        "respiratory failure",
    "hypocapnia":                 "low CO2 — possible hyperventilation",
    "hyperventilation":           "hyperventilation",
    "severe_acidosis":            "severe blood acidosis",
    "acidosis":                   "blood acidosis",
    "alkalosis":                  "blood alkalosis",
    "severe_alkalosis":           "severe blood alkalosis",

    # coagulation
    "coagulopathy":               "coagulation abnormality",
    "bleeding_risk":              "elevated bleeding risk",
    "critical_bleeding_risk":     "critical bleeding risk",
    "severe_coagulopathy":        "severe coagulation abnormality",
    "thrombosis_risk":            "possible thrombosis",
    "pe_dvt_suspected":           "possible pulmonary embolism or DVT",
    "dic_risk":                   "possible disseminated intravascular coagulation",

    # metabolic / inflammatory
    "hyperuricemia":              "elevated uric acid",
    "gout_risk":                  "gout risk",
    "severe_gout":                "severe gout",
    "tissue_hypoperfusion":       "possible tissue hypoperfusion",
    "sepsis_risk":                "possible sepsis",
    "lactic_acidosis":            "lactic acidosis",
    "inflammation":               "systemic inflammation",
    "severe_inflammation":        "severe systemic inflammation",
    "critical_inflammation":      "critical inflammatory response",
    "bacterial_infection":        "possible bacterial infection",
    "severe_sepsis":              "possible severe sepsis",
    "tissue_damage":              "tissue damage",
    "severe_tissue_damage":       "severe tissue damage",
    "muscle_damage":              "muscle damage",
    "rhabdomyolysis_risk":        "rhabdomyolysis risk — muscle breakdown",
    "rhabdomyolysis":             "rhabdomyolysis — severe muscle breakdown",

    # thyroid
    "hyperthyroidism":            "hyperthyroidism — overactive thyroid",
    "severe_hyperthyroidism":     "severe hyperthyroidism",
    "hypothyroidism":             "hypothyroidism — underactive thyroid",
    "severe_hypothyroidism":      "severe hypothyroidism",

    # vitamins / minerals
    "deficiency":                 "deficiency",
    "severe_deficiency":          "severe deficiency",
    "toxicity_risk":              "toxicity risk",
    "b12_deficiency":             "vitamin B12 deficiency",
    "severe_b12_deficiency":      "severe vitamin B12 deficiency",
    "folate_deficiency":          "folate deficiency",
    "severe_folate_deficiency":   "severe folate deficiency",
    "iron_deficiency":            "iron deficiency",
    "severe_iron_deficiency":     "severe iron deficiency",
    "iron_overload":              "iron overload",
    "hemochromatosis_risk":       "possible hemochromatosis",

    # pancreas / other
    "pancreatitis_risk":          "possible pancreatitis",
    "pancreatitis":               "pancreatitis",
    "severe_pancreatitis":        "severe pancreatitis",
    "prostate_risk":              "elevated PSA — prostate evaluation needed",
    "prostate_cancer_risk":       "high PSA — prostate cancer screening needed",
    "adrenal_insufficiency":      "adrenal insufficiency",
    "addisons_risk":              "possible Addison's disease",
    "hypercortisolism":           "elevated cortisol",
    "cushings_risk":              "possible Cushing's syndrome",

    # fallback
    "normal":                     "within normal range",
    "approaching_threshold":      "approaching abnormal threshold",
    "unknown_test":               "not in reference database",
}

# ── MECHANISM PLAIN LANGUAGE MAP ─────────────────────────────────────────────

MECHANISM_LABELS = {
    "cyp3a4_inhibition":          "CYP3A4 enzyme inhibition — slows drug metabolism",
    "cyp3a4_induction":           "CYP3A4 enzyme induction — speeds up drug metabolism",
    "cyp2d6_inhibition":          "CYP2D6 enzyme inhibition",
    "cyp2c9_inhibition":          "CYP2C9 enzyme inhibition",
    "cyp2c19_inhibition":         "CYP2C19 enzyme inhibition",
    "p_glycoprotein":             "P-glycoprotein efflux transporter interaction",
    "pharmacodynamic_synergy":    "additive or synergistic pharmacodynamic effect",
    "pharmacodynamic_antagonism": "opposing pharmacodynamic effect",
    "protein_binding":            "plasma protein binding competition",
    "renal_excretion":            "altered renal drug excretion",
    "hepatic_metabolism":         "altered hepatic drug metabolism",
    "qt_prolongation":            "QT interval prolongation — cardiac arrhythmia risk",
    "serotonergic":               "serotonergic pathway interaction",
    "adrenergic":                 "adrenergic pathway interaction",
    "anticoagulant_effect":       "compounding anticoagulant effect",
    "photosensitivity":           "increased photosensitivity",
    "sedation":                   "additive CNS sedation",
    "hypoglycemia":               "compounding blood glucose lowering",
    "hypotension":                "additive blood pressure lowering",
    "nephrotoxicity":             "combined nephrotoxic effect",
    "hepatotoxicity":             "combined hepatotoxic effect",
    "immunosuppression":          "compounding immunosuppressive effect",
    "electrolyte_imbalance":      "electrolyte disruption",
    "absorption_interference":    "impaired drug absorption",
    "drug_lab_interaction":       "drug effect on lab value",
    "activity_increase":          "increased drug activity",
    "activity_decrease":          "decreased drug activity",
    "metabolism_increase":        "increased drug metabolism",
    "metabolism_decrease":        "decreased drug metabolism",
    "serum_level_increase":       "elevated serum drug levels",
    "serum_level_decrease":       "reduced serum drug levels",
    "unknown":                    "mechanism not classified",
}

# ── ACTION PLAIN LANGUAGE MAP ─────────────────────────────────────────────────

ACTION_LABELS = {
    "contraindicated":    "CONTRAINDICATED — do not use together",
    "avoid_combination":  "avoid this combination",
    "adjust_dose":        "dose adjustment required",
    "monitor_closely":    "monitor closely",
    "separate_timing":    "separate administration timing",
    "use_with_caution":   "use with caution",
}

SEVERITY_RANK = {"critical": 4, "abnormal": 3, "borderline": 2, "normal": 1}
INT_RANK      = {"high": 3, "medium": 2, "low": 1}


# ── HELPERS ───────────────────────────────────────────────────────────────────

def _label(condition: str) -> str:
    return CONDITION_LABELS.get(condition, condition.replace("_", " "))

def _mech(mechanism: str) -> str:
    return MECHANISM_LABELS.get(mechanism, mechanism.replace("_", " "))

def _action(action: str) -> str:
    return ACTION_LABELS.get(action, action.replace("_", " "))


# ── SUMMARY BUILDER ───────────────────────────────────────────────────────────

def _build_summary(
    rule_results: list[RuleResult],
    interactions: list[CompoundRisk],
) -> str:
    critical   = [r for r in rule_results if r.severity == "critical"]
    abnormal   = [r for r in rule_results if r.severity == "abnormal"]
    borderline = [r for r in rule_results if r.severity == "borderline"]
    normal     = [r for r in rule_results if r.severity == "normal"]
    high_int   = [i for i in interactions if i.severity == "high"]
    medium_int = [i for i in interactions if i.severity == "medium"]

    parts = []

    total = len(rule_results)
    parts.append(f"Analysis completed for {total} lab value(s).")

    if not critical and not abnormal and not borderline:
        parts.append("All values are within normal reference ranges.")
    else:
        flags = []
        if critical:
            flags.append(
                f"{len(critical)} critical value(s) requiring immediate attention"
            )
        if abnormal:
            flags.append(f"{len(abnormal)} abnormal value(s)")
        if borderline:
            flags.append(f"{len(borderline)} borderline value(s)")
        if normal:
            flags.append(f"{len(normal)} normal value(s)")
        parts.append("Findings include: " + ", ".join(flags) + ".")

    if high_int:
        parts.append(
            f"{len(high_int)} high-severity drug interaction(s) detected — "
            "immediate clinical review recommended."
        )
    elif medium_int:
        parts.append(
            f"{len(medium_int)} moderate drug interaction(s) detected — "
            "monitoring advised."
        )
    elif interactions:
        parts.append(
            f"{len(interactions)} low-severity drug interaction(s) noted."
        )

    return " ".join(parts)


# ── CRITICAL FLAGS BUILDER ────────────────────────────────────────────────────

def _build_critical_flags(rule_results: list[RuleResult]) -> list[str]:
    flags = []
    for r in rule_results:
        if r.severity != "critical":
            continue
        flags.append(
            f"{r.test.upper()} is {r.value} {r.unit} "
            f"(reference: {r.reference_range_display}) — "
            f"{_label(r.condition)}. Immediate clinical attention required."
        )
    return flags


# ── ABNORMAL FINDINGS BUILDER ─────────────────────────────────────────────────

def _build_abnormal_findings(rule_results: list[RuleResult]) -> list[str]:
    findings = []

    for r in rule_results:
        if r.severity not in ("abnormal", "borderline"):
            continue

        direction = ""
        # infer direction from condition name for context
        low_keywords  = ["deficiency", "low", "hypo", "anemia", "penia",
                         "insufficiency", "hypoglycemia", "acidosis"]
        high_keywords = ["elevated", "high", "hyper", "osis", "emia",
                         "failure", "crisis", "toxicity"]

        cond = r.condition.lower()
        if any(k in cond for k in low_keywords):
            direction = "below normal"
        elif any(k in cond for k in high_keywords):
            direction = "above normal"

        prefix = (
            "Borderline:" if r.severity == "borderline"
            else "Abnormal: "
        )
        dir_str = f" ({direction})" if direction else ""

        findings.append(
            f"{prefix} {r.test} is {r.value} {r.unit}{dir_str} "
            f"(reference: {r.reference_range_display}) — "
            f"suggests {_label(r.condition)}."
        )

    return findings


# ── DRUG INTERACTION NOTES BUILDER ────────────────────────────────────────────

def _build_interaction_notes(interactions: list[CompoundRisk]) -> list[str]:
    notes = []

    for i in interactions:
        # distinguish drug-lab from drug-drug
        if str(i.drug2).startswith("[lab]"):
            lab_part = i.drug2.replace("[lab] ", "")
            notes.append(
                f"{i.drug1.title()} with lab finding {lab_part}: "
                f"{_label(i.effect)} — {_mech(i.mechanism)}. "
                f"Recommended action: {_action(i.clinical_action)}."
            )
        else:
            notes.append(
                f"{i.drug1.title()} + {i.drug2.title()}: "
                f"{_label(i.effect)} via {_mech(i.mechanism)}. "
                f"Severity: {i.severity.upper()}. "
                f"Recommended action: {_action(i.clinical_action)}."
            )

    return notes


# ── PUBLIC INTERFACE ──────────────────────────────────────────────────────────

def generate_report(
    rule_results: list[RuleResult],
    interactions: list[CompoundRisk],
) -> ReportOutput:
    """
    Entry point called by app.py.
    Fully deterministic — no API calls, no external dependencies.
    Produces a structured ReportOutput from rule_results and interactions.
    """
    rule_results = sorted(
        rule_results,
        key=lambda r: SEVERITY_RANK.get(r.severity, 0),
        reverse=True,
    )
    interactions = sorted(
        interactions,
        key=lambda i: INT_RANK.get(i.severity, 0),
        reverse=True,
    )

    return ReportOutput(
        summary=_build_summary(rule_results, interactions),
        critical_flags=_build_critical_flags(rule_results),
        abnormal_findings=_build_abnormal_findings(rule_results),
        drug_interaction_notes=_build_interaction_notes(interactions),
        disclaimer=(
            "This report is AI-generated and is not a substitute for "
            "professional clinical judgment. All findings must be reviewed "
            "by a qualified healthcare provider."
        ),
    )