from test import *
lab()
a=np.load('fixes.npz');b=np.load('../../fix01/src/fixes.npz')
for k in ('xy','times'):assert np.array_equal(a[k],b[k][:-1])
assert b['times'][-1]-a['times'][-1]==1800
xy=b['xy'];z=list(csv.DictReader(open('pred.csv')))
v,h=step(xy[-2:-1],xy[-1:],'ellipsoid')
print('new speed and heading',v,h)
r=np.array([[float(i['lon']),float(i['lat'])] for i in z])
d=geo.inv(*r.T,*np.repeat(xy[-1:],4,axis=0).T)[2]
d2=step(r,np.repeat(xy[-1:],4,axis=0),'sphere')[0]*926
assert np.max(abs(d2-d)/d)<.006
for i,row in enumerate(z):print(row['method'],round(d[i],1),round(d2[i],1),d[i]<=1500)
v,h=step(xy[:-1],xy[1:],'ellipsoid')
print('last 5 kt',v[-5:],'last 5 headings',h[-5:])
for speed in [10,12.2,15,18,20,25,30]:
 # Six positions, five chords. Maximum stationary time within one half hour or split across two consecutive intervals
 transit=30*np.maximum(0,1-np.maximum(v[-5:]-300/926,0)/speed)
 print(speed,'max stop per half hour at ±150m',round(max(transit),3),'across interior fix',round(max(transit[1:]+transit[:-1]),3))
