"""Independent 100-m pixel ranking for the largest Jan 14 estimate."""
import csv
import numpy as np
from scipy.spatial import cKDTree
from survey import positions,xy
from datetime import timedelta
rows=list(csv.DictReader(open('moments.csv')))
assert len(rows)==54
peak=max(rows,key=lambda r:float(r['jan14_new_km2']))
assert (peak['mask'],peak['start_day_0_is_Dec31'],peak['utc_plus_h'])==('hourly','6','8')
fixes=[((t+timedelta(hours=8)).strftime('%Y-%m-%d'),xy(x,y)) for phase,t,x,y in positions() if phase==3]
def index(start,end):
    return cKDTree([p for t,p in fixes if f'2026-01-{start:02d}'<=t<=f'2026-01-{end:02d}'])
trees=index(6,15),index(6,13),index(14,14)
def pixels(tree,limits):
    l,b,h,t=limits
    x=np.arange(l,h,.1)+.05
    y=np.arange(b,t,.1)+.05
    return np.concatenate([tree.query(np.reshape(np.stack(np.meshgrid(x,a),axis=-1),(-1,2)))[0] for a in np.array_split(y,20)])
def limits(tree):
    return (*np.floor(tree.mins-14),*np.ceil(tree.maxes+14))
# Rank exactly 723,640 0.01-km2 pixels by minimum distance to a fix.
dist=pixels(trees[0],limits(trees[0]))
r=float(np.partition(dist,723639)[723639])
assert r<14
ext=limits(trees[2])
increment=np.count_nonzero((pixels(trees[2],ext)<=r)&(pixels(trees[1],ext)>r))/100
assert abs(r-float(peak['r_km']))<.02 and abs(increment-float(peak['jan14_new_km2']))<2
print('grid %.4f km and %.2f km2'%(r,increment))
