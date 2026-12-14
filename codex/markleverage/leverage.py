from inputs import *
from solve import *
import json,shapely as sh
from itertools import product
from math import copysign
from xml.etree import ElementTree as ET

KM=(.2*1.852)**2
area10=100*1.852**2
z=np.load('../../markalltiles/src/terrain.npy')
strip=z[2].astype(bool); outline=z[3].astype(bool)
changed=strip!=outline
cell=np.where(changed)
a,b,t=cell
loc=(a,b)
def soft(mx,mid,width):
    return mx/(1+np.exp((np.nan_to_num(z[0].astype(float))-mid)/width))
base=(1-z[1]*soft(.9,15,3.5))*(1-z[4]*soft(.9,18,4))
pod=soft(.85,18,4)
P=((1-pod*strip)*base).mean(2)
Q=((1-pod*outline)*base).mean(2)
old,near=(z[k][cell].astype(bool) for k in (1,4))
unit=(base[cell]*pod[cell]/100)*np.where(strip[cell],1.,-1.)
del base,pod,z
contrast=N.astype(float)-S
c=contrast[loc]
n=len(t)
key=a*110+b
def agg(x):
    return np.bincount(key,x,minlength=430*110).reshape(430,110)
assert np.max(abs(agg(unit)-(Q-P)))<1e-14
assert not np.any(N&S)
# Recreate the same curvilinear atlas. Samples run along s first inside each 10x10 cell.
north=np.gradient(g.la);east=np.gradient(g.lo)*np.cos(np.deg2rad(g.la))
norm=np.hypot(north,east)
def ll(ss,dd):
    lat0=np.interp(ss,g.dist,g.la)
    lat=lat0-dd*np.interp(ss,g.dist,east/norm)/60
    lon=np.interp(ss,g.dist,g.lo)+dd*np.interp(ss,g.dist,north/norm)/60/np.cos(np.deg2rad((lat+lat0)/2))
    return np.stack([lon,lat],-1)
