"""Separate map transcription for the actual 14 Nov 2014 +/-50d panel."""
from digit import pdf,runs
import csv,numpy as np,pymupdf as fitz
from pathlib import Path
doc=fitz.open(pdf)
assert doc[27].get_image_info(xrefs=True)[0]['xref']==110
a=np.frombuffer(doc.xref_stream(110),np.uint8).reshape(520,600)
rgb=fitz.Pixmap(doc,110)
col=np.frombuffer(rgb.samples,np.uint8).reshape(520,600,3)
legend=runs(a[43,111:393])
index={value:i for i,value in enumerate(legend)}
colors=list(dict.fromkeys(map(tuple,col[44,111:393])))
assert len(index)==len(colors)==64
assert np.max(abs(np.where(a[5,39:583]==66)[0]+39-np.linspace(39,582,15)))<=1
assert np.array_equal(np.where(a[57:490,36]==66)[0]+57,np.arange(57,490,48))
assert (np.diff(a[10:489,40:583],axis=0)!=0).sum()>0
entries={}
with open('spatial.csv','w')as f:
 d=csv.writer(f,lineterminator='\n')
 d.writerow(['north_degS','south_degS','mid_degS','west_degE','east_degE','mid_degE','color_rank','lo_pct','center_pct','hi_pct','unmasked_px'])
 for i,j in np.ndindex(30,28):
  y,x=17+i*16,round(39+(j+.5)*543/28)
  if i<5 and x<410:continue # title and colorbar
  cell=a[y-5:y+6,x-6:x+7]
  vals=[index[z] for z in cell.ravel() if z in index]
  # black text and grid, white ocean background and magenta outlines excluded
  if not vals:continue
  assert len(vals)>65 and len(set(vals))==1,(i,j,len(vals),set(vals))
  k=vals[0]
  # Verify smaller, offset area against RGB
  check=[colors.index(tuple(z))for z in col[y-2:y+5,x-3:x+5].reshape(-1,3)if tuple(z)in colors]
  assert check and set(check)=={k}
  lo=100*max(0,min(k/64,(k-.5)/63))
  hi=100*min(1,max((k+1)/64,(k+.5)/63))
  coords=[31+i/3,31+(i+1)/3,31+(i+.5)/3,84+j/2,84+(j+1)/2,84+(j+.5)/2]
  d.writerow([*[f'{v:.6f}'for v in coords],k,f'{lo:.3f}',f'{100*(k+.5)/64:.3f}',f'{hi:.3f}',len(vals)])
  entries.setdefault(i,[]).append(k)
assert len(entries)==30
summary=[]
for i,row in entries.items():
 summary.append('%.3f S  n=%d  center range %.2f - %.2f  equal-cell mean %.2f'%(31+(i+.5)/3,len(row),100*(min(row)+.5)/64,100*(max(row)+.5)/64,100*(np.mean(row)+.5)/64))
Path('spatial.txt').write_text('\n'.join(summary)+'\n')
print('spatial cells',sum(map(len,entries.values())))
