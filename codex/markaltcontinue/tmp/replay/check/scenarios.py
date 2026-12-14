from link import *
zoom=(.16,40,.08)
def test(out,angles,t,mir,model='pch',ft=0.,yaw=(0,0),pos=site):
    T,A,S=(x.ravel() for x in np.meshgrid(t,angles,mir))
    B,F=raw(source(model,ft),T,A,S,out,pos,yaw)
    z=abs(margins(B)).max((0,2,3))
    x,y=minExtra(F)
    return T,A,S,B,F,z,x,y
if __name__=='__main__':
    out,_=profile(roll=2.25,hold=500,zoom=zoom)
    print(out)
    def fits(site):
        for yaw in [(0,0),(-.5,.5),(.5,-.5)]:
            T,A,S,B,F,z,x,y=test(out,np.arange(100,241,.25),np.arange(303.47,303.531,.002),[-1,1],ft=.499,yaw=yaw,pos=site)
            j=np.where(z<=1,x,np.inf).argmin();print('near',yaw,z[j],x[j],A[j],S[j],T[j])
        T,A,S,B,F,z,x,y=test(out,np.arange(0,360,.5),np.arange(405,416,.125),[1],model='s2',pos=site)
        score=np.maximum(z,np.abs(F-np.array([182,-2])).max((0,2))/13)
        j=score.argmin();print('free',score[j],z[j],x[j],A[j],S[j],T[j],F[:,j,:],B[:,j,:])
    for pos in [site,(92.1835,-36.05325),(92.2244625,-36.0908625)]:fits(pos)
