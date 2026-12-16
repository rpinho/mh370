# Separate step change on either side of the existing 3200 m cutoff.
from experiment import *
import experiment
if __name__=='__main__':
 code=inspect.getsource(solve)
 code=code.replace("if cap>0:text=text.replace",'''if cap<0:
   assert cap in (-2,-3)
   text=text.replace("250.0 if freq_hz <= 8.0 else 125.0",str(125. if cap==-2 else 250.))
   text=text.replace("2000.0 if freq_hz <= 8.0 else 1000.0",str(250. if cap==-2 else 125.))
  if cap>0:text=text.replace''')
 code=code.replace('def solve(q):','def split_solver(q):')
 open('branch.py','w').write('from experiment import *\n'+code)
 from branch import split_solver
 experiment.solve=split_solver
 run('split',[(c,256,2.)for c in (-2,-3)]+[(62.5,256,v) for v in (1.,.5,.25)],[(7,'HA08s'),(0,'HA01'),(0,'HA08s')])
