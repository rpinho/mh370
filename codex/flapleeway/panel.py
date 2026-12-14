"""Audit exact template overlaps against the source figure embedded in EP172633."""
import numpy as np, io, hashlib, pymupdf
from PIL import Image
from pathlib import Path
from scipy.ndimage import correlate
def image():
    f=Path('../public1.pdf')
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='42f1d128046339ad65c21aea84c5eae44f2ed38f1051a0a92fd0d52cd839cbaa'
    with pymupdf.open(f) as doc:
        assert 63 in [item[0] for item in doc[16].get_images()]
        a=np.asarray(Image.open(io.BytesIO(doc.extract_image(63)['image'])).convert('RGB'))
    assert a.shape==(850,560,3) and np.isin(a,[0,255]).all()
    return a//255@np.array([4,2,1])
def audit(D):
    b=image()
    ticks=[44,89,134,179,224,269,304,332,360,388,416,444,472,500,528,578,606,634,662,690,718,746,774,802]
    assert np.all(b[ticks,542]==0) and np.all(b[18,[56,125,195,264,334,403,473,543]]==0)
    circle=b[54:63,366:375]==5
    triangle=b[643:652,366:375]==5
    assert (circle.sum(),triangle.sum())==(47,31)
    masks={i:correlate((b==i).astype(int),circle.astype(int)) for i in [0,4,5,7]}
    covered=np.zeros_like(b)
    summaries=[]
    for day,x,f,u,af,au,dd,r,ar in D:
        samples=[]
        for j,(col,y) in enumerate([(5,f),(4,u),(5,af),(4,au),(5,dd),(0,r),(0,ar)]):
            ty,tx=np.nonzero(triangle if j==4 else circle)
            Y=y+ty-4;X=x+tx-4
            assert not np.any(b[Y,X]==7)
            count=(b[Y,X]==col).sum()
            assert count>=8
            if j!=4:
                assert count==masks[col][y,x] and masks[7][y,x]==0
            samples.append(int(count))
            if col==5: covered[Y,X]=1
        summaries.append(samples)
    # magenta in the figure data region except the legend at x=403.
    assert not ((b[:,100:385]==5)&(covered[:,100:385]==0)).any()
    print('min visibly matching pixels F U angleF angleU delta replica angleReplica',np.min(summaries,axis=0))
    return np.array(summaries)
def ph(d):return np.exp(1j*np.deg2rad(d))
def arguments(d):
    day,x,f,u,af,au,dd,r,ar=np.moveaxis(d,-1,0)
    return ((x-56)*14/487,(269-f)/9*ph((416-af)/1.4),(269-u)/9*ph((416-au)/1.4),(269-r)/9*ph((416-ar)/1.4),(690-dd)/2.8)
def variants(w,u):
    choices={'buoy':u,'wind':1.2*w}
    for t in (0,10,20):
        h=ph(t)
        choices.update({
          'add'+str(t):u+10*h,
          'both'+str(t):(u+10)*h,
          'turn'+str(t):(np.abs(u)+10)*u/np.abs(u)*h,
          'windhead'+str(t):(np.abs(u)+10)*h,
          'proxyAdd'+str(t):1.2*w+10*h,
          'proxyTurn'+str(t):(1.2*w+10)*h})
    return choices
def rms(v):return np.sqrt(np.mean(abs(v)**2,axis=-1))
def controls():
    rng=np.random.default_rng(20261213)
    n=8192
    w=rng.uniform(1,10,(n,14))
    u=rng.uniform(4,14,(n,14))*ph(rng.uniform(-40,40,(n,14)))
    A=variants(w,u)
    for key in ['turn20','both20','add20','windhead20','proxyAdd20','proxyTurn20']:
        x=rng.normal(0,.1,w.shape)+1j*rng.normal(0,.1,w.shape)
        f=A[key]+x
        best=np.argmin(np.stack([rms(f-y) for y in A.values()]),axis=0)
        frac=np.mean(best==list(A).index(key))
        assert frac>.99
    # π-rotation of source not allowed. Verify add20 via an independent SIN, COS solve.
    e=20*np.pi/180
    assert np.max(abs(A['add20'].real-u.real-10*np.cos(e)))<1e-10
    assert np.max(abs(A['add20'].imag-u.imag-10*np.sin(e)))<1e-10
    mag=A['add20']*ph(rng.uniform(-180,180,w.shape))
    print('controls synthetic',n,'per family >99% recovery, random phase null min RMSE <1',int(np.sum(np.min(np.stack([rms(mag-y) for y in A.values()]),axis=0)<1)))
