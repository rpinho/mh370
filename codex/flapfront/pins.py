import hashlib,sys
from pathlib import Path
paths=Path('requested.txt').read_text().splitlines()
inputs=[Path('..')/r.split()[0] for r in paths]+[Path('../../flapnative/src')/k for k in ['velocity.npz','uwnd.txt','vwnd.txt']]+[Path('../../flapnative/validated')/k for k in ['u201403','v201403']]
text=''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n'for p in inputs)
if __name__=='__main__':
 if '--write' in sys.argv:Path('SHA256SUMS').write_text(text)
 assert text==Path('SHA256SUMS').read_text()
