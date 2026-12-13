# AI Resume Builder & ATS Analyzer

An AI-powered web application built using Python and Flask to help users create professional resumes and analyze existing resumes against job descriptions.

## Features

### 1. AI Resume Builder
- Enter personal, educational, and professional details.
- Generate a structured professional resume using Google Gemini AI.
- Preview the generated resume.
- Download the resume as a PDF.

### 2. ATS Resume Analyzer
- Upload an existing resume in PDF format.
- Enter the target job description.
- Analyze the resume using Google Gemini AI.
- Receive an ATS compatibility score and analysis.
- Get suggestions to improve resume content.
- Identify relevant keywords based on the job description.

## Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- Google Gemini API
- PyPDF2
- ReportLab
- python-dotenv

## Project Structure

```text
AI-Resume-Builder-ATS-Analyzer/
│
├── app.py
├── gemini.py
├── parser.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── home.html
│   ├── builder.html
│   ├── index.html
│   ├── result.html
│   └── resume_result.html
│
└── static/
    └── style.css
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/akshyakrithika/AI-Resume-Builder-ATS-Analyzer.git
```

### 2. Navigate to the project folder

```bash
cd AI-Resume-Builder-ATS-Analyzer
```

### 3. Install the required dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Gemini API key

Create a `.env` file in the root project folder and add:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

Replace the placeholder with your own Gemini API key.

**Important:** Never upload your actual `.env` file or API key to GitHub.

### 5. Run the application

```bash
python app.py
```

### 6. Open the application

Visit the following address in your browser:

```text
http://127.0.0.1:5000
```

## Project Objective

The objective of this project is to simplify resume creation and help job seekers understand how well their resumes match specific job descriptions through AI-powered analysis and improvement suggestions.

## Note

This project uses the Google Gemini API. An active API key and internet connection are required for AI-powered features.
