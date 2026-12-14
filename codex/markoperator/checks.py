from measure import *
def local(j):
    if j==0:return np.array([[263,440],[280,421],[300,401],[320,381],[310,510],[331,489],[352,468],[373,447]]),8
    return np.array([[380,265],[410,235],[440,205],[470,175],[535,420],[565,390],[595,360],[625,330]]),14
def check(j,source):
    L=np.array(json.load(open('fit.json'))[str([2019+5*j,source])])
    a,dx,dy=ref(source)
    z=hp(dy-dx,8)
    radius=8 if not j else 20
    r=offset(z,j,L,radius,local(j))
    nominal=kms(position(L,r[:,:2]))
    d=np.linalg.norm(nominal,axis=1)
    e=np.linalg.norm(nominal-kms(r[:,2:4]),axis=1)
    rows=[[2019+5*j,source,*u[:2],u[4],dist,err]for u,dist,err in zip(r,d,e)]
    return rows
if __name__=='__main__':
    rows=[]
    for j in [0,1]:
        for src in ['ETO','GMT']:rows.extend(check(j,src))
    csvout('local.csv','year grid col row ncc km_from_window residual_km',rows)

def stack(j,source):
    # Use a shared translation across eight local tiles to suppress aliases.
    L=np.array(json.load(open('fit.json'))[str([2019+5*j,source])])
    _,dx,dy=ref(source)
    f=patches(j)[0]
    z=hp(dy-dx,8)
    centers,h=local(j)
    radius=8 if not j else 20
    kmpp=[2.9,.98][j]
    extra=round(260/kmpp)
    ext=radius+h+extra
    q=np.arange(-ext,ext+1)
    pt=np.array(np.meshgrid(q,q)).reshape(2,-1).T
    blocks=[]
    for x,y in centers:
        loc=position(L,pt+[x,y])
        tmpl=f[y-h:y+h+1,x-h:x+h+1]
        refpic=cv2.remap(z,loc.reshape((len(q),len(q),2)).astype('f'),None,cv2.INTER_LINEAR)
        scores=cv2.matchTemplate(refpic,tmpl,cv2.TM_CCOEFF_NORMED)
        blocks.append((tmpl,refpic,scores))
    axis=np.arange(-extra,extra+1)
    v,u=np.meshgrid(axis,axis)
    eligible=np.argwhere((u*u+v*v)*kmpp**2>=90**2)
    rng=np.random.default_rng(197001+j)
    wrong=eligible[rng.integers(0,len(eligible),4096)]
    def result(s):
        a=cv2.dilate(s,np.ones((radius*2+1,radius*2+1),'uint8'))
        mx=a[extra+radius,extra+radius]
        pos=np.argwhere(s[extra:-extra,extra:-extra]==mx)[0][::-1]-radius
        null=a[wrong[:,0]+radius,wrong[:,1]+radius]
        return (*pos,kmpp*np.linalg.norm(pos),mx,np.percentile(null,99),np.sum(null>=mx))
    S=np.stack([b[2] for b in blocks])
    rows=[]
    for label,s in [('all',S.mean(0)),('NW',S[:4].mean(0)),('SE',S[4:].mean(0))]+[(f'omit{i}',np.delete(S,i,axis=0).mean(0))for i in range(8)]:
        rows.append([2019+j*5,source,label,*result(s)])
    # Positive control with integer translations of reference-only windows plus noise.
    if source=='ETO':
        err=[]
        for t in range(4096):
            _,pic,_=blocks[t%8]
            i,k=rng.integers(0,2*radius+1,2)
            patch=pic[extra+i:extra+i+2*h+1,extra+k:extra+k+2*h+1]
            inject=patch+rng.standard_normal(patch.shape).astype('f')*patch.std()
            cc=cv2.matchTemplate(pic[extra:-extra,extra:-extra],inject,cv2.TM_CCOEFF_NORMED)
            _,score,_,(x,y)=cv2.minMaxLoc(cc)
            err.append(np.hypot(x-k,y-i))
        print(2019+j*5,'planted 4096, exact',np.sum(np.array(err)==0),'within 1px',np.sum(np.array(err)<=1),'max error px',round(max(err),2))
    return rows
if __name__=='__main__':
    rows=[]
    for j in [0,1]:
        for src in ['ETO','GMT']:rows.extend(stack(j,src))
    csvout('joint.csv','year grid tiles x_px y_px residual_km approx_ncc wrong_p99 wrong_at_least_as_high_outof4096',rows)
