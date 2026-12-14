from phase import *
g,w,v=design()
rng=np.random.default_rng(274863)
def num(t,key):return np.array([float(r[key])for r in t])
def sel(t,**kw):return [r for r in t if all(r[k]==v for k,v in kw.items())]
data=table('band')
for variant in ['full','trim']:
    for name,c in [('sides','brightness'),('sides','contrast'),('band_sides','contrast')]:
        t=sel(table(name),variant=variant,channel=c)
        p=num(t,'pitch_m').reshape(-1,2)
        a=num(t,'heading').reshape(-1,2)
        d=num(t,'disagreement').reshape(-1,2)
        t1=(d<=.125)
        t2=(abs(np.diff(a,axis=1).ravel())<=1)&(p.max(1)/p.min(1)<=1.1)
        print(variant,name,c,'within 1/8',t1.sum(),'/36','both geometries',t2.sum(),'/18','both geometry & phase',(t2&t1.all(1)).sum(),'/18')
    t=sel(data,channel='contrast',variant=variant)
    a=delta(num(t,'midpoint_phase'),.5)
    b=delta(np.stack([num(t,'phase_i'),num(t,'phase_j')]),.5)
    p=num(t,'pitch_m')
    print(variant,'contrast midpoint trough within .1',(a<=.1).sum(),'members',(b<=.1).sum(),'median absolute offset',round(np.median(a*p),2),round(np.median(b*p),2))
    for c in ['brightness','contrast']:
        for mult in ['1x','2x','4x']:
            z=sel(table('multiples'),variant=variant,channel=c,option=mult)
            print(variant,c,mult,'pos power',(num(z,'power')>0).sum(),'within 1/8',(num(z,'side_disagreement')<=.125).sum(),'power median',round(np.median(num(z,'power')),5))

rows=[]
for key in ['row','column']:
    x=num(table('grid'),key)
    for period in (1,80,160,320,512):
        z=(w*np.exp(2j*np.pi*x/period)).sum()
        rows.append([key,period,abs(z),phase(z)])
save('lattice','coordinate pixel_period R phase',rows)

# Conditional lateral translations in whole 400 m cycles, preserving each paired geometry.
rows=[]
for design_name,wt,label in [('group',w,g),('thin',v,np.arange(18))]:
    shifts=rng.integers(4,size=(8192,max(label)+1))[:,label]
    refs=[];obs=[]
    for key,z,k in tests():
        if key[0]!='multiples' or key[3]=='1x':continue
        mult=int(key[3][0])
        test=abs((z*wt).sum())
        ref=abs((np.exp((2j*np.pi/mult)*shifts)*z*wt).sum(1))
        refs.append(ref)
        obs.append((key,test))
    maxref=np.max(refs,axis=0)
    for (key,test),ref in zip(obs,refs):
        def rank(d):return (1+(d>=test-1e-12).sum())/8193
        rows.append([design_name,*key,test,rank(ref),rank(maxref)])
save('conditional','design family variant channel option location R rank family_rank',rows)

# Average raw standardized transects on both sides with no phase correction
prof=table('profiles')
out=[]
for kind in ['full','trim']:
    for side in ['-1','1']:
        s=sel(prof,variant=kind,side=side)
        counts=num(s,'n').reshape(18,-1)
        x=num(s,'cycles').reshape(18,-1)[0]
        for key in ['brightness','contrast']:
            y=num(s,key).reshape(18,-1)
            for x0,vals,ct in zip(x,y.T,counts.T):
                ok=ct>0
                out.append([kind,side,key,x0,ok.sum(),np.average(vals,weights=w*ok),np.average(vals,weights=v*ok)])
save('transect','variant side channel cycles sites group thin',out)

for key in ['brightness','contrast']:
    y=num(sel(prof,variant='full'),key).reshape(18,2,-1)
    ct=num(sel(prof,variant='full'),'n').reshape(18,2,-1)
    def vals(pt):
        q=np.abs(x-pt)<.076
        den=ct[:,:,q].sum(-1)
        return np.where(den>0,(y[:,:,q]*ct[:,:,q]).sum(-1)/np.maximum(den,1),np.nan)
    def avg(y):
        ok=~np.isnan(y)
        return np.average(y[ok],weights=w[ok])
    z=vals(0)
    for side in [0,1]:
        print(key,side,'exterior weighted mean ±3 cycles / half-step',
              np.round([avg(vals(k)[:,side]) for k in np.arange(-3,3.1,.5)],3))
    for n in [1,2,3,4]:
        cmp=z-(vals(-n)+vals(n))/2
        print(key,'midpoint minus ±',n,'weighted',round(avg(cmp.mean(1)),3),'positive',(cmp.mean(1)>0).sum(),'of',np.isfinite(cmp.mean(1)).sum())