xy=ll(g.s[a]+.2*(.5+t%10),g.d[b]+.2*(.5+t//10))
xycell=ll(g.s[:-1,None]+1,g.d[None,:-1]+1)
assert np.max(abs(xycell-np.stack([g.x,g.y],-1)))<6e-6
tr=json.load(open('../../marknewcoverage/src/oi-2018-coverage-traced.geojson'))
traced=sh.union_all([sh.geometry.shape(f['geometry'])for f in tr['features'] if f['properties']['kind']=='covered'])
pm,=[r for r in ET.parse('../../markgrid/src/raw/doc.kml').findall('.//{*}Placemark') if str(r.findtext('{*}name')).startswith('Ocean Infinity 2018')]
outline_map=sh.Polygon([[float(x) for x in q.split(',')[:2]] for q in pm.findtext('.//{*}coordinates').split()])
for geom,ref in [(traced,strip[cell]),(outline_map,outline[cell])]:
    sh.prepare(geom)
    assert np.array_equal(sh.contains_xy(geom,*xy.T),ref)
print('Disputed coordinates verified',n,'in S, N',int(S[loc].sum()),int(N[loc].sum()))
print('Disputed area nominal km2',round(n*KM,3),'in both disks',round(sum(c!=0)*KM,3))
def draw(p,local=False):
    W=shifted(p['along_ne_nm'],p['lat'] if local else None)
    J=binids(p['across_nm'])
    return scatter(W,J)*(6 if local else 1)/len(p)
paired,crossed=[load(k) for k in ['paired','crossed']]
samples={k:draw(x)for k,x in [('both',paired),('positive',paired[::2]),('negative',paired[1::2]),('crossed',crossed)]}
samples['local']=draw(crossed,True)
def prior(sign='both',drift='all',rat=.25,mix=.25):
    L=modes[drift]
    return (1-mix)*g.normal(((1-rat)*spiral+rat*samples[sign])*L)+mix*g.normal(B*L)
reference={(r['design'],r['sign'],r['drift'],float(r['rat']),float(r['mix']),r['mask']):r for r in csv.DictReader(open('../../markalong/src/effects.csv')) if r['model']=='joint'}
def check(weight,sign='both',drift='all',rat=.25,mix=.25):
    for mask,X in [('strip',P),('outline',Q)]:
        design=sign if sign in ['crossed','local'] else 'paired'
        row=reference[design,'both' if design!='paired' else sign,drift,rat,mix,mask]
        post=g.normal(weight*X)
        assert abs(post[S].sum()-float(row['south']))<1e-11 and abs(post[N].sum()-float(row['north']))<1e-11
A=prior()
check(A)
det=A[loc]*unit
D=det*c
p=A*P;q=A*Q
Z0,Z1=p.sum(),q.sum()
H0,H1=(p*contrast).sum(),(q*contrast).sum()
assert abs(D.sum()+H0-H1)<1e-14 and abs(det.sum()+Z0-Z1)<1e-14
print('Z, numerator, gap',Z0,H0,H0/Z0,'to',Z1,H1,H1/Z1)
# Exact normalized decomposition. Each mass change dZ contributes dZ*(c - gap0)/Z1.
decomp=det*(c-H0/Z0)/Z1
assert abs(decomp.sum()-H1/Z1+H0/Z0)<1e-14
rows=[]
for reg,code in [('south',-1),('north',1),('outside',0)]:
    for label,mark in [('outline_only',False),('trace_only',True)]:
        ix=(c==code)&(strip[cell]==mark)
        for flag,subset in [('any',True),('neither',~old&~near),('old',old&~near),('recent',near&~old),('both',old&near)]:
            pos=ix&subset
            if flag=='any':print(reg,label,int(pos.sum()),round(pos.sum()*KM,3),'normalized pp',round(decomp[pos].sum()*100,4))
            rows.append([reg,label,flag,pos.sum(),pos.sum()*KM,det[pos].sum(),D[pos].sum(),100*decomp[pos].sum()])
write('decomposition','region disagreement other_coverage samples km2 change_denominator change_numerator normalized_pp',rows)
def inside(w):
    i,j,k=w
    return (a>=i)&(a<i+k)&(b>=j)&(b<j+k)
def bounds(w):
    i,j,k=w
    return g.s[i],g.s[i+k],g.d[j],g.d[j+k]
def boundary(w):
    s0,s1,d0,d1=bounds(w)
    x=np.linspace(s0,s1,int(round((s1-s0)*5))+1)
    y=np.linspace(d0,d1,len(x))
    pts=ll(np.r_[x,x[1:]*0+s1,x[-2::-1],x[1:]*0+s0],np.r_[y*0+d0,y[1:],y[:-1]*0+d1,y[-2::-1]])
    return sh.Polygon(pts)
features=[];wr=[];records={}
def mark(w,name,extra):
    poly=sh.geometry.polygon.orient(boundary(w))
    assert poly.is_valid
    features.append(dict(type='Feature',geometry=sh.geometry.mapping(poly),properties=dict(name=name,**extra)))
def windowinfo(w,tag,score,strict):
    i,j,k=w
    pick=inside(w)
    cx,cy=ll(g.s[i]+k,g.d[j]+k)
    area=abs(Geod(ellps='WGS84').geometry_area_perimeter(boundary(w))[0])/1e6
    wr.append([tag,i,j,k*2,*bounds(w),cy,cx,area,pick.sum()*KM,(pick&outline[cell]).sum()*KM,(pick&strip[cell]).sum()*KM,(pick&~old&~near).sum()*KM,score,strict])
    mark(w,tag,dict(disputed_km2=round(pick.sum()*KM,3),side_nm=k*2))
    records[tag]=w
    print(tag,'i j side_nm',i,j,k*2,'center',round(cy,4),round(cx,4),'changed km²',round(pick.sum()*KM,2),'gap/worst pp',round(score,4),round(strict,4))
def results(start,Z,H,delta,which):
    return (H+D[which].sum()*delta)/(Z+det[which].sum()*delta)
rng=np.random.default_rng(19941)
thresholds=[];blocks=[]
for start,H,Z,delta in [('strip',H0,Z0,1),('outline',H1,Z1,-1)]:
    direction=-np.sign(H)
    gains=direction*delta*D
    need=abs(H)
    ratio=need/gains.sum()
    print(start,'uniform switch to tie',ratio)
    for mode in ['sample','cell','block']:
        values={'sample':gains,'cell':agg(gains),'block':g.blocks(agg(gains))}[mode]
        ids,gain,prev=fewest(values,need)
        labels={'sample':np.arange(n),'cell':key,'block':a//5*22+b//5}[mode]
        pick=np.isin(labels,ids)
        assert abs(gains[pick].sum()-gain)<1e-12 and prev<=need<gain
        first=results(start,Z,H,delta,pick)
        assert first*H<0
        thresholds.append([start,mode,len(ids),len(np.unique(labels)),int(pick.sum()),pick.sum()/n,pick.sum()*KM,need,gain,prev,first,ratio])
        print(start,mode,'units',len(ids),'disputed km²',round(pick.sum()*KM,2),'fraction',round(pick.sum()/n,5))
        if mode=='block':
            for rank,idx in enumerate(ids):
                i,j=divmod(int(idx),22)
                w=(5*i,5*j,5)
                pick=inside(w)
                xx,yy=ll(g.s[5*i]+5,g.d[5*j]+5)
                blocks.append([start,rank+1,i,j,yy,xx,pick.sum()*KM,(pick&outline[cell]).sum()*KM,(pick&strip[cell]).sum()*KM,(pick&~old&~near).sum()*KM,gains[pick].sum()/need,100*decomp[pick].sum()])
                if rank<5:mark(w,start+'_block_'+str(rank+1),dict(i=i,j=j))
    for robust in (False,True):
        field=gains.clip(min=0) if robust else gains
        goal=need-gains.clip(max=0).sum() if robust else need
        witness=square(agg(field),goal)
        if witness is None:
            print('no window',start,robust); continue
        w,gain,prev=witness
        pick=inside(w)
        assert prev<=goal<gain and abs(field[pick].sum()-gain)<1e-12
        adverse=pick|(gains<0)
        ordinary=results(start,Z,H,delta,pick)
        worst=results(start,Z,H,delta,adverse)
        assert ordinary*H<0 and (not robust or worst*H<0)
        # Independent direct remask against the original pre-mask grid.
        alt=(P if start=='strip' else Q)+agg(unit*delta*pick)
        assert abs((contrast*g.normal(A*alt)).sum()-ordinary)<1e-12
        tag=start+('_robust' if robust else '_flip')
        windowinfo(w,tag,100*ordinary,100*worst)
        possible=windows(integral(agg(field)),w[2])
        random=possible.ravel()[rng.integers(possible.size,size=4096)]
        print('same-side placements flipping, total, random hits',sum((possible>goal).ravel()),possible.size,sum(random>goal))
write('minimum','from_mask mode unit_count all_disputed_units samples fraction_all_disputes nominal_km2 needed gain predecessor_gain new_gap uniform_fraction',thresholds)
write('windows','window i j side_nm s0 s1 d0 d1 lat lon footprint_geod_km2 disputed_km2 outline_only_km2 trace_only_km2 neither_km2 gap_pp adverse_gap_pp',wr)
write('blocks','from_mask rank i j lat lon disputed_km2 outline_only_km2 trace_only_km2 neither_km2 fraction_to_flip normalized_pp',blocks)
Path('witnesses.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),allow_nan=False)+'\n')

# Hold all four proposed windows fixed when testing changes to the prior.
def window_test(sign,drift,rat,mix):
    weight=prior(sign,drift,rat,mix)
    check(weight,sign,drift,rat,mix)
    gap0=(weight*P*contrast).sum()
    gap1=(weight*Q*contrast).sum()
    den0=(weight*P).sum()
    den1=(weight*Q).sum()
    z=weight[loc]*unit
    lever=z*c
    # Rank hinges on signed unnormalized mass. For witnesses from the strip,
    # evaluate how much of the window's extra detection weight is necessary.
    out=[sign,drift,rat,mix,gap0/den0*100,gap1/den1*100]
    for tag,wnd in records.items():
        pick=inside(wnd)
        fromstrip=tag.startswith('strip')
        delta=1 if fromstrip else -1
        h,den=(gap0,den0)if fromstrip else(gap1,den1)
        goal=1 if fromstrip else -1
        alt=pick|((goal*delta*lever)<0)
        inds=[pick,alt]
        for ix in inds:
            out.append(100*(h+delta*lever[ix].sum())/(den+delta*z[ix].sum()))
        out.append(-h/(delta*lever[pick].sum()))
    return out
scenarios=list(product(['both','positive','negative'],modes,[0,.10,.25,.50],[0,.10,.25]))
scenarios+=list(product(['crossed','local'],modes,[.25],[.25]))
rows=[window_test(*args)for args in scenarios]
write('sensitivity','sign drift rat mix strip_pp outline_pp '+' '.join(f'{tag}_{field}' for tag in records for field in ['gap_pp','adverse_pp','weight_to_tie']),rows)
for row in rows:
    if row[2:4]==[.25,.25] and (row[1]=='all' or row[0]=='both'):
        print('Scenario',*row[:4],'strip, outline, switched strip, adverse strip, tie fraction',*np.round(row[4:9],4))
print('Unique scenario rows',len(rows))
eligible=[row for row in rows[:108] if row[4]<0 and row[5]>0]
print('Strip S/outline N rows, fixed strip flips, robust',len(eligible),sum(row[6]>0 for row in eligible),sum(row[7]>0 for row in eligible))
# Additional diagnostic. Interpolate only disputed samples unsupported by
# another campaign or with prior overlap. All agreeing samples are unchanged.
for name,pick in [('all',np.ones(n,dtype=bool)),('square',inside(records['strip_flip']))]:
    overlap=pick&(old|near)
    free=pick&~overlap
    h=H0+D[free].sum()
    z=Z0+det[free].sum()
    print('Only unsupported switches',name,'gap pp',round(100*h/z,4),'required fraction on overlapping',round(-h/D[overlap].sum(),5),
          'older',int(sum(pick&old)),'recent',int(sum(pick&near)))

# Exploratory common window after the frozen single-scenario witness proved fragile.
def common_window(signs,drifts):
    weighted=[]; names=[]
    for sign,drift in product(signs,drifts):
        weight=prior(sign,drift,.25,.25)
        gap0=(weight*P*contrast).sum()
        gap1=(weight*Q*contrast).sum()
        if gap0>=0 or gap1<=0:continue
        lever=weight[loc]*unit*c
        cost=-gap0-lever.clip(max=0).sum()
        weighted.append(integral(agg(lever.clip(min=0)))/cost)
        names.append((sign,drift))
    prefix=np.array(weighted)
    for k in range(1,111):
        field=prefix[:,k:,k:]-prefix[:,:-k,k:]-prefix[:,k:,:-k]+prefix[:,:-k,:-k]
        floor=field.min(0)
        i,j=np.unravel_index(floor.argmax(),floor.shape)
        if floor[i,j]>1:
            w=(int(i),int(j),k)
            print('common window',len(names),w,'floor',round(floor[i,j],4),'weakest',*names[field[:,i,j].argmin()])
            return w,names
common=[]
for tag,drifts in [('full_common',['all']),('broad_common',['all','no_barnacle'])]:
    w,names=common_window(samples.keys(),drifts)
    hit=inside(w)
    for sign,drift in names:
        W=prior(sign,drift,.25,.25)
        val=W[loc]*unit
        diff=val*c
        adverse=hit|(diff<0)
        h=(W*P*contrast).sum()
        den=(W*P).sum()
        def out(which):return 100*(h+diff[which].sum())/(den+val[which].sum())
        assert out(adverse)>0
        common.append([tag,sign,drift,100*h/den,out(hit),out(adverse),-h/diff[hit].sum()])
        if sign=='both' and drift=='all':
            windowinfo(w,tag,out(hit),out(adverse))
write('common','window sign drift strip_pp window_pp adverse_pp weight_to_tie',common)
write('windows','window i j side_nm s0 s1 d0 d1 lat lon footprint_geod_km2 disputed_km2 outline_only_km2 trace_only_km2 neither_km2 gap_pp adverse_gap_pp',wr)
Path('witnesses.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=features),allow_nan=False)+'\n')
# Disputed-only query polygons for requesting independent track records.
queries=[]
for tag,w in records.items():
    if tag=='strip_robust':continue
    for label,geom,other in [('outline_only',outline_map,traced),('trace_only',traced,outline_map)]:
        q=boundary(w).intersection(geom).difference(other)
        if q.is_empty:continue
        assert q.is_valid
        queries.append(dict(type='Feature',properties=dict(name=tag,coverage=label),
                            geometry=sh.geometry.mapping(sh.orient_polygons(q))))
Path('queries.geojson').write_text(json.dumps(dict(type='FeatureCollection',features=queries),allow_nan=False)+'\n')
# Raw coordinates for an independent native-chart screen of the southern disk.
idx=c==-1
np.save('tmp_targets.npy',np.column_stack([xy[idx],outline[cell][idx],det[idx]]))
np.save('tmp_norm.npy',np.array([Z1,H1,det[(c!=-1)&(D<0)].sum(),D[(c!=-1)&(D<0)].sum()]))
# Paired resampling of the primary 150 complete flight inputs. The windows
# are kept fixed throughout, so the uncertainty excludes spatial selection.
L=modes['all']
u=g.normal(B*L)
sub=[('strip',P),('outline',Q)]
for tag in ['strip_flip','full_common','broad_common']:
    pick=inside(records[tag])
    sub.extend([(tag,P+agg(unit*pick)),(tag+'_adverse',P+agg(unit*(pick|(D<0))))])
raw=shifted(paired['along_ne_nm'])
jj=binids(paired['across_nm'])
draws=rng.multinomial(150,np.full(150,1/150),size=4096)/150
bo=[]
for tag,X in sub:
    def moments(f):
        field=L*(.75*X*f+.25*(u*X*f).sum())
        pair=(field[:,jj]*raw).sum(0).reshape(-1,2).mean(1)
        return .75*(spiral*field).sum()+.25*(draws@pair)
    gaps=100*moments(contrast)/moments(1)
    bo.append([tag,100*(A*X*contrast).sum()/(A*X).sum(),*np.percentile(gaps,[2.5,50,97.5]),(gaps>0).mean()])
write('bootstrap','scenario nominal_pp low median high fraction_north',bo)
