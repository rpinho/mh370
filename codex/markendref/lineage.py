from config import *
import csv
import numpy as np
from audit import hav
d=np.load(root/'results/viable_endpoints.npz')
with open('lineage.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('npz_row,model_class,root_id,final_elite_id,arc7_lat,arc7_lon,end_lat,end_lon,chi2_red,fuel_margin_kg,is_searched,dist_to_searched_km,relative_deg,alt_relative_deg,alt_end_lat,alt_end_lon,alt_drift_ok,shift_km'.split(','))
    for c in classes:
        g=np.load(c+'.npz')
        ids=np.flatnonzero(d['model_class']==c)
        assert len(ids)==len(g['f'])
        assert len(np.unique(g['f']))==19
        x=np.c_[d['end_lat'][ids],d['end_lon'][ids]]
        s=hav(x,g['shift'])
        for i,j in enumerate(ids):
            angle=g['p'][i,-1]
            alt=angle-90 if angle>0 else angle+90
            assert -90<=alt<=90 and abs(abs(alt-angle)-90)<1e-10
            assert bool(g['passcut'][i])==(-36.5<=g['shift'][i,0]<=-28)
            w.writerow([j,c,g['f'][i],g['pa'][i],d['arc7_lat'][j],d['arc7_lon'][j],*x[i],d['chi2_red'][j],d['fuel_margin_kg'][j],int(d['is_searched'][j]),d['dist_to_searched_km'][j],angle,alt,*g['shift'][i],int(g['passcut'][i]),s[i]])
