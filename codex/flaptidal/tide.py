import datetime as dt
import csv
from pathlib import Path
import numpy as np
from utide.harmonics import const, ut_E
from pyTMD.constituents import arguments
from scipy.interpolate import RegularGridInterpolator

cons='2n2 k1 k2 m2 n2 o1 p1 q1 s2'.split()
idx=np.array([list(const.name).index(name.upper()) for name in cons])
lat=np.arange(530,566)/8-90
lon=np.arange(425,466)/8
def constants(c):
    src='2n' if c=='2n2' else c
    z=src.endswith('z')
    text=Path('raw/'+src+'.ascii').read_text().splitlines()
    meta=Path('raw/'+src+'.das').read_text()
    assert src.removesuffix('z')+' ' in meta
    def field(var,unit):
        assert ('String units "'+unit+'"') in meta.split(var+' {')[1].split('}')[0]
        for axis,coords in [('LAT',lat),('LON',lon)]:
            k=text.index(f'{var}.{axis}[{len(coords)}]')
            assert np.array_equal(np.fromstring(text[k+1],sep=','),coords)
        i=text.index(f'{var}.{var}[36][41]')
        data=np.array([np.fromstring(line.split(',',1)[1],sep=',') for line in text[i+1:i+37]])
        data[data==-999]=np.nan
        return data
    def load(a,p):
        amp=field(a,'cm' if z else 'cm s-1')
        phase=field(p,'degrees')
        assert np.nanmin(amp)>=0
        return .01*amp*np.exp(-1j*np.deg2rad(phase))
    if z:return load('AMPL','PHAS')
    return np.stack([load('UAMP','UPHA'),load('VAMP','VPHA')],axis=-1)

grid=np.stack([constants(c) for c in cons],axis=2)
interp=RegularGridInterpolator((lat,lon),grid)
def position(row,f):
    return np.stack([float(row[k+'0'])*(1-f)+float(row[k+'1'])*f for k in 'yx'],axis=-1)
def clock(row,f):
    start,end=[dt.datetime.fromisoformat(row[k]).replace(tzinfo=dt.timezone.utc) for k in ('start','end')]
    assert abs((end-start).total_seconds()-float(row['dt_s']))<1
    return start.timestamp()+f*(end-start).total_seconds()
def astros(t,y):
    # pyTMD arguments require MJD, UTide uses Python ordinals. Greenwich astronomical forcing.
    pu,pf,G=arguments(t/86400+40587,cons,corrections='OTIS')
    primary=pf*np.exp(1j*(pu+np.deg2rad(G)))
    days=t/86400+dt.date(1970,1,1).toordinal()
    secondary=ut_E(days,days.mean(),const.freq[idx],idx,y,[False]*4,None)
    return primary,secondary,np.exp(1j*np.deg2rad(G))
def predict(row,n=17):
    f=np.linspace(0,1,n)
    loc=position(row,f)
    hc=interp(loc)
    assert np.isfinite(hc).all()
    alt=interp(loc,method='nearest')
    astro,ref,nonodal=astros(clock(row,f),loc[:,0].mean())
    def calc(h,b):
        return (b[:,:,None]*h).real.sum(axis=1)
    def avg(v):
        return np.trapezoid(v,x=f,axis=0)
    v=calc(hc,astro)
    return np.stack([avg(v),avg(calc(hc,ref)),avg(calc(alt,astro)),avg(calc(hc,nonodal)),v[n//2],avg(calc(hc.conj(),astro))])
rows=list(csv.DictReader(open('raw/segments.csv')))
if __name__=='__main__':
    for row in rows:
        print(row['cycle'],predict(row))
