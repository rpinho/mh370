import time,subprocess,sys,os
while subprocess.run(['ps','-p','67765','-o','pid='],capture_output=True).returncode==0:time.sleep(1)
os.environ['MH_ROOT']='../../../outputs/mh370'
for cmd in (['source.py','../../north'],['check.py']):subprocess.run([sys.executable,'-B',*cmd],check=True)
