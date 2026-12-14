"""Generate registration sensitivity layers after validating blind image controls."""
import json
import numpy as np
import scipy.ndimage as ndi
from panels import names,dates,crosses
from registration import project,geofit,geocheck,xy,zone,fit
from classify import classify,control

def labels(frame,green,blue):
    assert np.all((green+blue)<=frame+2.e-6)
    return np.select([green>=0.9,blue>=0.9,frame>=.025],[3,2,1],default=0).astype('u1')

def merge(c):
    # A site only depicts its own progress. Retain a visible marking even when
    # an adjacent site's frame shows blue at the same location. Keep a flag.
    f=c[5:]
    green=(f==3).any(0)
    blue=(f==2).any(0)
    mixed=(f==1).any(0)
    final=np.select([green,mixed,blue],[3,1,2],default=0).astype('u1')
    return np.concatenate((c[:5],final[None])),green&blue

def counts(a):return np.bincount(a.ravel(),minlength=4).tolist()

def controls():
    d=geocheck()
    for key in ['S1-2_seam_km','S3-4_seam_km_lat_shift_0','S2-3_normal_km_lat_shift_0']:
        assert max(d[key])<2
    for i,name in enumerate(names):
        c=control(i)
        a,sig,m=geofit(i)
        assert m['held_px']<1.5 and m['held_px']<m['flat_px']
        assert min(c['test_green']+c['test_ocean']+c['test_alt'])>=0.8
        assert c['green_to_blue']==c['blue_to_green']==0
        assert max(c['injected_false_green'],c['injected_false_blue'])<.001
        assert min(c['injected_green'],c['injected_blue'])>.95
        assert max(c['random_green'],c['wrong_shift_green'])<min(c['test_green'])
        d[name]={**m,**c,'A':a.tolist()}
    return d

def on_grid(k,ll):
    a,sig,_=geofit(k)
    c=crosses[k]
    alternate=fit(project(c[:,:2],zone(k)),c[:,2:])
    proj=project(ll,zone(k))
    q=xy(a,proj).T[::-1]
    alt=xy(alternate,proj).T[::-1]
    frame,green,hue,blue,_=classify(k)
    d={}
    for prefix,s in [('',sig),('wide_',2*sig)]:
        for key,z in [('frame',frame),('green',green),('blue',blue),('hue',hue)]:
            # Integrate over a discrete Gaussian translation kernel, then
            # bilinearly interpolate at fractional pixel-center coordinates.
            x=ndi.gaussian_filter(z.astype(float),s,mode='constant',truncate=5)
            d[prefix+key]=ndi.map_coordinates(x,q,order=1,mode='grid-constant').astype('f4')
            if not prefix:
                d['affine_'+key]=ndi.map_coordinates(x,alt,order=1,mode='grid-constant').astype('f4')
        if prefix: continue
        d['pixel']=ndi.map_coordinates((frame.astype('u1')+2*green+blue).astype('u1'),q,order=0,mode='grid-constant')
    return d

def main():
    check=controls()
    with np.load('raw/master_grid_2x2nm.npz',allow_pickle=False) as source:
        lat,lon=source['lat_grid'],source['lon_grid']
    assert lat.shape==lon.shape==(430,110)
    ll=np.c_[lon.ravel(),lat.ravel()]
    assert np.isfinite(ll).all()
    panels=[on_grid(i,ll) for i in range(len(names))]
    arrays={k:np.stack([p[k] for p in panels]).reshape(-1,*lat.shape) for k in panels[0]}
    report={}
    for prefix in ['', 'wide_', 'affine_','hue_']:
        geom='' if prefix=='hue_' else prefix
        pos='hue' if prefix=='hue_' else prefix+'green'
        code=labels(arrays[geom+'frame'],arrays[pos],arrays[geom+'blue'])
        results,flag=merge(code)
        arrays[prefix+'panel']=code
        arrays[prefix+'epoch']=results
        arrays[prefix+'overlap']=flag
        report[prefix+'counts']=dict(by_panel=dict(zip(names,map(counts,code))),by_day=dict(zip(dates,map(counts,results))),overlap=int(flag.sum()))
    last=arrays['epoch'][-1]
    report['changes']={name:dict(marked_then_clear=int(((e==3)&(last==2)).sum()),
                               marked_both=int(((e==3)&(last==3)).sum()),
                               clear_then_marked=int(((e==2)&(last==3)).sum())) for name,e in zip(dates,arrays['epoch'])}
    arrays.update(names=np.array(names),dates=np.array(dates),lat_grid=lat,lon_grid=lon)
    np.savez_compressed('coverage.npz',**arrays)
    for f,obj in [('checks',check),('results',report)]:
        with open(f+'.json','w') as out:json.dump(obj,out,indent=2,sort_keys=True,allow_nan=False);out.write('\n')
    print(report['counts'])
    print(report['changes'])

if __name__=='__main__':main()
