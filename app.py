
from flask import Flask, render_template, request, send_file
from werkzeug.utils import secure_filename
from parser import extract_text_from_pdf
from gemini import analyze_resume, generate_resume

import os
import uuid
import traceback
import json

from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.lib import colors

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    HRFlowable
)


# ==========================================
# PDF RESUME GENERATION
# ==========================================

def create_resume_pdf(data):

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=48,
        leftMargin=48,
        topMargin=42,
        bottomMargin=42
    )

    styles = getSampleStyleSheet()

    navy = colors.HexColor("#17365D")
    dark = colors.HexColor("#333333")
    grey = colors.HexColor("#555555")

    # NAME STYLE
    name_style = ParagraphStyle(
        "NameStyle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=25,
        leading=30,
        textColor=navy,
        alignment=TA_CENTER,
        spaceAfter=5
    )

    # CONTACT STYLE
    contact_style = ParagraphStyle(
        "ContactStyle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=15,
        alignment=TA_CENTER,
        textColor=grey,
        spaceAfter=15
    )

    # PROFESSIONAL TITLE STYLE
    title_style = ParagraphStyle(
        "ProfessionalTitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=11,
        leading=15,
        alignment=TA_CENTER,
        textColor=grey,
        spaceAfter=8
    )

    # SECTION HEADING STYLE
    heading_style = ParagraphStyle(
        "HeadingStyle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11,
        leading=14,
        textColor=navy,
        spaceBefore=13,
        spaceAfter=5
    )

    # NORMAL TEXT STYLE
    body_style = ParagraphStyle(
        "BodyStyle",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=dark,
        spaceAfter=4
    )

    # SUBHEADING STYLE
    subheading_style = ParagraphStyle(
        "SubheadingStyle",
        parent=body_style,
        fontName="Helvetica-Bold",
        fontSize=9.5,
        textColor=dark,
        spaceBefore=5,
        spaceAfter=3
    )

    story = []

    # SAFELY FORMAT TEXT
    def safe(value):
        if value is None:
            return ""
        return escape(str(value))

    # SECTION HEADING
    def add_section(title):

        story.append(
            Paragraph(title.upper(), heading_style)
        )

        story.append(
            HRFlowable(
                width="100%",
                thickness=0.8,
                color=navy,
                spaceAfter=7
            )
        )

    # BULLET POINTS
    def add_bullets(points):

        if isinstance(points, str):
            points = [points]

        for point in points or []:

            if point:
                story.append(
                    Paragraph(
                        "&#8226;&nbsp; " + safe(point),
                        body_style
                    )
                )

    # OPTIONAL TEXT SECTION
    def add_optional_section(title, content):

        if not content:
            return

        add_section(title)

        if isinstance(content, list):
            add_bullets(content)
        else:
            story.append(
                Paragraph(
                    safe(content).replace("\n", "<br/>"),
                    body_style
                )
            )

    # ======================================
    # NAME
    # ======================================

    story.append(
        Paragraph(
            safe(data.get("name")),
            name_style
        )
    )

    # PROFESSIONAL TITLE
    if data.get("professional_title"):

        story.append(
            Paragraph(
                safe(data.get("professional_title")),
                title_style
            )
        )

    # ======================================
    # CONTACT DETAILS
    # ======================================

    contact = data.get("contact") or {}

    contact_items = []

    contact_fields = [
        ("[E]", "email"),
        ("[P]", "phone"),
        ("[LOC]", "location"),
        ("[in]", "linkedin"),
        ("[GH]", "github"),
        ("[W]", "portfolio")
    ]

    for icon, field in contact_fields:

        value = contact.get(field)

        if value:

            contact_items.append(
                f"<b>{icon}</b> {safe(value)}"
            )

    if contact_items:

        story.append(
            Paragraph(
                " &nbsp;&nbsp; | &nbsp;&nbsp; ".join(contact_items),
                contact_style
            )
        )

    # ======================================
    # PROFESSIONAL SUMMARY
    # ======================================

    if data.get("summary"):

        add_section("Professional Summary")

        story.append(
            Paragraph(
                safe(data["summary"]),
                body_style
            )
        )

    # ======================================
    # TECHNICAL SKILLS
    # ======================================

    if data.get("skills"):

        add_section("Technical Skills")

        for skill in data["skills"]:

            category = safe(skill.get("category"))

            items = ", ".join(
                safe(item)
                for item in skill.get("items", [])
            )

            story.append(
                Paragraph(
                    f"<b>{category}:</b> {items}",
                    body_style
                )
            )

    # ======================================
    # EDUCATION
    # ======================================

    if data.get("education"):

        add_section("Education")

        for edu in data["education"]:

            story.append(
                Paragraph(
                    safe(edu.get("degree")),
                    subheading_style
                )
            )

            institution = safe(edu.get("institution"))
            year = safe(edu.get("year"))
            details = safe(edu.get("details"))

            info = " | ".join(
                item
                for item in [institution, year]
                if item
            )

            if info:
                story.append(
                    Paragraph(info, body_style)
                )

            if details:
                story.append(
                    Paragraph(details, body_style)
                )

    # ======================================
    # EXPERIENCE
    # ======================================

    if data.get("experience"):

        add_section("Experience")

        for exp in data["experience"]:

            title = safe(exp.get("role"))
            company = safe(exp.get("company"))
            duration = safe(exp.get("duration"))

            story.append(
                Paragraph(
                    title,
                    subheading_style
                )
            )

            info = " | ".join(
                item
                for item in [company, duration]
                if item
            )

            if info:
                story.append(
                    Paragraph(info, body_style)
                )

            add_bullets(exp.get("points"))

    # ======================================
    # PROJECTS
    # ======================================

    if data.get("projects"):

        add_section("Projects")

        for project in data["projects"]:

            story.append(
                Paragraph(
                    safe(project.get("title")),
                    subheading_style
                )
            )

            technologies = project.get("technologies", [])

            if technologies:

                tech_text = ", ".join(
                    safe(item)
                    for item in technologies
                )

                story.append(
                    Paragraph(
                        f"<b>Technologies:</b> {tech_text}",
                        body_style
                    )
                )

            add_bullets(project.get("points"))

    # ======================================
    # CERTIFICATIONS
    # ======================================

    if data.get("certifications"):

        add_section("Certifications")

        add_bullets(data["certifications"])

    # ======================================
    # ADDITIONAL RESUME SECTIONS
    # ======================================

    add_optional_section(
        "Relevant Coursework",
        data.get("coursework")
    )

    add_optional_section(
        "Achievements and Awards",
        data.get("achievements")
    )

    add_optional_section(
        "Languages",
        data.get("languages")
    )

    add_optional_section(
        "Workshops and Training",
        data.get("workshops")
    )

    add_optional_section(
        "Interests and Hobbies",
        data.get("interests")
    )

    # BUILD PDF
    document.build(story)

    buffer.seek(0)

    return buffer


