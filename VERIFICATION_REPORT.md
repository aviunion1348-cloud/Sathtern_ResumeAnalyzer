# Verification report — ResumeLens

**Verification date:** 2026-08-09  
**Runtime used:** fresh virtual environment with Flask 3.0.3, pypdf 4.3.1, python-docx 1.1.2, and fpdf2 2.7.9.

## Acceptance evidence

| Check | Actual result |
|---|---|
| Skill/data packs | **1,656** inspectable skills, 93 TXT fixtures, 25 real PDF/DOCX fixtures, and 93 app-produced reports are present. |
| Three sample resumes | Excellent AI sample: **94**; poor/minimal: **8**; spaced ALL-CAPS sample: **74**. Scores separate sensibly. |
| Fields | Excellent sample detects email, phone, links, experience, projects, and education; spaced skills heading is detected. |
| Missing skills | Good AI sample correctly identifies missing MLOps; poor sample lists Machine Learning and other absent role requirements. |
| Formats | Generated text-bearing PDF and DOCX fixtures both extracted readable text. |
| Report bytes | Product report begins `%PDF-` and passes the nontrivial-byte test. |

## Final double run

```text
Run 1: Ran 6 tests in 1.847s — OK
Run 2: Ran 6 tests in 1.855s — OK
```

## Torture chamber — executed twice

Both runs passed:

- Good / poor / weird score separation.
- 10-page pasted-resume analysis.
- No-detectable-skills feedback with an honest roadmap.
- Spaced ALL-CAPS headings.
- Valid blank/image-like PDF recovery path (paste-text recommendation, not fake OCR).
- Valid PDF report bytes.
- 20 repeat analyses with stable score.

Measured final 10-page analysis: **1,047.2 ms**, score 88. This is local verification timing rather than a cross-machine guarantee.

## Server, UI, defensive, and portability checks

- Three clean-process starts passed `/health`, first-paint `/`, and a real `/api/analyze` request.
- Occupied-port fallback passed through `run.py` with a requested `PORT`.
- Default served DOM includes `data-theme="light"` and a real theme control; Node 20.20.2 syntax-checks the UI script. This is a DOM verification, not a fabricated screenshot claim.
- API tests cover a Unicode filename upload, tiny input, no-skills resume, and scanned-PDF recovery.
- Client uses a 60-second abort/retry path; file limits are handled before unbounded extraction.
- Pinned requirements installed together in a fresh venv. Windows batch/PowerShell launchers were statically audited for Python 3.9+, venv reuse, retry, and auto-port behavior.
- **Extracted-deliverable retest:** the final zip was extracted into a new directory, dependencies were installed into a separate new venv, all six tests passed, and `/health` plus a resume-analysis request returned `ok`.

## Reproduce

```text
python -m unittest discover -s tests -v
python tools/torture.py
python tools/generate_assets.py
```
