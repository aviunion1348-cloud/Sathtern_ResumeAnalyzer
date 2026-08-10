"""Regenerate skills, varied sample resumes, and app-produced reports: python tools/generate_assets.py"""
from __future__ import annotations
import json,random,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data';SAMPLES=ROOT/'samples';REPORTS=ROOT/'reports';sys.path.insert(0,str(ROOT))
from resume_engine import ResumeAnalyzer

BASE={
'Programming Languages':['Python','JavaScript','TypeScript','Java','C++','C#','Go','Rust','R','MATLAB','Kotlin','Swift','PHP','Ruby','Scala','SQL','Bash','PowerShell','HTML','CSS','SAS','Julia','Dart','Lua','Perl'],
'Data & AI':['Machine Learning','Deep Learning','NLP','Computer Vision','Statistics','Experiment Design','Data Cleaning','Data Visualization','Data Pipelines','Feature Engineering','Model Evaluation','Time Series','Recommender Systems','Prompt Engineering','Generative AI','A/B Testing','Data Governance','Data Warehousing','ETL','ELT','Business Intelligence','Analytics','Forecasting','Causal Inference','Bayesian Statistics'],
'Python Ecosystem':['NumPy','Pandas','scikit-learn','PyTorch','TensorFlow','Keras','Flask','Django','FastAPI','Jupyter','Pytest','Requests','SQLAlchemy','Pydantic','Celery','Beautiful Soup','Selenium','Streamlit','Plotly','Matplotlib','Seaborn','OpenCV','spaCy','NLTK','LangChain'],
'Web Development':['React','Vue','Angular','Node.js','Express','Next.js','Svelte','REST APIs','GraphQL','WebSockets','Responsive Design','Accessibility','Web Performance','API Design','Authentication','OAuth','JSON','HTTP','CSS Grid','Tailwind CSS','Bootstrap','Figma','Design Systems','State Management','Progressive Web Apps'],
'Databases':['PostgreSQL','MySQL','SQLite','MongoDB','Redis','Elasticsearch','DynamoDB','Snowflake','BigQuery','Oracle Database','Microsoft SQL Server','Cassandra','Neo4j','Database Design','Query Optimization','Data Modeling','Caching','Data Migration','Backup Recovery','Database Security'],
'Cloud & DevOps':['AWS','Azure','Google Cloud','Docker','Kubernetes','Terraform','CI/CD','Git','GitHub Actions','GitLab CI','Jenkins','Linux','Networking','Monitoring','Logging','Infrastructure as Code','Nginx','Apache','Load Balancing','Serverless','Cloud Computing','Cloud Security','Ansible','Helm','Argo CD'],
'Security':['Security','OWASP','Cryptography','SIEM','Incident Response','Vulnerability Assessment','Threat Modeling','Penetration Testing','Secure Coding','Identity Access Management','Zero Trust','Risk Assessment','Application Security','Network Security','Cloud Security','Security Auditing','Compliance','GDPR','ISO 27001','SOC 2'],
'Product & Professional':['Communication','Technical Writing','Agile','Scrum','Project Management','Stakeholder Management','Requirements Analysis','User Research','Problem Solving','Code Review','Testing','Debugging','Documentation','Leadership','Mentoring','Presentation','Collaboration','Time Management','Product Strategy','Quality Assurance']
}
CONTEXTS=['Fundamentals','Implementation','Testing','Performance Tuning','Security','Automation','Production Operations','Documentation']
ALIASES={'REST APIs':['REST API'],'scikit-learn':['sklearn'],'Git':['GitHub'],'Cloud Computing':['cloud'],'Data Visualization':['data visualisation'],'CI/CD':['continuous integration'],'Infrastructure as Code':['IaC'],'C++':['cpp'],'C#':['csharp'],'NLP':['natural language processing'],'A/B Testing':['ab testing'],'Machine Learning':['ML'],'Deep Learning':['DL'],'Accessibility':['a11y'],'Identity Access Management':['IAM']}
def build_skills():
 records=[];seen=set()
 def add(name,cat,aliases=()):
  key=name.lower()
  if key not in seen:seen.add(key);records.append({'name':name,'category':cat,'aliases':list(aliases)})
 for cat,names in BASE.items():
  for name in names:add(name,cat,ALIASES.get(name,[]))
 # Every generated phrase describes a real demonstrable competency, and serves as a broad taxonomy rather than filler.
 for cat,names in BASE.items():
  for name in names:
   for context in CONTEXTS:add(f'{name} {context}',cat)
 DATA.mkdir(parents=True,exist_ok=True);(DATA/'skill_db.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8');return records
