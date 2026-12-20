
import json
import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()


# ==========================================
# GEMINI CONFIGURATION
# ==========================================

def get_gemini_model():

    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key is missing. Check your .env file."
        )

    genai.configure(api_key=api_key)

    return genai.GenerativeModel("gemini-2.5-flash")


# ==========================================
# JSON RESPONSE PARSER
# ==========================================

def parse_gemini_response(response):

    if not response.text:
        raise ValueError("Gemini returned an empty response.")

    text = response.text.strip()

    # Remove markdown code fences if present.
    if text.startswith("```"):
        text = text.replace("```json", "", 1)
        text = text.replace("```", "").strip()

    return json.loads(text)


# ==========================================
# ATS RESUME ANALYZER
# ==========================================

def analyze_resume(resume_text, job_description):

    model = get_gemini_model()

    prompt = f"""
You are an expert ATS resume reviewer and professional
recruitment specialist.

Your task is to thoroughly analyse the COMPLETE uploaded
resume against the given job description.

IMPORTANT:
Do NOT analyse only the Professional Summary.
You MUST examine every section of the resume separately.

==========================================
STEP 1: IDENTIFY ALL RESUME SECTIONS
==========================================

First identify all sections actually present in the resume.

These may include:

1. Professional Summary
2. Career Objective
3. Technical Skills
4. Soft Skills
5. Education
6. Internship
7. Work Experience
8. Projects
9. Certifications
10. Achievements
11. Relevant Coursework
12. Workshops and Training
13. Positions of Responsibility
14. Languages
15. Additional Information

Also identify any other sections present in the uploaded
resume, even if their headings are different.

==========================================
STEP 2: ANALYSE EACH SECTION
==========================================

Examine every identified section individually.

Check for:

- Grammar and spelling mistakes.
- Weak or unclear sentences.
- Unnecessary words.
- Poor sentence construction.
- Missing relevant job-description keywords.
- Weak project descriptions.
- Poorly explained responsibilities.
- Inconsistent terminology.
- Unprofessional wording.
- Repeated information.
- ATS readability.
- Relevant improvements in technical skills presentation.

Compare the resume with the job description.

Do not suggest unnecessary changes to content that
is already clear, correct and relevant.

==========================================
STEP 3: GENERATE MULTIPLE CORRECTIONS
==========================================

This is extremely important.

Return a separate correction for EACH distinct piece
of content that genuinely needs improvement.

Do not combine the entire resume into one correction.

For example:

- One correction for the Professional Summary.
- Another correction for Technical Skills.
- Another correction for a Project description.
- Another correction for Internship responsibilities.
- Another correction for an Education description.

Continue for every other section that needs improvement.

Generate up to 20 meaningful corrections if required.

Do not artificially create corrections just to reach 20.

If several sentences in one section need improvement,
you may return separate corrections for them.

IMPORTANT PDF COMPATIBILITY RULES:

1. The "original" field MUST contain the exact original
   text copied from the supplied resume.

2. Do not paraphrase or shorten the original text.

3. Keep each correction focused on one sentence,
   bullet point or reasonably short paragraph.

4. Avoid combining text from different pages,
   paragraphs or sections into one correction.

5. The suggested text should replace the original text
   directly and must not contain explanations.

6. Preserve the original meaning and factual information.

7. Never invent skills, achievements, projects,
   qualifications, certifications or experience.

8. Do not add job-description keywords unless the
   original resume provides evidence for them.

9. If a section is already good, leave it unchanged.

10. Do not return the same correction more than once.

==========================================
STEP 4: ATS SCORE AND FEEDBACK
==========================================

Provide:

- Estimated ATS score between 0 and 100.
- Resume strengths.
- Resume weaknesses.
- Missing relevant keywords.
- General suggestions.

The score must reflect the actual match between
the resume and the job description.

==========================================
REQUIRED JSON OUTPUT
==========================================

Return ONLY valid JSON in this exact structure:

{{
    "estimated_ats_score": 0,

    "strengths": [],

    "weaknesses": [],

    "missing_keywords": [],

    "general_suggestions": [],

    "corrections": [
        {{
            "section": "Professional Summary",
            "original": "Exact original text from resume",
            "suggested": "Improved replacement text",
            "reason": "Why this correction is necessary",
            "source_evidence": "Evidence from the original resume"
        }}
    ]
}}

==========================================
FINAL INSTRUCTIONS
==========================================

- Inspect the COMPLETE resume, not just its first section.
- Return all genuinely necessary corrections.
- Do not stop after generating the first correction.
- Do not focus only on the Professional Summary.
- Keep every original text passage accurate.
- Make every correction independently usable.
- Return an empty corrections array only if no
  improvements are genuinely required.
- Return valid JSON only.
- Do not include Markdown or explanations outside JSON.

==========================================
RESUME:
==========================================

{resume_text[:25000]}

==========================================
JOB DESCRIPTION:
==========================================

{job_description[:12000]}
"""

    response = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.2
        }
    )

    result = parse_gemini_response(response)

    # Validate the expected output structure.
    if not isinstance(result, dict):
        raise ValueError("Invalid ATS response from Gemini.")

    result.setdefault("estimated_ats_score", 0)
    result.setdefault("strengths", [])
    result.setdefault("weaknesses", [])
    result.setdefault("missing_keywords", [])
    result.setdefault("general_suggestions", [])
    result.setdefault("corrections", [])

    # Ensure corrections are valid objects.
    result["corrections"] = [
        item for item in result["corrections"]
        if isinstance(item, dict)
        and item.get("original")
        and item.get("suggested")
    ]

    return result


