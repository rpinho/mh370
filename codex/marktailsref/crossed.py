from paired import *

def relocate(draw,site,still=False,dt=0.5):
    a,k=draw
    k=k.copy()
    lat,lon,deg,profile=site
    mach=a[2]/k['wind'].atmo_at(a[1])[3]
    if still:
        profile=WindProfile.still_air()
    k.update(chi0_rad=math.radians(deg),arc_normal_rad=math.radians(deg),wind=profile,dt_s=dt)
    return (a[0],a[1],mach*profile.atmo_at(a[1])[3]),k

if __name__=='__main__':
    ds=load_ncep_profiles()
    sites=[(lat,lon,deg,ncep_profile_at(ds,lat,lon)) for lat,lon,deg in recipe.ARC_CORRIDOR]
    independent=inputs(129781,100)
    save('crossed.csv',[(i,relocate(d,s),sign,False) for i,d in enumerate(independent)
        for s in sites for sign in (1,-1)])
    save('still.csv',[(i,relocate(d,s,True),sign,False) for i,d in enumerate(independent[:6])
        for s in sites for sign in (1,-1)])
    save('refined.csv',[(i,(a,dict(k,dt_s=.25)),sign,False) for i,(a,k) in enumerate(inputs()) if i%5==0
        for sign in (1,-1)])
