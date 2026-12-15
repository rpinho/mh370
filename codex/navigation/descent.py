"""Necessary timing condition for each lead under an explicit post-logon descent scenario."""
import csv
from navigation import cross,save
with open('points.csv') as f:
    pts=[(float(p['lon']),float(p['lat'])) for p in csv.DictReader(f)]
rows=[]
for lon,lat in pts:
    for altitude in [5000,8000,10000,11000,12000]:
        for err in [-60,0,60]:
            d=abs(cross(lon,lat,altitude,err))/1.852
            for kts in [450,500,550]:
                # first eight seconds included at zero net vertical loss to favor larger reach
                h=altitude/0.3048
                min_minutes=d/kts*60
                assert min_minutes>8/60
                reach=(8/60+h/14600)*kts/60
                limit=h/(min_minutes-8/60)
                rows.append([lon,lat,altitude,err,kts,d,reach,limit,reach>=d])
                if err==0 and altitude==10000 and kts==500:print(lon,lat,'min nm',round(d,2),'scenario reach nm',round(reach,2),'max mean descent fpm',round(limit))
save('descent','lon lat h_m offset_us speed_kt distance_nm reach_nm max_mean_sink_fpm within_reach',rows)
