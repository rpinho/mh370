"""Kinematics from the linked CSIRO 12.2 animation. Coordinates in pixels then SI."""
from pathlib import Path
import hashlib,subprocess
import numpy as np
from scipy.ndimage import label,find_objects
from pyproj import Geod
def unit(z):return z/np.abs(z)
def rot(d):return np.exp(1j*np.deg2rad(d))
def arg(z):return np.angle(z,deg=True)
geo=Geod(ellps="WGS84")
sx=geo.inv(147.278,-43.0645,147.296,-43.0645)[2]/719
sy=geo.inv(147.278,-43.06,147.278,-43.069)[2]/492
def loc(t):
    return (147.278+(np.real(t)-137)*.018/719,-43.06+(np.imag(t)+77)*.009/492)
def direct(p,q):
    h,_,l=geo.inv(*loc(p),*loc(q))
    return l*rot(90-h)
def step(p,q):
    return (q-p).real*sx+1j*(q-p).imag*sy
def extract():
    f=Path('../d12p2map1.mp4')
    assert hashlib.sha256(f.read_bytes()).hexdigest()=='c77f4a7d21306f967db1fd2831c22662f6cc17f1e8da3e68b348edd661d1c754'
    frames=np.frombuffer(subprocess.check_output(['ffmpeg','-loglevel','error','-i',str(f),'-f','rawvideo','-pix_fmt','rgb24','-']),dtype='u1').reshape(-1,600,900,3)
    assert len(frames)==30
    r=frames[0,:,:,0]
    assert (r[568,[137,217,297,376,456,536,616,696,776,856]]<32).all()
    assert (r[[77,132,187,241,296,351,405,460,515,569],78]<32).all()
    def centers(mask):
        points=[]
        for y,x in find_objects(label(mask,np.ones((3,3)))[0]):
            if x.start>=325 and 3<=y.stop-y.start<=16 and 3<=x.stop-x.start<=16 and y.start>60 and y.stop<560:
                n=mask[y,x].sum()
                points.append((n,(x.stop+x.start-1)*.5-1j*(y.stop+y.start-1)*.5))
        return points
    table=[]
    for i,im in enumerate(frames[:19]):
        r,g,b=im.astype('i2').transpose(2,0,1)
        c=np.minimum(g,b)-r
        # Only moving arrows in this box. Approximate raw downwind from farthest cyan pixel.
        y,x=np.nonzero(c[195:285,165:263]>75)
        z=x+165-228+1j*(210-y-195)
        wind=z[np.argmax(np.abs(z))]*8/46
        (n0,p0),(n1,p1)=sorted(centers(c>90),key=lambda e:e[0])
        assert 25<=n0<38 and n1>=40
        v=sorted([q for n,q in centers(r-np.maximum(g,b)>80) if n>=14],key=lambda x:x.real)
        if len(v)==2: # visually overlapping red pair on left in 13–17
            v.insert(0,v[0])
        dr=sorted([q for n,q in centers(b-np.maximum(g,r)>80) if n>=14],key=lambda x:x.real)
        F=[q for n,q in centers(np.minimum(r,b)-g>80) if n>=14]
        if 2<=i<=17:
            assert len(dr)==len(v)==3 and len(F)==1
        if i==0:
            dr=[470-150j,498-173j,545-194j]
            v=[494-100j,522-128j,554-138j]
            F=[560-94j]
        if i==18:
            dr=[459-349j,509-359j,571-384j]
            v=[373-392j,380-398j,443-431j]
            F=[405-530j]
        if i==1: # uncolored buoys, skip
            dr=v=[np.nan]*3
        # replica blinks off, manual read from identity and open outline
        R={0:556-75j,2:538-111j,9:473-238j,17:398-400j,18:389-420j}.get(i,np.nan)
        table.append([wind,p0,p1,F[0],R,*v,*dr])
    return np.array(table)
def norm(z):return np.sqrt(np.mean(abs(z)**2))
def control():
    rng=np.random.default_rng(202612137)
    n=8192
    W=rng.uniform(.05,.13,(n,1))*rot(rng.uniform(-180,180,(n,1)))
    W=W*rot(rng.normal(0,20,(n,15)))
    R=rng.normal(0,.1,(n,2))@np.array([1,1j])
    E=.10*unit(W).mean(1)*rot(20)
    U=W.mean(1)
    # Independent position errors in the start and end mark for each track
    noise=(rng.uniform(-1,1,(n,2,3,2))@np.array([1,1j]))
    noise=(noise[:,1]-noise[:,0])*2.04/2250
    def choose(S):
        p0,p1,refs=np.stack([R+U,R+S,R])+noise.T
        t=abs(p1-p0-E)
        a=abs(p1-refs-(p0-refs)*rot(20)-E)
        return (t<a).mean(),np.mean(np.minimum(t,a)<.01)
    a,b=choose(U+E)
    c,d=choose(U*rot(20)+E)
    e,f=choose(U+E*rot(rng.uniform(30,330,n)))
    print('synthetic simulations',n,'extra correctly chosen',a,'total correctly chosen',1-c,'shifted 30-330 accepted (<1 cm/s)',f)
    assert a>.999 and c<.001 and b>.99 and d>.99 and f<.02
