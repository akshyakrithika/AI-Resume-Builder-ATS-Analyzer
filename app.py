from flask import Flask, render_template, request, send_file, session,abort
from werkzeug.utils import secure_filename
from parser import extract_text_from_pdf
from gemini import analyze_resume, generate_resume

import os
import uuid
import traceback
import json
import fitz
import re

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

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from xml.sax.saxutils import escape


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

# Flask Secret Key for Session Management
app.secret_key = "my_resume_app_secret_key_2026"

UPLOAD_FOLDER = "uploads"
ANALYSIS_FOLDER = "analysis_data"

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["ANALYSIS_FOLDER"] = ANALYSIS_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(ANALYSIS_FOLDER, exist_ok=True)


def normalize_corrections(corrections):
    """Normalize correction field names so the review page always receives
    section, original, suggested, and reason keys.
    """
    if not isinstance(corrections, list):
        return []

    normalized = []
    for item in corrections:
        if not isinstance(item, dict):
            continue

        def first_value(*keys):
            for key in keys:
                value = item.get(key)
                if value is not None and str(value).strip():
                    return str(value).strip()
            return ""

        normalized.append({
            **item,
            "section": first_value("section", "category", "resume_section") or "Resume Improvement",
            "original": first_value(
                "original", "original_content", "original_text", "current", "current_text", "before", "old_text"
            ),
            "suggested": first_value(
                "suggested", "suggested_content", "suggested_text", "improved", "improved_text", "replacement", "new_text"
            ),
            "reason": first_value("reason", "explanation", "why", "improvement_reason")
        })

    return normalized


def get_analysis_report(analysis_id=None):
    """Load ATS results from disk instead of storing large data in cookies."""
    analysis_id = analysis_id or session.get("analysis_id")

    if not analysis_id or not re.fullmatch(r"[a-f0-9-]{36}", analysis_id):
        return None

    report_path = os.path.join(
        app.config["ANALYSIS_FOLDER"],
        analysis_id + ".json"
    )

    if not os.path.isfile(report_path):
        return None

    try:
        with open(report_path, "r", encoding="utf-8") as report_file:
            return json.load(report_file)
    except (OSError, json.JSONDecodeError):
        return None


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
        return "No resume uploaded.", 400

    uploaded_file = request.files["resume"]
    job_description = request.form.get("job_description", "").strip()

    if not uploaded_file or not uploaded_file.filename:
        return "Please choose a resume PDF.", 400

    if not uploaded_file.filename.lower().endswith(".pdf"):
        return "Only PDF files are allowed.", 400

    if not job_description:
        return "Please enter a job description.", 400

    analysis_id = str(uuid.uuid4())
    pdf_path = os.path.join(app.config["UPLOAD_FOLDER"], analysis_id + ".pdf")
    report_path = os.path.join(app.config["ANALYSIS_FOLDER"], analysis_id + ".json")

    try:
        uploaded_file.save(pdf_path)

        # Validate the PDF before sending it to the parser.
        with fitz.open(pdf_path) as check_pdf:
            if check_pdf.is_encrypted:
                raise ValueError("This PDF is password-protected. Please upload an unlocked PDF.")
            if len(check_pdf) == 0:
                raise ValueError("The uploaded PDF has no pages.")

        resume_text = extract_text_from_pdf(pdf_path)

        if not resume_text or not resume_text.strip():
            raise ValueError(
                "No selectable text was found. This may be a scanned/image-only PDF. "
                "Please upload a text-based PDF."
            )

        result = analyze_resume(resume_text, job_description)

        # Normalize common Gemini return formats.
        if isinstance(result, str):
            result = json.loads(result)
        if not isinstance(result, dict):
            raise ValueError("The AI returned an invalid analysis format.")

        # Gemini may occasionally use alternate field names. Standardize them
        # before saving so every page uses the same keys.
        result["corrections"] = normalize_corrections(result.get("corrections", []))

        with open(report_path, "w", encoding="utf-8") as report_file:
            json.dump(result, report_file, ensure_ascii=False, indent=2)

        # Only a short identifier is kept in Flask's cookie session.
        session["analysis_id"] = analysis_id

        return render_template(
            "result.html",
            report=result,
            analysis_id=analysis_id
        )

    except Exception as error:
        traceback.print_exc()
        for path in (pdf_path, report_path):
            if os.path.exists(path):
                os.remove(path)
        return f"Analysis error: {error}", 500


@app.route("/review-corrections")
def review_corrections():

    report = get_analysis_report()
    if not report:
        return "Please analyze a resume first. The analysis may have expired.", 404

    corrections = normalize_corrections(report.get("corrections", []))

    return render_template("review.html", corrections=corrections)


