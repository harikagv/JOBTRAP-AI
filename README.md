# JOBTRAP AI

> **Detect Fake Jobs Before They Trap You.**
> An Explainable AI-Powered System for Detecting Fraudulent Job and Internship Opportunities.

---

## 1. Project Introduction

**JOBTRAP AI** is a full-stack cybersecurity and recruitment verification platform built for college students, fresh graduates, job seekers, and university placement departments. It analyzes job postings, internship advertisements, recruitment emails, application URLs, and company/recruiter metadata using a hybrid Machine Learning, NLP, and static URL forensics pipeline—and explains **why** an opportunity is flagged.

## 2. Problem Statement

Students and fresh graduates are increasingly targeted by fraudulent recruitment campaigns involving:
- Advance registration fees, laptop deposits, or training charges.
- Fake paid internships promising "ISO-verified" certificates or guaranteed MNC placement.
- Phishing emails harvesting Aadhaar, PAN, passport scans, bank details, or OTPs.
- Lookalike domains, URL shorteners, and raw IP application links.
- Recruiter impersonation using free webmail accounts (`@gmail.com`, `@yahoo.com`) or WhatsApp/Telegram handles.

Black-box classifiers alone are insufficient for high-stakes career decisions; candidates need **transparent, explainable risk evidence**.

## 3. Objectives

- Detect suspicious recruitment patterns across jobs, internships, emails, URLs, and company claims.
- Combine **TF-IDF + Random Forest + XGBoost** classification with deterministic, explainable fraud rules and optional Sentence Transformer semantic similarity.
- Calculate a calibrated **0–100 Risk Score** (`LOW RISK`, `MEDIUM RISK`, `HIGH RISK`, `VERY HIGH RISK`) with per-indicator rationale.
- Perform **zero-execution static URL analysis** while blocking private, loopback, and internal network addresses.
- Persist user histories and generate downloadable **Explainable AI PDF reports**.

## 4. Key Features

- **Landing Page & Auth**: Modern dark-navy cybersecurity UI, bcrypt password hashing, JWT authentication, and protected dashboard routes.
- **Security Command Dashboard**: Live KPIs, Risk Distribution Donut Chart, Analysis Activity Timeline, Severity Comparison Chart, and Suspicious Indicator Frequency Chart backed by real saved records (with proper empty states).
- **Job & Internship Fraud Analyzer**: Dedicated modes for full-time roles and internship ads with synthetic sample loaders.
- **Recruitment Email Analyzer**: Paste text or upload `.txt` / `.eml` / `.html` files (safely stripped offline via BeautifulSoup), highlighting suspicious phrases and sender spoofing.
- **Safe URL Scanner**: Checks HTTPS, IP hosts, shorteners, subdomain depth, punycode, suspicious TLDs, lookalike brand spoofing, and risky URL keywords without fetching external pages.
- **Company & Recruiter Verification**: Evaluates corporate domain vs. recruiter email alignment, free webmail usage, missing evidence, and explicit verification limitations.
- **Explainable Reports & PDF Export**: 12-section structured report view and backend-generated PDF download (`ReportLab`).

## 5. Technology Stack

- **Frontend**: React 18, Vite, Tailwind CSS, Lucide React, Recharts, Axios, React Router
- **Backend**: Python 3.12, FastAPI, Pydantic v2, Uvicorn, BeautifulSoup4, ReportLab
- **AI / ML**: Scikit-learn (`TfidfVectorizer`, `RandomForestClassifier`), XGBoost (`XGBClassifier`), Joblib, Pandas, NumPy, optional `sentence-transformers`
- **Database**: MongoDB (`pymongo`) with automatic documented Local JSON Store fallback (`backend/local_db/`) for local development when MongoDB is unavailable
- **Security**: `bcrypt` password hashing, JWT (`PyJWT`), strict URL & upload validation

## 6. System Architecture

```text
User Input (Job / Internship / Email / URL / Company)
   │
   ▼
Text Extraction & Preprocessing (BeautifulSoup safe strip, lexical stats, URL/email extraction)
   │
   ├──► TF-IDF Vectorizer ──► Random Forest + XGBoost (+ optional SentenceTransformer)
   ├──► Explainable Rule Engine (Fees, PII, No-Interview, Urgency, Salary, Certificates)
   ├──► Safe Static URL Analyzer (HTTPS, IP, Shortener, Lookalikes, Keywords, Policy Blocks)
   └──► Company & Recruiter Consistency Checker (Domain alignment, Free webmail check)
   │
   ▼
Calibrated Risk Score (0–100) + Risk Category + Safety Recommendations
   │
   ▼
MongoDB / Local Fallback Persistence + Explainable JSON & PDF Report
```

## 7. Project Folder Structure

```text
jobtrap-ai/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database.py
│   │   ├── ml/
│   │   │   ├── company_verifier.py
│   │   │   ├── predictor.py
│   │   │   ├── preprocessor.py
│   │   │   ├── report_generator.py
│   │   │   ├── rule_engine.py
│   │   │   └── url_analyzer.py
│   │   ├── routes/
│   │   │   ├── analysis.py
│   │   │   ├── auth.py
│   │   │   └── dashboard.py
│   │   ├── schemas/
│   │   │   └── schemas.py
│   │   └── utils/
│   │       ├── sample_data.py
│   │       └── security.py
│   ├── datasets/
│   │   └── demo_job_scams.csv
│   ├── trained_models/
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   ├── index.html
│   ├── package.json
│   ├── tailwind.config.js
│   └── vite.config.js
├── scripts/
│   └── train_model.py
├── tests/
│   ├── test_api.py
│   ├── test_risk_engine.py
│   └── test_url_scanner.py
├── .env.example
├── .gitignore
└── README.md
```

