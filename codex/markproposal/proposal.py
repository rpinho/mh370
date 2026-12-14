"""Piecewise conditional importance proposal in the prior unit 5-cube."""
from dataclasses import dataclass
import numpy as np
from scipy.special import gammaln, softmax, logsumexp

# Lat2 and FL index the cells. Conditional variables are lon2, track, Mach.
A, B = [0,4], [1,2,3]

def linearize(x, fn, active=range(5), eps=0.0001):
    y = np.concatenate([x]+[x+np.eye(5)[j]*eps for j in active])
    h = fn(y).reshape((1+len(active),len(x),-1))
    return h[0], ((h[1:]-h[:1])/eps).transpose(1,2,0)

def fit(x, fn, steps=4):
    x = x.copy()
    for _ in range(steps):
        r, J = linearize(x, fn, B)
        # Damped local fit. Only the *centers* are bounded for stability.
        update = np.linalg.solve(J.transpose(0,2,1)@J + np.eye(3),
                                 J.transpose(0,2,1)@r[...,None])[...,0]
        x[:,B] = np.clip(x[:,B] - update, -.2, 1.2)
    return x

@dataclass
class Proposal:
    nlat: int
    nfl: int
    x: np.ndarray
    shift: np.ndarray
    L: np.ndarray
    mass: np.ndarray
    # Defensive components: uniform cells and a full independent prior.
    prior: float = .01
    df: float = 6.

    def center(self,x,index):
        return (self.x[index][:,B] +
                (self.shift[index]@(x[:,A]-self.x[index][:,A])[...,None])[...,0])

    def logq(self,x):
        index = np.floor(x[:,A]*[self.nlat,self.nfl]).astype(int)
        index = index[:,0]*self.nfl + index[:,1]
        d = x[:,B] - self.center(x,index)
        L = self.L[index]
        zz = np.linalg.solve(L,d[...,None])[...,0]
        t = self.df
        logt = (gammaln((t+3)/2)-gammaln(t/2)-1.5*np.log(t*np.pi)
                -.5*(t+3)*np.log1p((zz*zz).sum(1)/t)
                -np.log(L.diagonal(axis1=1,axis2=2)).sum(1))
        loglocal = logt+np.log(len(self.mass)*self.mass[index])
        inside = ((x>=0)&(x<1)).all(1)
        return np.logaddexp(np.log1p(-self.prior)+loglocal,
                            np.where(inside,np.log(self.prior),-np.inf))

    def sample(self,rng,n):
        i = rng.choice(len(self.mass),n,p=self.mass)
        x = self.x[i].copy()
        x[:,A] += (rng.random((n,2))-.5)/[self.nlat,self.nfl]
        z = rng.normal(size=(n,3)) * np.sqrt(self.df/rng.chisquare(self.df,(n,1)))
        x[:,B] = self.center(x,i) + (self.L[i]@z[...,None])[...,0]
        mask = rng.random(n) < self.prior
        x[mask] = rng.random((mask.sum(),5))
        return x

def proposal(fn, nlat, nfl, scale=1.10, temp=1.7, floor=.20, steps=4, origin=.5):
    x = np.full((nlat*nfl,5),origin,dtype=float)
    x[:,A] = (np.indices((nlat,nfl)).reshape(2,-1).T+.5)/[nlat,nfl]
    x = fit(x,fn,steps)
    r,J = linearize(x,fn)
    F = J[:,:,B]
    cov = np.linalg.inv(F.transpose(0,2,1)@F + np.eye(3))
    proj = cov@F.transpose(0,2,1)
    x[:,B] -= (proj@r[...,None])[...,0]
    shift = -proj@J[:,:,A]
    L = np.linalg.cholesky(cov)*scale
    # Estimate the marginal mass, suppress centers outside the box.
    z = (np.clip(x[:,B],0,1)-x[:,B])/np.sqrt(cov.diagonal(axis1=1,axis2=2))
    rough = -.5*((r*r).sum(1)+(z*z).sum(1))/temp + np.log(L.diagonal(axis1=1,axis2=2)).sum(1)
    mass = floor/len(x)+(1-floor)*softmax(rough)
    return Proposal(nlat,nfl,x,shift,L,mass)

def normalize(logw):
    if not np.isfinite(logsumexp(logw)):
        raise ValueError("zero or nonfinite total weight")
    return softmax(logw)

def ess(w):
    return float(w.sum()**2/(w@w))
