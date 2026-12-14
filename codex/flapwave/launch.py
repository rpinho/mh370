import subprocess,os,sys
with open('../download.log','x') as f:
 print(subprocess.Popen([sys.executable,'-Bu','download.py'],env=dict(os.environ,PYTHONPATH='../../flight13102/lib'),stdin=subprocess.DEVNULL,stdout=f,stderr=subprocess.STDOUT,start_new_session=True).pid)
