from sample import *
from scipy.sparse.csgraph import connected_components
def array(name,keys):
    return np.array([[int(r[k])for k in keys.split()]for r in read(name)],'int64')
audit=array('audit','draws inbounds unique excluded duplicate retained').sum(0)
print('draws inbounds unique excluded duplicates retained',audit)
T=array('bins',fields).reshape(18,256,-1)
f={k:i for i,k in enumerate(fields.split())}
D=np.array([[geo.inv(*a,*b)[2]for a in centers]for b in centers])
n,g=connected_components(D<10000,directed=False)
wg=1/(n*np.bincount(g)[g])
j=[]
for i in range(len(g)):
    if (D[i,j]>19000).all():j.append(i)
wt=np.zeros(18);wt[j]=1/len(j)
print('clusters',n,'thin',j)
rng=np.random.default_rng(47182)
params=[('groups',g,wg),('thin',np.arange(18),wt)]
save('groups','id group weight thin',zip(range(1,19),g,wg,(wt>0).astype(int)))
shifts={name:rng.integers(256,size=(8192,label.max()+1))[:,label]for name,label,w in params}
b=(np.arange(256)+.5)/256
def categories(scale):
    line,mid,q,other=masks(b,1/scale)
    return {'line':line,'mid':mid,'together':line|mid,'quarter':q,'other':other,'complement':~(line|mid)}
def rates(r,k):
    a=dict(zip(fields.split(),r))
    c=a['positive'];z={'all':a['edge4']+a['inside4'],'four':a['inside4'],'eight':a['inside8']}[k]
    run={'all':'all','four':'inside','eight':'diag'}[k]
    den=c+z
    return [den,c,z,z/den,a[run+'100'],a[run+'200'],a['intensity']/c,a['gradients'],a['absdiff']/a['gradients']]
rows=[]
for mode in ['all','four','eight']:
    for scale in [64,32,16]:
        for region,ok in categories(scale).items():
            per=T[:,ok].sum(1)
            for idx,t in enumerate([per.sum(0),*per]):
                vals=rates(t,mode)
                rows.append([idx,mode,scale,region,*vals])
                if idx==0 and scale==32:print(mode,region,*[round(x,6)for x in vals])
save('rates','id mode denominator class eligible positive missing rate long100 long200 mean_intensity neighbor_pairs absdiff',rows)

# Simultaneous one-sided depletion test at the primary scale. Common rotations for linked sites.
sweep=[]
for scale in [64,32,16]:
    for region,ok in list(categories(scale).items())[:3]:
        select=np.array([np.roll(ok,j)for j in range(256)],dtype='float64')
        for mode,names in [('four',['inside4','inside100','inside200']),('eight',['inside8','diag100','diag200']),('all',['edge4','all100','all200'])]:
            A=T[:,:,[f['positive'],*[f[q] for q in names]]].astype(float)
            if mode=='all':A[:,:,1]+=T[:,:,f['inside4']]
            A[:,:,0]+=A[:,:,1]
            hit=select@A
            rest=A.sum(1,keepdims=True)-hit
            assert min(hit[:,:,0].min(),rest[:,:,0].min())>0
            diff=rest[:,:,1:]/rest[:,:,:1]-hit[:,:,1:]/hit[:,:,:1]
            for idx,length in enumerate([0,100,200]):
                sweep.append(((scale,region,mode,length),diff[:,:,idx]))
rows=[]
for design,label,w in params:
    jobs=[]
    for key,d in sweep:
        z=shifts[design]
        sim=(d[np.arange(18)[None,:],z]*w).sum(1)
        obs=w@d[:,0]
        jobs.append((key,obs,sim,d))
    fullmax=np.max([sim for key,obs,sim,d in jobs],axis=0)
    maxref=np.max([sim for key,obs,sim,d in jobs if key[0]==32 and key[2]=='four'],axis=0)
    for key,obs,sim,d in jobs:
        def rank(t):return ((t>=obs-1e-15).sum()+1)/8193
        rem=[np.average(d[:,0],weights=w*(label!=i))for i in set(label)]
        primary=key[0]==32 and key[2]=='four'
        r=[design,*key,obs,(d[w>0,0]>0).sum(),rank(sim),rank(maxref)if primary else '',rank(fullmax),min(rem),max(rem),w@d[:,8],w@d[:,-8]]
        rows.append(r)
        if primary:print('rank',*r[:5],*[round(v,7)for v in r[5:10]])
save('rank','design denominator class mode minimum depletion sites_positive rank family9 family81 dropmin dropmax plus_shift minus_shift',rows)
rows=[]
for mode in ['four','eight','all']:
    for scale in [32,64,16]:
        for name in ['line','mid','quarter','off']:
            rr=[r for r in read('span')if r['class']==name and int(r['denominator'])==scale and r['mode']==mode]
            vals=np.array([[int(r[k]) for k in ['nominal','eligible','partial_mask','any_missing','full_missing']]for r in rr]).sum(0)
            bridge=[r for r in read('bridges')if r['class']==name and int(r['denominator'])==scale and r['mode']==mode]
            ncomp=len(set(r['component']for r in bridge)) if mode!='all' else ''
            nsite=len(set(r['id']for r in rr if int(r['full_missing'])))
            rows.append([mode,scale,name,*vals,nsite,ncomp])
            if scale==32:print('strip',*rows[-1])
save('crossing','mode denominator class nominal eligible partial_mask any_missing full_missing sites_full components_across',rows)
