"""Ensure the new cross-track component uses one common geodetic origin."""
from flight import *
x=(92.4364103112798,-35.86657985183553)
a=delta(ORIGIN,END)
u=a/np.linalg.norm(a);p=np.array([-u[1],u[0]])
good=p@(delta(ORIGIN,x)-a);bad=p@delta(END,x)
print('cross components at common vs mixed origins',good,bad)
assert abs(abs(good)-1.259)<.005 and abs(bad)<.04
for v in json.load(open('fine.json')):assert min(v['x'][:-1])>=.05
