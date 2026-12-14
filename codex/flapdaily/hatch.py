from delta import *
def run():
 a=np.load('increments.npz')
 g=a['visible_gray'];Y=a['occluded']
 p=sh.geometry.shape(json.loads(Path('assignments.geojson').read_text())['features'][4]['geometry'])
 internal=sh.intersects_xy(proj(p).buffer(-15000),xxm,yym)
 G=internal&(yy>-34)&~Y[3]
 pos=G&g[3]&g[5]&g[6]
 neg=G&~g[3]&~g[5]&~g[6]&~g[:3].any(0)
 target=internal&(yy< -34.5)&g[5]&g[6]
 block=(xx*2).astype(int)*100+(-yy*2).astype(int)
 print(pos.sum(),neg.sum(),target.sum(),len(np.unique(block[pos])),len(np.unique(block[neg])))
 (r,_,_),X,Y=jred()
 patch=np.array([nd.map_coordinates(jgrid()[0][:,:,0].astype(float),[Y+dy,X+dx],order=1)for dx in range(-2,3)for dy in range(-2,3)])
 variants=[('lower20',np.percentile(patch,20,0)),('mean',patch.mean(0)),('sample',r)]
 out=[]
 rng=np.random.default_rng(728)
 for k,v in variants:
  b=[];s=[]
  for z,lab in [(neg,0),(pos,1)]:
   for group in np.unique(block[z]):
    hits=z&(block==group);b.append((group,lab,np.median(v[hits]),hits.sum()))
   s.append(len(np.unique(block[z])))
  a=np.array(b);thr=(np.median(v[neg])+np.median(v[pos]))/2 if min(s)else np.nan
  if min(s)>=6:
   def score(y):
    y=y.astype(bool);p=[]
    for group in np.unique(a[:,0]):
     train=a[:,0]!=group
     t=(np.median(a[train&y,2])+np.median(a[train&~y,2]))/2
     for j in np.where(~train)[0]:p.append([y[j],a[j,2]>t])
    p=np.array(p);return np.mean(p[p[:,0],1]),np.mean(~p[~p[:,0],1])
   sen,spe=score(a[:,1]);null=np.array([np.mean(score(rng.permutation(a[:,1])))for i in range(2000)])
   false=np.mean(null>=(sen+spe)/2)
  else:sen=spe=false=np.nan
  out.append(dict(color=k,negative_blocks=s[0],positive_blocks=s[1],n_neg=neg.sum(),n_pos=pos.sum(),n_target=target.sum(),median_neg=np.median(v[neg])if neg.any()else None,median_pos=np.median(v[pos])if pos.any()else None,median_target=np.median(v[target]),threshold=thr,sen=sen,spe=spe,null=false,meets=(sen+spe>=1.8 and min(sen,spe)>=.8 and false<.05)))
 save('dehatch',out)
if __name__=='__main__':run()
