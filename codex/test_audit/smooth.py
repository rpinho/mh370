"""Independent replay of the later, separate continuous-turn connectors."""
from audit import *
def smooth(rows,offset):
    x0,y0,t0=(95.7581,7.1558,-1914.) if offset else (*radar,-2268.)
    alt=11470.115413384721
    def val(k):return np.array([float(r[k]) for r in rows])
    turn,initial,speed,course,final,duration=[val(k) for k in ('turn_center_after_18','radCourse','radSpeed','track39','kt39','dur')]
    blend=lambda v:np.clip(v,0,1)**2*(3-2*np.clip(v,0,1))
    def rate(t,p):
        hd=np.radians(initial+(course-initial)*blend(.5+(t+3600-turn)/duration))
        v=(speed+(final-speed)*blend((t+1905.096)/703.096))*1852/3600
        b=np.radians(p[1]);r=1-E*np.sin(b)**2
        return np.degrees([np.sin(hd)*v/((A/np.sqrt(r)+alt)*np.cos(b)),np.cos(hd)*v/(A*(1-E)*r**-1.5+alt)])
    t=t0;p=np.tile([[x0],[y0]],(1,len(rows)))
    errors={}
    for next_t,z in [(-2073,12520),(-1976.095,12560),(-1975.595,12520),(-1971.596,12520),(-1914.096,12500),(-1905.096,12480),(-1202,0)]:
        if next_t<t:continue
        n=math.ceil(next_t-t);step=(next_t-t)/n
        for i in range(n):
            a=rate(t,p);b=rate(t+step/2,p+step*a/2);c=rate(t+step/2,p+step*b/2);d=rate(t+step,p+step*c)
            p=p+step*(a+2*b+2*c+d)/6;t+=step
        if z:errors[next_t]=bto(t,*p,alt)-z
    miss=g.inv(*p,val('x39'),val('y39'))[2]
    out=[]
    for i,r in enumerate(rows):
        d=dict(site=r['site'],mode=r['mode'],offset=offset,miss_nm=miss[i]/1852,delta_m=miss[i]-1852*float(r['closure_nm']),
            bto28=errors[-1905.096][i],delta_us=errors[-1905.096][i]-float(r['err28']))
        for t in (-2073,-1976.095,-1975.595,-1971.596,-1914.096):
            d['resid_t'+str(t)]=errors[t][i] if t in errors else ''
        assert abs(d['delta_m'])<1 and abs(d['delta_us'])<.005
        out.append(d)
    return out
if __name__=='__main__':
    joined=smooth(read('smooth_radar'),False)+smooth(read('smooth_offset'),True)
    save('smooth_check',joined)
