# Student LaTeX CV Generator

A small Flask app where students fill a form and instantly download a PDF CV generated from your LaTeX template.

## 1. Install

You need:

- Python 3.10+
- LaTeX compiler (`pdflatex`)
  - Windows: install MiKTeX
  - macOS: install MacTeX
  - Linux: install TeX Live

Then:

```bash
pip install -r requirements.txt
```

## 2. Run locally

```bash
python app.py
```

Open:

```text
http://127.0.0.1:5000
```

## 3. Edit the CV design

Edit:

```text
templates/cv_template.tex.j2
```

## 4. Important privacy note

Do not ask pupils for unnecessary sensitive data such as full home address, ID numbers, or private family information.
