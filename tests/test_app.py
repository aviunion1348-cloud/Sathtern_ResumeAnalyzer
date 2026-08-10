from __future__ import annotations
import io,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from app import app,engine
ROOT=Path(__file__).resolve().parents[1]
class ResumeTests(unittest.TestCase):
 def setUp(self):app.config['TESTING']=True;self.client=app.test_client()
 def sample(self,name):return (ROOT/'samples'/name).read_text(encoding='utf-8')
 def test_three_resume_acceptance(self):
  good=engine.analyze(self.sample('01_excellent_ai.txt'),'AI Engineer');poor=engine.analyze(self.sample('21_poor_minimal.txt'),'AI Engineer');weird=engine.analyze(self.sample('26_weird_format.txt'),'AI Engineer')
  self.assertGreater(good['score'],85);self.assertLess(poor['score'],15);self.assertGreater(weird['score'],poor['score'])
  self.assertTrue(good['contact']['emails']);self.assertTrue(good['contact']['phones']);self.assertTrue(good['sections']['experience']);self.assertTrue(weird['sections']['skills'])
  self.assertIn('MLOps',good['missing_skills']);self.assertIn('Machine Learning',poor['missing_skills'])
 def test_pdf_docx_and_report(self):
  for filename in ['excellent_ai.pdf','excellent_ai.docx']:
   raw=(ROOT/'samples'/filename).read_bytes();text=engine.read_file(filename,raw);self.assertGreater(len(text.split()),30,filename)
  result=engine.analyze(self.sample('01_excellent_ai.txt'),'AI Engineer');pdf=engine.report_pdf(result);self.assertTrue(pdf.startswith(b'%PDF-'));self.assertGreater(len(pdf),600)
 def test_api_upload_and_light_first_paint(self):
  html=self.client.get('/').get_data(as_text=True);self.assertIn('data-theme="light"',html);self.assertIn('id="theme"',html)
  response=self.client.post('/api/analyze',json={'text':self.sample('11_average_data.txt'),'target':'Data Scientist'});payload=response.get_json();self.assertTrue(payload['ok']);self.assertEqual(payload['result']['target_role'],'Data Scientist')
  response=self.client.post('/api/analyze',data={'target':'AI Engineer','file':(io.BytesIO(self.sample('21_poor_minimal.txt').encode()),'résumé.txt')},content_type='multipart/form-data');self.assertTrue(response.get_json()['ok'])
 def test_defensive_layouts_and_no_skills(self):
  empty=self.client.post('/api/analyze',json={'text':'hi','target':'AI Engineer'}).get_json();self.assertFalse(empty['ok'])
  from fpdf import FPDF
  blank=FPDF();blank.add_page();scan_bytes=bytes(blank.output())
  with self.assertRaises(ValueError):engine.read_file('scan.pdf',scan_bytes)
  result=engine.analyze('Sam Lee\nsam@example.com\n\nEXPERIENCE\nHelped at a shop.\n\nEDUCATION\nSchool certificate.','Web Developer')
  self.assertEqual(result['matched_skill_count'],0);self.assertTrue(result['missing_skills'])
 def test_double_run_stability(self):
  text=self.sample('26_weird_format.txt');a=engine.analyze(text,'AI Engineer');b=engine.analyze(text,'AI Engineer');self.assertEqual(a['score'],b['score']);self.assertEqual(a['missing_skills'],b['missing_skills'])
 def test_extended_portfolio_pack(self):
  corpus=ROOT/'samples'/'portfolio_corpus'
  self.assertEqual(len(list(corpus.glob('portfolio_resume_*.txt'))),63)
  self.assertEqual(len(list(corpus.glob('portfolio_resume_*.docx'))),21)
  self.assertEqual(len(list(corpus.glob('portfolio_resume_*.pdf'))),21)
  reports=list((ROOT/'reports'/'portfolio_evidence').glob('*.pdf'))
  self.assertEqual(len(reports),63);self.assertTrue(reports[0].read_bytes().startswith(b'%PDF-'))
if __name__=='__main__':unittest.main(verbosity=2)
