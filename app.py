from __future__ import annotations
import io,json,os
from pathlib import Path
from flask import Flask,jsonify,render_template,request,send_file
from resume_engine import ROLE_REQUIREMENTS,ResumeAnalyzer
ROOT=Path(__file__).resolve().parent;engine=ResumeAnalyzer(ROOT/'data')
app=Flask(__name__);app.config.update(MAX_CONTENT_LENGTH=11*1024*1024,JSON_AS_ASCII=False)
def error(msg,status=400):return jsonify({'ok':False,'error':msg,'retry':True}),status
@app.get('/')
def index():return render_template('index.html',roles=list(ROLE_REQUIREMENTS))
@app.get('/health')
def health():return jsonify({'ok':True,'service':'ResumeAnalyzer','skills':len(engine.skills),'engine':'offline extraction + rule scoring'})
@app.get('/api/samples')
def samples():
 try:return jsonify({'ok':True,'samples':json.loads((ROOT/'samples'/'index.json').read_text(encoding='utf-8'))})
 except Exception:return jsonify({'ok':True,'samples':[]})
@app.get('/api/sample/<name>')
def sample(name):
 try:
  safe=Path(name).name
  if Path(safe).suffix.lower()!='.txt':return error('Only inspectable text samples are loaded into the editor.',400)
  return jsonify({'ok':True,'text':(ROOT/'samples'/safe).read_text(encoding='utf-8'),'filename':safe})
 except Exception:return error('That sample is unavailable.',404)
@app.post('/api/analyze')
def analyze():
 try:
  file=request.files.get('file');target=str(request.form.get('target','AI Engineer')) if file else str((request.get_json(silent=True) or {}).get('target','AI Engineer'))
  if file and file.filename:text=engine.read_file(file.filename,file.read());source=Path(file.filename).name
  else:
   payload=request.get_json(silent=True) or {};text=str(payload.get('text',''));source='pasted resume'
  result=engine.analyze(text,target);return jsonify({'ok':True,'result':result,'source':source})
 except ValueError as e:return error(str(e))
 except Exception:return error('The resume reader recovered from an unexpected file or layout. Paste text or retry with a smaller, text-based file.',200)
@app.post('/api/report')
def report():
 try:
  payload=request.get_json(silent=True) or {};result=payload.get('result')
  if not isinstance(result,dict) or 'score' not in result:return error('Analyse a resume before downloading a report.')
  pdf=engine.report_pdf(result)
  if not pdf.startswith(b'%PDF-'):return error('The report generator did not produce valid PDF bytes. Please retry.',200)
  return send_file(io.BytesIO(pdf),mimetype='application/pdf',as_attachment=True,download_name='resume-analysis-report.pdf')
 except Exception:return error('The PDF report could not be generated. Copy the on-screen feedback instead.',200)
@app.errorhandler(413)
def large(_):return error('That upload is too large for the 10 MB local limit. Use a smaller file or paste text.',413)
@app.errorhandler(404)
def missing(_):return error('That route is not available. Return to the resume analyser.',404)
@app.errorhandler(500)
def internal(_):return error('The resume analyser recovered from a server-side problem. Nothing is still loading; please retry.',500)
if __name__=='__main__':app.run(host='0.0.0.0',port=int(os.environ.get('PORT','5003')),debug=False)
