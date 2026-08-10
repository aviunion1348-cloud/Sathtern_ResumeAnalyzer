# ResumeLens — Offline Resume Analyzer

ResumeLens is a local Flask tool for reviewing TXT, selectable-text PDF, and DOCX resumes. It extracts contact/sections, matches an inspectable 1,656-entry skill taxonomy, compares a selected target role, provides a transparent 0–100 score, and produces a real PDF report.

## Run anywhere

- **Windows:** double-click `RUN.bat`.
- **PowerShell:** `powershell -ExecutionPolicy Bypass -File RUN.ps1`
- **macOS/Linux:** `python3 -m pip install -r requirements.txt && python3 run.py`

The app selects a free port from 5003 onward; `/health` shows readiness and skills loaded.

## Product behavior

- Drag/drop and paste input; TXT/PDF/DOCX extraction; friendly limits and error recovery.
- Name, Unicode-aware email, phone, portfolio/social links, education, experience, projects, certifications, and headings—including spaced ALL-CAPS headings—are handled conservatively.
- Target roles: AI Engineer, Data Scientist, Web/Backend/Frontend Developer, Cloud Engineer, Cybersecurity Analyst.
- Score: skills 35, sections 20, contact 15, action verbs 10, quantification 10, length 10.
- Matched/missing skills, priority roadmap, section tips, local history, dark toggle, 93 TXT portfolio fixtures, 25 real PDF/DOCX fixtures, 93 app-produced PDF reports, and downloaded PDF report.
- Image-only/scanned PDFs are never passed off as read text; the app asks for pasted OCR text instead.

## Verify

```text
python -m unittest discover -s tests -v
```

Tests cover excellent/poor/weird layouts, score separation, PDF/DOCX extraction, valid PDF bytes, API upload, default light first paint, no-skill feedback, scanned-PDF path, and duplicate-run stability.

## Honest build note

This app was architected, specified, tested, and iterated with agentic-AI workflows. The honest claim is AI-orchestrated development and verification discipline, not hand-coding every line without assistance.
