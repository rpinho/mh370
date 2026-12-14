from base import *
if __name__=='__main__':
 for src in ('ETO','GMT'):
    a,dx,dy=ref(src)
    shade=hp(dy-dx,8)
    for j,photo in enumerate(images):
        if j==0:photo=photo[180:555,100:550]
        field=hp(cv2.cvtColor(photo,cv2.COLOR_BGR2GRAY).astype('f'),5 if j==0 else 12)
        scores=[]
        for scale in np.linspace(.48,.61,14) if j==0 else np.linspace(2,3.6,17):
            sub=cv2.resize(field,None,fx=1/scale,fy=.84/scale,interpolation=cv2.INTER_LINEAR)
            h,w=sub.shape
            r=shade[:,:] if j==0 else shade[480:1200,500:1450]
            m=cv2.matchTemplate(r,sub,cv2.TM_CCOEFF_NORMED)
            _,q,_,(x,y)=cv2.minMaxLoc(m)
            scores.append((round(q,4),round(scale,3),x,y))
        print(src,j,sorted(scores,reverse=True)[:6])
