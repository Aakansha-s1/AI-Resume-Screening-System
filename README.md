# AI Resume Screening System

A simple Flask project for educational demonstration. Upload a job description and multiple resumes (PDF, DOCX, TXT), compare detected skills and basic text similarity, rank candidates, and download a CSV report.

## Run on Windows
1. Install Python 3.10 or newer.
2. Extract this ZIP.
3. Double-click `START_PROJECT.bat`.
4. Open http://127.0.0.1:5000 in your browser.
5. Keep the terminal open while using the app. Press Ctrl+C to stop it.

## Files
- `app.py` – Flask routes, resume text extraction, scoring and CSV export.
- `templates/` – website pages.
- `static/style.css` – dark theme.
- `requirements.txt` – required Python packages.
- `.gitignore` – excludes local/private files from Git.

## GitHub upload
Create an empty GitHub repository, then open a terminal in this folder and run:
```bash
git init
git add .
git status
git commit -m "Initial commit - AI Resume Screening System"
git branch -M main
git remote add origin YOUR_REPOSITORY_URL
git push -u origin main
```
Before committing, check `git status`. Do not upload real resumes, personal data, `venv`, or database files.

## How scoring works
Final score = 70% skill match + 30% basic word/adjacent-word cosine similarity. This is a transparent educational baseline, not a trained or validated hiring model.

## Limitations and responsible use
- Scanned/image-only PDFs are not OCR processed.
- Skills come from a small predefined vocabulary in `app.py`.
- Education and experience extraction are simple keyword/pattern checks.
- Scores may be affected by resume wording and formatting.
- Use this only as a human decision-support demo. Never automatically reject or select applicants using the score; review original resumes and apply fair, job-related criteria.
