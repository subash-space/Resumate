# 🦉 RESUMATE V2.0 – Premium AI Resume Screening & Talent Intelligence Platform

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B.svg)](https://streamlit.io/)
[![MongoDB](https://img.shields.io/badge/MongoDB-PyMongo-47A248.svg)](https://www.mongodb.com/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **RESUMATE V2.0** is an executive-grade AI recruitment platform engineered for talent acquisition teams, recruitment agencies, and engineering leaders. Built with a futuristic dark-navy glassmorphic interface, glowing orange branding accents, and sub-second parsing capabilities, RESUMATE transforms raw resumes into structured candidate intelligence and multi-dimensional job matching.

---

## 🎨 Visual Design & Layout Architecture

- **Visual Aesthetic**: Premium obsidian and dark navy background (`#080c15`), bright orange branding accents (`#ff7a1a`), green matching indicators (`#10b981`), purple statistics (`#8b5cf6`), and glassmorphism cards with subtle translucent borders.
- **Left Hero Composition**: Recreates the executive SaaS product landing with brand owl emblem, action CTA, feature pills, and real database metrics.
- **Top 4 Analytics KPI Cards**: Real numbers for *Total Jobs*, *Total Candidates*, *Resumes Screened*, and *Shortlisted Candidates*.
- **Top Candidates Section**: Candidate rankings with avatar initials, roles, match percentages, star ratings, and subtle orange glowing border on the #1 candidate.
- **Right-Side Candidate Intelligence Panel**: Circular match score gauge, AI analysis with matched and missing skills, 5-axis Radar chart, and keyword highlights.
- **Fixed Navigation Sidebar**: 11 functional recruitment modules with instant access.

---

## ⚡ Functional Modules

| Navigation | Module Name | Description |
| :--- | :--- | :--- |
| 🏠 | **Dashboard** | Executive overview with Hero card, 4 KPI cards, candidate ranking, and intelligence panel. |
| 💼 | **Jobs** | Job Description management, active openings, and custom JD creation form. |
| 👥 | **Candidates** | Talent directory with multi-skill filters, search, delete, and shortlisting. |
| 📄 | **Resume Screening** | High-speed multi-file PDF and DOCX parsing with entity extraction. |
| 🎯 | **Talent Matching** | Multi-dimensional candidate screening and batch candidate pool ranking. |
| ✍️ | **Resume Phrasing Workspace** | Before/after executive resume phrasing with copyable text. |
| ⭐ | **Shortlisted** | High-priority candidate roster for interview scheduling. |
| 📊 | **Analytics** | Plotly charts of top in-demand skills and domain distribution. |
| ⚡ | **Benchmark & Performance** | Empirical test results verifying sub-second parsing and 8ms batch ranking. |
| 📑 | **Reports** | One-click CSV and Excel (XLSX) exports. |
| ⚙️ | **Settings** | MongoDB credentials, connection diagnostic, and offline storage mode. |

---

## ⏱️ Verified Benchmark & Performance Test Results

All benchmarks are based on real empirical test executions ([`test_resume_parser.py`](file:///C:/Users/Subash/.gemini/antigravity/scratch/resume_parser/test_resume_parser.py)):

### 1. Resume Processing Test
- **Document 1 (`alex_morgan_senior_python_dev.pdf`)**: 227.9 ms | 27 skills detected
- **Document 2 (`priya_sharma_data_scientist.pdf`)**: 47.9 ms | 28 skills detected
- **Document 3 (`david_chen_fullstack_engineer.docx`)**: 182.3 ms | 25 skills detected
- **Total Batch 3-Document Processing Time**: **499.2 ms** (Sub-second execution)

### 2. Multi-Dimensional Talent Matching Test (Alex Morgan)
- **Overall Fit Score**: **77.2%**
- **Score Breakdown**:
  - Technical Skills Score: **93.3%** (50% weight)
  - Role & Title Alignment: **50.0%** (20% weight)
  - Experience Fit Score: **100.0%** (15% weight)
  - Semantic Context Score: **36.9%** (15% weight)
- **Hiring Recommendation**: `Strong Alignment – Priority Candidate`
- **Matched Skills (14)**: AWS, Agile / Scrum, CI/CD, Django, Docker, FastAPI, Git, GraphQL, JavaScript, MongoDB, PostgreSQL, Python, Redis, TypeScript
- **Missing Skills (1)**: React

### 3. Batch Candidate Ranking
- **Rank 1**: Alex Morgan – 77.2% (Strong Alignment – Priority Candidate)
- **Rank 2**: David Chen – 54.1% (Low Alignment – Core Stack Gap)
- **Rank 3**: Priya Sharma – 46.2% (Low Alignment – Core Stack Gap)
- **Execution Time**: **8.00 ms** across candidate pool

---

## 🚀 How to Run on Windows 11

### Step 1: Open PowerShell
```powershell
cd C:\Users\Subash\.gemini\antigravity\scratch\resume_parser
```

### Step 2: Run the Benchmark Test Suite
```powershell
python test_resume_parser.py
```

### Step 3: Launch the Streamlit Web Application
```powershell
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser.

---

## ⚖️ Ethical AI Notice
> **Important Recruiter Notice:**
> RESUMATE's match score is an automated screening aid. It does **NOT** constitute an autonomous hiring decision. Candidate evaluations should always include comprehensive interviews, portfolio reviews, and holistic assessments.
