from base import *
photo=images[1]
field=hp(cv2.cvtColor(photo,cv2.COLOR_BGR2GRAY).astype('f'),14)
field[80:630,250:720]=0
field[440:570,540:976]=0
field[:90,:320]=0
field[620:,:450]=0
field[630:,850:]=0
a,dx,dy=ref('ETO')
target=np.float32([hp(z,8)[460:1280,430:1490]for z in [dy,dx]])
scores=[]
for sc in np.arange(1.1,2.2,.025):
 for rot in range(-10,11,2):
    mat=cv2.getRotationMatrix2D((529,360),rot,1/sc)
    mat[0,2]-=529-360
    mat[1,2]-=360-270
    mat[1]*=.83
    block=cv2.warpAffine(field,mat,(720,448))
    mx,my=[cv2.matchTemplate(z,block,cv2.TM_CCOEFF_NORMED) for z in target]
    q=np.hypot(mx,my)
    _,p,_,(x,y)=cv2.minMaxLoc(q)
    scores.append((round(p,4),round(float(sc),3),rot,x+790,y+684,round(float(mx[y,x]),3),round(float(my[y,x]),3)))
print(sorted(scores,reverse=True)[:16])
