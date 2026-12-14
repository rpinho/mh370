from model import *
def hulls(k,m,clock,tail,extra=np.zeros(2)):
    T,Q,V=grids(k,m,clock)
    Q[...,:2]-=extra
    H=Q[...,2].max((1,2))+1
    assert H.max()<14000 and Q[...,2].min()>1
    radial=size(Q[...,:2]).max(2)
    separation=size(Q[:,0,:,:2]-Q[:,1,:,:2]).max(1)+.01*radial.sum(1)+24
    altitude=np.abs(Q[:,0,:,2]-Q[:,1,:,2]).max(1)+2
    far=radial.max(1)*1.01+tail+12
    return T,Q,V,H,far,separation,altitude
def diff(ep,k,m,pad,hulls,site,tight=True):
    T,Q,V,H,far,dx,dz=hulls
    x,y=site
    assert abs(y)<35 and far.max()<275000
    A,U=satellite(ep,0);B,W=satellite(ep,1)
    assert min(size(A),size(B),size(ideal))>D+6400000
    assert max(size(U),size(W))<85
    ds=size(A-B)
    eps=(size(A-ideal)+H)/D
    b0,f0,c=link(ep,0,x,y,0.)
    b1,f1,_=link(ep,1,x,y,0.)
    dv=dx*(1+H/R)+dz+ds
    # common site to either position and differential between positions
    ch=size(c[:2])+ku*(far*((2/D+1.32/R)*eps+H/(R*D))+H/D)
    cz_upper=c[2]+ku*far*(1/D+1/R)
    cz_lower=c[2]-ku*((far*(1+H/R)+H)/D+far/R)
    dch=ku*(dx*((2/D+1.32/R)*eps+H/(R*D))+(ds+dz)/D)
    dcz=ku*(dx/R+dv/D)
    bias=f0-f1+ku*(size(U-W)*(far*(1+H/R)+H)+size(W)*(dv+ds))/D
    a,b=V[:,0],V[:,1]
    width=int(m[1]) if m[0]=='s' else np.inf
    ev=.3048*pad/width
    eh=np.sqrt(2)*4*pad/width
    yaw=np.pi/360*pad
    du=a-b
    dvh=size(du[...,:2])+2*eh+yaw*(size(a[...,:2])+size(b[...,:2]))
    assert np.all(cz_lower>0)
    dvz=du[...,2]+2*ev
    vert=np.maximum(cz_upper[:,None]*dvz,cz_lower[:,None]*dvz)
    val=vert+ch[:,None]*dvh+dch[:,None]*(size(b[...,:2])+eh)+dcz[:,None]*(abs(b[...,2])+ev)+bias[:,None]
    return val.max(1)
def globalDiff():
    tab={(int(r['id']),r['method'],int(r['center']),r['ep'],int(r['pad'])):float(r['bound']) for r in read('differential')}
    rows=[];limited=[]
    for k in range(1,11):
        for m in methods:
            H=hulls(k,m,60,10120)
            T,_,_,alt,far,sep,dz=H
            values=[]
            for ep in ephem:
                for id,pt in pts.items():
                    res=diff(ep,k,m,1,H,pt)
                    values.append(res.max())
                    if k in [4,10] and id in [671,674,1357]:
                        for pad in (0,1):
                            upper=diff(ep,k,m,pad,H,pt)
                            orig=tab[k,m,id,ep,pad]
                            i=upper.argmax()
                            rows.append([id,k,m,ep,pad,orig,upper[i],T[i,0],T[i,1],(upper>=132).sum()])
            limited.append([k,m,max(values),far.max(),sep.max(),(sep+dz).max(),alt.max()])
    save('differences','id case method orbit padded original independent cell_start cell_end remaining',rows)
    save('range','case method maxHz horizontal_m horizontal_sep_m full_sep_bound_m height_m',limited)
    for k in range(1,11):
        print(k,'all sites padded',np.round([r[2]for r in limited if r[0]==k],4))
    print('independent lower than original upper',sum(r[6]<=r[5]for r in rows),'of',len(rows))
if __name__=='__main__':globalDiff()
