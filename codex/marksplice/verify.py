from fractions import Fraction as F
from pathlib import Path
from zipfile import ZipFile
from io import TextIOWrapper
import csv
def read(fn):return [list(map(F,row)) for row in list(csv.reader(open(fn)))[1:]]
def bernstein(A,B):
    # h evaluated in normalized time on a one-second interval.
    def side(s,z):
        _,h,v,a,j=s
        return [h,h+z*v/7,h+2*z*v/7+a/42,h+3*z*v/7+3*a/42+z*j/210]
    return side(A,1)+side(B,-1)[::-1]
def diff(c):
    return [(y-x)*(len(c)-1) for x,y in zip(c,c[1:])]
def test():
    orig,zipname=[x.split()[-1] for x in Path('INPUTS').read_text().splitlines()]
    with ZipFile(zipname) as z:
        h=[F(row[-1])*F('0.3048') for row in list(csv.reader(TextIOWrapper(z.open('Case 04.csv'))))[1:]]
    seq=read('exact.csv')
    knots={x[0]:x for x in seq}
    prior={x[0]:x for x in read(orig)}
    assert all(knots[F(i)][1]==v for i,v in enumerate(h))
    assert all(knots[k]==prior[k] for k in [298,F('303.5'),F('311.527'),317])
    assert len(seq)==len(knots) and seq[0][0]==0 and seq[-1][0]==453
    caps=[0,0]
    for a,b in zip(seq,seq[1:]):
        t,x,y,z,j=a
        dt=b[0]-t
        assert dt>0
        if 288<=t<327:
            # Exact midpoint quadrature with Simpson weights. The highest power
            # integrated here is cubic.
            j1=b[4];jm=(j+j1)/2
            integ=lambda k:dt**(k+1)*(j+4*jm/2**k+j1*0**k)/6
            assert b[1]==x+y*dt+z*dt*dt/2+integ(2)/2
            assert b[2]==y+z*dt+integ(1)
            assert b[3]==z+integ(0)
            assert max(abs(z),abs(z+j*dt/2),abs(b[3]))<=6
            assert max(abs(j),abs(j1))<F('25.087')
        else:
            assert dt==1
            p=bernstein(a,b)
            for order in range(4):
                assert p[0]==a[order+1] and p[-1]==b[order+1]
                if order>=2:caps[order-2]=max(caps[order-2],*map(abs,p))
                p=diff(p)
    print('all chart observations, burst jets, Simpson constraints and exterior continuity verified')
    print('Bernstein bounds outside [288,327]',list(map(float,caps)))
    second=[abs(a-2*b+c) for a,b,c in zip(h,h[1:],h[2:])]
    print('global necessary |a| peak',float(max(second)),'near time',second.index(max(second))+1)
    for rec in csv.DictReader(open('bounds.csv')):
        t,x,v,a,j=knots[F(rec['t'])]
        d=t-int(t)
        terms=[(2*(h[int(t)]-x+v*d)/d**2,d),(2*(h[int(t)+1]-x-v*(1-d))/(1-d)**2,1-d)]
        # Jerk is nonzero at both bursts. In the direction reducing acceleration,
        # the maximum permitted -6 bound forces a rapid jerk change.
        S=j*j/(2*(6+a))
        assert (abs(j)/S)<min(d,1-d)
        print('necessary Lipschitz constant for fixed burst jerk',float(t),float(S))
        for fixed in [False,True]:
            J=F(rec['J_lower_fixed_a' if fixed else 'J_lower_free_a'])
            lo,hi=(a,a) if fixed else (F(-6),F(6))
            # Independently invert upper envelopes, integrating piecewise quadratics.
            for y,D in terms:
                for s in [-1,1]:
                    left,right=F(-6),F(6)
                    for _ in range(60):
                        r=(left+right)/2
                        z=min((6-r)/J,D)
                        area=r*z*(2*D-z)+J*z*z*(D-F(2,3)*z)+6*(D-z)**2
                        if area<s*y*D*D:left=r
                        else:right=r
                    if s==1:lo=max(lo,left)
                    else:hi=min(hi,-left)
            assert lo>hi
    print('necessary jerk inequalities confirmed for fixed and free epoch acceleration')
if __name__=='__main__':test()
