"""Conditional terminal witnesses and controls. All times relative to first burst."""
from history import pre,previous,walk,follow,satpath,PREV
from glide import *
from dataclasses import asdict
from scipy.integrate import cumulative_trapezoid
import json
def residual(q,site,r,step=.5):
    a,b=follow(*site,r,step=step)
    measurements=np.array([bto(*a,q.h,0),bto(*b,r.sol(DELTA)[0],DELTA)])
    w=1/np.square([63.,43.])
    diff=measurements-[18400,18380]
    return a,b,measurements,(w@diff)/m.sqrt(w.sum())

def frequency(q,r,a,b):
    out=[]
    for t,(x,y),drift,target in zip((0,DELTA),(a,b),(q.drift1,q.drift2),(182,-2)):
        h,v,azi=r.sol(t)[:3]
        g=epochs(q,calibrate(q))(t)[0]
        vx=q.east+v*m.cos(g)*m.sin(azi)
        vy=q.north+v*m.cos(g)*m.cos(azi)
        vz=-v*m.sin(g)
        pos=satpath(t-30.584)
        vel=satpath(t-30.584,nu=1)
        xyz=np.asarray(XYZ.transform(x,y,h))
        gr=np.asarray(XYZ.transform(x,y,0))
        U=np.array([m.cos(x*D)*m.cos(y*D),m.sin(x*D)*m.cos(y*D),m.sin(y*D)])
        E=np.array([-m.sin(x*D),m.cos(x*D),0])
        N=np.cross(U,E)
        speed=vx*E+vy*N
        ideal=42164000*np.array([m.cos(64.5*D),m.sin(64.5*D),0])
        unit=lambda a:a/np.linalg.norm(a)
        level=150-38+(1646652500*(unit(pos-xyz)@(speed-vel)-unit(ideal-gr)@speed)
                 -3615152500*(unit(pos-PERTH)@vel))/299792458.
        factor=(unit(pos-xyz)@U)*1646652500/299792458.
        pred=level+factor*vz+drift
        out.append((level,factor*FPM*100,pred,pred-target))
    return out

def fit(q,name,bracket=(0,77),z=0,step=4):
    def loss(hold):return residual(q,SITES[name],simulate(q,hold,step))[-1]-z
    if loss(bracket[0])*loss(bracket[1])>0:return None
    return brentq(loss,*bracket,xtol=2e-5)

def summarize(q,name,hold,step=1):
    r=simulate(q,hold,step)
    d=trace(q,hold,r,.2)
    a,b,obs,z=residual(q,SITES[name],r)
    f=frequency(q,r,a,b)
    roll_max=abs(q.turn)*m.pi/(2*q.roll)
    summary=dict(site=name,hold_s=hold,first_lon=a[0],first_lat=a[1],second_lon=b[0],second_lat=b[1],
     first_us=obs[0],second_us=obs[1],weighted_z=z,first_Hz=f[0][2],second_Hz=f[1][2],
     t_impact_s=r.t[-1],final_heading_deg=d[-1,3],max_KCAS=d[:,12].max(),max_M=d[:,11].max(),
     min_n=d[:,9].min(),max_n=d[:,9].max(),max_CL=d[:,10].max(),max_turn_rate_deg_s=np.abs(d[:,8]).max(),
     max_roll_deg_s=roll_max,max_energy_err_J_kg=np.abs(d[:,13]).max(),max_sink_fpm=d[:,6].max(),
     dist1_nm=GEO.inv(*a,*SITES[name])[2]/1852,dist2_nm=GEO.inv(*b,*SITES[name])[2]/1852,
     max_tas_kt=d[:,2].max(),min_tas_kt=d[:,2].min(),max_slope_deg=d[:,14].max())
    summary['screen']=bool(summary['max_KCAS']<330 and summary['max_M']<.85 and summary['min_n']>.1 and
        summary['max_n']<2 and summary['max_CL']<1.2 and roll_max<6 and abs(q.turn)<=45 and
        max(abs(v[-1]) for v in f)<13 and abs(z)<1.001 and np.all(np.abs(obs-[18400,18380])<=[63,43]))
    return summary,r,d

def csvout(path,rows):
    with open(path,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def export(q,name,r,d,hold,deg=3.7):
    # Build a full geographic history from 00:10:59.928 to the impact. Heading is relative to true north.
    h,v,e,n,u,w,rp,angle=pre(q,deg)
    prior=[]
    for t in np.r_[np.arange(-PREV,-120,1.),np.arange(-120,0,.2)]:
        if t<-120:
            e0,n0=e+(t+PREV)*u,n+(t+PREV)*w
            h0,v0=h,v
        else:
            h0,v0,e0,n0=rp.sol(t)
        g,dg=angle(t)
        load,cl,drag=aero(q,h0,v0,g,dg,0)
        p,rho,a=atmos(h0)
        M=v0/a
        qc=p*((1+.2*M*M)**3.5-1)
        cas=340.294*m.sqrt(5*((1+qc/101325)**(2/7)-1))/K
        prior.append([t,h0,v0/K,q.heading,e0,n0,v0*m.sin(g)/FPM,0,0,load,cl,M,cas,0,g/D,drag])
    path=np.vstack([prior,d])
    x,y=SITES[name]
    xx,yy=walk(x,y,path[::-1,4],path[::-1,5],path[::-1,1],True)
    table=np.column_stack([path[:,0],xx[::-1],yy[::-1],path[:,1:4],path[:,6:13],path[:,14:]])
    np.savetxt('path_'+name+'.csv',table,fmt='%.9f',delimiter=',',
        header='seconds,lon,lat,h_m,TAS_kt,heading_deg,sink_fpm,bank_deg,heading_rate_deg_s,load_g,CL,Mach,KCAS,gamma_down_deg,drag_weight',comments='')
    return table

def run():
    q=Model()
    print('q',q,'sinks fpm',np.array(q.sinks())/FPM)
    rows=[]
    for name in SITES:
        hold=fit(q,name)
        if hold is None:
            print('no bracket',name)
            continue
        s,r,d=summarize(q,name,hold)
        a,b,obs,z=residual(q,SITES[name],r)
        prev=previous(q,*a,3.7)
        f=frequency(q,r,a,b)
        path=export(q,name,r,d,hold)
        s.update(previous_lon=prev[0],previous_lat=prev[1],previous_h_m=prev[2],previous_TAS_kt=prev[3],previous_BTO_us=prev[4],previous_BFO_Hz=prev[5],previous_M=prev[6])
        print(name,'hold, initial pos, duration, range, z, last two Hz',np.round([hold,*a,r.t[-1],s['dist1_nm'],z,f[0][2],f[1][2]],4))
        print('prev',np.round(prev,4),'maxM KCAS',path[:,11:13].max(axis=0),'energy err',s['max_energy_err_J_kg'])
        s['all_three']=bool(s['screen'] and abs(prev[4]-18040)<29 and abs(prev[5]-252)<7 and path[:,11].max()<.85 and path[:,12].max()<330)
        rows.append(s)
        csvout('witness.csv',rows)
    Path('parameters.json').write_text(json.dumps(asdict(q),indent=2)+'\n')
if __name__=='__main__':run()
