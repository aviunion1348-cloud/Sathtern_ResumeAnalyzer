"""Defensive, offline resume extraction and scoring engine."""
from __future__ import annotations
import io,json,re,unicodedata
from collections import Counter
from pathlib import Path
from typing import Dict,List,Optional,Tuple

EMAIL_RE=re.compile(r"(?<!\S)[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+",re.UNICODE)
PHONE_RE=re.compile(r"(?<!\w)(?:\+?\d[\d(). -]{6,}\d)(?!\w)")
URL_RE=re.compile(r"(?:https?://|www\.)[^\s<>]+|(?:linkedin\.com|github\.com)/[^\s<>]+",re.I)
WORD_RE=re.compile(r"[\w+#.-]+",re.UNICODE)
HEADINGS={
 'summary':['summary','professional summary','profile','objective','career objective','about me'],
 'skills':['skills','technical skills','core skills','competencies','tech stack'],
 'experience':['experience','work experience','employment','employment history','professional experience','work history','internships'],
 'education':['education','academic background','qualifications','academics'],
 'projects':['projects','personal projects','academic projects','selected projects'],
 'certifications':['certifications','certificates','courses','training','licenses'],
}
ACTION_VERBS={'built','developed','designed','implemented','created','led','managed','improved','optimized','analysed','analyzed','deployed','automated','delivered','engineered','collaborated','reduced','increased','launched','tested','maintained','researched','integrated','migrated','mentored','presented','solved','architected'}
ROLE_REQUIREMENTS={
 'AI Engineer':['Python','Machine Learning','Deep Learning','PyTorch','TensorFlow','SQL','Docker','Git','REST APIs','MLOps','Data Pipelines','Statistics','NLP','Cloud Computing'],
 'Data Scientist':['Python','SQL','Statistics','Pandas','NumPy','Machine Learning','Data Visualization','Experiment Design','Jupyter','Data Cleaning','scikit-learn','Communication'],
 'Web Developer':['HTML','CSS','JavaScript','Python','Flask','REST APIs','Git','SQL','React','Accessibility','Testing','Docker'],
 'Backend Developer':['Python','Flask','REST APIs','SQL','PostgreSQL','Docker','Git','Testing','Authentication','Linux','API Design','Caching'],
 'Frontend Developer':['HTML','CSS','JavaScript','React','Accessibility','Testing','Git','Responsive Design','TypeScript','Web Performance','REST APIs','Figma'],
 'Cloud Engineer':['Linux','Docker','Kubernetes','AWS','CI/CD','Terraform','Python','Networking','Monitoring','Git','Security','Infrastructure as Code'],
 'Cybersecurity Analyst':['Linux','Networking','Python','Security','SIEM','Incident Response','Vulnerability Assessment','OWASP','Cryptography','Risk Assessment','Git','Cloud Security'],
}

