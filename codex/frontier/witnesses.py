"""Seek counterexamples to a geographic exclusion with constant horizontal speed."""
from earliest import *
from gaps import tr
from math import radians,sin,cos
from scipy.optimize import least_squares
def delta(head,rate,hold,T,kt):
    b=radians(head)
    w=radians(rate)
    u=b+w*hold
    speed=kt*1852/3600
    return speed*np.array([(cos(b)-cos(u))/w+(T-hold)*sin(u),(sin(u)-sin(b))/w+(T-hold)*cos(u)])
def example(q,z,site,rate,T):
    end=np.array(tr.transform(*site))
    def error(x):
        y,hold=x
        ll=pair(y,q,z)[1:3]
        return np.array(tr.transform(*ll))+delta(q.track,rate,hold,T,q.kt)-end
    hit=least_squares(error,[site[1],24],bounds=([site[1]-.5,0],[site[1]+.5,T]),xtol=1e-12)
    y,d=hit.x
    xx,yy,hh=pair(y,q,z)[1:4]
    # Independent direct geodesic integration, with true compass heading in lieu of grid north.
    x2,y2=xx,yy
    for dt,begin,final in [(d,q.track,q.track+d*rate),(T-d,q.track+d*rate,q.track+d*rate)]:
        for j in range(500):
            x2,y2,_=geo.fwd(x2,y2,begin+(final-begin)*(j+.5)/500,q.kt*1852*dt/3600/500)
    return [q.h,q.track,z,rate,T,q.kt,y,xx,yy,hh,d,q.track+d*rate,np.linalg.norm(error(hit.x)),geo.inv(*site,x2,y2)[2],hh/.3048*60/T]
def main():
    rows=[]
    for key,site in [('A',(92.69278,-34.81045)),('B',(92.70389,-34.81773))]:
        for h in [10000,5000]:
            for head in [180,225]:
                for z in [0,-1,-2]:
                    for rate in [1,2,3,4]:
                        row=example(replace(Case(),h=h,track=head),z,site,rate,88)
                        rows.append([key,*row])
                        if row[-3]<.01 and z==-1:print(key,np.round(row,4))
    save('paths','site alt_m heading z rate_dps T kt initial_lat second_lon second_lat second_alt_m turn_s rollout_deg miss_m geodesic_miss_m mean_descent_fpm',rows)
if __name__=='__main__':main()
