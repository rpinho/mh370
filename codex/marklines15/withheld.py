from archive import *
from outcomes import read
def main():
    reports=np.vstack(load())
    tr=reports[(reports[:,3]>=1.3)&(reports[:,3]<=2.4)&(reports[:,4]>=0)&(reports[:,4]<360)]
    en=np.array([project(lat,lon,tr[:,1],tr[:,2]) for lat,lon in centers()])
    d=np.linalg.norm(en,axis=2)
    free=d.min(0)>2000
    with open('withheld.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id crossing original_offset pitch fitted_offset residual_m valid'.split())
        for h in read('surface'):
            if h['gap_limit']!='2.5':continue
            t=(datetime.fromisoformat(h['time'])-zero).total_seconds()/3600
            idx=int(h['id'])-1
            use=free&(d[idx]<=15000)&(np.abs(tr[:,0]-t)>12)
            deg=mode(tr[use,4])
            use&=abs(wrap(tr[:,4]-deg))<=10
            ang,p,off,s,k,_,_=fit(en[idx,use],deg)
            z=float(h['offset_m'])
            w.writerow([idx+1,h['time'],z,p,round(off,3),round(wrap(z-off,p),3),int(s>=.5 and k>=4 and use.sum()>=20)])
    valid=[h for h in read('withheld') if h['valid']=='1']
    print('omit 12 h around each crossing',len(valid),'within 100m',sum(abs(float(h['residual_m']))<100 for h in valid))
    arr=read('fit')
    print('distinct geometric line pitches',sorted({r['pitch'] for r in arr}))
    print('aligned within 40m',sum(abs(float(q['offset']))<40 for q in arr))
    print('within-pair along separation (m)',np.round(abs(np.array([float(r['dist'])*np.sin(np.deg2rad(float(s['error_deg']))) for r,s in zip(targets(),arr)])),1))
    print('14/15 longitudinal and lateral difference (m)',np.round(rotate(project(*centers()[13],centers()[14:15,1],centers()[14:15,0]),float(arr[13]['fitted'])),1).ravel())
if __name__=='__main__':main()
