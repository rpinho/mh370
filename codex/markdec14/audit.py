from geometry import *
from pypdf import PdfReader
from scipy.interpolate import RegularGridInterpolator
def controls(t,p,c):
    i,a,b,u,v,h,s,ok=c
    # Hold out both bracketing observations and fit v and u separately
    for name,idx in [('all',np.arange(a,b+1)),('bracket excluded',np.array([k for k in range(a,b+1) if k not in (i,i+1)]))]:
        rate,intercept=np.polyfit(t[idx]-u,p[idx],1)
        tau=-intercept[0]/rate[0]
        crossing=(tau*rate[1]+intercept[1])*1852
        residual=p[idx]-((t[idx]-u)[:,None]*rate+intercept)
        print(name,'knots',round(float(np.linalg.norm(rate)),4),'course',round(float((44.5+np.rad2deg(np.arctan2(rate[1],rate[0])))%360),4),'stamp',stamp(u+tau),'across m',round(float(crossing),2),'max residual m along/across',np.max(abs(residual),axis=0).__mul__(1852).round(1))
    rng=np.random.default_rng(11882)
    # Shift only across the inferred lane, over one 1600m period; all along-lane locations match axis.
    shift=rng.uniform(-800,800,4096)
    print('arbitrary lane phase within observed, 50 and 150 m', [int(np.sum(abs(shift-1852*v)<=r)) for r in (abs(v*1852),50,150)])
    tilt=rng.uniform(-90,90,4096)
    err=abs((h-44.5+90)%180-90)
    print('uniform angle within observed and 10 deg',int((abs(tilt)<=err).sum()),int((abs(tilt)<=10).sum()))
    print('angles within 1 degree of lane hitting observed or better',int((abs(tilt/90)<=err).sum()))
    # Fixed normal separation using well-supported crossing, cross-checked with spherical segment.
    for r in (0,50,100,150,300,500,750):
        zz=1852*v+np.array([-r,r])
        print('transverse excursion m',r,'inside approx 150m half-band',list(map(bool,abs(zz)<=150)),'both centroid ranges at most m',round(float(np.max(abs(xy(centers)[:,1,None]*1852-zz))),2))
    for lay in (0,2,4,6,7,8,9,10):
        sta=-lay/1.852
        when=np.interp(sta,p[a:b+1,0][::-1],t[a:b+1][::-1])
        print('assumed along-track lag km',lay,'crossing UTC',stamp(when),'lag min',round(float((when-u)*60),2))
    print('time to traverse 911–920 m in min',np.round(np.array([911.,920.])/1852/s*60,2))
def depth():
    raw=(root/'marknav/src/eto.dods').read_bytes().split(b'Data:\n')[1]
    n=1501*2641
    z=np.frombuffer(raw,dtype='>f4',offset=8,count=n).reshape(1501,2641)
    la=np.frombuffer(raw,dtype='>f8',offset=16+n*4,count=1501)
    lo=np.frombuffer(raw,dtype='>f8',offset=24+n*4+1501*8,count=2641)
    assert la.min()<origin[1]<la.max() and lo.min()<origin[0]<lo.max()
    data=RegularGridInterpolator((la,lo),z)
    bottom=abs(float(data(origin[::-1])[0]))
    print('ETOPO1 m below sea level at midpoint',round(bottom,1))
    for L in (8,9):
        print('illustrative cable km, straight max horizontal if sensor at bottom, km',L,round(np.sqrt(L**2-(bottom/1000)**2),3))
def evidence():
    doc=PdfReader(root/'flaparcsource/src/raw/operational.pdf')
    for k,terms in [(64,['8,000 m','9,000 m','catenary']),(65,['currents','50 m']),(68,['1.8 knots','2,000 m','nadir']),(221,['04 December 2014','30 December 2014'])]:
        text=' '.join(doc.pages[k-1].extract_text().split())
        assert all(item in text for item in terms)
        print('ATSB page',k,'tokens verified',terms)
    import re
    dates=[]
    for k,page in enumerate(doc.pages,1):
        text=' '.join(page.extract_text().split())
        if re.search(r'\b(?:19|20|21)\s+(?:Dec(?:ember)?|12)[, ]+2014\b|\b2014-12-(?:19|20|21)\b',text,re.I):dates.append(k)
    print('pages explicitly dated 19–21 December 2014',dates)
if __name__=='__main__':
    verify()
    print('pair centers m in NE,SE frame',np.round(xy(centers)*1852,2))
    dec,store=analyze('2014-12')
    _,nov=analyze('2014-11')
    _,jan=analyze('2015-01')
    passes=[(u,c,tr,p) for u,g,c,tr,p in store if g==2.5 and valid(c)]
    assert len(passes)==2
    _,c,tr,p=min(passes,key=lambda row:abs(row[1][4]))
    print('common trajectory for all December candidates',all(t is tr for u,g,cross,t,pp in store))
    controls(tr[:,0],p,c)
    i,a,b,u,v,h,s,ok=c
    print('bracket reports course/speed',tr[i:i+2,3:])
    azi,_,dist=geo.inv(*tr[i,1:3],*tr[i+1,1:3])
    ha,_,sa=geo.inv(*tr[i,1:3],*origin)
    print('independent WGS84 bearing, speed, perpendicular m',round(azi%360,3),round(dist/1852/(tr[i+1,0]-tr[i,0]),3),round(sa*abs(np.sin(np.deg2rad(ha-azi))),3))
    print('seven point reported course/speed ranges',np.round([tr[a:b+1,3:].min(axis=0),tr[a:b+1,3:].max(axis=0)],2))
    assert abs(abs(v*1852)-sa*abs(np.sin(np.deg2rad(ha-azi))))<1
    offsets=np.array([cross[4]*1852 for uu,g,cross,tt,pp in sorted(nov+store,key=lambda z:z[0]) if g==2.5 and 1<=cross[6]<=6])
    print('nearby November–December offsets m conditional long gaps',offsets.round(1),'spacings',np.diff(offsets).round(1))
    print('apparent 20 Dec aligned residuals m',np.round((p[a:b+1,1]-v-(p[a:b+1,0]*np.tan(np.deg2rad(h-44.5))))*1852,2))
    depth()
    evidence()
