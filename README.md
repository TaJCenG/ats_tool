# ATS Resume Optimizer

An intelligent Applicant Tracking System (ATS) tool that analyzes job descriptions, parses resumes, matches skills, optimizes bullet points, scores resumes, and generates formatted PDFs.

## Features

- 📄 **Job Description & Resume Parsing** – Extract structured data from text or uploaded PDF/DOCX files.
- 🤖 **AI-Powered Matching** – Uses OpenAI‑compatible models (e.g., NVIDIA NIM) to identify matched/missing skills.
- ✨ **Resume Optimization** – Rewrites bullet points with action verbs and metrics, emphasizing matched skills.
- 📊 **ATS Scoring** – 0–100 score based on keyword match, relevance, and completeness.
- 📑 **PDF Export** – Download an ATS‑friendly formatted resume as PDF.

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, MySQL, Redis (optional), Celery (optional)
- **AI Integration**: OpenAI / NVIDIA NIM (fallback to dummy logic)
- **Frontend**: HTML5, CSS3, JavaScript (vanilla)
- **PDF Generation**: pdfkit + wkhtmltopdf

## Prerequisites

- Python 3.10+
- MySQL (or any SQLAlchemy‑supported DB)
- wkhtmltopdf (for PDF export – [download](https://wkhtmltopdf.org/downloads.html))

## Setup

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/ats-tool.git
cd ats-tool