def main():
    controls()
    D=np.loadtxt('centers.csv',skiprows=1,delimiter=',',dtype=int)
    summaries=audit(D)
    w,f,u,r,delta=arguments(D)
    day,x=D.T[:2]
    gap=np.angle(f/u,deg=True)-delta
    bad=abs(gap)>1
    assert set(x[bad])=={133,293}
    print('panel 2-3 mismatch >1 deg',x[bad],np.round(gap[bad],2))
    clean=(x!=140)&~bad
    print('means F-U (speed, bearing wind, bearing U), scalar speed diff, F angle to wind, F angle to U via panel2 and panel3')
    for mask in (day>0,clean,day==11,day==12,day==13):
        print(mask.sum(),np.round([np.mean(y[mask]) for y in (abs(f-u),np.angle(f-u,deg=True),np.angle((f-u)/u,deg=True),abs(f)-abs(u),np.angle(f,deg=True),np.angle(f/u,deg=True),delta)],2))
    print('observed vector segment table. day, x, wind, |F|, |U|, |R|, F-U scalar, F-U vector magnitude, ∠(F/U), ∠(F-U)')
    for z in np.column_stack((day,x,w,abs(f),abs(u),abs(r),abs(f)-abs(u),abs(f-u),np.angle(f/u,deg=True),np.angle(f-u,deg=True))):
        print(' '.join(f'{v:.2f}' for v in z))
    print('rmse cm/s, all, clean, day 11,12,13, omit 11,12,13, panel3 instead, swapped x=140 angles, high winds only')
    g=abs(f)*u/abs(u)*ph(delta)
    # compare the effect of swapping speeds independently from angles
    alt=f.copy();alt[-2:]=abs(f[-2:][::-1])*f[-2:]/abs(f[-2:])
    for key,y in dict(variants(w,u),replica=r).items():
        scores=[rms((f-y)[m]) for m in [day>0,clean,day==11,day==12,day==13,day!=11,day!=12,day!=13]]
        scores.extend([rms(g-y),rms(alt-y),rms((f-y)[w>7])])
        print(key,' '.join(f'{v:.3f}' for v in scores))
    rng=np.random.default_rng(20261214)
    # Place one uniform random perturbation per axis per reported center.
    data=D+rng.uniform(-1.5,1.5,(8192,*D.shape))
    W,F,U,R,delta=arguments(data)
    V=variants(W,U)
    for i,j in [('add20','both20'),('add20','turn20'),('add20','add10'),('proxyAdd20','proxyAdd10'),('proxyTurn20','proxyTurn10')]:
        print('fraction lower RMSE for',i,'vs',j,'under pixel trials',np.mean(rms(V[i]-F)<rms(V[j]-F)))
    # Converting measured speeds to a right-angle view using the second panel, independently recover the increments
    ft=(269-D[:,2])/9;ut=(269-D[:,3])/9
    recovered=np.sqrt(ft**2+ut**2-2*ft*ut*np.cos((D[:,5]-D[:,4])*np.pi/252))
    assert np.max(abs(recovered-abs(f-u)))<1e-10
    # Two leading rivals, same F-U residual. Test magnitude and angle constancy.
    for mode in (day>0,day!=11,day!=12,day!=13,day==11,day==12,day==13):
        avg=(f-u)[mode].mean();print('best constant cm/s and bearing',np.round([abs(avg),np.angle(avg,deg=True)],2))
    for factor in [.8,1,1.1,1.2,1.4]:
        scores=[rms(f-(1.2*w*factor+10*ph(d))) for d in (10,20)]
        print('wind gain test add10,20',factor, np.round(scores,3))
    # At which wind multiplier do 10° and 20° have equal sum of squared errors?
    def diff(k):
        return rms(f-(1.2*w*k+10*ph(20)))**2-rms(f-(1.2*w*k+10*ph(10)))**2
    tie=diff(0)/(diff(0)-diff(1))
    print('exact gain tie via affine squared-loss difference',round(float(tie),5))
    assert abs(diff(tie))<1e-8
    for anchor in [u,1.2*w]:
        # Descriptive leverage on paired angular comparisons (known-day, no p-value)
        z=f-anchor
        losses=np.abs(z-10*ph(20))**2-np.abs(z-10*ph(10))**2
        from itertools import product
        # all ordered whole-day resamples
        res=[np.concatenate([losses[day==k] for k in keys]).mean() for keys in product((11,12,13),repeat=3)]
        print('rmse(20)<rmse(10) in whole day resamplings out of 27',sum(v<0 for v in res))
        print('wins by row',int(np.sum(losses<0)), 'out of 14')
        if anchor is u:
            # direct scalar fit, or a single fitted turn, trained on the held-in days
            for test in [11,12,13]:
                a=day!=test; b=~a; h=np.mean(z[a]); m=10*h/abs(h)
                print('angle-only learned out-of-day, held',test, round(float(np.angle(m,deg=True)),2), 'rmse',round(float(rms(z[b]-m)),2))
        z=f-anchor
        print('leave day out fitted constant vs wind proportional vs 20deg 10cm/s')
        m=np.array([np.mean(z[day!=t]) for t in day])
        n=np.array([wi*np.sum((z*w)[day!=t])/np.sum((w*w)[day!=t]) for t,wi in zip(day,w)])
        print(np.round([rms(z-m),rms(z-n),rms(z-10*ph(20))],3))
if __name__=='__main__':
    main()