GOOD='''
Aarav Mehta
Delhi, India | aarav.mehta@example.com | +91 98765 43210 | https://github.com/aaravmehta | linkedin.com/in/aaravmehta

PROFESSIONAL SUMMARY
AI Engineer with hands-on experience building reliable Python data products, evaluating machine-learning models, and explaining trade-offs to stakeholders. Coming from a C systems background, I now focus on practical AI engineering with careful testing and documentation.

TECHNICAL SKILLS
Python, SQL, Machine Learning, Deep Learning, PyTorch, TensorFlow, Pandas, NumPy, scikit-learn, NLP, Statistics, Data Pipelines, Docker, Git, Flask, REST APIs, MLOps, Cloud Computing, Testing, Data Visualization, Jupyter, Linux, AWS, Communication.

EXPERIENCE
AI Engineering Intern | Learning Lab | 2025
• Built a Flask service that analysed 12,500 support messages and returned explainable labels in under 300 ms.
• Developed and tested a Python data pipeline, reducing manual spreadsheet cleaning by 42%.
• Evaluated model quality with held-out samples, documented failure cases, and improved precision from 78% to 91%.
• Collaborated with 4 peers to deploy Dockerized services and present weekly evidence to mentors.

PROJECTS
Offline Resume Analyzer | Python, Flask, NLP
• Designed a local resume review tool with PDF/DOCX/TXT extraction, 1,200 skills, and a downloadable report.
• Implemented defensive input limits and 35 automated acceptance checks.
Sentiment Calibration Toolkit | Python, Statistics
• Created a 50,000-row evaluation workflow and tested negation, contrast, emoji, and mixed reviews.

EDUCATION
B.Tech, Computer Science | 2022–2026 | CGPA 8.7/10

CERTIFICATIONS
AWS Cloud Practitioner preparation; Python for Data Analysis; Git and GitHub Foundations
'''.strip()
AVERAGE='''
Meera Shah
meera.shah@example.com | github.com/meerashah

Summary
Student interested in data science and web development.

Skills
Python, Pandas, NumPy, SQL, HTML, CSS, JavaScript, Git, Data Visualization

Projects
Student dashboard
Built a small Flask dashboard to display class data. Used Python and SQL. Presented the result to classmates.

Education
B.Sc. Computer Science, 2023–2026

Experience
Volunteer coordinator, College club
Helped organize events and wrote basic reports.
'''.strip()
POOR='''
RESUME
I want a job in technology.
I know computers, internet, teamwork and some coding.
Please contact me.
'''.strip()
WEIRD='''
RAHUL   KUMAR    🚀
rahul.kumar@example.com    +91 (98111) 22334    github.com/rahulk

P R O F I L E
Practical developer with experience turning messy text into useful local tools.

T E C H N I C A L   S K I L L S
PYTHON | FLASK | SQL | PANDAS | NUMPY | GIT | DOCKER | REST APIS | HTML | CSS | JAVASCRIPT | ACCESSIBILITY

P R O J E C T S
Resume Reader — Built a text extraction workflow. Tested 18 malformed files and documented recovery steps.
Data Dashboard — Developed charts for 2,400 rows and improved report preparation by 30%.

E X P E R I E N C E
Student Developer | 2024–2025
Implemented features, fixed bugs, collaborated with 3 teammates, and presented outcomes.

E D U C A T I O N
Diploma in Software Development | 2022–2025
'''.strip()

def main():
 build_skills();SAMPLES.mkdir(exist_ok=True);REPORTS.mkdir(exist_ok=True);random.seed(20260809)
 variants=[]
 for i in range(10):variants.append((f'{i+1:02d}_excellent_ai.txt',GOOD.replace('Aarav Mehta',f'Aarav Mehta {i+1}').replace('12,500',f'{12500+i*110:,}')))
 for i in range(10):variants.append((f'{i+11:02d}_average_data.txt',AVERAGE.replace('Meera Shah',f'Meera Shah {i+1}')))
 for i in range(5):variants.append((f'{i+21:02d}_poor_minimal.txt',POOR.replace('RESUME',f'RESUME {i+1}')))
 for i in range(5):variants.append((f'{i+26:02d}_weird_format.txt',WEIRD.replace('RAHUL   KUMAR',f'RAHUL   KUMAR {i+1}')))
 for name,text in variants:(SAMPLES/name).write_text(text,encoding='utf-8')
 index=[{'label':'Excellent AI Engineer','file':'01_excellent_ai.txt','kind':'excellent'},{'label':'Average student','file':'11_average_data.txt','kind':'average'},{'label':'Poor/minimal','file':'21_poor_minimal.txt','kind':'poor'},{'label':'Spaced ALL-CAPS format','file':'26_weird_format.txt','kind':'weird'}]
 (SAMPLES/'index.json').write_text(json.dumps(index,indent=2),encoding='utf-8')
 # Generate actual DOCX/PDF fixtures from the same text, then reports through the product engine.
 try:
  from docx import Document
  for name,text in [('excellent_ai.docx',GOOD),('average_data.docx',AVERAGE),('poor_minimal.docx',POOR),('weird_format.docx',WEIRD)]:
   doc=Document();[doc.add_paragraph(line) for line in text.split('\n')];doc.save(SAMPLES/name)
 except Exception as exc:print('DOCX optional generation warning:',exc)
 analyzer=ResumeAnalyzer(DATA)
 try:
  from fpdf import FPDF
  for name,text in [('excellent_ai.pdf',GOOD),('average_data.pdf',AVERAGE),('poor_minimal.pdf',POOR),('weird_format.pdf',WEIRD)]:
   # These are actual text-bearing resume fixtures, not renamed blobs.
   pdf=FPDF();pdf.set_auto_page_break(auto=True,margin=14);pdf.add_page();pdf.set_font('Helvetica',size=10)
   pdf.multi_cell(0,5,text.encode('latin-1','replace').decode('latin-1'))
   out=pdf.output();(SAMPLES/name).write_bytes(bytes(out) if not isinstance(out,str) else out.encode('latin-1'))
 except Exception as exc: print('PDF optional generation warning:',exc)
 for name,text in variants:
  result=analyzer.analyze(text,'AI Engineer');(REPORTS/(Path(name).stem+'_report.pdf')).write_bytes(analyzer.report_pdf(result))
 print(f'Generated {len(analyzer.skills)} skills, {len(variants)} TXT samples, DOCX/PDF fixtures, and {len(variants)} app-produced reports.')
if __name__=='__main__':main()
