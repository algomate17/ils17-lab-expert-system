# ILS17 — International Lab System

A clinical analysis system that processes lab reports and detects abnormal values, drug interactions, and risk factors.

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



