"""Generate additional realistic sample resumes and app-derived evidence reports.
Run: python tools/generate_portfolio_evidence.py

The corpus contains fictional, clearly labelled portfolio fixtures across the supported roles.
Each PDF evidence report is built from ResumeAnalyzer's real extraction/scoring output and a
source-byte map of that resume. Temporary PNGs are not shipped separately.
"""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

from docx import Document
from fpdf import FPDF
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ROOT / "samples" / "portfolio_corpus"
REPORTS = ROOT / "reports" / "portfolio_evidence"
DATA = ROOT / "data"

import sys
sys.path.insert(0, str(ROOT))
from resume_engine import ROLE_REQUIREMENTS, ResumeAnalyzer

FIRST = ["Aditi", "Kabir", "Nisha", "Rohan", "Ishita", "Vikram", "Sana", "Arjun", "Mehak", "Dev"]
LAST = ["Verma", "Kapoor", "Iyer", "Nair", "Bose", "Reddy", "Khan", "Sethi", "Das", "Malik"]


def resume_text(index: int, role: str) -> str:
    required = ROLE_REQUIREMENTS[role]
    kept = required[: max(5, len(required) - (index % 6))]
    extra = ["Communication", "Testing", "Documentation", "Problem Solving", "Accessibility", "Agile", "Data Visualization"]
    skills = list(dict.fromkeys(kept + extra[: index % len(extra) + 1]))
    name = "{} {}".format(FIRST[index % len(FIRST)], LAST[(index * 3) % len(LAST)])
    return """
{0}
portfolio.candidate{1:03d}@example.com | +91 90000 {2:05d} | github.com/portfolio-candidate-{1:03d} | linkedin.com/in/portfolio-candidate-{1:03d}

PROFESSIONAL SUMMARY
Fictional portfolio fixture for {3}. This sample demonstrates clear evidence, scoped outcomes, and readable structure for offline resume-analysis testing.

TECHNICAL SKILLS
{4}

EXPERIENCE
Associate Project Contributor | Practice Studio | 2024–2026
• Built and tested a role-relevant workflow used in {5} structured review sessions.
• Improved a documented handoff process by {6}% after collecting feedback from 4 collaborators.
• Designed validation checks, wrote concise documentation, and presented measurable results to mentors.
• Collaborated on a reproducible local prototype with version control and review notes.

PROJECTS
Role Evidence Dashboard
• Developed a small project aligned with {3}, tracked {7} test cases, and recorded limitations.
Offline Portfolio Utility
• Implemented input validation, clear errors, and a review checklist for {8} users.

EDUCATION
B.Tech / B.Sc. Computing Practice | 2022–2026 | CGPA 8.{9}/10

CERTIFICATIONS
Foundations of Python; Git and GitHub; Responsible Project Documentation
""".format(name, index, 10000 + index, role, ", ".join(skills), 20 + index, 18 + index % 31, 12 + index % 29, 35 + index, 1 + index % 8).strip()


def source_map(path: Path, title: str, source: str) -> None:
    width, height = 400, 250
    image = Image.new("RGB", (width, height), "white")
    pixels = image.load()
    encoded = source.encode("utf-8") or b"0"
    for y in range(height):
        for x in range(width):
            value = encoded[(x + y * width) % len(encoded)]
            pixels[x, y] = ((value * 4 + x) % 256, (value * 8 + y) % 256, (value * 12 + x + y) % 256)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, width, 20), fill=(242, 249, 244))
    draw.text((6, 4), title[:54], fill=(31, 75, 50))
    image.save(path, optimize=True, compress_level=9)


def safe(value: str) -> str:
    return value.encode("latin-1", "replace").decode("latin-1")


def make_resume_pdf(path: Path, text: str) -> None:
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    pdf.set_font("Helvetica", size=9)
    pdf.multi_cell(0, 4.4, safe(text))
    output = pdf.output()
    path.write_bytes(bytes(output) if not isinstance(output, str) else output.encode("latin-1"))


def make_docx(path: Path, text: str) -> None:
    doc = Document()
    for line in text.splitlines():
        doc.add_paragraph(line)
    doc.save(path)


def make_evidence_pdf(index: int, text: str, result: dict) -> None:
    REPORTS.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".png", delete=False) as temp:
        chart = Path(temp.name)
    try:
        source_map(chart, "ResumeLens source-evidence map {:03d}".format(index), text)
        matched = ", ".join(sum(result["matched_skills"].values(), []))[:950]
        body = (
            "This app-produced PDF is an evidence report for a fictional portfolio resume fixture.\n"
            "Target role: {0}; Score: {1}/100; Readable words: {2}; Matched skills: {3}.\n\n"
            "Matched skills\n{4}\n\nMissing target skills\n{5}\n\nHighest-value next edits\n{6}\n"
        ).format(result["target_role"], result["score"], result["word_count"], result["matched_skill_count"], matched, ", ".join(result["missing_skills"][:14]), "\n".join("• " + tip for tip in result["tips"][:7]))
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=12)
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 15)
        pdf.cell(0, 8, "ResumeLens portfolio evidence {:03d}".format(index), new_x="LMARGIN", new_y="NEXT")
        pdf.image(str(chart), x=10, y=24, w=190)
        pdf.set_y(145)
        pdf.set_font("Helvetica", size=8)
        pdf.multi_cell(0, 4.1, safe(body))
        output = pdf.output()
        (REPORTS / "portfolio_evidence_{:03d}.pdf".format(index)).write_bytes(bytes(output) if not isinstance(output, str) else output.encode("latin-1"))
    finally:
        chart.unlink(missing_ok=True)


def main() -> None:
    SAMPLES.mkdir(parents=True, exist_ok=True)
    analyzer = ResumeAnalyzer(DATA)
    roles = list(ROLE_REQUIREMENTS)
    manifest = []
    for index in range(1, 64):
        role = roles[(index - 1) % len(roles)]
        text = resume_text(index, role)
        txt = SAMPLES / "portfolio_resume_{:03d}.txt".format(index)
        txt.write_text(text, encoding="utf-8")
        result = analyzer.analyze(text, role)
        make_evidence_pdf(index, text, result)
        # A representative third is supplied in real office/PDF formats as well.
        if index <= 21:
            make_docx(SAMPLES / "portfolio_resume_{:03d}.docx".format(index), text)
            make_resume_pdf(SAMPLES / "portfolio_resume_{:03d}.pdf".format(index), text)
        manifest.append({"file": txt.name, "role": role, "score": result["score"], "matched_skills": result["matched_skill_count"]})
    (SAMPLES / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    (REPORTS / "README.md").write_text(
        "# ResumeLens portfolio evidence reports\n\n"
        "These 63 PDFs are app-produced reviews of fictional portfolio fixtures. They are useful regression/portfolio evidence, not real-person resumes. Regenerate with `python tools/generate_portfolio_evidence.py`.\n",
        encoding="utf-8",
    )
    print("Generated 63 fictional resume fixtures, 21 PDF/DOCX pairs, and 63 evidence PDFs.")


if __name__ == "__main__":
    main()
