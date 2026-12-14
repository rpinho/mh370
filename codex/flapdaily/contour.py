from daily import *
T=[[(271,203),(341,203),(341,346),(271,346)],[(270,224),(330,202),(365,324),(299,349)],[(270,224),(320,205),(354,329),(299,349)],[(240,230),(307,230),(307,354),(240,354)],[(286,242),(345,285),(294,379),(236,337)],[(330,208),(430,198),(441,269),(342,284)],[(306,205),(409,202),(412,272),(306,272)]]
def run():
 decode()
 report=official()
 rows=[];pairs=[]
 D=[nd.distance_transform_edt(~(img(i).max(-1)==0))for i in [116,90]]
 D.append(np.minimum(*D))
 rng=np.random.default_rng(999)
 shapes=[extract(i)[0]for i in range(76,104,4)]
 for k,p in enumerate(shapes):
  q=proj(p)
  lon,lat=P.transform(*q.minimum_rotated_rectangle.exterior.xy,direction='INVERSE')
  for src,t in [('automatic',np.array([lon,lat]).T[:-1]*axes[116][:,0]+axes[116][:,1]),('hand',np.array(T[k]))]:
   c=sh.Polygon(transform(axes[116],t))
   xy=np.vstack([np.linspace(a,b,int(np.linalg.norm(a-b)),endpoint=False)for a,b in zip(t,np.roll(t,-1,axis=0))]).round().astype(int)
   u=rng.integers([42,44],np.array([474,580])-np.ptp(xy,axis=0),(5500,2))-xy.min(0)
   u=u[(abs(u)>5).any(1)][:5000]
   delta=xy[None,:,:]+u[:,None,:]
   vals=[(d[xy[:,1],xy[:,0]]<=2).mean()for d in D]
   null=(D[-1][delta[:,:,1],delta[:,:,0]]<=2).mean(1)
   rows.append(dict(day=report[k]['day'],type=src,km2=area(c),ratio_table=area(c)/report[k]['km2'],nested=area(p&c)/area(p),low=vals[0],high=vals[1],either=vals[2],scrambled_above70=(null>.7).sum(),accepted=vals[2]>.70))
   if src=='hand':
    for n,b in enumerate(shapes):
     pairs.append(dict(trace=k,source_mask=n,fraction_inside=area(b&c)/area(b),iou=iou(b,c)))
 save('contours',rows);save('pairs',pairs)
if __name__=='__main__':run()
