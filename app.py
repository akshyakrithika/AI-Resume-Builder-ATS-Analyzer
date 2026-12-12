from flask import Flask, render_template, request
import os

from parser import extract_text_from_pdf
from gemini import analyze_resume

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    if "resume" not in request.files:
        return "❌ No resume file uploaded."

    file = request.files["resume"]

    if file.filename == "":
        return "❌ Please select a PDF file."

    if not file.filename.lower().endswith(".pdf"):
        return "❌ Only PDF files are allowed."

    filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(filepath)

    job_description = request.form.get("job_description", "")

    if job_description.strip() == "":
        return "❌ Please enter a Job Description."

    try:
        resume_text = extract_text_from_pdf(filepath)

        if resume_text.strip() == "":
            return "❌ Could not extract text from the PDF."

    except Exception as e:
        return f"❌ Error reading PDF: {e}"

    try:
        result = analyze_resume(resume_text, job_description)

    except Exception as e:
        return f"❌ Gemini API Error: {e}"

    return render_template("result.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)