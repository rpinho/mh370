from transfer import *
def status():
 missing=[]
 for name,_ in urls():
  f=source(name)
  if not f.exists():missing.append(name);continue
  if f.stat().st_size<53000000:missing.append(name)
 return missing
if __name__=='__main__':
 for i in range(180):
  missing=status()
  if not missing:break
  print(i,missing,flush=True)
  time.sleep(20)
 assert not status()
 for args in [('1','1'),('4','1'),('1','3')]:
  subprocess.run([sys.executable,'-Bu','transfer.py','17',*args],check=True)
 subprocess.run([sys.executable,'-B','score.py'],check=True)
 print('17 months evaluated')
