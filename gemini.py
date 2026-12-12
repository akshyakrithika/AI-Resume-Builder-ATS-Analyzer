import google.generativeai as genai

API_KEY = "gemini_api_key"

genai.configure(api_key=API_KEY)

model = genai.GenerativeModel("gemini-2.5-flash")


def analyze_resume(resume_text, job_description):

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