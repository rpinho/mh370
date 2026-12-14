# Post hoc aggregation consistency diagnostic. This cannot reconstruct release counts.
import csv,numpy as np
from pathlib import Path
rows=list(csv.DictReader(open('spatial.csv')))
monthly=list(csv.DictReader(open('monthly.csv')))
estimated=list(csv.DictReader(open('late.csv')))
log=[]
for r in estimated:
 lat=r['mid_degS'];s=[a for a in rows if a['mid_degS']==lat]
 if not s:continue
 low=min(float(a['lo_pct'])for a in s)
 high=max(float(a['hi_pct'])for a in s)
 m=[a for a in monthly if a['mid_degS']==lat and '2014-09'<=a['month']<='2015-01']
 assert len(m)==5
 p=max(float(a['lo_pct'])for a in m)
 if low>float(r['weighted_hi_pct'])or high<float(r['weighted_lo_pct']):
  log.append(f"latitude {lat} spatial range [{low},{high}] vs day-weighted [{r['weighted_lo_pct']},{r['weighted_hi_pct']}]")
 if high<p:log.append(f"latitude {lat} spatial upper {high} below peak monthly lower {p}")
# Synthetic raster control for mask, edges, shuffled legend and foreground class recovery.
from digit import pdf,runs
import pymupdf as fitz
a=np.frombuffer(fitz.open(pdf).xref_stream(110),np.uint8).reshape(520,600)
legend=runs(a[43,111:393]);lookup=np.full(256,-1);lookup[legend]=np.arange(64)
assert len(rows)==188 and len(set((r['mid_degS'],r['mid_degE'])for r in rows))==188
assert len(set(r['mid_degS']for r in rows))==30
assert not [r for r in rows if float(r['mid_degS'])<32.5 and float(r['mid_degE'])<93]
# Independent center sampling at ±3 px both axes, excluding overlay pixels.
classes=[]
for r in rows:
 lat,lon=float(r['mid_degS']),float(r['mid_degE'])
 y,x=round(9+(lat-31)*48),round(39+(lon-84)*543/14)
 c=lookup[a[y-3:y+4,x-3:x+4]]
 sel=c[c>=0];assert len(sel) and set(sel)=={int(r['color_rank'])}
 classes.append(c)
rng=np.random.default_rng(7638)
c=np.stack(classes)
n=10000
injected=rng.integers(0,64,n)
pattern=c[rng.integers(0,len(c),n)]>=0
artificial=np.where(pattern,legend[injected,None,None],1)
dec=lookup[artificial]
assert (dec.max(axis=(1,2))==injected).all()
rate=(dec.max(axis=(1,2))==rng.permutation(injected)).mean()
assert rate<.025
log.append(f"{n} spatial injections pass, scrambled match {rate:.4f}")
log.append("Cross-check: 188 mapped cells with fully matching alternate center samples.")
Path('compare.txt').write_text('\n'.join(log)+'\n')
