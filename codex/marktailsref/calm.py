from crossed import *
if __name__=='__main__':
    ds=load_ncep_profiles()
    sites=[]
    for lat,lon,deg in recipe.ARC_CORRIDOR[::5]:
        wind=ncep_profile_at(ds,lat,lon)
        calm=WindProfile(wind.h,0*wind.u,0*wind.v,wind.t,wind.p)
        sites.append((lat,lon,deg,calm))
    save('calm.csv',[(i,relocate(d,s),sign,False) for i,d in enumerate(inputs(129781,100))
        for s in sites for sign in (1,-1)])
