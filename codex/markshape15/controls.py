from geometry import *
rng=np.random.default_rng(20261213)
def randomhole():
    mask=np.zeros((73,73),np.uint8)
    ang=rng.integers(0,180)
    cv.ellipse(mask,(36,36),(int(rng.integers(14,25)),int(rng.integers(4,10))),float(ang),0,360,1,-1)
    cv.circle(mask,tuple(np.rint([36,36]+unit(90-ang)*12).astype('i')),int(rng.integers(4,12)),1,-1)
    return mask
m=mirror(unit(90))
pos=[];neg=[];wrong=[]
for i in range(4096):
    mask=randomhole()
    a=Hole(mask)
    b=Hole(mask[:,::-1])
    c=Hole(randomhole())
    assert a.masked and b.masked and not (a.clipped or b.clipped)
    assert abs(a.c[0]+b.c[0])<1e-6
    assert abs(a.c[1]-b.c[1])<1e-6
    pos.append(dice(a,b,m))
    neg.append(dice(a,c,m))
    wrong.append(dice(a,b,rot(90)@m))
    gap,along,gaps=sections(a,b,np.array([800.,0]))
    assert abs(gap-(800-2*a.p[:,0].max()-5))<1e-6 and len(gaps) and min(gaps)>=gap-1e-6
for name,values in [('injected',pos),('unrelated',neg),('wrong axis',wrong)]:
    print(name,len(values),'percentiles',np.percentile(values,[0,50,95,100]).round(4),'above 0.95',sum(np.array(values)>.95))
assert min(pos)>.999 and np.median(neg)<.7 and np.median(wrong)<.65
assert Hole(np.ones((7,7))).clipped
assert not Hole(np.zeros((7,7))).masked
diagonal=np.eye(11)
assert Hole(diagonal,5,4).area==25 and Hole(diagonal,5,8).clipped
Y,X=np.indices((91,91))
errors=[]
for angle in range(180):
    im=np.sin((np.stack((X,Y),axis=-1)@unit(angle+90))*.32)
    th,coh=texture(im,np.ones_like(im),5)
    errors.append(delta(th,angle))
print('texture planted angle error max',round(max(errors),4))
assert max(errors)<3