def _font_details_for_rect(page, rect):
    """Find an approximate font style from the original PDF text."""
    default = (9.0, "helv", (0, 0, 0))
    try:
        for block in page.get_text("dict").get("blocks", []):
            for line in block.get("lines", []):
                for span in line.get("spans", []):
                    span_rect = fitz.Rect(span.get("bbox", (0, 0, 0, 0)))
                    if span_rect.intersects(rect):
                        flags = span.get("flags", 0)
                        bold = bool(flags & 16)
                        italic = bool(flags & 2)
                        if bold and italic:
                            font = "hebi"
                        elif bold:
                            font = "hebo"
                        elif italic:
                            font = "heit"
                        else:
                            font = "helv"
                        value = int(span.get("color", 0))
                        color = (
                            ((value >> 16) & 255) / 255,
                            ((value >> 8) & 255) / 255,
                            (value & 255) / 255,
                        )
                        return float(span.get("size", 9.0)), font, color
    except Exception:
        pass
    return default


def _normalise_pdf_text(value):
    """Normalise whitespace for comparing extracted PDF text."""
    return re.sub(r"\s+", " ", str(value or "")).strip()


def _find_replacement_location(doc, original):
    """Locate original text; prefer its full text block when it is an exact block."""
    target = _normalise_pdf_text(original)
    if not target:
        return None, None, None

    for page_number in range(len(doc)):
        page = doc[page_number]
        matches = page.search_for(original)

        if not matches:
            # PDF search can fail when line breaks/spacing differ. Try a
            # whitespace-normalised block match; only accept an exact block.
            for block in page.get_text("blocks"):
                if len(block) < 5:
                    continue
                block_text = _normalise_pdf_text(block[4])
                if block_text == target:
                    block_rect = fitz.Rect(block[:4])
                    return page_number, block_rect, block_rect
            continue

        # search_for may return one rectangle per line. Their union covers
        # the complete matched passage, including wrapped lines.
        rect = fitz.Rect(matches[0])
        for match in matches[1:]:
            rect |= fitz.Rect(match)

        # If the match is the complete text block, use the block bounds as
        # the redaction area and allow replacement text to wrap within it.
        for block in page.get_text("blocks"):
            if len(block) < 5:
                continue
            block_rect = fitz.Rect(block[:4])
            block_text = _normalise_pdf_text(block[4])
            if block_text == target and block_rect.intersects(rect):
                return page_number, block_rect, block_rect

        return page_number, rect, rect

    return None, None, None


def _available_text_rect(page, original_rect, block_rect=None):
    """Get a safe text area, expanding only when the matched text is a full block.

    PDF files do not reflow like Word documents. This uses the existing text
    block width and nearby whitespace where possible, without moving other
    page elements.
    """
    page_rect = page.rect
    rect = fitz.Rect(original_rect)

    if block_rect is not None:
        rect = fitz.Rect(block_rect)
        # Use the block's own width. Do not expand across columns or margins.
        rect.x0 = max(page_rect.x0 + 2, rect.x0)
        rect.x1 = min(page_rect.x1 - 2, rect.x1)

        # Extend downward only to the next text block, leaving a small gap.
        next_top = page_rect.y1 - 3
        for block in page.get_text("blocks"):
            if len(block) < 5:
                continue
            other = fitz.Rect(block[:4])
            if other.y0 > block_rect.y1 + 1 and other.x0 < block_rect.x1 and other.x1 > block_rect.x0:
                next_top = min(next_top, other.y0 - 2)
        rect.y1 = max(rect.y1, min(next_top, page_rect.y1 - 3))

    # A little inset avoids drawing on the page boundary.
    rect.x0 = max(page_rect.x0 + 1, rect.x0)
    rect.x1 = min(page_rect.x1 - 1, rect.x1)
    rect.y0 = max(page_rect.y0 + 1, rect.y0)
    rect.y1 = min(page_rect.y1 - 1, rect.y1)
    return rect


def _fit_text_size(text, rect, starting_size, font_name):
    """Find a font size that fits in the supplied replacement area."""
    test_doc = fitz.open()
    try:
        width = max(float(rect.width), 2)
        height = max(float(rect.height), 2)
        test_page = test_doc.new_page(width=width + 4, height=height + 4)
        test_rect = fitz.Rect(2, 2, width + 2, height + 2)
        size = max(float(starting_size), 5.0)

        while size >= 5.0:
            # A fresh page is required for each sizing attempt.
            test_page = test_doc.new_page(width=width + 4, height=height + 4)
            remaining = test_page.insert_textbox(
                fitz.Rect(2, 2, width + 2, height + 2),
                text,
                fontname=font_name,
                fontsize=size,
            )
            if remaining >= 0:
                return size
            size -= 0.5
        return None
    finally:
        test_doc.close()


