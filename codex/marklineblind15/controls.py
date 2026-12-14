from spectral import *
rng=np.random.default_rng(2303)
# random pitches, phases on two independent noisy transverse profiles
t=np.arange(-315,315)
x=t*binm
out=[]
for _ in range(64):
    f=rng.uniform(freq[0]+2,freq[-1]-2,(64,1))
    p=rng.uniform(-.5,.5,(64,1))
    z=2*np.pi*(t*f/N+p)
    amp=rng.uniform(.7,2.,(64,1))
    family=z[None,:,:]+np.zeros((2,1,1))
    noise=rng.standard_normal(family.shape)
    def recover(a):
        y=fft(a)
        score=cross(y)
        idx=freq[score[:,freq].argmax(1)]
        ii=np.arange(64)
        phase_est=phase(y.mean(0)[ii,idx])+idx*315/N
        return idx,phase_est,score[ii,idx]
    idx,est,top=recover(amp*np.cos(family)+noise)
    _,_,wrong=recover(rng.standard_normal(noise.shape))
    shuffled=np.copy(noise)
    for j in range(2):shuffled[j]+=amp*np.cos(z[:,rng.permutation(len(t))])
    _,_,scram=recover(shuffled)
    out.extend(zip(abs(f[:,0]-idx),delta(est,p[:,0]),top,wrong,scram))
d=np.array(out)
print('4096 profile trials, 95th bin, phase error',np.percentile(d[:,:2],95,axis=0).round(5),'power >.025 planted/noise/scramble',(d[:,2:]>.025).sum(0))
assert np.percentile(d[:,1],95)<.04 and (d[:,2]>.025).all() and not (d[:,3:]>.025).any()
# harmonic contest
harm=np.arange(55,220)
signal=2*np.pi*harm[:,None]*t/N
def dominant(a):
    z=abs(fft(a))[:,freq]
    return freq[z.argmax(1)]
a,b=np.cos(signal),np.cos(2*signal)
print('half period dominates when second harmonic twice as strong',np.sum(abs(dominant(a+2*b)-2*harm)<=1),'of',len(harm))
assert (abs(dominant(a+2*b)-2*harm)<=1).all()
# full spatial direction controls and center mask mutation
X,Y=np.meshgrid(np.arange(-8500,8500,80),np.arange(-8500,8500,80))
err=[]
for i in range(32):
    theta=rng.choice(headings[::4]);f=rng.integers(85,350)
    c,s=uv(theta)
    phase0=rng.uniform(-.5,.5)
    sig=np.cos(2*np.pi*((X*c+Y*s)*f/N/binm+phase0))+rng.normal(0,.5,X.shape)
    M,vals=prepare(X,Y,sig,sig,np.ones_like(X,dtype=bool),[(0,0)],80)
    sig[M==0]=1e6
    M2,repeated=prepare(X,Y,sig,sig,np.ones_like(X,dtype=bool),[(0,0)],80)
    assert np.array_equal(vals[0][M!=0],repeated[0][M2!=0])
    z=spectrum(X,Y,M,[vals[0]])[:,0]
    j,k=peak(cross(z))
    err.append([abs(theta-headings[j]),abs(f-k),delta(phase(z[:,j,k].mean()),phase0)])
print('32 directional trials max angle, bin, phase',np.max(err,0).round(5))
assert np.max(err,0)[0]<1.5 and np.max(err,0)[2]<.05
