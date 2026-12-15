"""Direct forward-clock RK4 checks of frozen backward fits. Requires NumPy and pyproj."""
import numpy as np, math, csv, datetime as dt
from pathlib import Path
from pyproj import Geod
g=Geod(ellps='WGS84')
A=6378137.; E=1-(1-1/298.257223563)**2; C=299792458.
def read(name):
    with open(name+'.csv') as f:return list(csv.DictReader(f))
def save(name,rows):
    with open(name+'.csv','w') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n'); w.writeheader()
        for r in rows:w.writerow({k:('%.8f'%v if isinstance(v,(float,np.floating)) else v) for k,v in r.items()})
def weather():
    # Packed as product, level, time, lat, lon, variable
    out=np.full((2,2,3,27,21,3),np.nan)
    for r in range(2):
        for v,k in enumerate(['air','uwnd','vwnd']):
            s=Path('R%d_%s.txt'%(r+1,k)).read_text()
            for l,line in enumerate(s.splitlines()):
                if line.startswith('['):
                    idx,data=line.split(',',1)
                    h,p,y=map(int,idx[1:-1].split(']['))
                    out[r,p,h,y,:,v]=np.fromstring(data,sep=',')
            for a,axis in [('time',[1877466,1877472,1877478]),('level',[250,200]),('lat',np.arange(20,-46,-2.5)),('lon',np.arange(65,116,2.5))]:
                text=s.split(k+'.'+a+'[')[1].splitlines()[1]
                assert np.array_equal(axis,np.fromstring(text,sep=','))
    assert dt.datetime(1800,1,1)+dt.timedelta(hours=1877466)==dt.datetime(2014,3,7,18)
    assert np.isfinite(out).all() and np.min(out[...,0])>180
    return out
data=weather()
radar=(96.3423,6.577)
# Forward time in seconds after 19 UTC on March 7.
events=[2462.906,6064.904,9686.905,13281.906]
links=[-1202,*events,15240,18659.928]
afc=[8,-1,-1,-18,-29,-33,-38]
satref=np.array([-2100,2400,6000,9600,13200,18600,19200])
satpos=1000*np.array([[18136.7,38071.8,1148.5],[18145.1,38067,1206.3],[18152.1,38064,1159.7],[18159.5,38061.3,1033.8],
 [18167.2,38058.3,837.2],[18177.5,38051.7,440],[18178.4,38050.8,390.5]])
satvel=np.array([[1.88,-1.17,26.90],[1.89,-.92,-1.48],[2,-.77,-24.22],[2.12,-.76,-45.31],[2.11,-.96,-63.31],[1.6,-1.51,-81.88],[1.5,-1.58,-83.21]])
def sat(t):
    i=np.searchsorted(satref,t)-1;assert 0<=i<len(satref)-1
    h=satref[i+1]-satref[i];u=(t-satref[i])/h
    return (1-u)**2*((1+2*u)*satpos[i]+u*h*satvel[i])+u*u*((3-2*u)*satpos[i+1]+(u-1)*h*satvel[i+1])
perth=np.array([-2368800.,4881100.,-3342000.])
nominal=42164000*np.array([math.cos(math.radians(64.5)),math.sin(math.radians(64.5)),0])
def length(v):return np.linalg.norm(v,axis=-1)
def ecef(x,y,h=0):
    a,b=np.radians([x,y]);n=A/np.sqrt(1-E*np.sin(b)**2)
    return np.stack([(n+h)*np.cos(a)*np.cos(b),(n+h)*np.sin(a)*np.cos(b),(n*(1-E)+h)*np.sin(b)],axis=-1)
def vel(x,y,e,n):
    a,b=np.radians([x,y])
    return np.stack([-e*np.sin(a)-n*np.cos(a)*np.sin(b),e*np.cos(a)-n*np.sin(a)*np.sin(b),n*np.cos(b)],axis=-1)
def bto(t,x,y,h):
    r=sat(t)
    return (length(r-perth)+length(r-ecef(x,y,h)))*2.e6/C-495679
