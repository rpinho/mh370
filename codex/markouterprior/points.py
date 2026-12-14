from core import *
from contextlib import ExitStack
from collections import Counter

def prior():
    records=[]
    def add(p,kind,x='lon',y='lat',tag=lambda r:'',select=lambda r:True):
        for i,r in enumerate(read(p),2):
            if select(r)and r[x]and r[y]and float(r[x])>70:
                records.append([kind,p,i,tag(r),float(r[x]),float(r[y])])
    add('review2022/analysis/examples.csv','GA2022_fig3',tag=lambda r:r['id'],select=lambda r:r['kind']=='new')
    add('surveygap/src/centroids.csv','surveygap_mark','longitude','latitude',lambda r:r['index'])
    add('review2022/analysis/largest.csv','GA2022_local_grid',tag=lambda r:r['layer']+'_'+r['connect'])
    add('simsmall/src/native.csv','prior_image','x','y',lambda r:r['site'])
    add('simsmall/src/native.csv','prior_image','px','py',lambda r:r['site']+'_native')
    add('simsmall/src/components.csv','prior_image','x','y',lambda r:'overview_'+r['shift']+'_'+r['eight']+'_'+r['rank'])
    add('simsmall/src/shapes.csv','prior_image','px','py',lambda r:r['n']+'_shape')
    add('simsmall/src/pairs.csv','prior_image','x','y',lambda r:r['n']+'_partner')
    add('aisinterior/src/pair.csv','prior_image',tag=lambda r:'native_'+r['layer'],select=lambda r:r['dx']==r['dy']=='0')
    for name in ('utm1','utm2','ori1','ori2'):
        add('aisinterior/src/'+name+'.csv','prior_image','x','y',lambda r:name)
    add('simmap/src/points.csv','prior_image','x','y',lambda r:r['name'],lambda r:r['group']=='P')
    add('simmap/src/points.csv','context_model','x','y',lambda r:r['name'],lambda r:r['group']!='P')
    add('simmap/src/sites.csv','context_model',tag=lambda r:r['index'])
    add('south_maps/holes.csv','DT_ring_label','label_x','label_y',lambda r:r['name'])
    add('southmask/src/edges.csv','DT_AUV_fill',tag=lambda r:r['group'])
    add('turnnative/src/results.csv','context_model',tag=lambda r:r['row'],select=lambda r:r['blank_center']=='1')
    add('turncomplete/src/results.csv','context_model',tag=lambda r:r['row'],select=lambda r:r['all_blank']=='1')
    add('aispriority/src/native.csv','context_model',tag=lambda r:r['row'],select=lambda r:r['blank_center']=='1')
    add('coverage_priority/local/sites.csv','named_site',tag=lambda r:r['site'],select=lambda r:r['site'] in ('A','B','C','W','SE'))
    for path in ('native','extra_native'):
        add('control_coverage/verified/'+path+'.csv','context_model',tag=lambda r:r['id'],select=lambda r:r['layer']=='0')
    add('aisdisplay/src/targets.csv','strip_origin',tag=lambda r:r['name'],select=lambda r:r['name']=='12062')
    return records

def clearance(ds,pt):
    # Center distances in each source's native grid. Window at least 1 km in each direction.
    out=[]
    for d in ds:
        r,c=d.index(*pt);pad=240
        a=max(0,r-pad);b=min(d.height,r+pad+1)
        l=max(0,c-pad);h=min(d.width,c+pad+1)
        if a>=b or l>=h:out.append(1000.);continue
        z=d.read(1,window=((a,b),(l,h)))
        y,x=np.where((z>=1)&(z<=255))
        if not len(x):out.append(1000.);continue
        x=d.transform.c+(x+l+.5)*d.transform.a
        y=d.transform.f+(y+a+.5)*d.transform.e
        good=(x-pt[0])**2*79000**2+(y-pt[1])**2*108000**2<1001**2
        out.append(min(1000.,float(geo.inv(*np.broadcast_arrays(*pt,x[good],y[good]))[2].min(initial=1000))))
    return out

