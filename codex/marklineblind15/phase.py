from analyze import *
from scipy.sparse.csgraph import connected_components

def table(name):return list(csv.DictReader(open(name+'.csv')))
def design():
    pairs=geometry()
    D=np.array([[geod.inv(*a[1],*b[1])[2] for b in pairs.values()] for a in pairs.values()])
    n,g=connected_components(D<10000,directed=False)
    keep=[]
    for i in range(len(D)):
        if np.all(D[i,keep]>=19000):keep.append(i)
    w=1/(n*np.bincount(g)[g])
    v=np.zeros(len(g));v[keep]=1/len(keep)
    return g,w,v
def tests():
    pairs=geometry()
    xy=np.stack([offsets(c,a,b) for j,c,a,b in pairs.values()])
    data=[]
    for name in ('alternatives','multiples'):
        tab=table(name)
        for opt in dict.fromkeys((r['variant'],r['channel'],r['option'])for r in tab):
            sample={int(r['i']):r for r in tab if (r['variant'],r['channel'],r['option'])==opt}
            def col(q):return np.array([float(sample[i][q])for i in pairs])
            th,p=col('heading'),col('pitch_m')
            mid=np.exp(2j*np.pi*col('midpoint_phase'))
            across=(xy*np.array(uv(th)).T[:,None,:]).sum(-1)
            both=mid*np.mean(np.exp(2j*np.pi*across/p[:,None]),axis=1)
            for part,z in [('mid',mid),('members',both)]:
                key=(name,*opt,part)
                data.append((key,z,np.cos(np.deg2rad(th-45))/p))
    return data

def trial():
    rng=np.random.default_rng(423123)
    g,w,v=design()
    print('groups',max(g)+1,'thin',sum(v>0))
    save('groups','i group weight thin',zip(geometry(),g,w,(v>0).astype(int)))
    jobs=tests()
    out=[]
    assert len(jobs)==64
    for typ,weights,label in [('group',w,g),('thin',v,np.arange(len(v)))]:
        shifts=rng.uniform(-6000,6000,(8192,max(label)+1))[:,label]
        jitter=rng.uniform(-200,200,(8192,max(label)+1))[:,label]
        vals=[]
        for key,z,k in jobs:
            def mean(d):return (np.exp(2j*np.pi*d*k)*(z*weights)).sum(-1)
            vals.append((key,mean(0),abs(mean(shifts)),abs(mean(jitter)),mean(-200),mean(200)))
        maxorig=np.max([a[2]for a in vals[:40]],axis=0)
        maxextra=np.max([a[2]for a in vals],axis=0)
        for key,z,ref,jit,left,right in vals:
            def rank(a):return ((a>=abs(z)).sum()+1)/8193
            family=(maxorig if key[0]=='alternatives'else maxextra)
            out.append([typ,*key,abs(z),phase(z),z.real,rank(ref),rank(family),*np.percentile(jit,[5,50,95]),left.real,right.real])
        for k in [0,40]:
            for row in sorted(out[-64+k:][:40],key=lambda t:-t[6])[:4]:
                print(*row[:6],*[round(float(a),5)for a in row[6:11]])
    save('ranks','design family variant channel option location R phase real rank family_rank jitter05 jitter50 jitter95 minus200_real plus200_real',out)
if __name__=='__main__':trial()