def bfo(t,x,y,h,e,n,af):
    # Derive range rates via finite differencing, independent of the project's Doppler implementation.
    obs=ecef(x,y,h);ground=ecef(x,y);v=vel(x,y,e,n)
    def ranges(s):
        r=sat(t+s)
        return length(r-obs-s*v)-length(nominal-ground-s*v),length(r-perth)
    step=.1
    (a,b),(c,d)=ranges(step),ranges(-step)
    return 150+af-(1646652500*(a-c)+3615152500*(b-d))/(2*step*C)
def replay():
    cases=[[94.4,7.5,200,800,91],[93.7,0,186,800,108],[92.9,-7.5,182,829,143],[92.7,-15,180,829,170],
           [92.9,-22.5,179,829,203],[93,-26.6,179,829,222],[93,-33.7,180,829,252]]
    values=[]
    for (x,y,b,kph,target),t,f in zip(cases,links,afc):
        z=bfo(t,x,y,10000,kph/3.6*np.sin(np.radians(b)),kph/3.6*np.cos(np.radians(b)),f)
        values.append(dict(t=t,reference_Hz=target,replay_Hz=z,diff_Hz=z-target))
    print('Table 9 differences',[round(float(r['diff_Hz']),3) for r in values])
    save('reference',values)
def flight(rows,dtmax=10):
    starts={r['name']:r for r in read('starts')}
    field=lambda k:np.array([float(starts[r['site']][k]) for r in rows])
    xt,yt,h,k=map(field,['x','y','h','kt'])
    mode=np.array([r['mode'] for r in rows])
    angle=np.radians([float(r['angle'] if 'angle' in r else r['course']) for r in rows])
    speed=np.array([float(r['rate'] if 'rate' in r else r['kt_M'] if 'kt_M' in r else r['kt_or_M']) for r in rows])
    span=np.array([float(r.get('transition_s','900')) for r in rows])
    i=np.array([int(r['product']=='R2') for r in rows]); j=np.array([int(r['level']=='200') for r in rows])
    def evaluate(t,p,want=False):
        x,y=p
        bl=(t+3600)/21600
        l=int(bl);a=bl-l
        r=(20-y)/2.5;s=(x-65)/2.5
        yy=r.astype(int);xx=s.astype(int)
        assert min(yy)>=0 and max(yy)<26 and min(xx)>=0 and max(xx)<20
        b=(r-yy)[:,None];c=(s-xx)[:,None]
        def at(T):
            return (1-b)*((1-c)*data[i,j,T,yy,xx]+c*data[i,j,T,yy,xx+1])+b*((1-c)*data[i,j,T,yy+1,xx]+c*data[i,j,T,yy+1,xx+1])
        temp,u,v=((1-a)*at(l)+a*at(l+1)).T
        z=np.sin(angle);q=np.cos(angle)
        speed_air=np.sqrt(401.87*temp)*speed
        side=q*u-z*v
        # Remove crosswind for track holds by pointing into it.
        heading=angle-np.where(mode=='track',np.arcsin(side/speed_air),0)
        e=np.where(mode=='ground',z*speed*1852/3600,u+speed_air*np.sin(heading))
        n=np.where(mode=='ground',q*speed*1852/3600,v+speed_air*np.cos(heading))
        ratio=np.clip((18659.928-t)/span,0,1)
        s=ratio**2*(3-2*ratio)
        e=e*s;n=n*s-(1-s)*k*1852/3600
        if want:return e,n
        lat=np.radians(y)
        g=1-E*np.sin(lat)**2
        return np.degrees([e/((A/np.sqrt(g)+h)*np.cos(lat)), n/(A*(1-E)*g**-1.5+h)])
    t=18659.928; p=np.array([xt,yt]);records={}
    c6=read('c6');calls=[15240+float(r['sec_since_231400']) for r in c6]
    wanted=[-1260,-1202,-1200,*events,*calls]
    for target in sorted(wanted,reverse=True):
        count=max(1,math.ceil((t-target)/dtmax));dt=(target-t)/count
        for l in range(count):
            a=evaluate(t,p)
            b=evaluate(t+dt/2,p+a*dt/2)
            c=evaluate(t+dt/2,p+b*dt/2)
            d=evaluate(t+dt,p+c*dt)
            p=p+dt*(a+2*b+2*c+d)/6
            t+=dt
        assert abs(t-target)<1e-6;t=target
        records[t]=(*p,h,*evaluate(t,p,True))
    u=np.array([bto(t,*records[t][:3])-z for t,z in zip(events,[11500,11740,12780,14540])])
    v=np.array([bfo(t,*records[t],f)-z for t,f,z in zip(events,afc[1:5],[111,141,168,204])])
    call=np.mean([bfo(t,*records[t],-33)-float(r['Hz']) for t,r in zip(calls,c6)],axis=0)
    dist=lambda x,y:g.inv(*radar,x,y)[2]/1852
    results=[];bounds=[]
    for l,r in enumerate(rows):
        def location(t):return [a[l] for a in records[t]]
        x,y,alt,e,n=location(-1202)
        rms=np.sqrt(np.mean(u[:,l]**2));peak=np.max(abs(v[:,l]))
        prim=dict(group=r['group'],site=r['site'],mode=r['mode'],product=r['product'],level=r['level'],
                  transition=span[l],cap_kt=r.get('speed',''),timing_RMS_us=rms,peak_BFO_Hz=peak,call23_Hz=call[l],
                  timing_delta_us=rms-float(r.get('timing_rms',r.get('rms'))),
                  peak_delta_Hz=peak-float(r.get('freq_max',r.get('freq',r.get('freq_peak')))),
                  call_delta_Hz=call[l]-float(r.get('call23',r.get('call_bias'))))
        if r['group']=='original':
            expected=next(t for t in read('radar') if all(t[k]==r[k] for k in ('site','mode','product','level')))
            nm=dist(*location(-1260)[:2]);nm40=dist(*location(-1200)[:2])
            prim.update(reach_delta_m=1852*(nm-float(expected['nm1839'])),min39_kt=nm*3600/1008,
                        min40_kt=nm40*3600/1068,margin40_kt=(nm40-10)*3600/1068)
        if r['group']=='constrained':
            nm=dist(*location(-1200)[:2]);prim['reach_delta_m']=1852*(nm-float(r['min_nm']))
        if r['group']=='refined':
            x0,y0=float(r['x28']),float(r['y28']);cap=float(r['speed']);margin=float(r['radius'])
            d1=dist(x0,y0);d2=g.inv(x0,y0,x,y)[2]/1852;time=703.096
            chord=ecef(x,y)-ecef(x0,y0);tangent=vel(x,y,e,n)
            theta=math.acos(chord@tangent/(length(chord)*length(tangent)))
            b=dict(site=r['site'],mode=r['mode'],product=r['product'],level=r['level'],speed=cap,margin=margin,
                   first_slack_nm=margin+cap*362.904/3600-d1,second_slack_nm=cap*time/3600-d2,
                   BTO28_us=bto(-1905.096,x0,y0,alt)-12480,delta28_us=bto(-1905.096,x0,y0,alt)-12480-float(r['err28']),
                   call39_Hz=bfo(-1202,x,y,alt,e,n,8)-88,delta39_Hz=bfo(-1202,x,y,alt,e,n,8)-88-float(r['call39']),
                   angle_deg=np.degrees(theta),chord_nm=length(chord)/1852,course39_deg=np.degrees(math.atan2(e,n))%360)
            for omega in [3,1,.5]:
                lost=(theta-math.sin(min(theta,math.pi/2)))/math.radians(omega)
                assert theta/math.radians(omega)<time
                b['slack_'+str(omega)+'_nm']=cap*(time-lost)/3600-b['chord_nm']
                b['min_'+str(omega)+'_kt']=b['chord_nm']*3600/(time-lost)
            bounds.append(b)
            prim['reach_delta_m']=1852*(d2-float(r['leg2']))
        for k0 in ('min39_kt','min40_kt','margin40_kt'):prim.setdefault(k0,'')
        results.append(prim)
    save('replay',results);save('turns',bounds)
    for name in ('original','constrained','refined'):
        print(name,'max abs differences',
          *[round(max(abs(r[k]) for r in results if r['group']==name),7) for k in ('timing_delta_us','peak_delta_Hz','call_delta_Hz','reach_delta_m')])
    print('18:28 and 18:39 checks',*[max(abs(b[k]) for b in bounds) for k in ('delta28_us','delta39_Hz')])
if __name__=='__main__':
    replay()
    rows=[dict(**r,group=g) for f,g in [('results','original'),('constrained','constrained'),('refined','refined')] for r in read(f)]
    flight(rows)
