from pathlib import Path
from models import *
from datetime import datetime,timedelta
def read(name):return list(csv.DictReader(open(name+'.csv')))
assert len(kind)==66836 and len(set(day))==18
assert len(Path('RAW').read_text().splitlines())==36
assert (datetime(1993,1,1)+timedelta(seconds=tm[T]-8)).isoformat()=='2014-03-07T18:55:37.341188'
assert sum((kind=='near')&(km<=1)&(day==66))==5
assert sum((kind=='near')&(km<=1)&(day!=66)&(z>=2))==0
assert len(read('revisit'))==18
assert np.all(A[T]==A[qtarget]) and np.all(geo[T]==geo[qtarget])
assert (z[T]>12) and np.isclose(zn[T],4.893611)
assert (abs(A[T,6,5]-.54776284)<1.e-7 and di[T]==1 and dj[T]==0)
assert sum(same)==11134 and sum(same&(zn>=zn[T]))==15
assert sum(off)==355 and sum(off&(zn>=zn[T]))==69
assert sum(held)==75 and sum(held&(zn>=zn[T]))==9
assert all(i[off]%16>=2) and all(i[off]%16<=13)
assert min(read('widths'),key=lambda r:float(r['training_med_rss']))['sigma']=='0.25'
assert read('alternate')[2]['eitherLowTail']=='0'
assert read('controls')[0]['strongGain']=='14'
assert read('controls')[2]['detected']=='0'
assert read('controls')[5]['both']=='0' and read('controls')[-1]['both']=='0'
assert read('planted')[3]['low']=='63'
# A model with two adjacent impulses also passes. Guard against overclaiming.
assert int(read('controls')[6]['both'])>2500
print('Raw archive, timestamp, geolocation, row continuity, revisit, null, injection and bias checks passed.')