class ResumeAnalyzer:
 def __init__(self,data_dir:Path):
  self.data_dir=data_dir
  try:self.skills=json.loads((data_dir/'skill_db.json').read_text(encoding='utf-8'))
  except Exception:self.skills=[]
  self.skill_names=[item.get('name','') for item in self.skills if len(item.get('name',''))>1]
 def normalize(self,text:str)->str:
  value=unicodedata.normalize('NFKC',text or '').replace('\x00',' ')
  value=value.replace('\r\n','\n').replace('\r','\n')
  return re.sub(r'[ \t]+',' ',value).strip()
 def heading_key(self,line:str)->Optional[str]:
  simple=re.sub(r'[^a-z ]','',line.lower()).strip()
  # Interpret spaced headings such as E X P E R I E N C E.
  if re.fullmatch(r'(?:[a-z]\s+){2,}[a-z]',simple):simple=simple.replace(' ','')
  simple=re.sub(r'\s+',' ',simple)
  compact=simple.replace(' ','')
  for key,values in HEADINGS.items():
   if simple in values or any(compact == value.replace(' ','') for value in values):return key
  return None
 def sections(self,text:str)->Dict[str,str]:
  lines=[line.strip(' •\t-–') for line in self.normalize(text).split('\n')]
  output={key:'' for key in HEADINGS};current=None
  for line in lines:
   key=self.heading_key(line)
   if key:current=key;continue
   if current and line:output[current]+=(line+'\n')
  # Infer a minimal skills region for chaotic text when no recognised heading exists.
  if not any(output.values()):
   output['summary']=self.normalize(text)[:1500]
  return {key:value.strip() for key,value in output.items()}
 def contact(self,text:str,lines:List[str])->Dict[str,object]:
  emails=list(dict.fromkeys(EMAIL_RE.findall(text)))
  phones=[]
  for raw in PHONE_RE.findall(text):
   digits=re.sub(r'\D','',raw)
   if 7<=len(digits)<=16:phones.append(raw.strip())
  urls=list(dict.fromkeys(URL_RE.findall(text)))
  name=''
  for line in lines[:12]:
   if not line or EMAIL_RE.search(line) or PHONE_RE.search(line) or URL_RE.search(line) or self.heading_key(line):continue
   if 2<=len(line)<=70 and len(line.split())<=7 and not re.search(r'\b(resume|curriculum|engineer|developer)\b',line,re.I):
    name=line.strip(' |,-');break
  return {'name':name,'emails':emails[:3],'phones':list(dict.fromkeys(phones))[:3],'links':urls[:5]}
 def match_skills(self,text:str)->List[Dict[str,str]]:
  lower=' '+self.normalize(text).lower()+' '
  matches=[];seen=set()
  for skill in self.skills:
   name=str(skill.get('name','')).strip();aliases=[name]+[str(x) for x in skill.get('aliases',[])]
   found=False
   for alias in aliases:
    alias=alias.strip().lower()
    if len(alias)<2:continue
    # Unicode-aware boundary avoids matching SQL in PostgreSQL or C in ordinary words.
    if re.search(r'(?<![\w+#.-])'+re.escape(alias)+r'(?![\w+#.-])',lower,re.I):found=True;break
   if found and name.lower() not in seen:
    seen.add(name.lower());matches.append({'name':name,'category':str(skill.get('category','Other'))})
  return sorted(matches,key=lambda x:(x['category'],x['name'].lower()))
 def extract(self,text:str)->Dict[str,object]:
  clean=self.normalize(text);lines=[x.strip() for x in clean.split('\n') if x.strip()]
  section_map=self.sections(clean);contact=self.contact(clean,lines);skills=self.match_skills(clean)
  return {'text':clean,'word_count':len(WORD_RE.findall(clean)),'contact':contact,'sections':section_map,'skills':skills}
 def score(self,extracted:Dict[str,object],target:str)->Tuple[Dict[str,float],List[str],List[str]]:
  contact=extracted['contact'];sections=extracted['sections'];matched=[x['name'] for x in extracted['skills']];matched_lower={x.lower() for x in matched}
  required=ROLE_REQUIREMENTS.get(target,ROLE_REQUIREMENTS['AI Engineer'])
  matched_required=[x for x in required if x.lower() in matched_lower]
  missing=[x for x in required if x.lower() not in matched_lower]
  skill_score=round(35*len(matched_required)/len(required),1)
  required_sections=['skills','experience','education','projects']
  sections_score=round(20*sum(bool(sections.get(k)) for k in required_sections)/len(required_sections),1)
  contact_score=(5 if contact['name'] else 0)+(5 if contact['emails'] else 0)+(3 if contact['phones'] else 0)+(2 if contact['links'] else 0)
  lower=extracted['text'].lower();action_count=sum(1 for verb in ACTION_VERBS if re.search(r'\b'+re.escape(verb)+r'\w*\b',lower))
  action_score=round(min(10,action_count/5*10),1)
  quant_count=len(re.findall(r'(?<!\w)(?:\d+(?:\.\d+)?%?|₹\s?\d[\d,]*|\$\s?\d[\d,]*|\d+\+)(?!\w)',extracted['text']))
  quant_score=round(min(10,quant_count/4*10),1)
  words=extracted['word_count']
  length_score=10 if 250<=words<=1500 else 7 if 120<=words<250 or 1500<words<=2200 else 3 if 60<=words<120 else 1
  parts={'skills':skill_score,'sections':sections_score,'contact':float(contact_score),'action_verbs':action_score,'quantification':quant_score,'length':float(length_score)}
  tips=[]
  if not contact['emails']:tips.append('Add a professional email address near your name.')
  if not contact['phones']:tips.append('Add a reachable phone number if appropriate for your region.')
  if not contact['links']:tips.append('Add a portfolio, GitHub, or LinkedIn link that supports your claims.')
  for key,label in [('skills','Skills'),('experience','Experience'),('education','Education'),('projects','Projects')]:
   if not sections.get(key):tips.append(f'Add a clearly labelled {label} section so screening tools and people can find it.')
  if action_count<4:tips.append('Use more specific action verbs: built, analysed, designed, deployed, improved, or automated.')
  if quant_count<3:tips.append('Quantify credible impact where you can: scope, time saved, users, accuracy, or measurable results.')
  if words<180:tips.append('Add enough concrete context; this resume is unusually short.')
  if words>1800:tips.append('Consider tightening repeated detail; this resume is long for a first review.')
  return parts,missing,tips
 def analyze(self,text:str,target:str='AI Engineer')->Dict[str,object]:
  target=target if target in ROLE_REQUIREMENTS else 'AI Engineer'
  extracted=self.extract(text)
  if extracted['word_count']<8:raise ValueError('I could not find enough readable resume text. Paste the resume text or choose a text-based file.')
  parts,missing,tips=self.score(extracted,target);total=round(sum(parts.values()))
  grouped={}
  for item in extracted['skills']:grouped.setdefault(item['category'],[]).append(item['name'])
  section_tips=[]
  for key,value in extracted['sections'].items():
   if value:section_tips.append({'section':key.title(),'tip':'Present the strongest relevant result first and keep formatting consistent.'})
   else:section_tips.append({'section':key.title(),'tip':'Not detected. Add a clear heading if this section is relevant.'})
  return {'target_role':target,'score':max(0,min(100,total)),'subscores':parts,'contact':extracted['contact'],'sections':{k:bool(v) for k,v in extracted['sections'].items()},'word_count':extracted['word_count'],'matched_skills':grouped,'matched_skill_count':len(extracted['skills']),'missing_skills':missing,'tips':tips,'section_tips':section_tips,'engine':'offline rules + 1,200+ skill taxonomy'}
 def read_file(self,filename:str,raw:bytes)->str:
  if len(raw)>10*1024*1024:raise ValueError('This file is over the safe 10 MB limit. Paste a relevant text section or use a smaller file.')
  suffix=Path(filename).suffix.lower()
  if suffix=='.txt':return raw.decode('utf-8',errors='replace')
  if suffix=='.pdf':
   try:
    from pypdf import PdfReader
    text='\n'.join((page.extract_text() or '') for page in PdfReader(io.BytesIO(raw)).pages)
    if len(WORD_RE.findall(text))<8:raise ValueError('This PDF appears image-based or has no selectable text. Offline OCR is not bundled; paste OCR text instead.')
    return text
   except ValueError:raise
   except Exception as exc:raise ValueError('This PDF could not be read safely. Try a text PDF or paste the resume.') from exc
  if suffix=='.docx':
   try:
    from docx import Document
    document=Document(io.BytesIO(raw));text='\n'.join(p.text for p in document.paragraphs)
    for table in document.tables:
     for row in table.rows:text+='\n'+' | '.join(cell.text for cell in row.cells)
    if len(WORD_RE.findall(text))<8:raise ValueError('The DOCX had too little readable text. Paste the resume content instead.')
    return text
   except ValueError:raise
   except Exception as exc:raise ValueError('This DOCX could not be read safely. Try saving it again or paste text.') from exc
  raise ValueError('Please upload a .txt, text-based .pdf, or .docx resume.')
 def report_pdf(self,result:Dict[str,object])->bytes:
  lines=[f"Resume review — {result['target_role']}",f"Overall score: {result['score']}/100",'', 'Subscores:']
  lines += [f"{key.replace('_',' ').title()}: {value}" for key,value in result['subscores'].items()]
  lines += ['', 'Matched skills: '+', '.join(sum(result['matched_skills'].values(),[]))[:900], 'Missing target skills: '+', '.join(result['missing_skills'][:12]), '', 'Next steps:']
  lines += ['- '+tip for tip in result['tips'][:10]]
  body='\n'.join(lines)
  try:
   from fpdf import FPDF
   pdf=FPDF();pdf.set_auto_page_break(auto=True,margin=14);pdf.add_page();pdf.set_font('Helvetica','B',15);pdf.multi_cell(0,8,'Resume analysis report');pdf.set_font('Helvetica',size=10);pdf.multi_cell(0,5,body.encode('latin-1','replace').decode('latin-1'));out=pdf.output();return bytes(out) if not isinstance(out,str) else out.encode('latin-1')
  except Exception:
   safe=body.encode('latin-1','replace').replace(b'(',b'[').replace(b')',b']')[:6500];stream=b'BT /F1 10 Tf 45 760 Td ('+safe.replace(b'\n',b') Tj 0 -13 Td (')+b') Tj ET';objects=[b'<< /Type /Catalog /Pages 2 0 R >>',b'<< /Type /Pages /Kids [3 0 R] /Count 1 >>',b'<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>',b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>',b'<< /Length %d >>\nstream\n%s\nendstream'%(len(stream),stream)];chunks=[b'%PDF-1.4\n'];offsets=[]
   for i,obj in enumerate(objects,1):offsets.append(sum(map(len,chunks)));chunks.append(f'{i} 0 obj\n'.encode()+obj+b'\nendobj\n')
   xref=sum(map(len,chunks));chunks.append(b'xref\n0 6\n0000000000 65535 f \n'+b''.join(f'{x:010d} 00000 n \n'.encode() for x in offsets)+b'trailer << /Size 6 /Root 1 0 R >>\nstartxref\n'+str(xref).encode()+b'\n%%EOF');return b''.join(chunks)