@app.route("/download-corrected", methods=["POST"])
def download_corrected():
    """Apply selected corrections to a copy of the originally uploaded PDF."""
    analysis_id = session.get("analysis_id")
    if not analysis_id:
        return "Please analyze a resume first.", 400

    # Validate the identifier before using it in a filesystem path.
    if not re.fullmatch(r"[a-f0-9-]{36}", analysis_id):
        return "Invalid analysis session. Please upload your resume again.", 400

    original_pdf_path = os.path.join(
        app.config["UPLOAD_FOLDER"], analysis_id + ".pdf"
    )
    if not os.path.isfile(original_pdf_path):
        return "Original resume PDF not found. Please upload it again.", 404

    report = get_analysis_report(analysis_id)
    if not report:
        return "ATS analysis report not found. Please analyze again.", 404

    raw_corrections = report.get("corrections", [])
    if not isinstance(raw_corrections, list):
        return "The correction data is invalid.", 400
    corrections = normalize_corrections(raw_corrections)

    selected = []
    for index, item in enumerate(corrections):
        if not isinstance(item, dict):
            continue
        if request.form.get(f"accept_{index}") != "yes":
            continue

        original = str(item.get("original", "")).strip()
        suggested = str(request.form.get(
            f"suggestion_{index}", item.get("suggested", "")
        )).strip()

        if original and suggested and original != suggested:
            selected.append((original, suggested))

    if not selected:
        return "No corrections were selected. Go back and select at least one correction.", 400

    doc = None
    try:
        # Never overwrite the uploaded source PDF.
        doc = fitz.open(original_pdf_path)
        edits = []
        skipped = []

        for original, suggested in selected:
            page_number, redaction_rect, block_rect = _find_replacement_location(doc, original)
            if page_number is None:
                skipped.append((original, "Original text was not found in the PDF."))
                continue

            page = doc[page_number]
            original_size, font_name, text_color = _font_details_for_rect(page, redaction_rect)
            text_rect = _available_text_rect(page, redaction_rect, block_rect)

            fitted_size = _fit_text_size(
                suggested, text_rect, original_size, font_name
            )
            if fitted_size is None:
                skipped.append((original, "Replacement text does not fit in the available space."))
                continue

            edits.append({
                "page_number": page_number,
                "redaction_rect": redaction_rect,
                "text_rect": text_rect,
                "suggested": suggested,
                "font_name": font_name,
                "font_size": fitted_size,
                "color": text_color,
            })

        if not edits:
            details = " ".join(reason for _, reason in skipped)
            return (
                "None of the selected corrections could be applied. "
                + details
                + " Your original resume has not been changed."
            ), 400

        # Redact all selected original passages before inserting replacements.
        # Keep the source file untouched; edits are only in this in-memory copy.
        pages_to_redact = set()
        for edit in edits:
            page = doc[edit["page_number"]]
            page.add_redact_annot(edit["redaction_rect"], fill=(1, 1, 1))
            pages_to_redact.add(edit["page_number"])

        for page_number in pages_to_redact:
            doc[page_number].apply_redactions(images=0, graphics=0)

        applied_count = 0
        failed_insertions = []
        for edit in edits:
            page = doc[edit["page_number"]]
            remaining = page.insert_textbox(
                edit["text_rect"],
                edit["suggested"],
                fontname=edit["font_name"],
                fontsize=edit["font_size"],
                color=edit["color"],
                overlay=True,
            )
            if remaining >= 0:
                applied_count += 1
            else:
                failed_insertions.append(edit["suggested"])

        if applied_count == 0:
            return (
                "The replacement text could not be inserted. "
                "Please shorten the suggested text or use a PDF with editable text. "
                "Your uploaded original remains unchanged."
            ), 400

        output = BytesIO(doc.tobytes(garbage=4, deflate=True))
        output.seek(0)
        response = send_file(
            output,
            as_attachment=True,
            download_name="Corrected_Resume.pdf",
            mimetype="application/pdf",
        )
        response.headers["X-Corrections-Applied"] = str(applied_count)
        response.headers["X-Corrections-Skipped"] = str(len(skipped) + len(failed_insertions))
        return response

    except Exception as error:
        traceback.print_exc()
        return f"Could not create corrected PDF: {error}", 500

    finally:
        if doc is not None:
            doc.close()


@app.route("/download-annotated")
def download_annotated():

    analysis_id = session.get("analysis_id")
    if not analysis_id:
        return "No analyzed resume found.", 400

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], analysis_id + ".pdf")
    if not os.path.isfile(filepath):
        return "Original PDF is no longer available.", 404

    report = get_analysis_report(analysis_id)
    if not report:
        return "Analysis report not found.", 404

    doc = fitz.open(filepath)
    try:
        for item in normalize_corrections(report.get("corrections", [])):
            original = str(item.get("original", "")).strip()
            if len(original) < 4:
                continue

            for page in doc:
                matches = page.search_for(original)
                if matches:
                    annotation = page.add_highlight_annot(matches)
                    annotation.set_info(content=item.get(
                        "reason", "Suggested improvement"
                    ))
                    annotation.update()
                    break

        output = BytesIO(doc.tobytes(garbage=4, deflate=True))
        output.seek(0)
        return send_file(
            output,
            as_attachment=True,
            download_name="Annotated_Resume.pdf",
            mimetype="application/pdf"
        )
    finally:
        doc.close()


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
