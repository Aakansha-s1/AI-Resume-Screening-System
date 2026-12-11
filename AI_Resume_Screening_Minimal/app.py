import csv
import io
import os
import re
from collections import Counter
from math import sqrt

from flask import Flask, render_template, request, send_file, flash, redirect, url_for, session
from werkzeug.utils import secure_filename
from pypdf import PdfReader
from docx import Document

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-for-local-demo")
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}
SKILLS = [
    "python", "java", "c++", "c", "flask", "django", "html", "css",
    "javascript", "react", "sql", "mysql", "sqlite", "mongodb",
    "machine learning", "deep learning", "nlp", "scikit-learn",
    "pandas", "numpy", "excel", "power bi", "git", "github",
    "data analysis", "communication", "problem solving", "aws"
]

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def extract_text(path, extension):
    if extension == "pdf":
        reader = PdfReader(path)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if extension == "docx":
        doc = Document(path)
        return "\n".join(p.text for p in doc.paragraphs)
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        return f.read()

def find_skills(text):
    text = text.lower()
    found = []
    for skill in SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, text):
            found.append(skill)
    return found

def vectorize(text):
    words = re.findall(r"[a-zA-Z+#.]+", text.lower())
    tokens = words + [words[i] + "_" + words[i+1] for i in range(len(words)-1)]
    return Counter(tokens)

def cosine_similarity(a, b):
    va, vb = vectorize(a), vectorize(b)
    if not va or not vb:
        return 0.0
    dot = sum(value * vb.get(key, 0) for key, value in va.items())
    denom = sqrt(sum(v*v for v in va.values())) * sqrt(sum(v*v for v in vb.values()))
    return (dot / denom) * 100 if denom else 0.0

def candidate_details(filename, text, jd_text, jd_skills):
    resume_skills = find_skills(text)
    matched = [s for s in jd_skills if s in resume_skills]
    missing = [s for s in jd_skills if s not in resume_skills]
    skill_score = (len(matched) / len(jd_skills) * 100) if jd_skills else 0
    similarity = cosine_similarity(jd_text, text)
    final_score = round(0.70 * skill_score + 0.30 * similarity, 2)
    exp_match = re.search(r"(\d+(?:\.\d+)?)\s*\+?\s*years?", text, re.I)
    experience = exp_match.group(1) if exp_match else "Not detected"
    education_terms = ["b.tech", "btech", "bachelor", "bca", "mca", "master", "mba", "b.sc", "m.sc"]
    education = [term for term in education_terms if term in text.lower()]
    return {
        "candidate_name": os.path.splitext(filename)[0],
        "file_name": filename,
        "score": final_score,
        "skill_score": round(skill_score, 2),
        "similarity_score": round(similarity, 2),
        "matched_skills": matched,
        "missing_skills": missing,
        "education": education or ["Not detected"],
        "experience": experience,
    }

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        jd_text = request.form.get("job_description", "").strip()
        files = request.files.getlist("resumes")
        if len(jd_text) < 30:
            flash("Please enter a job description with at least 30 characters.")
            return redirect(url_for("index"))
        files = [f for f in files if f and f.filename]
        if not files:
            flash("Please select at least one resume.")
            return redirect(url_for("index"))

        jd_skills = find_skills(jd_text)
        results = []
        for uploaded in files:
            safe_name = secure_filename(uploaded.filename)
            if not safe_name or not allowed_file(safe_name):
                continue
            extension = safe_name.rsplit(".", 1)[1].lower()
            temp_path = os.path.join(app.root_path, "uploads", safe_name)
            os.makedirs(os.path.dirname(temp_path), exist_ok=True)
            uploaded.save(temp_path)
            try:
                resume_text = extract_text(temp_path, extension)
                if resume_text.strip():
                    results.append(candidate_details(safe_name, resume_text, jd_text, jd_skills))
            except Exception as exc:
                flash(f"Could not read {safe_name}: {exc}")
            finally:
                try:
                    os.remove(temp_path)
                except OSError:
                    pass
        if not results:
            flash("No readable resumes found. Please use text-based PDF, DOCX, or TXT files.")
            return redirect(url_for("index"))
        results.sort(key=lambda x: x["score"], reverse=True)
        for i, item in enumerate(results, 1):
            item["rank"] = i
        session["last_results"] = results
        session["last_jd_skills"] = jd_skills
        return render_template("results.html", results=results, jd_skills=jd_skills)
    return render_template("index.html")

@app.route("/download-csv")
def download_csv():
    results = session.get("last_results", [])
    if not results:
        flash("Analyze resumes before downloading a CSV report.")
        return redirect(url_for("index"))
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Rank", "Candidate Name", "Match Score", "Skill Match", "Text Similarity",
                     "Experience", "Education", "Matched Skills", "Missing Skills", "File Name"])
    for r in results:
        writer.writerow([r["rank"], r["candidate_name"], r["score"], r["skill_score"],
                         r["similarity_score"], r["experience"], ", ".join(r["education"]),
                         ", ".join(r["matched_skills"]), ", ".join(r["missing_skills"]), r["file_name"]])
    memory = io.BytesIO(output.getvalue().encode("utf-8-sig"))
    memory.seek(0)
    return send_file(memory, mimetype="text/csv", as_attachment=True, download_name="resume_screening_results.csv")

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
