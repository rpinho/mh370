from search import *
from controls import independent
rng=np.random.default_rng(1523311)
N=8192
angles=np.arange(16)*PI/8
start=rng.uniform(-200,200,N)
amp=rng.uniform(.01,25,N)
peak=rng.uniform(0,2*PI,N)
d=start[:,None]+amp[:,None]*np.cos(angles-peak[:,None])
s,t=maximize_yaw(d)
assert abs((s-start)-amp).max()<1e-9
assert abs(np.exp(1j*peak)-np.exp(1j*t)).max()<1e-8
swapped=rng.permutation(peak)
assert (np.abs(np.exp(1j*swapped)-np.exp(1j*t))>.01).sum()>8000
print('Injected yaw recovery',N,'random phase swaps excluded',int((np.abs(np.exp(1j*swapped)-np.exp(1j*t))>.01).sum()))
gap=0.
for method,geo,site,mirror in product(['s1','pchip'],['plane','height'],[sites['1357'],sites['nom']],[False,True]):
    times=rng.uniform(reference-60,reference+60,256)
    a,yaw=sweep(times,method,geo,site,mirror,16)
    b,yaw2=sweep(times,method,geo,site,mirror,32)
    for j,orb in enumerate(ORBITS):
        independent_drop=0.
        for k in [0,1]:
            coords=place(path(method,geo,times+DT*k),geo,site,yaw[j],mirror)
            independent_drop+=(-1)**k*independent(coords,state(k,orb))
        gap=max(gap,np.max(abs(independent_drop-a[j])),np.max(abs(independent_drop-b[j])))
assert gap<1e-7
print('8192 orbit-time combinations, maximum yaw fit and independent projection error Hz',round(gap,11))
