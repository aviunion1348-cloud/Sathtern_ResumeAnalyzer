# Architecture

`resume_engine.py` has no web dependencies. It normalizes Unicode and spacing, recognizes normal and spaced headings, extracts contact details with conservative regular expressions, reads a JSON skill taxonomy, and returns structured analysis. It keeps extraction separate from scoring so both are testable.

The role score is intentionally transparent: 35 skills, 20 core sections, 15 contact, 10 action verbs, 10 quantification, and 10 sensible length. It is feedback—not an employment decision or a claim of ATS compatibility. Missing skills are direct comparisons with the selected role requirements.

`app.py` enforces a 10 MB input boundary and handles TXT/PDF/DOCX failures without raw browser tracebacks. `pypdf`, `python-docx`, and `fpdf2` are supported helpers; unusable file types receive an honest message. The frontend is vanilla JS with a 60-second AbortController, drag/drop, escaping, and local-only history. The HTML document begins in light mode.
