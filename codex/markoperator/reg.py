from base import *
def basemap(j):
    # Approximate peaks from a broad texture-only multiscale correlation search.
    if j==0:
        H=np.array([[1/.54,0,561-100/.54],[0,.84/.54,429-180*.84/.54]])
    else:
        H=cv2.getRotationMatrix2D((529,360),2,1/1.575)
        H[0,2]+=985;H[0,2]-=529
        H[1,2]-=360;H[1]*=.83;H[1,2]+=883
    return H
def patches(j):
    img=images[j]
    q=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY).astype('f')
    if j==0:
        # Approximate exclusion of the drawn corridor, labels, coastline and frame.
        ex=[[(0,610),(350,340),(470,190),(592,64),(640,95),(385,438),(97,740),(0,740)],
            [(244,548),(960,548),(960,674),(244,674)],[(530,257),(1080,257),(1080,411),(530,411)]]
        size=21; cols=np.arange(50,610,43);rows=np.arange(170,670,43)
    else:
        ex=[[(0,605),(246,414),(244,333),(587,0),(881,0),(0,730)],
            [(0,0),(330,0),(330,87),(0,87)],[(500,435),(989,435),(989,574),(500,574)],
            [(163,609),(451,609),(451,720),(163,720)],[(820,600),(1059,600),(1059,720),(820,720)]]
        size=42; cols=np.arange(62,1010,86);rows=np.arange(62,666,86)
    mask=np.zeros(q.shape,np.uint8)
    for polygon in ex:cv2.fillPoly(mask,[np.array(polygon,np.int32)],1)
    f=hp(q,5 if j==0 else 14)
    centers=[]
    for y in rows:
        for x in cols:
            if mask[y-size:y+size+1,x-size:x+size+1].mean()>.04:continue
            centers.append([x,y])
    return f,np.array(centers),size

def design(P,deg):
    x,y=(P[:,0]-350)/200,(P[:,1]-400)/200
    return np.c_[np.ones_like(x),x,y] if deg==1 else np.c_[np.ones_like(x),x,y,x*x,x*y,y*y]
def robust(P,Q,weights,deg=2):
    A=design(P,deg)
    w=weights.copy()
    for scale in [9,6,4,3,2,1.6,1.4,1.4,1.4]:
        L=np.linalg.lstsq(A*w[:,None],Q*w[:,None],rcond=None)[0]
        dist=np.linalg.norm(A@L-Q,axis=1)
        w=weights/np.sqrt(1+(dist/scale)**4)
    return L

def position(L,P):
    return design(np.asarray(P),1 if len(L)==3 else 2)@L
def inv(L,xy):
    B=np.linalg.inv(L[1:3])
    pts=(xy-L[0])@B*200+[350,400]
    for k in range(10):pts+=(xy-position(L,pts))@B*200
    return pts
def offset(a,j,initial,radius,local=None):
    f,pix,w=patches(j)
    if local is not None:pix,w=local
    rng=np.arange(-w-radius,w+radius+1)
    xx,yy=np.meshgrid(rng,rng)
    cloud=np.c_[xx.ravel(),yy.ravel()]
    rows=[]
    for i,(x,y) in enumerate(pix):
        loc=position(initial,cloud+[x,y])
        z=cv2.remap(a,loc.reshape((*xx.shape,2)).astype('f'),None,cv2.INTER_LINEAR)
        match=cv2.matchTemplate(z,f[y-w:y+w+1,x-w:x+w+1],cv2.TM_CCOEFF_NORMED)
        _,score,_,(u,v)=cv2.minMaxLoc(match)
        def sub(s):
            if len(s)!=3:return 0
            return (s[0]-s[2])/(2*(s[0]-2*s[1]+s[2])+1e-12)
        du=sub(match[v,u-1:u+2]);dv=sub(match[v-1:v+2,u])
        ox,oy=u+du-radius,v+dv-radius
        ex,ey=position(initial,np.array([[x+ox,y+oy]]))[0]
        rows.append([x,y,ex,ey,score,ox,oy])
    rows=np.array(rows)
    return rows
def run(j,source,phase=0):
    a,dx,dy=ref(source)
    z=hp(dy-dx,8)
    H=basemap(j)
    L=np.r_[H@np.array([350,400,1]),H[:,:2].T.ravel()*200].reshape(3,2)
    # Every fifth nonoverlapping tile reserved. No heldout fit updates.
    for it in range(3):
        r=offset(z,j,L,([25,15,12] if j==0 else [38,27,22])[it])
        train=(np.arange(len(r))%5!=phase)
        keep=train & (r[:,4]>.30)
        LL=robust(r[keep,:2],r[keep,2:4],r[keep,4],deg=2)
        if it<2:L=LL
    return LL,r
