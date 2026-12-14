from core import *
from scipy.optimize import minimize_scalar
def contours(y,h,t,ep,us):
 a=state(-30.584+t*delay,ep)[0];r=(us+495679)*C/2e6-norm(a-ground)
 q=vec(0,y,h);x=q[...,0];z=q[...,2]
 ang=np.arccos((x*x+norm(a[:2])**2+(z-a[-1])**2-r*r)/(2*x*norm(a[:2])))
 return np.rad2deg(ang+np.arctan2(a[1],a[0]))
def closest(x,y,us=18400):
 def f(lat):
  return g.inv(x,y,contours(lat,0,0,'hermite',us),lat)[2]
 z=minimize_scalar(f,bounds=(y-2,y+2),method='bounded')
 assert z.success and abs(z.x-y)<1.8
 return np.sign(terms(x,y,0.,0,'hermite')[0]-us)*z.fun
def read(n):return list(csv.DictReader(open(n+'.csv')))
def vars(ep):
 S=[state(-30.584+delay*i,ep)for i in range(2)]
 d=35e6
 assert min([norm(s)-6.4e6 for s,v in S]+[norm(ideal)-6.4e6])>d
 eps=(max(norm(s-ideal)for s,v in S)+14000)/d
 return S,d,eps
