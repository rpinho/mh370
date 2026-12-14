from geom import *
from pathlib import Path
from datetime import datetime
import json,zipfile,io,re,xml.etree.ElementTree as ET

Q=93.20250324,-34.56129070
def decode(f):
    s=Path('data/'+f+'.js').read_text()
    return json.loads(s[s.find('{'):s.rfind('}')+1])
def js(f):
    return [(datetime.strptime(t,'%Y-%m-%d %H:%MZ'),(x,y),row[1] if len(row)>=2 else None)
        for t,y,x,*row in next(iter(decode(f)['data'].values()))]
def kml(f):
    if f=='tracking':
        s=Path('data/tracking_MH370-CAPTION.net.kml').read_bytes()
    else:
        z=zipfile.ZipFile('data/'+f+'.zip');s=z.read(z.namelist()[0])
        if s[:2]==b'PK':
            z=zipfile.ZipFile(io.BytesIO(s));s=z.read(z.namelist()[0])
    tree=ET.fromstring(s)
    out=[]
    for p in tree.findall('.//{*}Placemark'):
        t=p.findtext('{*}name')
        q=p.findtext('{*}Point/{*}coordinates')
        if not q:continue
        x,y,*_=q.strip().split(',')
        out.append((datetime.strptime(t[:17],'%Y-%m-%d %H:%MZ'),(float(x),float(y)),t.split('Z')[-1].split('kts')[0]))
    return out

def study(name,L):
    nominal=0.5 if name.startswith('tracking') else 1
    near=min(L,key=lambda r:dist(Q,r[1]))
    wgs=dist(Q,near[1]);sph=min(hav(Q,r[1])for r in L)
    assert min(L,key=lambda r:cross(Q,r[1]))[0]==min(L,key=lambda r: hav(Q,r[1]))[0]
    counts={r:sum(dist(Q,row[1])<=r for row in L)for r in [5,10,20,30,50,100]}
    print(name,len(L),L[0][0],L[-1][0],near,round(wgs,3),round(sph,3),counts)
    segments=[];gaps=[];excess=0
    for (t,a,_),(u,b,_) in zip(L,L[1:]):
        h=(u-t).total_seconds()/3600
        if h!=nominal:
            gaps.append((h,str(t),dist(Q,a),dist(Q,b)));continue
        sp=dist(a,b)/h/1.852
        if sp>20:excess+=1;continue
        segments.append((*between(Q,a,b),t,a,b,sp,h))
    d,r,t,a,b,sp,h=min(segments)
    candidates=[s for s in segments if s[0]<d+1]
    true=min((*minseg(Q,x[3],x[4]),x[2])for x in candidates)
    print('seg WGS84',round(true[0],4),str(true[2]),round(true[1],4),'planar',round(d,4),str(t),round(r,4),'kt',round(sp,2),'gaps',len(gaps),'max',max(gaps,default=None),'over20kt',excess)
    return near
if __name__=='__main__':
    print(tests())
    for f in ['sc1','sc2','sc3','sc4','phase1','phase2','phase3','tracking']:
        a=js(f);near=study(f,a)
        if not f.startswith('sc'):
            b=kml(f);study(f+'kml',b)
            lookup=dict((t,p) for t,p,_ in a);overlap=[dist(lookup[t],p)for t,p,_ in b if t in lookup]
            print('same-time kml/js',len(overlap),'max km',round(max(overlap),3),'mismatch>100m',sum(v>.1 for v in overlap))
    shapes=decode('areas3')['areas']
    for k in ['OI2018','OI2025A','OI2025B']:
        a=shapes[k][2]
        assert wind(Q,a)==ray(Q,a)
        ds=min((between(Q,x,y),x,y,minseg(Q,x,y))for x,y in zip(a,a[1:]+a[:1]))
        print(k,'closed',a[0]==a[-1],'inside',ray(Q,a),ds)
