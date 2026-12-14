import numpy as np
from scipy.optimize import linprog
from scipy.sparse import coo_matrix
import csv
G=9.80665
FT=0.3048
LO=-3.5*G
HI=1.5*G
JLIST=[1.,1.5,2.,2.5,3.,4.,5.]+[G*x for x in [.1,.25,.5,1,2,4]]
K=1/(18*np.sqrt(3))
def save(f,rows):
    with open(f,'w') as fp:
        w=csv.DictWriter(fp,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        for row in rows:w.writerow({k:round(float(v),8) if isinstance(v,(float,np.floating)) else v for k,v in row.items()})

def future(y,J,L):
    # Earliest time after the hold when velocity reaches zero from below.
    h,v,a=y
    assert v<0 and a<=HI+1e-7 and J>0 and L>=0
    u=v+a*L
    r=max((HI-a)/J,0.)
    if u>=0:
        s=0.
        t=-v/a
    elif u+a*r+J*r*r/2>=0:
        t=L+(-a+np.sqrt(a*a-2*J*u))/J
        s=t-L
    else:
        t=L+r-(u+a*r+J*r*r/2)/HI
        s=r
    end=t-s if t<=L else L+s
    over=max(0.,t-end)
    # For fixed time t, full unsaturated jerk arc minus the excess after cap.
    b=h+t*v+a*t*t/2+J*(max(t-L,0.)**3-over**3)/6
    grad=np.array([1.,t,(t*t-over**2)/2])
    return b,t,grad

class Model:
    def __init__(self,H,E,J,m,outer):
        # h,v,a on a mesh. Outer necessary moment inequalities, inner exact constant-cell jerk.
        n=(len(H)-1)*m
        dt=1/m
        self.J=J
        self.m=m
        self.outer=outer
        self.n=n
        self.D=3*n+4 # last is a free epigraph variable for minimum height
        self.bounds=[(None,None),(None,None),(LO,HI)]*(n+1)+[(None,None)]
        for j,h in enumerate(H):self.bounds[3*j*m]=(h-E,h+E)
        self.rows=[];self.cols=[];self.vals=[];self.rhs=[]
        for i in range(n):
            k=3*i
            # The three local expressions are delta acceleration, velocity
            # trapezoid residual and cubic Hermite height residual.
            A=np.array([0,0,-1,0,0,1.])
            V=np.array([0,-1,-dt/2,0,1,-dt/2])
            Y=np.array([-1,-dt/2,-dt*dt/12,1,-dt/2,dt*dt/12])
            for sign in [1,-1]:
                self.add(k,sign*A,J*dt)
                if outer:
                    for z in [-1.,-.5,0.,.5,1.]:
                        self.add(k,sign*V+(z*dt/2)*A,(1+z*z)*J*dt*dt/4)
                    self.add(k,sign*Y,K*J*dt**3)
                else:
                    self.add(k,sign*V,0.)
                    self.add(k,sign*Y,0.)
    def add(self,k,arr,b):
        for j,r in enumerate(arr):
            if r:
                self.rows.append(len(self.rhs));self.cols.append(j+k);self.vals.append(r)
        self.rhs.append(b)
    def solve(self,obj):
        c=np.zeros(self.D)
        c[-len(obj):]=obj
        a=coo_matrix((self.vals,(self.rows,self.cols)),shape=(len(self.rhs),self.D)).tocsr()
        onlyeq=(np.arange(len(self.rhs))<6*self.n)&((np.arange(len(self.rhs))%3)!=0)&(not self.outer)
        inputs=dict(A_ub=a[~onlyeq],b_ub=np.array(self.rhs)[~onlyeq],bounds=self.bounds)
        if not self.outer:
            inputs.update(A_eq=a[onlyeq & ((np.arange(len(self.rhs))%6)<3)],b_eq=np.zeros(self.n*2))
        result=linprog(c,**inputs,method='highs',
            options={'primal_feasibility_tolerance':1e-9,'dual_feasibility_tolerance':1e-9})
        if not result.success and result.status!=2:
            result=linprog(c,**inputs,method='highs-ipm',
                options={'presolve':False,'primal_feasibility_tolerance':1e-8,'dual_feasibility_tolerance':1e-8})
        if result.status==2:return None
        if not result.success:raise ValueError((self.n,self.J,self.outer,obj,result.message))
        assert (a@result.x-np.array(self.rhs)).max()<5e-8
        return result.x
    def limits(self):
        xs=[self.solve(obj) for obj in [[1,0,0],[-1,0,0],[1,0],[-1,0]]]
        if xs[0] is None:
            assert all(x is None for x in xs)
            return None
        return np.array([xs[j][-3+j//2] for j in range(4)]),xs[1]
    def best(self,init,lag):
        # Maximize upper supporting planes for concave terminal continuation.
        x=init
        for it in range(50):
            y=x[-4:-1]
            b,t,grad=future(y,self.J,lag)
            if it and x[-1]<=b+2e-7:return x,b,t,it
            self.add(self.D-4,np.r_[-grad,1.],b-grad@y)
            x=self.solve([-1.])
            assert x is not None
        raise ArithmeticError('nonconvergent')
