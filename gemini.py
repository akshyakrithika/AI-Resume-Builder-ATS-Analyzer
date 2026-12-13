import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

def analyze_resume(resume_text, job_description):

    api_key=os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing. Please configure GEMINI_API_KEY.")

    genai.configure(api_key=api_key)

    model=genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
You are an ATS Resume Analyzer.

Resume:
{resume_text}

Job Description:
{job_description}

Analyze the resume and provide:

1. ATS Score (/100)
2. Strengths
3. Weaknesses
4. Missing Keywords
5. Suggestions
6. Improved Resume Summary
7. Improved Bullet Points
"""

    response = model.generate_content(prompt)

    return response.text




def generate_resume(details):
    api_key=os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing. Check your .env file.")

    genai.configure(api_key=api_key)


    prompt = f"""
You are an expert professional resume writer.

Create a polished, ATS-friendly professional resume
using only the information provided below.

USER INFORMATION:

Name: {details.get('name', '')}
Email: {details.get('email', '')}
Phone: {details.get('phone', '')}
Location: {details.get('location', '')}
LinkedIn: {details.get('linkedin', '')}
GitHub: {details.get('github', '')}

Summary: {details.get('summary', '')}
Education: {details.get('education', '')}
Skills: {details.get('skills', '')}
Projects: {details.get('projects', '')}
Experience: {details.get('experience', '')}
Certifications: {details.get('certifications', '')}

Professional Title: {details.get('professional_title', '')}
Portfolio: {details.get('portfolio', '')}
Relevant Coursework: {details.get('coursework', '')}
Achievements: {details.get('achievements', '')}
Languages: {details.get('languages', '')}
Workshops and Training: {details.get('workshops', '')}
Interests and Hobbies: {details.get('interests', '')}

REQUIREMENTS:

1. Write a professional summary.
2. Organize technical skills clearly.
3. Present education in a professional format.
4. Write experience using strong action verbs.
5. Present projects with descriptions and technologies.
6. Include certifications if provided.
7. Correct grammar and improve readability.
8. Do not invent information.
9. Do not add skills that the user has not provided.
10. Keep the resume concise and ATS-friendly.
11. Include additional information such as coursework, achievements,languages, workshops and interests when provided.
12. Do not invent information for optional sections.
13. Leave empty sections as empty strings.

Return ONLY valid JSON using this structure:

{{
  "name": "",
  "professional_title":"",
  "contact": {{
    "email": "",
    "phone": "",
    "location": "",
    "linkedin": "",
    "github": "",
    "portfolio": ""
  }},
  "summary": "",
  "skills": [
    {{
      "category": "",
      "items": []
    }}
  ],
  "education": [
    {{
      "degree": "",
      "institution": "",
      "year": "",
      "details": ""
    }}
  ],
  "experience": [
    {{
      "role": "",
      "company": "",
      "duration": "",
      "points": []
    }}
  ],
  "projects": [
    {{
      "title": "",
      "technologies": [],
      "points": []
    }}
  ],
  "certifications": [],
  "coursework": "",
  "achievements": "",
  "languages": "",
  "workshops": "",
  "interests": ""
}}
"""

    model = genai.GenerativeModel("gemini-2.5-flash")

    response = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json"
        }
    )

    return json.loads(response.text)
