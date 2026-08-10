"""Portable ResumeLens launcher: python run.py."""
from __future__ import annotations
import os,socket,webbrowser
from threading import Timer
from app import app
def free_port(start=5003):
 for port in range(start,start+101):
  with socket.socket() as probe:
   if probe.connect_ex(('127.0.0.1',port))!=0:return port
 return 0
if __name__=='__main__':
 start=int(os.environ.get('PORT','5003'))
 port=free_port(start)
 if not port:raise SystemExit(f'No free local port found from {start} to {start + 100}.')
 url=f'http://127.0.0.1:{port}';print(f'ResumeLens is starting at {url}')
 Timer(.8,lambda:webbrowser.open(url)).start();app.run(host='0.0.0.0',port=port,debug=False,use_reloader=False)
