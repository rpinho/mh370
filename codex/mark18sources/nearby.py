"""Exploratory contrast after the target appeared entirely green."""
from operator_test import *
im=cv2.imread(str(W/'marknav/src/hes69.jpeg'))[:,:,::-1].astype(float)
x,y=np.meshgrid(np.arange(-80,80.1,.5),np.arange(-80,80.1,.5))
q=(np.hypot(x,y)>=30)&(np.hypot(x,y)<=80)
ll=np.column_stack(tr.transform(x[q],y[q],direction='INVERSE'))
d=vectors()
L=json.load(open(W/'markoperator/src/fit.json'))
T=proj(d['progress'])
Y=proj(d['other18'])
a=sh.contains_xy(T.buffer(-3),x[q],y[q])
b=~sh.contains_xy(T.buffer(3),x[q],y[q])
other=sh.contains_xy(Y,x[q],y[q])
rows=[]
for mode in ('ETO','GMT'):
    pix=inverse(np.array(L[f"[2019, '{mode}']"]),ll)
    rgb=im[points(pix,im.shape)]
    r,g,bl=rgb.T
    green=(g-r>55)&(g-bl>15)&(g>90)&(g<180)
    grey=(rgb.mean(1)>70)&(rgb.mean(1)<150)&(np.ptp(rgb,axis=1)<35)
    for key,sel in [('progress',a),('outside',b),('progress_only',a&~other),('other_only',b&other)]:
        if not sel.any():continue
        rows.append([mode,key,int(sel.sum()),green[sel].mean(),grey[sel].mean()])
save('annulus','mode area samples OI grey',rows)
