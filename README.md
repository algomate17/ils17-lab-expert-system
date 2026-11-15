<<<<<<< HEAD
# ILS17: Al Clinical Lab & Drug Interaction System

ILS17 is a Python application that extracts laboratory values from text and PDF reports and checks them against clinical rules. It flags abnormal and critical results and detects drug-drug and drug-laboratory interactions, graded by severity. Analysis logic and clinical data are kept separate from the interface. Results appear in a Streamlit dashboard and can be exported as a PDF report, to support early clinical review.
=======


# ILS17: AI Clinical Lab and Drug Interaction System

ILS17 is a Python-based clinical decision-support application that processes laboratory reports from text and PDF inputs to identify abnormal and critical results, evaluate clinical conditions using predefined rules, and detect potential drug–drug and drug–laboratory interactions. It combines automated data extraction, rule-based clinical analysis, and severity classification in a modular system, presenting structured findings through an interactive Streamlit dashboard with downloadable PDF reports to support preliminary clinical review.


## Screenshots

### 1. Text Input Interface

![Text Input Interface](screenshots/text_input.png)

### 2. PDF Input Interface

![PDF Input Interface](screenshots/pdf_input.png)

### 3. Laboratory Analysis Results

![Laboratory Analysis Results](screenshots/analysis_results.png)

### 4. Structured Clinical Lab Analysis

![Structured Clinical Lab Analysis](screenshots/clinical_analysis.png)

### 5. Drug Interaction and Risk Analysis

![Drug Interaction and Risk Analysis](screenshots/drug_interactions.png)

### 6. Generated Clinical Report

![Generated Clinical Report](screenshots/clinical_report.png)
>>>>>>> 224e1f6 (Update ILS17 README and add application screenshots)

---

## Key Features

- **Multiple Input Formats:** Accepts laboratory reports through raw text input and PDF file uploads.
- **Automated Data Extraction:** Extracts laboratory test names, measured values, and associated units from submitted reports.
- **Laboratory Assessment:** Evaluates extracted results against predefined clinical reference ranges and thresholds.
- **Abnormality Detection:** Identifies and categorises abnormal and critical laboratory findings.
- **Clinical Rule Evaluation:** Applies predefined clinical rules to identify potential conditions and risk patterns.
- **Drug–Drug Interaction Analysis:** Identifies potential interactions between medications.
- **Drug–Laboratory Interaction Analysis:** Evaluates potential interactions between medications and laboratory findings.
- **Severity Classification:** Categorises identified risks according to predefined severity levels.
- **Structured Clinical Summary:** Presents laboratory findings and interaction assessments in an organised format.
- **PDF Report Generation:** Generates downloadable clinical analysis reports for documentation and further review.

## System Architecture

ILS17 follows a modular architecture in which the processing pipeline, clinical analysis logic, supporting datasets, and presentation layer are maintained separately.

The application is organised into the following components:

- **Input Layer:** Handles raw text and uploaded PDF laboratory reports.
- **Extraction Layer:** Processes submitted reports and extracts relevant laboratory information.
- **Analysis Layer:** Applies clinical reference ranges, thresholds, and predefined rules to evaluate laboratory findings.
- **Interaction Analysis Layer:** Evaluates potential drug–drug and drug–laboratory interactions.
- **Presentation Layer:** Displays structured results through an interactive Streamlit dashboard.
- **Reporting Layer:** Generates downloadable PDF reports containing the analysis results.

This design supports separation of responsibilities, maintainability, and future extension of the application.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web interface |
| Pandas | Laboratory data processing |
| Pydantic | Data validation and structured models |
| ReportLab | PDF report generation |

## Project Structure

```text
ILS17/
│
├── core/                   # Clinical analysis and processing logic
├── data/                   # Clinical reference and interaction datasets
│
├── screenshots/            # Application screenshots
│   ├── text_input.png
│   ├── pdf_input.png
│   ├── analysis_results.png
│   ├── clinical_analysis.png
│   ├── drug_interactions.png
│   └── clinical_report.png
│
├── app.py                  # Application processing pipeline
├── streamlit_app.py        # Streamlit user interface
├── requirements.txt        # Project dependencies
└── README.md
```

## Installation and Execution

### Prerequisites

- Python 3.9 or later
- pip package manager

### 1. Clone the Repository

```bash
git clone https://github.com/algomate17/ils17-lab-expert-system.git
cd ils17-lab-expert-system
```

<<<<<<< HEAD

## Structure

- core/ → analysis logic  
- data/ → clinical datasets  
- app.py → processing pipeline  
- streamlit_app.py → UI  
- requirements.txt → dependencies  

---


## Run Locally
=======
### 2. Install Dependencies
>>>>>>> 224e1f6 (Update ILS17 README and add application screenshots)

```bash
pip install -r requirements.txt
```

### 3. Run the Application

```bash
streamlit run streamlit_app.py
```
<<<<<<< HEAD

---

## Author

**Jeet Maru**

LinkedIn: [jeetmaru17](https://www.linkedin.com/in/jeetmaru17)

=======
>>>>>>> 224e1f6 (Update ILS17 README and add application screenshots)

Once the application starts, Streamlit will provide a local URL through which the dashboard can be accessed in a web browser.

## Intended Use and Limitations

ILS17 is developed as an academic project to explore the application of automated laboratory data extraction, rule-based clinical assessment, and drug interaction analysis in healthcare-related software systems.

The application is intended to support preliminary analysis and identification of potential clinical risks. Its findings depend on the accuracy of extracted data, the clinical reference datasets, and the implemented rules.

ILS17 is not a substitute for professional medical judgement, clinical diagnosis, or independent verification by qualified healthcare professionals. It has not been established as a validated medical device.

---

## Author

**Jeet Maru**

[LinkedIn](https://www.linkedin.com/in/jeetmaru17)
