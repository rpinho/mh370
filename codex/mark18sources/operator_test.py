from charts import *
import cv2
from scipy.spatial.distance import cdist
def inverse(L,ll):
    uv=(ll-[78,-20])*[60,-60]
    inv=np.linalg.inv(L[1:3])
    q=(uv-L[0])@inv
    for _ in range(9):
        x,y=q.T
        e=(x*x)[:,None]*L[3]+(x*y)[:,None]*L[4]+(y*y)[:,None]*L[5]
        u=(uv-L[0]-e)@inv
        err=np.max(np.abs(q-u))
        q=u
    assert err*200<1e-4
    return q*200+[350,400]
def main():
    j=cv2.imread(str(W/'marknav/src/hes69.jpeg'))[:,:,::-1].astype(float)
    p=W/'markoperator/src'
    fit=json.load(open(p/'fit.json'))
    x,y=centers('possible')
    ll=np.column_stack([x,y])
    lower=sh.contains_xy(site(),x,y)
    rows=[];stress=[]
    # Registration measurements downsampled only in the common-shift stress test.
    sample=ll[::20]
    a,b=tr.transform(*sample.T)
    for mode in ('ETO','GMT'):
        M=np.array(fit[f"[2019, '{mode}']"])
        cen=inverse(M,ll)
        held=[r for r in csv.DictReader(open(p/'held.csv'))if r['year']=='2019'and r['grid']==mode]
        yy,xx=points(cen,j.shape)
        seen=np.unique(yy*j.shape[1]+xx)
        distance=cdist(np.column_stack([seen%j.shape[1],seen//j.shape[1]]),np.array([[float(h['col']),float(h['row'])]for h in held]))
        print('operator',mode,'pixel range',np.round(cen.min(0),2),np.round(cen.max(0),2),'nearest check px',round(distance.min(),2))
        for tol in (0,10,-10):
            red,g,blue=j.transpose(2,0,1)
            grey=(j.mean(2)>70-tol)&(j.mean(2)<150+tol)&(np.ptp(j,axis=2)<35+tol)
            green=(g-red>55-tol)&(g-blue>15-tol)&(g>90-tol)&(g<180+tol)
            status=green.astype(int)-grey.astype(int)
            field=status[yy,xx]
            stats=[(field==k).mean() for k in (1,-1,0)]
            rows.append([mode,tol,len(seen),distance.min(),*stats,(field[lower]==1).mean(),(field[~lower]==1).mean()])
            if tol:continue
            print('color, grey, unclear',np.round(stats,5))
            pred=(status[points(inverse(M,sample),j.shape)]==1).mean()
            assert abs(pred-stats[0])<.001
            for r in (3,6):
                hit=[]
                for v,w in shifts(r):
                    z=np.column_stack(tr.transform(a+v,b+w,direction='INVERSE'))
                    px=inverse(M,z)
                    hit.append((status[points(px,j.shape)]==1).mean())
                stress.append([mode,r,len(sample),pred,min(hit),max(hit)])
    save('operator','calibration tolerance pixels nearest_check_px OI grey unclear OI_inside_site OI_outside_site',rows)
    save('operator_shift','calibration km samples initial min_OI max_OI',stress)
if __name__=='__main__':main()
