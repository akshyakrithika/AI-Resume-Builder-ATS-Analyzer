# CareerProof AI

CareerProof AI is a Flask-based career workspace that helps users build resumes, analyze them against job descriptions, review suggested corrections, and organize job applications.

## Features

- **Resume Builder:** Create a professional PDF resume with predefined and custom sections.
- **ATS Analyzer:** Compare a text-based PDF resume with a job description and receive an estimated match score.
- **Resume Review:** Review suggested changes before downloading a corrected or annotated PDF.
- **Career Profile:** Maintain a master profile for comparing your experience with job requirements.
- **Job Description Analysis:** Extract skills, responsibilities, requirements, and eligibility notes.
- **Profile-to-Job Matching:** Compare job requirements with your saved profile.
- **Application Studio:** Draft cover letters, recruiter messages, and interview-preparation questions.
- **Application Tracker:** Track applications across Saved, Applied, Assessment, Interview, Rejected, and Offer stages.

## Technologies

| Technology | Purpose |
|---|---|
| Python and Flask | Backend and web application |
| HTML and CSS | User interface |
| Google Gemini API | AI-assisted analysis and drafting |
| PyPDF2 and PyMuPDF | PDF extraction and processing |
| ReportLab | PDF generation |
| SQLite | Local career data storage |
| python-dotenv | Environment configuration |

## Project Structure

```text
CareerProof-AI/
├── app.py
├── career_module.py
├── gemini.py
├── parser.py
├── pdf_generator.py
├── static/
│   └── style.css
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── builder.html
│   ├── result.html
│   ├── resume_result.html
│   ├── review.html
│   └── career/
│       ├── dashboard.html
│       ├── profile.html
│       ├── jobs.html
│       ├── job_detail.html
│       ├── studio.html
│       └── applications.html
├── agensi-skill/
│   └── SKILL.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/akshyakrithika/AI-Resume-Builder-ATS-Analyzer.git
cd AI-Resume-Builder-ATS-Analyzer
```

### 2. Create a virtual environment

Use Python 3.10 or newer.

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

On macOS or Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example file.

Windows:

```powershell
Copy-Item .env.example .env
```

macOS or Linux:

```bash
cp .env.example .env
```

Edit `.env` with your own values:

```env
GEMINI_API_KEY=your_gemini_api_key_here
FLASK_SECRET_KEY=replace_with_a_long_random_secret
GEMINI_MODEL=gemini-2.5-flash
```

Never commit your real `.env` file or API key.

### 5. Run the application

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Getting Started

1. Open the resume builder to enter your details and generate a PDF, or open the analyzer to upload an existing text-based PDF.
2. Paste a job description to compare your resume with the role.
3. Review the estimated match score, missing keywords, and suggested changes.
4. Select appropriate corrections and download the resulting PDF.
5. Use the career workspace to maintain your profile, prepare application materials, and track applications.

## Agensi Skill

The `agensi-skill/` folder contains the skill instructions for agent-based use. The Flask website and the Agensi skill are separate experiences: the website's dashboard and styling are not automatically included when someone uses the skill through an AI agent.

## Accuracy and Limitations

- ATS scores and profile-to-job match percentages are estimates, not actual employer ATS results or guarantees of selection.
- Only add skills and experience you can honestly demonstrate.
- Scanned or image-only PDFs may not support text extraction.
- Review generated PDFs for spacing, alignment, and page breaks.
- AI-generated suggestions should be checked for accuracy before use.

## Privacy and Security

Career profile and tracker data are stored locally in `career_data.db`. AI features may send resume text, job descriptions, or profile information to Gemini. Avoid submitting sensitive information without permission.

Do not commit API keys, `.env`, personal resumes, generated reports, or local databases. The application is intended for local use; add authentication, HTTPS, and appropriate data protections before public or multi-user deployment.

## Future Improvements

- Resume version history
- Evidence-backed claim verification
- Guided learning roadmaps
- Additional file formats and OCR
- User accounts and cloud synchronization

## Author

CareerProof AI is an AI-assisted resume and career application project built with Python, Flask, and Google Gemini.
