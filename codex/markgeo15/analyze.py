import csv,json
from contextlib import ExitStack
from dyads import *
meta=json.load(open('metadata.json'))
n,w=meta['north'],meta['west']
old=[x for x in csv.DictReader(open('frozen.csv')) if x['has_disk']=='yes']
ids=np.array([int(x['component']) for x in old])
coords=np.array([[float(x['test_lon']),float(x['test_lat'])] for x in old])
links=np.array([[205,206],[671,674],[723,725],[931,935]])
def writer(name,header):
    z=csv.writer(stack.enter_context(open(name+'.csv','w',newline='')),lineterminator='\n')
    z.writerow(header.split())
    return lambda *a:z.writerow([round(v,11 if name=="components" else 6) if isinstance(v,float) else v for v in a])

def measure(tag):
    q=1 if tag.startswith('gp') else 4
    a=np.load('tmp/'+tag+'.npy')
    ix=np.where(((a[:,0]>=40/q**2)&(a[:,1]==0)) | (a[:,2]>0))[0]
    z,edge,mask,x,y,xx,yy,xy=a[ix].T
    lon=w+meta['dx']*x*q
    lat=n-meta['dy']*y*q
    sx,sy=scales(lat)
    sx*=meta['dx']*q
    sy*=meta['dy']*q
    d=np.sqrt(4/np.pi*z*sx*sy)
    xx*=sx**2
    yy*=sy**2
    xy*=(-sx*sy)
    diff=np.hypot(xx-yy,2*xy)
    major=np.sqrt((xx+yy+diff)*8)
    minor=np.sqrt((xx+yy-diff)*8)
    axis=(90-np.degrees(np.arctan2(2*xy,xx-yy))/2)%180
    loc=np.column_stack(((lon-w)*92000,(n-lat)*111000))
    nearest=np.full_like(d,np.inf)
    membership={}
    for k,(cx,cy) in enumerate(coords):
        ip=np.where(mask.astype(int)&(1<<k))[0]
        if tag=="other4" and not len(ip):continue
        assert len(ip)==1
        j=ip[0]
        membership[ids[k]]=j
        dv=geo.inv(lon,lat,np.full_like(lon,cx),np.full_like(lat,cy))[2]
        nearest=np.minimum(nearest,dv)
        mapped(tag,ids[k],ix[j],int(edge[j]),dv[j])
    for i in np.where(((d>=40)&(edge==0))|(mask>0))[0]:
        catalog(tag,ix[i],int(edge[i]),lon[i],lat[i],int(z[i]),d[i],major[i],minor[i],axis[i],nearest[i])
    def projected(i,az):
        t=np.deg2rad(az)
        return 4*np.sqrt(xx[i]*np.sin(t)**2+yy[i]*np.cos(t)**2+xy[i]*np.sin(2*t))
    for r,t in links:
        if r not in membership or t not in membership:continue
        i,j=membership[r],membership[t]
        u,v=np.searchsorted(ids,[r,t])
        aa,_,dd=geo.inv(*coords[u],*coords[v])
        az,_,dist=geo.inv(lon[i],lat[i],lon[j],lat[j])
        frozen(tag,r,t,dd,aa%180,dist,az%180,d[i],d[j],projected(i,az),projected(j,az),
               projected(i,az+90),projected(j,az+90),major[i],major[j],axis[i],axis[j])
    for low,high in ((80,600),(80,240),(40,600)):
        for omit in (0,2500,10000):
            index=np.where((d>=low)&((d<high) if high==240 else (d<=high))&(edge==0)&
                   (major<=4*minor)&(nearest>=omit))[0]
            name=f'{tag}_{low}_{high}_{omit}'
            a,b=pairs(loc[index],1700)
            keep=similar(d[index],a,b)
            i,j=index[a[keep]],index[b[keep]]
            dist,az,mx,my=vec(loc,i,j,n)
            hs=count(*pack(dist,az,mx,my))
            standard=(dist>=100)&(dist<1600)
            target_win=(dist>=700)&(dist<1000)&(az>=122.5)&(az<167.5)
            if low==40 and omit==0:
                exact,_,length=geo.inv(lon[i],lat[i],lon[j],lat[j])
                assert np.max(np.abs(length[standard]-dist[standard]),initial=0)<.01
                for k in np.where(standard)[0]:
                    p,jj=i[k],j[k]
                    dyad(tag,ix[p],ix[jj],min(nearest[p],nearest[jj]),dist[k],az[k],d[p],d[jj],
                         projected(p,az[k]),projected(jj,az[k]),int(mx[k]//10000),int(my[k]//10000),
                         int(target_win[k]))
            summary(name,len(index),standard.sum(),target_win.sum(),hs[target],hs.max(),
                    centers[hs.argmax()//8],headings[hs.argmax()%8])
            if tag=='gp4' and low==80 and omit==2500:
                print('primary',name,len(index),hs[target],target_win.sum(),flush=True)
                h,ref=test(loc[index],d[index],n,239321+high)
                assert np.array_equal(hs,h)
                for lbl,ys in zip(('displace','permute'),ref):
                    maximum=ys.max(1)
                    for k,s in enumerate(h):
                        p=(1+(ys[:,k]>=s).sum())/(N+1)
                        fam=(1+(maximum>=s).sum())/(N+1)
                        vals=(name,lbl,centers[k//8],headings[k%8],s,ys[:,k].mean(),
                            np.quantile(ys[:,k],.95),np.median(maximum),p,fam,min(1.,2*fam))
                        nulls(*vals)
                        if k==target: print(*vals)
with ExitStack() as stack:
    catalog=writer('components','source id edge lon lat pixels D major minor axis nearest_m')
    dyad=writer('dyads','source i j nearest_m separation angle Di Dj aligned_i aligned_j blockX blockY target')
    mapped=writer('mapped','source frozen id edge offset_m')
    frozen=writer('prior','source a b old_dist old_az dist az Di Dj aligned_i aligned_j across_i across_j major_i major_j az_i az_j')
    summary=writer('summary','screen endpoints pairs targets target_blocks best_blocks best_distance best_heading')
    nulls=writer('nulls','screen null distance heading blocks null_avg null95 median_max raw_p max_p adjusted_p')
    for tag in ('gp4','gp8','union4','union8','other4'):measure(tag)
