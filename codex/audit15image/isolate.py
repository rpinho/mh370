import ast,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1])
s=p.read_text();rows=s.splitlines(True)
nodes=[n for n in ast.parse(s).body if (isinstance(n,ast.ImportFrom) and n.module in ['__future__','typing','b777_fuel','trajectory_bto','fork_a_kinematics']) or (isinstance(n,ast.Assign) and 'VIIRS_' in rows[n.lineno-1]) or getattr(n,'name',None) in ['_ang_diff_deg','simulate_smooth_bank_hold']]
out=''.join(''.join(rows[n.lineno-1:n.end_lineno])+'\n' for n in nodes)
Path('original.py').write_text(out+'\nimport numpy as np\n')
print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)
