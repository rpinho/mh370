import numpy as np,datetime as dt
def choose(s):
    a=np.loadtxt('../'+s+'a.pas',usecols=(1,2,5,6))
    inc=np.deg2rad(dict(j2=66.04,c2=92,sa=98.55)[s])
    y=np.deg2rad(-35.55);ph=np.arcsin(np.sin(y)/np.sin(inc))
    for c,p,t,x in a:
        tm=dt.datetime(1985,1,1)+dt.timedelta(seconds=t)
        if not dt.datetime(2014,3,7)<=tm<=(dt.datetime(2014,4,1) if s=='c2' else dt.datetime(2014,3,24)):continue
        adj=np.rad2deg(np.arctan(np.cos(inc)*np.tan(ph)))-np.rad2deg(ph)*(6745 if s=='j2' else 6000)/86164
        lon=x+adj*(1 if p%2 else -1)
        if (tm<dt.datetime(2014,3,24) and abs(lon-92.25)<5.5) or (s=="c2" and abs(lon-89.25)<3):
            print(f'raw/{s}p{int(p):04}c{int(c):03}.nc https://www.star.nesdis.noaa.gov/pub/sod/lsa/rads/data/{s}/a/c{int(c):03}/{s}p{int(p):04}c{int(c):03}.nc')
for s in ['j2','c2','sa']: choose(s)
