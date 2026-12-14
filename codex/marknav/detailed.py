from photo import *
def get():
 import requests
 for key,u in [('clean.png','https://mh370.radiantphysics.com/wp-content/uploads/2024/03/searcharea-1.png'),('clean.html','https://mh370.radiantphysics.com/2024/03/05/ocean-infinity-proposes-new-search-for-mh370/')]:
  p=Path(key)
  if not p.exists():
   r=requests.get(u,timeout=20);r.raise_for_status();p.write_bytes(r.content)
def do():
 assert 'searcharea-1.png' in Path('clean.html').read_text()
 new=np.asarray(Image.open('clean.png').convert('RGB')).astype(float)
 # 2024 photo reproduced from a 900-px-wide preview. Corner projections initially use nominal corresponding map edges.
 a=np.array([[55,47],[820,25],[810,567],[22,535]],np.float32)
 b=np.array([[0,0],[1058,0],[1058,719],[0,719]],np.float32)
 M=cv2.getPerspectiveTransform(a,b)
 p=cv2.warpPerspective(new,np.linalg.inv(M),(840,580))
 aa=norm(p.mean(2)).astype('f4')
 keep=mask.copy()
 keep&=~((ix<305)&(iy<150))
 test=keep&((ix//84+iy//84)%4==2)
 train=keep&~ndi.binary_dilation(test,iterations=8)
 m=np.asarray(json.load(open('registered.json'))['etopatch'])
 pts=sites();pts['LEP']=(93.7875,-34.2342)
 positions=tran(list(pts.values()),'32746')
 r=(new[:,:,0]>180)&(new[:,:,1]<70)&(new[:,:,2]<70)
 y,x=np.where(r)
 print('red',len(y),np.quantile(x,[.10,.50,.90]),np.quantile(y,[.10,.50,.90]))
 lep=np.array([np.median(x),np.median(y)])
 out={};rows=[]
 for label,h in json.load(open('photo.json')).items():
  if not label.endswith('fit'):continue
  src=np.load('base.npz')[label[:3]]
  H=iterate(src,np.asarray(h),m,train,aa)
  z=view(src,H,m)
  y,x=np.where(test);rng=np.random.default_rng(580);sel=rng.choice(len(y),1024,replace=False)
  x=x[sel];y=y[sel]
  v=aa[y,x];v-=v.mean();v/=np.linalg.norm(v)
  true=np.corrcoef(v,z[y,x])[0,1]
  rad=rng.uniform(20,80,4096);theta=rng.uniform(0,2*np.pi,4096)
  i=y+np.rint(rad*np.sin(theta)).astype(int)[:,None]
  j=x+np.rint(rad*np.cos(theta)).astype(int)[:,None]
  w=z[i%580,j%840];w-=w.mean(1,keepdims=True)
  f=(w@v)/np.linalg.norm(w,axis=1)
  print(label,'displaced true,max,false',np.round((true,f.max()),4),sum(f>=true))
  pred=pos(M@H,reg(m,positions));out[label]=(M@H).tolist()
  def inv(q):return reg(reverse(m),pos(np.linalg.inv(M@H),q))
  print('independent landmark mismatch km',round(float(np.linalg.norm(inv([lep])[0]-positions[-1])),3))
  for tol in [18,30,42]:
   green=np.linalg.norm(new-[97,159,181],axis=2)<tol
   gray=np.linalg.norm(new-[164,155,157],axis=2)<tol
   d=cKDTree(inv(np.column_stack(np.where(green)[::-1]))).query(positions)[0]
   for k,xy,ds in zip(pts,pred,d):
    x,y=np.rint(xy).astype(int)
    rows.append([label,k,tol,*xy,*new[y,x],int(gray[y,x]),int(green[y,x]),ds])
    if tol==30:print(k,x,y,new[y,x].astype(int),round(float(ds),2))
  for spot in [(247,362),(310,304),(326,391),(342,396),(344,431)]:
   q=inv([np.array(spot)*1059/900])[0]
   print('other',spot,np.round(tran(q,'32746',True),4),np.min(np.linalg.norm(q-positions[:-1],axis=1)))
 json.dump(out,open('cleanfit.json','w'),indent=1)
 with open('clean.csv','w')as fp:
  fp.write('model,key,tol,x,y,R,G,B,gray,blue,distanceKM\n');csv.writer(fp,lineterminator='\n').writerows(rows)
if __name__=='__main__':get();do()
