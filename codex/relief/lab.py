from line import *
rng=np.random.default_rng(53021);n=4096
y=np.arange(1,n+1)+.0
height=rng.uniform(5,110,n)
z=np.zeros((n+2,15));z[1:-1,6]=height
x=rng.uniform(.25,4,n);u=rng.uniform(7,12,n)
true=height*(u-x)/(6-x)
def calc(z):return horizon(z,x,y,u,y)
assert abs(calc(z)-true).max()<1e-9
assert abs(horizon(z,u,y,x,y)-height*(u-x)/(u-6)).max()<1e-9
for slope in [0,-17,22]:
 grid=slope*np.indices(z.shape)[1]-4000
 assert max(calc(grid))<1e-8 and abs(calc(z+grid)-true).max()<1e-8
match=lambda a:sum(abs(a-true)<1e-6)
assert match(calc(z)[rng.permutation(n)])<6
assert match(rng.uniform(0,200,n))<5
assert max(calc(z.T.T*0))==0
# The same flat sampled bed may omit a 60 m triangular spike at half range.
assert 60/.5>100
assert abs(horizon(z.T,y,x,y,u)-true).max()<1e-9
z[1,4]=np.nan
assert np.isnan(calc(z)[0])
# Diagonal over a saddle. Required height attained at the zero endpoint limit.
g=np.array([[0.,10.,0.],[10.,0.,0.],[0.,0.,0.]])
assert abs(horizon(g,0.,0.,np.array([1.]),np.array([1.]))[0]-20)<1.e-10
print(n,'planted',match(calc(np.nan_to_num(z))),'shuffled',match(calc(z)[rng.permutation(n)]))