# ==========================================
# FLASK APPLICATION
# ==========================================

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ==========================================
# HOME PAGE
# ==========================================

@app.route("/")
def home():

    return render_template("home.html")


# ==========================================
# RESUME BUILDER PAGE
# ==========================================

@app.route("/resume-builder")
def resume_builder():

    return render_template("builder.html")


# ==========================================
# ATS ANALYZER PAGE
# ==========================================

@app.route("/analyzer")
def analyzer():

    return render_template("index.html")


# ==========================================
# GENERATE RESUME
# ==========================================

@app.route("/build-resume", methods=["POST"])
def build_resume():

    details = request.form.to_dict()

    try:

        resume_data = generate_resume(details)

        return render_template(
            "resume_result.html",
            resume=resume_data
        )

    except Exception as e:

        traceback.print_exc()

        return f"Resume generation error: {e}"


# ==========================================
# DOWNLOAD RESUME PDF
# ==========================================

@app.route("/download-resume", methods=["POST"])
def download_resume():

    resume_content = request.form.get("resume", "")

    if not resume_content.strip():

        return "No resume content available."

    try:

        resume_data = json.loads(resume_content)

        pdf_file = create_resume_pdf(resume_data)

        return send_file(
            pdf_file,
            as_attachment=True,
            download_name="Professional_Resume.pdf",
            mimetype="application/pdf"
        )

    except Exception as e:

        traceback.print_exc()

        return f"PDF generation error: {e}"


# ==========================================
# ATS RESUME ANALYZER
# ==========================================

@app.route("/analyze", methods=["POST"])
def analyze():

    if "resume" not in request.files:

        return "No resume file uploaded."

    file = request.files["resume"]

    job_description = request.form.get(
        "job_description", ""
    )

    if file.filename == "":

        return "Please select a PDF file."

    if not file.filename.lower().endswith(".pdf"):

        return "Only PDF files are allowed."

    if not job_description.strip():

        return "Please enter a Job Description."

    filename = secure_filename(file.filename)

    if not filename:

        return "Invalid file name."

    unique_filename = str(uuid.uuid4()) + ".pdf"

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        unique_filename
    )

    try:

        file.save(filepath)

        resume_text = extract_text_from_pdf(filepath)

        if not resume_text.strip():

            return "Could not extract text from the PDF."

        result = analyze_resume(
            resume_text,
            job_description
        )

        return render_template(
            "result.html",
            result=result
        )

    except Exception as e:

        traceback.print_exc()

        return f"An error occurred while analyzing your resume: {e}"

    finally:

        if os.path.exists(filepath):

            os.remove(filepath)


# ==========================================
# FILE SIZE ERROR HANDLER
# ==========================================

@app.errorhandler(413)
def file_too_large(error):

    return "File is too large. Please upload a PDF smaller than 5 MB."


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    app.run(debug=False)
