from vectors import *
import av, pymupdf as mu
from scipy.ndimage import label,find_objects
# thresholds and assignment by position, independent of manual sheet
def extract():
 frames=[f.to_ndarray(format='rgb24')for f in av.open('raw/fieldfilm.mp4').decode(video=0)]
 assert len(frames)==30
 ticks=[f[:24,315:620].astype(float) for f in frames]
 assert max(abs(ticks[j]-ticks[18]).mean()for j in range(19,29))<1.5
 assert abs(ticks[29]-ticks[0]).mean()<1.5
 assert min(abs(ticks[j]-ticks[j-1]).mean() for j in range(1,19))>3
 ds=[];winds=[];arrows=[];raw=[]
 for i,f in enumerate(frames[:19]):
  r,g,b=f.astype(float).transpose(2,0,1)
  area=np.zeros_like(r,dtype=bool);area[40:555,350:610]=True
  origin=np.array([228,210])
  delta=np.array([1.,-1.])
  for name,m in [('F',(r>110)&(g<135)&(b>110)&(r>1.4*g)&(b>1.4*g)),('U',(r>125)&(g<130)&(b<130)&(r>1.4*g)&(r>1.4*b)),('D',(r<135)&(g<135)&(b>110)&(b>1.4*g)&(b>1.4*r)),('wind',(g>110)&(r<160)&(b>110)&(g>1.25*r)&(b>1.25*r))]:
   y,x=np.where(m[200:380,155:255]);y+=200;x+=155
   if name=='D':
    k=abs(x-228)<14;x=x[k];y=y[k]
   coords=np.c_[x,y]
   a=coords[np.argmax(mag(coords-origin))]
   vec=(a-origin)*delta*(8/46 if name=='wind'else .2/90)
   if name=='wind':winds.append(vec)
   if name=='F':F=vec
   if name=='U':U=vec
   if name=='D':D=vec
  arrows.append(dict(i=i,clock='12:%02d:%02d'%((600+150*i)//60,(i%2)*30),wind_e=vec[0],wind_n=vec[1],FLspeed=mag(F-D),wavespeed=mag(U-D),FLleft=diff(F-D,U-D),windbearing=bearing(vec)))
  if i not in range(2,17):continue
  row=[]
  for name,m in [('F',(r>130)&(g<95)&(b>130)),('U',(r>130)&(g<100)&(b<100)),('D',(r<110)&(g<110)&(b>123)),('C',(g>140)&(r<115)&(b>140))]:
   L,n=label(m&area);pts=[]
   for k,(y,x) in enumerate(find_objects(L)):
    t,u=np.where(L[y,x]==k+1)
    if len(t)<15:continue
    pts.append([x.start+u.mean(),y.start+t.mean()])
   if name=='C':pts=sorted(pts)
   # U1/U2 overlap near y=350-365. Their order is irrelevant to group averages.
   if name=='U' and len(pts)==2 and i>=15:pts.insert(0,pts[0])
   assert len(pts)=={'F':1,'U':3,'D':3,'C':2}[name]
   row.extend(pts)
  row.insert(1,[np.nan]*2);A=np.array(row)
  for j in [0,5,6,7,8,9]:
   ds.append(mag(A[j]-X[i,j]))
  ds.append(mag(A[2:5].mean(0)-X[i,2:5].mean(0)))
  raw.append(A)
 assert max(ds)<2
 print('independent digitization max px',max(ds))
 G=[]
 for lo,hi in [(2,9),(9,16)]:
  for m in ['end','ols']:
   G.append(dict(a=lo,b=hi,method=m,**analysis(speed(np.array(raw)[lo-2:hi-1],m))))
 save('centroids',G)
 save('arrows',arrows)
 return np.array(winds),arrows
def clock(a,b):
 q=np.array([a]+[i for i in range(19)if a<i<b]+[b],float)
 def interpolate(u):
  j=int(u);return X[j]if j==u else X[j]*(1-u+j)+X[j+1]*(u-j)
 return q,np.array([interpolate(j)for j in q])
def measure(q,t,mode):
 if mode=='end':return (t[...,-1,:,:]-t[...,0,:,:])*scale/150/(q[-1]-q[0])
 w=q-q.mean();return np.einsum('...tij,t->...ij',t,w/(w@w))*scale/150
def alt(A,wind):
 W=A['W'];L=A['L']
 w=unit(wind);wave=unit(W)
 return dict(observed=L,baseline=W,extra_wind_0=W+.1*w,extra_wind_10=W+.1*rotate(w,10),extra_wind_20=W+.1*rotate(w,20),extra_wave_20=W+.1*rotate(wave,20),total_wave_20=(mag(W)+.1)*rotate(wave,20),total_wind_20=(mag(W)+.1)*rotate(w,20),model_square=A['Srel'])
def assess():
 winds,arrows=extract();pred=[];corr=[];stress=[];rad=[];per=[]
 rng=np.random.default_rng(23572)
 for a,b in [(1.6,9.6),(9.6,17.6),(1.6,17.6),(2,9),(9,16),(2,16),(2,10),(10,17)]:
  q,t=clock(a,b)
  E=measure(q,t,'end')
  A=vel(E);L,W=A['L'],A['W']
  wind=winds[int(np.ceil(a)):int(np.floor(b))+1].mean(0)
  for mode in ['end','ols']:
   B=measure(q,t,mode);Z=vel(B)
   corr.append(dict(a=a,b=b,method=mode,**analysis(B),arrow_wind_speed=mag(wind),arrow_wind_bearing=bearing(wind),FLleft_arrow=diff(Z['L'],wind),Wleft_arrow=diff(Z['W'],wind)))
  for ref in ['Crel','arrow']:
   H=A[ref]if ref=='Crel'else wind
   for k,v in alt(A,H).items():
    pred.append(dict(a=a,b=b,ref=ref,model=k,east=v[0],north=v[1],speed=mag(v),bearing=bearing(v),left_wave=diff(v,W),left_wind=diff(v,H),error=mag(v-L)))
  for j in range(2,8):
   Z=E[j]
   per.append(dict(a=a,b=b,j=j,east=Z[0],north=Z[1],speed=mag(Z),bearing=bearing(Z),relF=mag(E[0]-Z),relF_bearing=bearing(E[0]-Z)))
  if (a,b)not in [(1.6,9.6),(9.6,17.6),(2,9),(9,16)]:continue
  for jitter in [2.,4.]:
   p=t[[0,-1]]+rng.uniform(-jitter,jitter,(20000,2,10,2))
   V=measure(q,p,'end')
   for k,v in analysis(V).items():
    low,hi=np.quantile(v,[.025,.975]);stress.append(dict(a=a,b=b,test='px'+str(jitter),field=k,low=low,hi=hi))
  # vary endpoints by up to one displayed frame, use only available times.
  D=[]
  for shift in [-1,0,1]:
   for shift2 in [-1,0,1]:
    Q,T=clock(max(0,a+shift),min(18,b+shift2));D.append(measure(Q,T,'end'))
  # One drogued and one undrogued reference omitted at a time.
  V=[]
  for j in range(2,5):
   for k in range(5,8):
    d=E.copy()
    d[j]=E[[i for i in range(2,5)if i!=j]].mean(0)
    d[k]=E[[i for i in range(5,8)if i!=k]].mean(0)
    V.append(d)
  for n,R in [('timeframe',D),('omit',V),('scale',[E*np.array([j,k])for j in [.995,1.005]for k in [.995,1.005]])]:
   for k,v in analysis(np.array(R)).items():stress.append(dict(a=a,b=b,test=n,field=k,low=v.min(),hi=v.max()))
  # independent arrow wind range from +/- 2px each axis on mean tip
  T=np.array([wind+np.array([x,y])*8/46 for x in [-2,2]for y in [-2,2]])
  rad.append(dict(a=a,b=b,wind_min=bearing(T).min(),wind_max=bearing(T).max(),FLleft_min=diff(L,T).min(),FLleft_max=diff(L,T).max()))
 save('timed',corr);save('predictions',pred);save('stress',stress);save('windbounds',rad);save('individual',per)
if __name__=='__main__':assess()
