from flask import Flask, render_template, request, send_file, after_this_request
from jinja2 import Environment, FileSystemLoader
from pathlib import Path
import subprocess
import tempfile
import shutil
import re

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "templates"

# ---------- Safety helpers ----------
def latex_escape(value: str) -> str:
    """Escape user input so it cannot break LaTeX."""
    if value is None:
        return ""
    value = str(value).strip()
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(ch, ch) for ch in value)

def split_lines(value: str):
    """Turn textarea lines into a clean list of bullet points."""
    if not value:
        return []
    lines = [line.strip(" -•\t\r") for line in value.splitlines()]
    return [latex_escape(line) for line in lines if line]

def clean_url(value: str) -> str:
    """Allow simple URL text for LinkedIn. Empty is okay."""
    value = (value or "").strip()
    if not value:
        return ""
    if not re.match(r"^https?://", value):
        value = "https://" + value
    return latex_escape(value)

@app.route("/", methods=["GET"])
def form():
    return render_template("form.html")

@app.route("/generate", methods=["POST"])
def generate():
    data = {
        "full_name": latex_escape(request.form.get("full_name")),
        "headline": latex_escape(request.form.get("headline")),
        "city_country": latex_escape(request.form.get("city_country")),
        "phone": latex_escape(request.form.get("phone")),
        "email": latex_escape(request.form.get("email")),
        "linkedin": clean_url(request.form.get("linkedin")),

        "profile": latex_escape(request.form.get("profile")),

        "education_title": latex_escape(request.form.get("education_title")),
        "education_dates": latex_escape(request.form.get("education_dates")),
        "education_place": latex_escape(request.form.get("education_place")),
        "education_bullets": split_lines(request.form.get("education_bullets")),

        "experience_title": latex_escape(request.form.get("experience_title")),
        "experience_dates": latex_escape(request.form.get("experience_dates")),
        "experience_place": latex_escape(request.form.get("experience_place")),
        "experience_bullets": split_lines(request.form.get("experience_bullets")),

        "project_title": latex_escape(request.form.get("project_title")),
        "project_dates": latex_escape(request.form.get("project_dates")),
        "project_place": latex_escape(request.form.get("project_place")),
        "project_bullets": split_lines(request.form.get("project_bullets")),

        "programming": latex_escape(request.form.get("programming")),
        "tools": latex_escape(request.form.get("tools")),
        "languages": latex_escape(request.form.get("languages")),
        "soft_skills": latex_escape(request.form.get("soft_skills")),

        "certificates": split_lines(request.form.get("certificates")),
        "interests": latex_escape(request.form.get("interests")),
    }

    env = Environment(
        loader=FileSystemLoader(str(TEMPLATE_DIR)),
        block_start_string="((*",
        block_end_string="*))",
        variable_start_string="(((",
        variable_end_string=")))",
        comment_start_string="((#",
        comment_end_string="#))",
        autoescape=False,
    )
    template = env.get_template("cv_template.tex.j2")
    tex_content = template.render(**data)

    tmpdir = Path(tempfile.mkdtemp(prefix="cvgen_"))
    tex_file = tmpdir / "cv.tex"
    pdf_file = tmpdir / "cv.pdf"
    tex_file.write_text(tex_content, encoding="utf-8")

    try:
        subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", str(tex_file.name)],
            cwd=tmpdir,
            check=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
        )
    except FileNotFoundError:
        shutil.rmtree(tmpdir, ignore_errors=True)
        return (
            "Error: pdflatex is not installed. Install TeX Live or MiKTeX, then try again.",
            500,
        )
    except subprocess.CalledProcessError as e:
        log = (tmpdir / "cv.log").read_text(errors="ignore") if (tmpdir / "cv.log").exists() else ""
        shutil.rmtree(tmpdir, ignore_errors=True)
        return "LaTeX compilation failed. Check your input.<br><pre>{}</pre>".format(log[-3000:]), 500

    @after_this_request
    def cleanup(response):
        shutil.rmtree(tmpdir, ignore_errors=True)
        return response

    filename = f"{request.form.get('full_name','cv').strip().replace(' ', '_')}_CV.pdf" or "cv.pdf"
    return send_file(pdf_file, as_attachment=True, download_name=filename, mimetype="application/pdf")

if __name__ == "__main__":
    app.run(debug=True)
