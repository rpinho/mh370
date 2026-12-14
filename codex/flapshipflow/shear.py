from test import *
from deepfetch import depths
Z=np.fromstring(Path('zall.txt').read_text().strip().splitlines()[-1],sep=',')
def load_deep(name):
 p=Path('data')/name
 header,b=p.read_bytes().split(b'Data:\n',1)
 assert ('Int16 '+name[1]+'[').encode()in header
 m=int(name[2:4]);ki=int(name[-2:]);j=0;out=[]
 for k in ['>i4','>f8','>f8','>f8','>f8']:
  a,c=np.frombuffer(b,'>i4',2,j);j+=8;assert a==c and a>0
  x=np.frombuffer(b,k,a,j);j+=x.nbytes;out.append(x)
 f,t,depth,y,x=out
 assert j==len(b)and f.min()>=-32768 and f.max()<=32767
 assert np.array_equal(depth,Z[ki:ki+2])
 assert np.allclose(y,np.arange(121)*.1-27,atol=.00001,rtol=0)
 assert np.allclose(x,np.arange(121)*.1+46,atol=.00001,rtol=0)
 assert np.array_equal(t,(np.array([29]) if m==11 else np.arange(30,34))+.5+(dt.date(2014,11,1)-dt.date(1979,1,1)).days)
 return f.reshape(-1,2,121,121)
def test():
 save('deep_sources','name url sha256',[(n,url,hashlib.sha256((Path('data')/n).read_bytes()).hexdigest())for n,url in depths()])
 raw=list(csv.DictReader(open('../../flapgauge/src/fncm_firstbin.csv')))
 a=[r for r in raw if r['good']=='1'and abs(float(r['depth_m'])-52.34)<.01]
 def col(k):return np.array([float(r[k])for r in a])
 t=np.array([(dt.datetime.fromisoformat(r['time'])-dt.datetime(2014,11,1,tzinfo=dt.timezone.utc)).total_seconds()/86400 for r in a])
 x,y=col('longitude'),col('latitude');obs=np.column_stack([col('ew_ms'),col('ns_ms')])
 local=col('local')==1
 az,_,km=Geod(ellps='WGS84').inv(x[:-1],y[:-1],x[1:],y[1:])
 speeds=km/(np.diff(t)*86400)
 stable=np.r_[False,(np.abs(az-55)<10)&(speeds>3)&(speeds<7)&(np.diff(t)*86400<500)]
 table=[];paired=[]
 bins={(int(r['idx']),float(r['z'])):[float(r['east']),float(r['north'])]for r in csv.DictReader(open('bins.csv'))}
 surface=field()[29:34,1:]
 def calc(F,k,z):
  assert Z[k]<z<Z[k+1]
  return RGI((np.arange(29,34)+.5,Z[k:k+2],np.arange(121)*.1-27,np.arange(121)*.1+46),F)(np.column_stack([t,np.full(len(t),z),y,x]))
 upper=calc(surface,8,52.34)
 true=np.array([[float(r['predicted_e']),float(r['predicted_n'])]for r in csv.DictReader(open('profiles.csv'))])
 ok=np.isfinite(upper[:,0]);assert ok.sum()>800 and abs(upper[ok]-true[ok]).max()<1e-9
 rng=np.random.default_rng(99134);aa,bb,shift=rng.normal(size=(3,4096,2))
 assert abs((aa+shift)-(bb+shift)-(aa-bb)).max()<1e-12
 assert np.median(norm(aa+shift-bb-shift[rng.permutation(4096)]-(aa-bb)))>1
 for k,z in [(26,244.34),(31,484.34),(38,1012.34)]:
  vals=np.stack([np.concatenate([load_deep(f'D{v}{m}_{k}') for m in [11,12]])for v in 'uv'],-1)
  assert np.array_equal(vals[...,0]==-32768,vals[...,1]==-32768)
  f=vals.astype(float)*.0003051851;f[vals==-32768]=np.nan
  bottom=calc(f,k,z);deepobs=np.array([bins.get((int(j),z),[np.nan,np.nan])for j in col('idx')])
  common=ok&np.isfinite(bottom[:,0])&np.isfinite(deepobs[:,0])
  for tag,sel in [('near',local),('outside',~local),('near_stable',local&stable),('outside_stable',~local&stable)]:
   use=common&sel;assert use.sum()>10
   o=obs[use];v=upper[use];b=deepobs[use];d=bottom[use]
   a1=v-o;d1=d-b;err=a1-d1
   table.append([tag,z,len(o),*o.mean(0),*v.mean(0),*b.mean(0),*d.mean(0),*a1.mean(0),*err.mean(0),norm(a1).mean(),norm(err).mean(),norm(v-o+b).mean(),np.mean(np.sign(o[:,0])==np.sign(v[:,0])),np.mean(np.sign((o-b)[:,0])==np.sign((v-d)[:,0]))])
  for g in np.flatnonzero(common):paired.append([int(col('idx')[g]),z,int(local[g]),*obs[g],*upper[g],*deepobs[g],*bottom[g]])
 save('shear','region depth n obs_e obs_n bran_e bran_n deep_e deep_n deep_bran_e deep_bran_n err_e err_n diff_e diff_n raw_error shear_error zero_deep_error east_agree east_shear_agree',table)
 save('pairs','idx depth local obs_e obs_n model_e model_n deep_e deep_n deepmod_e deepmod_n',paired)
 for line in table:print(line[:3],np.round(line[3:],3))
if __name__=='__main__':test()
