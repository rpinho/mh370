import os,sys,numpy as np,json
os.environ['HS_REGION']=sys.argv[2]
import env as E
from pathlib import Path
E.DATA=sys.argv[1]
assert (Path(E.DATA)/E.MOS_FILE).is_file()
st=json.load(open('stations.json'))
def save(k,s,lat,lon,extend):
 e=E.path_env(s['lat'],s['lon'],lat,lon,extend_m=extend)
 np.savez_compressed('inputs/'+k+'.npz',**e)
 print(k,e['dist'],e['zb'][0],np.interp(e['dist'],e['r'],e['zb']),flush=True)
if sys.argv[2]=='indian':
 s=st['HA01']
 for b in (301.6,301.61,302.36):
  x,y,_=E.GEOD.fwd(s['lon'],s['lat'],b,6500e3)
  save(str(b),s,y,x,45000.)
  if b!=301.61:save('legacy'+str(b),s,y,x,0.)
else:
 s=st['H10N'];w=dict(lat=-45.950,lon=-59.773)
 save('rev',s,w['lat'],w['lon'],45000.)
 save('fwd',w,s['lat'],s['lon'],0.)
