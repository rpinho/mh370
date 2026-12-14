from evaluate import *
ctr,locs,ts,_=read()
rng=np.random.default_rng(seed+1)
rows=[]
for lo,hi in [(0,2),(0,10),(1,5)]:
    ang=rng.uniform(0,2*np.pi,N)
    r=np.sqrt(rng.uniform(lo**2,hi**2,N))
    disp=np.vstack([[0,0],np.c_[r*np.sin(ang),r*np.cos(ang)]])
    m=np.hstack([measured(c,disp,locs,ts)for c in ctr.values()])
    ranks3=ranks(m)
    for i,x in enumerate(m[0]):
        rows.append([lo,hi,list(ctr)[i//2],['consecutive','separated'][i%2],x,*[z[0,i]for z in ranks3]])
csvout('adjacent.csv','lower_km upper_km id metric km_capped rank bonferroni family_min',rows)
