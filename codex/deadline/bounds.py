"""Conditional speed/distance check if impact preceded missing IFE message."""
import sys
sys.path.insert(0,'../timing')
from timing import Case,replace,sites,nearest,save,pair
q=Case()
names={'north':'A','north2':'B','west':'W','southeast':'SE'}
time_left=21*60+6-(19*60+37.443)
def main():
 rows=[]
 for name,point in dict(sites,C=(92.62271,-34.78569)).items():
  for alt in [5000,10000,11500]:
   for track in [135,180,225]:
    case=replace(q,h=alt,track=track)
    hh=pair(point[1],case)[3]
    for z in [-1.,0.,1.]:
     nm,_=nearest(point,case,z,True)
     needed=abs(nm)*3600/time_left
     height_ft=hh/.3048
     descent=height_ft*60/time_left
     rows.append([names.get(name,name),alt,track,z,nm,time_left,needed,descent,abs(nm)-500*time_left/3600])
     if alt==10000 and track==180:print(rows[-1][0],z,'nm',round(nm,3),'speed',round(needed,1),'fpm',round(descent))
 save('minimum','site altitude_m track_deg timing_z signed_nm available_s min_avg_ground_kt min_avg_sink_fpm shortfall_at500kt_nm',rows)
if __name__=='__main__':main()
