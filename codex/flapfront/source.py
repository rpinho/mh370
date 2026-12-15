from pathlib import Path
import numpy as np,re,struct,csv,datetime as dt
from scipy.interpolate import RegularGridInterpolator as Grid,LinearNDInterpolator as Tri
from scipy.integrate import solve_ivp
from scipy.io import netcdf_file
from pyproj import Geod
G=Geod(ellps='WGS84')
zero=dt.datetime(2014,3,8)
P=np.array([92.2495901109383,-35.5550457266654])
root=Path('../../flapnative')
raw=Path('../raw')
def decode(path,types):
    b=path.read_bytes().split(b'Data:\n',1)[1]; j=0; out=[]
    for k in types:
        n,m=struct.unpack_from('>ii',b,j);assert m==n and n>0
        a=np.frombuffer(b,'>'+k,n,j+8);j+=8+a.nbytes
        out.append(a.astype(float))
    assert j==len(b)
    return out
def model(kind):
    ix=(zero-dt.datetime(1979,1,1)).days
    if kind=='H':
        a,t,y,x=decode(raw/'hy2',['i4','f8','f8','f8'])
        t=t-(zero-dt.datetime(2000,1,1)).days*24
        z=np.load(root/'src/velocity.npz')
        flow=Grid((z['t'],z['y'],z['x']),z['uv'].transpose(1,2,3,0)/1000)
        assert np.all(np.isin(z['t'],t))
        a=a/1000
    else:
        a,t,y,x=decode(raw/'bran',['f4','f8','f8','f8']);t=(t-ix)*24
        assert np.array_equal(t,np.arange(31)*24-156)
        velocity=[]
        for q in 'uv':
            v,b,depth,lat,lon=decode(root/'validated'/(q+'201403'),['i4','f8','f8','f8','f8'])
            assert np.array_equal((b-ix)*24,t) and depth[0]==2.5
            velocity.append(v.reshape((len(t),len(lat),len(lon)))[:,80:181,540:701]*.0003051851)
        velocity=np.stack(velocity,axis=-1)
        assert abs(velocity).max()<3
        flow=Grid((t,lat[80:181],lon[540:701]),velocity)
    assert -5<a.min() and a.max()<5 and t[0]<0 and t[-1]>364
    elev=Grid((t,y,x),a.reshape((len(t),len(y),len(x))))
    return elev,flow
def winds():
    records=[]
    for k in ('uwnd','vwnd'):
        s=(root/'src'/(k+'.txt')).read_text()
        t,y,x=[np.fromstring(row,sep=',') for row in re.findall(r'\.(?:time|lat|lon)\[\d+\]\n([^\n]+)',s)]
        values=[np.fromstring(row,sep=',') for row in re.findall(r'^\[\d+\]\[\d+\], (.+)$',s,re.M)]
        records.append(np.array(values).reshape(len(t),len(y),len(x)))
    return Grid((t-1877472,y,x),np.stack(records,axis=-1))
def track(flow,wind):
    def motion(t,p):
        x,y=p
        east,north=flow([t,y,x])[0]+.012*wind([t,y,x])[0]
        phi=np.deg2rad(y)
        e2=.00669437999014;R=6378137;K=1-e2*np.sin(phi)**2
        return np.rad2deg([east*np.sqrt(K)/(R*np.cos(phi)),north*K**1.5/(R*(1-e2))])*3600
    return solve_ivp(motion,[1/3,364],P,method='DOP853',max_step=1.,rtol=1e-10,atol=1e-10,dense_output=True).sol
def inkm(x,y,ctr):
    lon,lat=np.broadcast_to(np.asarray(ctr).T.reshape(2,-1),(2,len(x)))
    return G.inv(lon,lat,x,y)[2]/1000
def tracks():
    files=[raw/line.split()[0].split('/')[1] for line in Path('requested.txt').read_text().splitlines() if '.nc ' in line]
    data={};samples=[]
    for file in files:
        with netcdf_file(file,'r',mmap=False)as n:
            def val(name):
                v=n.variables[name];r=v.data.astype(float)
                r[r==getattr(v,'_FillValue',np.nan)]=np.nan
                return r*getattr(v,'scale_factor',1.)+getattr(v,'add_offset',0.)
            assert n.filename==file.name.encode() and n.variables['time'].units.startswith(b'seconds since 1985-01-01')
            t=(val('time')-(zero-dt.datetime(1985,1,1)).total_seconds())/3600
            x,y,z,fg=map(val,['lon','lat','ssha','flags'])
            assert np.nanmax(abs(y))<=90 and np.nanmax(abs(y))>=60
            m=(x>83)&(x<101)&(y>-41)&(y<-29)
            if file.name.startswith('c2'):
                mdt=val('mdt_cnescls22')
                samples.extend(np.stack((x[m],y[m],mdt[m]),axis=1))
            corr=val('mss_dtu21')-val('geoid_egm2008')
            valid=m&(t>=1/3)&(t<=364)&(fg==0)&(abs(z)<1)
            if valid.any():data[file.stem]=(t[valid],x[valid],y[valid],z[valid],corr[valid])
    samples=np.array(samples);assert np.isfinite(samples).all() and np.all(abs(samples[:,2])<2)
    mdt=Tri(samples[:,:2],samples[:,2])
    return data,mdt
if __name__=='__main__':
    info,m=tracks();print(len(info))
    for k in 'HB':
        g,f=model(k);s=track(f,winds())
        print(k,s(364),g([0,P[1],P[0]]),f([0,P[1],P[0]]))
