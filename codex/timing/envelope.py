"""Upper bound on horizontal progress for illustrative track-rate limits."""
from timing import Case,replace,sites,geo,pair,save,np
def reach(case,z,name,dps=(1,2,3,4,5,6,8,10),step=.001):
    x,y=sites[name]
    # Starts sampled along the second-epoch locus in the first-epoch latitude parameter.
    rows=np.array([pair(lat,case,z)[:4] for lat in np.arange(y-.42,y+.421,step)])
    a,b,d=geo.inv(rows[:,1],rows[:,2],np.full(len(rows),x),np.full(len(rows),y))
    d=d/1852
    t=rows[0,3]/.3048/14600*60.
    assert min(d[0],d[-1])>500*t/3600
    # For any unit axis, integrate the maximum velocity component on that axis.
    # Relaxation permits zero speed whenever projection is negative, and accepts
    # mutually incompatible optimal paths for distinct axes. This is a necessary test.
    axis=np.arange(-180,180,1)
    need=d[:,None]*np.cos(np.radians(a[:,None]-axis))
    turn=np.radians(abs((axis-case.track+180)%360-180))
    result=[]
    for rate in dps:
        omega=np.radians(rate)
        left=np.maximum(0,turn-omega*t)
        projected=(np.sin(np.minimum(turn,np.pi/2))-np.sin(np.minimum(left,np.pi/2)))/omega
        projected+=np.maximum(0,t-turn/omega)
        cap=500*projected/3600.
        assert min(cap)>-1e-6 and max(cap)<=500*t/3600+.0001
        residual=np.max(need-cap,axis=1)
        j=residual.argmin()
        result.append([rate,t,rows[j,1],rows[j,2],d[j],axis[np.argmax(need[j]-cap)],residual[j]])
    return result

base=Case()
rows=[]
for label,q,z in [('base',base,0),('minus',base,-1),('plus',base,1),
    ('southwest',replace(base,track=225),0),('southeast',replace(base,track=135),0),
    ('low',replace(base,h=5000),0),('high',replace(base,h=11500),0),
    ('clock',replace(base,step=7812.5),0)]:
    for name in sites:
        r=reach(q,z,name)
        rows.extend([label,name,z,q.h,q.track,*i] for i in r)
        print(label,name,np.round([i[-1] for i in r],2))
        if label=='base':
            check=reach(q,z,name,step=.00025)
            assert np.max(np.abs(np.array(r)[:,-1]-np.array(check)[:,-1]))<.1
save('envelope','scenario site shift_z h_m initial_track_deg rate_deg_s available_seconds best_start_lon best_start_lat distance_nm limiting_axis_deg min_shortfall_nm',rows)
