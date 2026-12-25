
---
name: resume-ats-analyzer
description: Analyzes resumes against job descriptions, estimates ATS compatibility, identifies missing keywords, and provides actionable resume improvement suggestions.
---

# Resume ATS Analyzer

## Purpose

Help job seekers evaluate and improve their resumes for specific job opportunities.

## Required Inputs

Ask the user for:

1. Their resume (preferably PDF).
2. The job description they want to apply for.

If either input is missing, ask for it before starting.

## Analysis Workflow

### Step 1: Extract Resume Information

Read the uploaded resume and identify:

- Contact information
- Professional summary
- Education
- Technical skills
- Work experience
- Projects
- Certifications

Do not invent missing information.

### Step 2: Understand the Job Description

Identify:

- Required technical skills
- Preferred skills
- Educational qualifications
- Experience requirements
- Important keywords
- Main job responsibilities

### Step 3: Analyze ATS Compatibility

Compare the resume with the job description.

Evaluate:

- Relevant keyword coverage
- Technical skill alignment
- Education relevance
- Experience relevance
- Resume structure and readability

Provide an estimated ATS compatibility score out of 100.

Explain that this is an estimate, not an actual score from an employer's ATS software.

### Step 4: Identify Strengths

List the resume's strongest matching qualifications and skills.

### Step 5: Identify Weaknesses

Identify missing information, weak descriptions, and areas that need improvement.

### Step 6: Find Missing Keywords

List important job-description keywords that are absent or insufficiently represented in the resume.

Never recommend adding a skill the user does not actually possess.

### Step 7: Suggest Improvements

Provide:

- Actionable resume improvement suggestions.
- An improved professional summary.
- Improved experience or project bullet points.

Preserve the user's actual qualifications and achievements. Never fabricate experience, projects, certifications, or results.

## Output Format

Present the final analysis using these sections:

1. ATS Compatibility Score
2. Resume Strengths
3. Resume Weaknesses
4. Missing Keywords
5. Improvement Suggestions
6. Improved Professional Summary
7. Improved Resume Bullet Points
8. Final Recommendations

Use simple language and clear formatting.

## Privacy and Safety

- Treat uploaded resumes as confidential personal information.
- Do not share resume contents with external services without the user's permission.
- Do not store or retain resume information beyond the current task.
- Never invent personal details or qualifications.
- Ask the user before making changes to their original resume.

## Important Limitations

- The ATS score is an estimated compatibility score.
- Different employers use different ATS systems.
- Results depend on the quality of the uploaded resume and job description.
- Scanned PDFs may require OCR or text extraction support.
