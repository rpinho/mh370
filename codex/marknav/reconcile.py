from photo import *
def run():
 for k,u,r,n,d in json.load(open('extra.json')):
  if d:
   p=(Path('records')/k).read_bytes()
   assert hashlib.sha256(p).hexdigest()==d
  print('extra',k,r,n)
 assert '93.7875' in Path('records/published').read_text()
 assert 'IG Hotspot' in Path('records/announce').read_text()
 # stress adjustment solely by four independently described features
 P=tran([[91.8,-35.3],[92.6,-34.7],[92.8,-35.6],[93.7875,-34.2342]],'32746')
 pts=sites()
 for r in json.load(open('p2.geojson'))['features']:
  k=r['properties']['CONTACT_RE']
  if k in ('FE0194','FE0196'):pts[k]=r['geometry']['coordinates'][:2]
 u=tran(list(pts.values()),'32746')
 red=np.array([[247,362],[310,304],[326,391],[405,260]])*1059/900
 m=np.asarray(json.load(open('registered.json'))['etopatch'])
 z=np.asarray(Image.open('clean.png').convert('RGB')).astype(float)
 blue,gray=(np.linalg.norm(z-q,axis=-1)<30 for q in [[97,159,181],[164,155,157]])
 for label,h in json.load(open('cleanfit.json')).items():
  def inverse(xy):return reg(reverse(m),pos(np.linalg.inv(h),xy))
  co=inverse(red)
  err=co-P
  d=np.linalg.norm(err,axis=1)
  print('known landmarks',label,'kilometer residuals',np.round(d,3),'vector bias',np.round(err.mean(0),3))
  assert np.max(d)<5
  rng=np.random.default_rng(392)
  theta=rng.uniform(0,2*np.pi,4096);radius=rng.uniform(10,50,4096)
  shifted=err[None,:,:]+(radius[:,None]*np.column_stack((np.cos(theta),np.sin(theta))))[:,None,:]
  print('4/4 <5 km on coherent 10–50 km shifts',sum(np.linalg.norm(shifted,axis=2).max(1)<=5))
  tree=cKDTree(inverse(np.column_stack(np.where(blue)[::-1])))
  for correction in [err.mean(0),np.zeros(2)]:
   pred=pos(np.asarray(h),reg(m,u+correction))
   ok=np.rint(pred).astype(int)
   x,y=ok.T
   print('adjustment km',np.round(correction,3),'green distances km',np.round(tree.query(u+correction)[0],2))
   print('gray center',gray[y,x].astype(int),'blue center',blue[y,x].astype(int))
 print('order',list(pts))
if __name__=='__main__':run()
