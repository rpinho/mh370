import subprocess,json,hashlib,pathlib
r=json.load(open('../../marksstref/usf/index.json'))['files'][6]
c=r['content_details']
url=c['download_url'].replace('data.mendeley.com','digitalcommonsdata.usf.edu')
p=pathlib.Path('../Feb25_animation.mp4')
if not p.exists(): subprocess.run(['curl','-fLsS','--retry','3',url,'-o',p],check=True)
assert hashlib.sha256(p.read_bytes()).hexdigest()==c['sha256_hash']