## 8. Installation & Setup

### Prerequisites
- Python 3.10+ (tested with Python 3.12)
- Node.js 18+ & npm (tested with Node.js 22 LTS)
- Optional: MongoDB running locally on `mongodb://localhost:27017`

### Step 1: Configure Environment
```bash
cp .env.example .env
```

### Step 2: Backend Dependencies
```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Install packages:
pip install -r backend/requirements.txt
```

### Step 3: Frontend Dependencies
```bash
cd frontend
npm install
cd ..
```

## 9. Database Setup

- **MongoDB Mode**: Start `mongod` locally or set `MONGODB_URI` in `.env`. Collections created: `Users`, `JobAnalyses`, `EmailAnalyses`, `URLAnalyses`, `Reports`.
- **Local Development Fallback Mode**: If MongoDB is unreachable and `ALLOW_LOCAL_FALLBACK=true` in `.env`, the backend automatically stores collections in `backend/local_db/*.json`. Check active mode via `GET /api/health` or the **Settings** page.

## 10. Model Training Instructions

1. *(Optional, recommended for real-world data)* Download the **EMSCAD Employment Scam Aegean Dataset** (`fake_job_postings.csv`) and place it at `backend/datasets/fake_job_postings.csv`.
2. Run the training script:
```bash
python scripts/train_model.py
```
If `fake_job_postings.csv` is not present, the script automatically trains on the clearly labelled synthetic demonstration dataset (`backend/datasets/demo_job_scams.csv`) and records `is_demo_dataset: true` in `backend/trained_models/model_metadata.json`. If no `.joblib` models exist at runtime, the engine falls back transparently to its rule-based analyzer.

## 11. Running the Application

### Start Backend (from project root)
```bash
cd backend
..\.venv\Scripts\uvicorn.exe app.main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend (in a second terminal)
```bash
cd frontend
npm run dev
# On Windows PowerShell if npm.ps1 is blocked by execution policy, use:
# npm.cmd run dev
```

Open `http://localhost:5173` in your browser.
- FastAPI interactive docs: `http://localhost:8000/docs`
- Demo evaluation account: `demo@jobtrapai.edu` / `Demo@1234`

## 12. API Documentation

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health, DB mode, and ML status |
| `POST` | `/api/auth/register` | Register a new user (bcrypt hashed) |
| `POST` | `/api/auth/login` | Authenticate and obtain JWT token |
| `GET` | `/api/auth/me` | Current user profile |
| `GET` | `/api/samples` | Retrieve synthetic demonstration test cases |
| `POST` | `/api/analyze/job` | Analyze job posting |
| `POST` | `/api/analyze/internship` | Analyze internship advertisement |
| `POST` | `/api/analyze/email` | Analyze pasted recruitment email |
| `POST` | `/api/analyze/email/upload` | Analyze uploaded `.txt`/`.eml`/`.html` email |
| `POST` | `/api/analyze/url` | Safe static URL inspection |
| `POST` | `/api/company/verify` | Company & recruiter consistency assessment |
| `GET` | `/api/dashboard/stats` | Aggregated user KPIs & chart series |
| `GET` | `/api/history` | List saved analyses with filters |
| `GET` | `/api/history/{analysis_id}` | Fetch individual analysis record |
| `DELETE` | `/api/history/{analysis_id}` | Delete an analysis record |
| `GET` | `/api/reports/{analysis_id}` | Fetch full Explainable AI Report JSON |
| `GET` | `/api/reports/{analysis_id}/pdf` | Download Explainable AI Report as PDF |

## 13. Testing

Run the automated test suite from the project root:
```bash
.\.venv\Scripts\pytest.exe tests -v
```

## 14. Sample Test Cases

Built-in synthetic test cases (selectable directly in the UI) cover:
1. Suspicious Job Advertisement (advance deposit, WhatsApp PII request, `bit.ly`)
2. Normal Software Engineer Job (`LOW RISK`)
3. Suspicious Internship Advertisement (paid ISO certificate, referral trap, IP URL)
4. Normal Data Science Internship (`LOW RISK`)
5. Suspicious Recruitment Email (lookalike domain, processing fee, blacklisting threat)
6. Suspicious Recruitment URL (spoofed brand subdomain, `.xyz` TLD, payment keywords)

## 15. Limitations & Future Enhancements

- **Demo Dataset Caveat**: Unless trained on the full EMSCAD dataset, ML confidence reflects only synthetic demonstration examples and must never be presented as real-world accuracy.
- **Static URL & Company Checks**: URL checks are lexical/structural indicators, not proof of fraud. Corporate registry / WHOIS verification requires optional external API integration (`WHOIS_API_KEY` / `CLEARBIT_API_KEY`).
- **Future Enhancements**: Live WHOIS/DNS age lookups (via sandboxed worker), browser extension for LinkedIn/Internshala overlays, and campus placement bulk CSV batch scanning.
