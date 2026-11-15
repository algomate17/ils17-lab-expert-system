# ILS17: Al Clinical Lab & Drug Interaction System

ILS17 is a Python application that extracts laboratory values from text and PDF reports and checks them against clinical rules. It flags abnormal and critical results and detects drug-drug and drug- laboratory interactions, graded by severity. Analysis logic and clinical data are kept separate from the interface. Results appear in a Streamlit dashboard and can be exported as a PDF report, to support early clinical review.

---

## Overview

ILS17 processes clinical lab data from multiple input formats and applies rule-based medical logic to generate structured insights.

The system is designed to assist in early detection of risk patterns and support clinical decision-making.

---

## What It Does

- Accepts input as:
  - Raw lab report text  
  - Uploaded PDF reports  

- Extracts laboratory values automatically  

- Identifies:
  - Abnormal and critical lab values  
  - Clinical conditions based on thresholds  

- Detects:
  - Drug–drug interactions  
  - Drug–lab interactions  

- Generates:
  - Structured clinical summary  
  - Categorized findings (critical, abnormal)  
  - Interaction analysis with severity  

- Displays:
  - Clean dashboard UI (Streamlit)  
  - Tabulated lab findings  
  - Highlighted risk indicators  

- Exports:
  - Downloadable PDF clinical report  

---

## Tech Stack

- Python  
- Streamlit  
- Pandas  
- Pydantic  
- ReportLab  

---


## Structure

- core/ → analysis logic  
- data/ → clinical datasets  
- app.py → processing pipeline  
- streamlit_app.py → UI  
- requirements.txt → dependencies  

---


## Run Locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

---

## Author

**Jeet Maru**

LinkedIn: [jeetmaru17](https://www.linkedin.com/in/jeetmaru17)



