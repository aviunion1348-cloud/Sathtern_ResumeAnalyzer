"""Dependency-free ResumeLens torture check. Run: python tools/torture.py"""
from __future__ import annotations
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from resume_engine import ResumeAnalyzer

def main():
    engine=ResumeAnalyzer(ROOT/'data');checks=[]
    good=(ROOT/'samples'/'01_excellent_ai.txt').read_text(encoding='utf-8')
    poor=(ROOT/'samples'/'21_poor_minimal.txt').read_text(encoding='utf-8')
    weird=(ROOT/'samples'/'26_weird_format.txt').read_text(encoding='utf-8')
    scores=[engine.analyze(value,'AI Engineer')['score'] for value in (good,poor,weird)]
    checks.append(('good/poor/weird score separation',scores[0]>scores[2]>scores[1]))
    ten_page=(good+'\n')*12;checks.append(('10-page pasted resume',engine.analyze(ten_page,'AI Engineer')['word_count']>1000))
    no_skills='Nia Rao\nnia@example.com\n\nEXPERIENCE\nHelped people at a store.\n\nEDUCATION\nSchool certificate.'
    no_skill_result=engine.analyze(no_skills,'Web Developer');checks.append(('no skills honest feedback',no_skill_result['matched_skill_count']==0 and bool(no_skill_result['missing_skills'])))
    checks.append(('spaced ALL-CAPS headings',engine.analyze(weird,'AI Engineer')['sections']['skills']))
    from fpdf import FPDF
    blank=FPDF();blank.add_page()
    try: engine.read_file('scan.pdf',bytes(blank.output())); scan_ok=False
    except ValueError: scan_ok=True
    checks.append(('corrupt/scanned PDF rescue path',scan_ok))
    report=engine.report_pdf(engine.analyze(good,'AI Engineer'));checks.append(('real PDF report bytes',report.startswith(b'%PDF-') and len(report)>600))
    repeat=[engine.analyze(weird,'AI Engineer')['score'] for _ in range(20)];checks.append(('20 repeat analyses',len(set(repeat))==1))
    failed=[name for name,ok in checks if not ok]
    for name,ok in checks:print(('PASS' if ok else 'FAIL'),name)
    if failed:raise SystemExit('Torture failures: '+', '.join(failed))
    print('ResumeLens torture chamber: PASS')
if __name__=='__main__':main()
