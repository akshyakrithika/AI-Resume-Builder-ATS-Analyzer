# AI Resume Builder & ATS Analyzer

## Project Overview
AI Resume Builder & ATS Analyzer is a Python-based web application that analyzes resumes using Google's Gemini AI. It helps job seekers understand how well their resumes match a particular job description.

## Features
- Upload an existing resume in PDF format.
- Extract text from the uploaded resume.
- Generate an AI-powered ATS analysis.
- Calculate an ATS score out of 100.
- Identify resume strengths and weaknesses.
- Find missing keywords based on the job description.
- Provide suggestions for resume improvement.
- Generate an improved resume summary and bullet points.

## Technologies Used
- Python
- Flask
- Google Gemini API
- PyPDF2
- HTML
- CSS
- JavaScript

## Project Workflow
1. User uploads a PDF resume.
2. User enters a job description.
3. The application extracts text from the resume.
4. The extracted text and job description are sent to Gemini AI.
5. Gemini analyzes the resume and generates feedback.
6. The results are displayed on the webpage.

## Installation and Setup

### 1. Clone the repository
```bash
git clone https://github.com/akshyakrithika/AI-Resume-Builder-ATS-Analyzer.git
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure the Gemini API key

Create a `.env` file in the project folder:

```env
GEMINI_API_KEY=your_gemini_api_key
```

### 4. Run the application
```bash
python app.py
```

### 5. Open in your browser
```text
http://127.0.0.1:5000
```

## Security Notes
- Keep your Gemini API key private.
- Never upload your `.env` file to GitHub.
- Uploaded resumes are deleted after analysis.

## Project Objective
To help job seekers evaluate and improve their resumes using AI-powered feedback and job-description matching.
