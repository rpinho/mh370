import math,csv,os,sys
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace
import numpy as np
from geographiclib.geodesic import Geodesic
import src.score_mh370 as recipe
from src.tracked import simulate_3dof as tracked
from src.physics import M_TO_NM,FT_TO_M,WindProfile,ncep_profile_at,load_ncep_profiles
from src.model_a_3dof import simulate_3dof as baseline
regime='rat_only_glide'
SEED=30000+1000*recipe.REGIMES.index(regime)
assert SEED==32000
def inputs(seed=SEED,count=150):
    # Let the original function consume all RNG calls, including unused spiral settings.
    draws=[]
    def grab(*a,**kw):
        draws.append((a,kw))
        return SimpleNamespace(cross_arc_m=0,ground_range_m=0,flight_time_s=0,max_cas_kt=0,
             max_mach=0,max_descent_rate_fpm=0,vmo_mmo_exceeded=False,structural_breakup=False)
    recipe.simulate_3dof=grab
    try: recipe._mc_chunk_model_a((regime,seed,count))
    finally: recipe.simulate_3dof=baseline
    assert len(draws)==count
    return draws
def project(x,y,az):
    return x*np.sin(az)+y*np.cos(az), x*np.cos(az)-y*np.sin(az)
def run(task):
    i,(a,k),sign,reference=task
    k=k.copy()
    k['bank_deg']*=sign
    az=k['arc_normal_rad']
    lat,lon,deg=next(p for p in recipe.ARC_CORRIDOR if math.radians(p[2])==az)
    wind=k['wind']
    m=k['params']
    r=tracked(*a,**k)
    assert r.h_end==0
    if reference:
        ref=baseline(*a,**k)
        assert all(getattr(r,j)==v for j,v in vars(ref).items())
    x,y=r.x_end*M_TO_NM,r.y_end*M_TO_NM
    normal,along=project(x,y,az)
    heading=r.chi_end
    u,v=wind.wind_at(0.)
    speed=r.final_tas_ms*math.cos(r.gamma_end)
    track=math.atan2(speed*math.sin(heading)+u,speed*math.cos(heading)+v)
    endpoint=Geodesic.WGS84.Direct(lat,lon,math.degrees(math.atan2(x,y)),r.ground_range_m)
    return dict(draw=i,lat=lat,lon=lon,az_deg=deg,bank_deg=k['bank_deg'],alt_ft=a[1]/FT_TO_M,
        mach=a[2]/wind.atmo_at(a[1])[3],mass_kg=m.mass_kg,cd0=m.cd0_clean,oswald=m.oswald_e,
        cd_inlet=m.cd_wm_inlet,cd_rat=m.cd_rat_disk,cas_kt=k['target_cas_kt'],time_s=r.flight_time_s,
        east_nm=x,north_nm=y,across_nm=r.cross_arc_m*M_TO_NM,along_sw_nm=along,along_ne_nm=-along,
        range_nm=r.ground_range_m*M_TO_NM,turn_deg=math.degrees(heading-az),
        heading_deg=math.degrees(heading)%360,ground_track_deg=math.degrees(track)%360,
        end_lat=endpoint['lat2'],end_lon=endpoint['lon2'],exceed=int(r.vmo_mmo_exceeded),breakup=int(r.structural_breakup))
def save(path,tasks):
    with ProcessPoolExecutor(max_workers=int(os.getenv('JOBS',5))) as pool, open(path,'w',newline='') as fd:
        for i,row in enumerate(pool.map(run,tasks,chunksize=2)):
            if not i:
                w=csv.DictWriter(fd,row.keys(),lineterminator='\n')
                w.writeheader()
            w.writerow(row)
            if i%10==0:fd.flush()
if __name__=='__main__':
    draws=inputs()
    save('paired.csv',[(i,d,sign,sign==1 and i%10==0) for i,d in enumerate(draws) for sign in (1,-1)])
