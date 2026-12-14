import november as late_wa
from westtracks import *
coarse,wind=load(Y/'ocean.npz');fine=ocean(11,1,1,[])
late_wa.w=wind
out=[];raw=[]
ref={(r['grid'],r['seed'],r['site']):float(r['retained']) for r in rows('november.csv')if r['windage']=='0.012'and r['turn']=='0'}
for shift in [0,6,-6]:
 late_wa.wind=Grid(wind.x0+np.arange(wind.nx)*wind.dx,wind.y0+np.arange(wind.ny)*wind.dy,wind.tx+shift/24,wind.values)
 jobs=[(label,f,seed,.012,0)for seed in range(71311,71323) for label,f in [('coarse',coarse),('native',fine)]]
 with ThreadPoolExecutor(5)as pool:table=[r for z in pool.map(late_wa.calc,jobs)for r in z]
 if shift==0:assert all(ref[r[0],str(r[1]),r[2]]==r[6]for r in table)
 raw.extend([[shift]+r for r in table])
 for grid in ['coarse','native']:
  v=np.array([[r[6]for r in table if r[0]==grid and r[2]==s]for s in ['A','SE']])*100
  out.append([shift,grid,*v.mean(1),np.mean(v[0]-v[1]),sum(v[0]>v[1])])
save('phase','shift grid A SE diff npos',out)
save('phaseall','shift grid seed site windage turn water retained ever center upper maxever exit dry',raw)
