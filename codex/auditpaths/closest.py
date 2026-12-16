from intersections import *
from scipy.optimize import minimize_scalar
rows=[]
for line in open('agy_targets_v2.jsonl'):
 j=json.loads(line)
 if j['id'] not in ('agy_FB32.2_HA08S','agy_FA35.7_HA08S'):continue
 f=Path(sys.argv[1])/('hi_'+j['name']+'sill.nc');t=tile(f);Y,X=t.grid
 l,k=np.unravel_index(np.nanargmin(t.values),t.values.shape);x,y=X[k],Y[l]
 s=st[j['station']];az,_,dist=gd.inv(s['lon'],s['lat'],j['lon'],j['lat'])
 def loc(r):return gd.fwd(s['lon'],s['lat'],az,r)[:2]
 def depth(r):return t(loc(r)[::-1])
 sep=minimize_scalar(lambda r:gd.inv(x,y,*loc(r))[2],bounds=(0,dist),method='bounded')
 r,b,c=path(j,10.);u=t((b,c));m=np.nanargmin(u);d=minimize_scalar(depth,bounds=(r[m]-11,r[m]+11),method='bounded')
 rows.append(dict(path=j['id'],box_depth=t.values[l,k],x=x,y=y,offset_m=sep.fun,near_on_path=depth(sep.x),tile_path_depth=d.fun,lon=loc(d.x)[0],lat=loc(d.x)[1],original_sill=j['sill_depth']))
print(rows)
with open('closest.csv','w')as fp:
 w=csv.DictWriter(fp,list(rows[0]));w.writeheader();w.writerows(rows)