def main():
    control()
    t=extract()
    w,u,s,F,R=t[:,:5].T
    pos=t[:,1:]
    print('scale m/px',sx,sy)
    # Independent angular reference from tracking the cyan wind-arrow tips
    inc=step(s[:-1],s[1:])/150-step(u[:-1],u[1:])/150
    print('per step shifted by 0/1 RMSE [cm/s]',*(round(norm(inc-.1*unit(w[i:18+i])*rot(20))*100,3) for i in (0,1)))
    rng=np.random.default_rng(202612138)
    scramble=unit(w[1:])[np.argsort(rng.random((8192,18)),axis=1)]
    print('scrambles <= matched RMSE',np.sum((abs(inc-.1*scramble*rot(20))**2).mean(1)<=norm(inc-.1*unit(w[1:])*rot(20))**2))
    print('windows (cm/s except angle in deg)')
    for l,h in [(2,17),(2,9),(9,17),(0,18)]:
        dt=(h-l)*150
        v=step(pos[l],pos[h])/dt
        assert np.max(abs(v-direct(pos[l],pos[h])/dt))<.0001
        base,pred,f,r=v[:4]
        red=v[4:7].mean()
        blue=v[7:]
        B=blue.mean()
        A=unit(w[l+1:h+1]).mean()
        E=.10*rot(20)*A
        H=base-B
        Q=pred-base
        print(f'frames {l}-{h}: wind arrows mean heading {arg(A):.2f}, implied {arg(H):.2f}')
        print('animated 1.2%, Q, total, U, F, replica, F-U. speed and angle vs implied wind',[(round(float(100*abs(k)),2),round(float(arg(k/H)),2)) for k in [H,Q,pred-B,red-B,f-B,r-B,f-red]])
        print('omit one red, leave one drogue out angle range for observed F-U vs implied proxy wind',end=' ')
        rr=(v[4:7].sum()-v[4:7])/2
        bb=(blue.sum()-blue)/2
        var=arg((f-rr[:,None])/(base-bb))
        print(np.round([var.min(),var.max()],2))
        print('paired error magnitude',round(float(100*abs(Q-(f-red))),3))
        print('proxy errors red, F', np.round(100*np.abs([base-red,pred-f]),2))
        print('model gaps extra, total [integrated arrows, proxy angle only]',np.round(100*np.abs([Q-E,Q-E-H*(rot(20)-1), Q-.10*rot(20)*unit(H),Q-.10*rot(20)*unit(H)-H*(rot(20)-1)]),2))
        print('leave out one drogue. extra delta, total delta, angle of Q vs inferred wind',[(round(float(100*abs(Q-E)),2),round(float(100*abs(Q-E-b*(rot(20)-1))),2),round(float(arg(Q/b)),2)) for b in base-(blue.sum()-blue)/2])
        if (l,h)==(2,17):
            # Triangle error bound: centers ±1.5px / axis, common 0.5% scale uncertainty.
            dv=2*1.5*np.hypot(sx,sy)/dt+.005*max(abs(v))
            eps=.10*abs(rot(3)-1) # all downwind arrow bearings within 3°
            # total difference D=P-B-(base-B)*R20-E; derivative wrt B is R20-1.
            print('under assumed errors upper extra and lower total',100*(abs(Q-E)+2*dv+eps),100*(abs(Q-E-H*(rot(20)-1))-(2+abs(rot(20)-1))*dv-eps))
            # Parenthesized total-vs-extra midpoint test. Uniform worst case including all center variations.
            # S=pred-base-E-(base-B)*(rot-1)/2. Extra is closer iff S projects positively onto -L.
            # pixel perturbations for pred,base,B enter with coefficients 1,-(1+rot)/2,(rot-1)/2.
            L=H*(rot(20)-1)
            S=Q-E-L/2
            for px in [1,1.5,2]:
                de=2*np.hypot(sx,sy)*px/dt*1.005
                ds=.005*(abs(Q)+abs(L)/2)+de*(1+abs(1+rot(20))/2+abs(rot(20)-1)/2)+eps
                da=np.arcsin((2*de+.005*abs(H))/abs(H))
                margin=abs(S)*np.cos(np.abs(np.angle(-S/L))+da)-ds
                print('adversarial margin (cm/s) with ±px',px,round(float(100*margin),4))
                if px==1.5: assert margin>0
            # independent ordinary least squares on all colored frames
            ts=np.arange(l,h+1)*150;ts=ts-ts.mean()
            z=step(0,pos[l:h+1])
            sl=ts@z/(ts@ts)
            print('OLS speeds (+angles), observed F,U,F-U',[(round(float(abs(k)*100),2),round(float(arg(k/(sl[0]-sl[-3:].mean()))),2)) for k in [sl[2]-sl[-3:].mean(),sl[4:7].mean()-sl[-3:].mean(),sl[2]-sl[4:7].mean()]])
            # Model variants against deployed F using animation wind direction, not CSIRO ocean field
            for q in [10,20]:
                for name,b in [('blue+1.2%',base),('red',red)]:
                    print(q,name,'turn increment vs turn both',np.round(100*np.abs([f-b-.10*rot(q)*A, f-B-(b-B)*rot(q)-.10*rot(q)*A]),2))
if __name__=='__main__':
    main()