# ==========================================
# RESUME BUILDER
# ==========================================

def generate_resume(details):

    model = get_gemini_model()

    prompt = f"""
You are an expert professional resume writer.

Create a polished, ATS-friendly professional resume
using ONLY the information provided below.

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
Positions of Responsibility: {details.get('positions_of_responsibility', '')}
Volunteer Experience: {details.get('volunteer_experience', '')}
Publications: {details.get('publications', '')}
References: {details.get('references', '')}

REQUIREMENTS:

1. Write a professional summary.
2. Organize technical skills clearly.
3. Present education professionally.
4. Write experience using strong action verbs.
5. Present projects with descriptions and technologies.
6. Include certifications if provided.
7. Correct grammar and improve readability.
8. Do not invent information.
9. Do not add skills that the user has not provided.
10. Keep the resume concise and ATS-friendly.
11. Include additional information such as coursework,
    achievements, languages, workshops and interests
    when provided.
12. Do not invent information for optional sections.
13. Leave empty sections as empty strings.
14. Include positions of responsibility, volunteer experience, publications and references only when the user provides them.
15. Keep all user-provided facts accurate. Do not invent dates, metrics, organizations or achievements.
16. Preserve each user-defined custom section title and its content. Do not silently discard any additional section.

Return ONLY valid JSON using this structure:

{{
    "name": "",
    "professional_title": "",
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
    "interests": "",
    "positions_of_responsibility": "",
    "volunteer_experience": "",
    "publications": "",
    "references": "",
    "custom_sections": [
        {{"title": "", "content": ""}}
    ]
}}
"""

    response = model.generate_content(
        prompt,
        generation_config={
            "response_mime_type": "application/json",
            "temperature": 0.2
        }
    )

    result = parse_gemini_response(response)
    if not isinstance(result, dict):
        raise ValueError("Invalid resume data returned by Gemini.")

    # Preserve user-defined sections exactly as entered, even if the model
    # omits or rewrites them in its structured response.
    result["custom_sections"] = details.get("custom_sections", []) or []

    # Preserve factual optional fields exactly as the user entered them.
    for field in (
        "positions_of_responsibility", "volunteer_experience",
        "publications", "references", "coursework", "achievements",
        "languages", "workshops", "interests"
    ):
        if details.get(field):
            result[field] = details[field]

    return result