def component(ds,pt,pts,base=3,pad=850,dhzero=False):
    # Use cell centers of the nominated full-resolution raster as sampling lattice.
    d=ds[base];j,i=d.index(*pt)
    x=d.transform.c+(np.arange(i-pad,i+pad+1)+.5)*d.transform.a
    y=d.transform.f+(np.arange(j-pad,j+pad+1)+.5)*d.transform.e
    blank=np.ones((len(y),len(x)),bool)
    for k,b in enumerate(ds):
        t=b.transform
        ix=np.floor((x-t.c)/t.a).astype(int)
        iy=np.floor((y-t.f)/t.e).astype(int)
        q=(ix>=0)&(ix<b.width)
        w=(iy>=0)&(iy<b.height)
        if not q.any()or not w.any():continue
        a,c=iy[w].min(),iy[w].max()+1
        l,h=ix[q].min(),ix[q].max()+1
        z=b.read(1,window=((a,c),(l,h)))[np.ix_(iy[w]-a,ix[q]-l)]
        blank[np.ix_(w,q)]&=(z==256)|((z==0)&(not dhzero or k!=1))
    fill,edge=local_label(blank,pad,pad)
    flags=[]
    for p in pts:
        a,b=d.index(*p);a,b=a-j+pad,b-i+pad
        flags.append(fill is not None and 0<=a<len(y)and 0<=b<len(x)and fill[a,b])
    count=int(fill.sum())if fill is not None else 0
    return flags,count,int(edge)

def loadpolys():
    rec=[json.loads(line)for line in open('outer.geojsonl')]
    keys=[x['properties']['id']for x in rec]
    poly=np.array([shape(x['geometry'])for x in rec])
    assert len(set(keys))==len(keys) and s.is_valid(poly).all()
    return keys,poly,s.STRtree(poly)
def main():
    ext,gp=domain()
    data=prior()
    keys,polys,tree=loadpolys()
    entries=[]
    for i,r in enumerate(data,1):
        p=Point(*r[-2:])
        kind='outer'if ext.contains(p)else ('GP'if gp.covers(p)else'outside')
        match='|'.join(sorted(keys[k]for k in tree.query(p,predicate='intersects')))
        entries.append([i,*r,kind,match])
    save('points','key source path line tag lon lat region intersects',entries)
    print('groups',sorted(Counter((r[1],r[7])for r in entries).items()))
    active=[r for r in entries if r[7]=='outer'and r[1]=='prior_image']
    P=[r[5:7]for r in active]
    print('explicit prior image references',len(P))
    rows=[];members=[]
    with ExitStack()as stack:
        ds=[stack.enter_context(rasterio.open(W/p))for p in files]
        # Existing native reference maxima first, then original overview positions.
        for k in sorted(range(len(active)),key=lambda i:(active[i][4]!='native_1',i)):
            r=active[k];p=P[k]
            distances=clearance(ds,p)
            flagged=False
            for name,m in members:
                if m[k]:
                    flagged=True; break
            if not flagged:
                name='outer'+str(len(members)+1)
                ds_flags=[]
                for lattice,alt in [(3,False),(2,False),(3,True)]:
                    flags,n,edge=component(ds,p,P,lattice,850,alt)
                    if not flags[k]:raise RuntimeError(('anchor not blank',r))
                    ds_flags.append(np.asarray(flags))
                    rows.append([name,r[0],lattice,int(alt),n,edge,'|'.join(str(active[i][0])for i in np.where(flags)[0])])
                members.append((name,np.logical_and.reduce(ds_flags)))
            near=min(distances)
            q=[name,r[0],r[4],*p,*distances,max(0,near-4.1),min(near,1000),r[-1]]
            yield q
    save('topology','class anchor lattice dhj_zero_active pixels truncated aliases',rows)
if __name__=='__main__':
    list1=list(main())
    save('image_refs','class key name lon lat gp_m dhj_m auv_m dt_m lower_m center_capped_m intersects',list1)
    for row in list1:print(row[0],row[2],*row[3:5],round(row[9],1),row[-1])
