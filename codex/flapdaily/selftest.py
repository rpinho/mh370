from delta import *
W=np.load('windows.npz')
z=(W['lower']==4)&(W['upper']==5)&(yy< -34.5)
A=np.load('increments.npz')
rows=[]
for rad in [0,15,35,100]:
 plan=json.loads(Path('assignments.geojson').read_text())['features']
 P0=proj(sh.geometry.shape(plan[3]['geometry']))
 P1=proj(sh.geometry.shape(plan[4]['geometry']))
 o=[]
 for j,p in enumerate([P0,P1]):
  overlap=sh.intersects_xy(p.buffer(rad*1e3),xxm,yym)&z
  o.append(overlap.sum())
 rows.append(dict(km=rad,march31=o[0],april1=o[1],N=z.sum()))
save('challenge_plan',rows)
Z=np.load('official.npz')
q=Z['through_2014-04-02_90']&Z['through_2014-04-01_90']&(yy< -34.5)
assert np.all(q[z])
r=sh.geometry.shape(json.loads(Path('assignments.geojson').read_text())['features'][4]['geometry'])
Q=sh.geometry.shape(json.loads(Path('undated.geojson').read_text())['geometry'])
save('april1_compare',[dict(source='JACC',nominal_km2=area(r),CSIRO_area=area(Q),IoU_CSIRO=iou(r,Q))])
assert iou(r,Q)>.9
