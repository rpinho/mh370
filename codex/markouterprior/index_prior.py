from points import *
from scipy.cluster.hierarchy import fclusterdata

def rows(path):return list(csv.DictReader(open(path+'.csv')))
def xy(r):return float(r['lon']),float(r['lat'])

def main():
    entries=[r for r in rows('points') if r['region']=='outer']
    models=[r for r in entries if r['source']=='context_model']
    # Complete-linkage 1 m coordinate duplicates. This identifies references only.
    m=np.array([xy(r)for r in models])
    xyz=Transformer.from_crs(4979,4978,always_xy=True)
    X=np.array(xyz.transform(*m.T,np.zeros(len(m)))).T
    group=fclusterdata(X,t=1.,criterion='distance',method='complete')
    aliases=[[r['key'],min(int(a['key'])for i,a in enumerate(models)if group[i]==group[k])]
             for k,r in enumerate(models)]
    save('model_aliases','key canonical',aliases)
    print('context references, groups',len(models),len(set(group)))
    rings=[r for r in entries if r['source']=='DT_ring_label']
    names=[next((v for v in r['intersects'].split('|')if v.startswith('sss_deeptow-')),None)for r in rings]
    print('Southern ring labels and distinct rings',len(rings),len(set(names)-{None}),names.count(None))
    ps=rows('probes')
    for code in ('sss_deeptow','AGY','ATSBmap','named_site'):
        a=[r for r in ps if r['source']==code]
        print('representatives',code,len(a),'zero, conservative',
          sum(r['positive']=='0'for r in a),sum(r['dhj_zero_positive']=='0'for r in a))
    site=[r for r in entries if r['source']in('named_site','strip_origin')]
    site.extend(r for r in entries if r['source']=='prior_image'and r['tag'] in ('C12','C13'))
    pts=[xy(r)for r in site]
    origin=xy(next(r for r in site if r['source']=='strip_origin'))
    pr=[]
    with ExitStack()as stack:
        ds=[stack.enter_context(rasterio.open(W/p))for p in files]
        for r,p in zip(site,pts):
            az,_,dist=geo.inv(*origin,*p)
            v=dist*np.exp(1j*np.radians(az-47.3))
            d=clearance(ds,p)
            pr.append([r['key'],r['tag'],*p,max(0,min(d)-4.1),v.real,v.imag,r['intersects']])
        # Extended local check. Keep aliases of the 17 frozen explicit hits unchanged.
        for k in (3,2):
            flags,n,edge=component(ds,origin,pts,k,1500,True)
            print('12062 neighborhood',k,'connection to named anchors',
                [r['tag']for r,f in zip(site,flags)if f],'clipped',edge)
    save('named','key tag lon lat clearance_lower_capped_m axis_m right_m intersects',pr)
    idx={r['key']:r['class'] for r in rows('image_refs')}
    refs=[]
    for r in entries:
        if r['source'] in ('named_site','prior_image','strip_origin'):
            refs.append([r['key'],r['source'],r['tag'],idx.get(r['key'],''),*xy(r),r['intersects']])
    save('anchors','key type tag alias lon lat intersects',refs)
    print('anchors',len(refs))
if __name__=='__main__':main()
