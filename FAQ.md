# FAQ

**Is the score a hiring verdict?** No. It is an explainable editing aid based on visible evidence. A human should review relevance, truthfulness, and job fit.

**Will it OCR an image-only PDF?** No. Offline OCR is deliberately not hidden or fabricated. ResumeLens says when it finds no selectable text and asks for pasted/OCR text.

**Can I trust matched skill chips blindly?** No. They are text matches. Remove or clarify any skill claim you cannot evidence in an interview.

**How many skills and fixtures are included?** 1,656 inspectable taxonomy entries. `python tools/generate_assets.py` rebuilds the database, 30 baseline text samples, real DOCX/PDF fixtures, and baseline reports. `python tools/generate_portfolio_evidence.py` adds 63 clearly labelled fictional portfolio fixtures, 21 PDF/DOCX pairs, and 63 app-derived evidence reports.

**Does it upload resumes to the internet?** No. Requests go only to the local Flask server started on your machine.
