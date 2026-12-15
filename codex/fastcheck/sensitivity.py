"""Frozen starting location and one-at-a-time changes after the last contact."""
from controls import best
from signals import *
from solve import trace
if __name__=='__main__':
    q,sec=best()
    with open(Path(__file__).parent/'examples.csv') as f:row=next(csv.DictReader(f))
    site=SITES['A']
    rows=[]
    for name,v in [('A',q),('recover_12s',replace(q,recovery=12)),('recover_15s',replace(q,recovery=15)),
        ('recover_17s',replace(q,recovery=17)),('recover_20s',replace(q,recovery=20)),
        ('no_bank',replace(q,turn=0)),('glide_4deg',replace(q,glide=4)),
        ('glide_3deg',replace(q,glide=3)),('no_recovery',replace(q,glide=epochs(q,calibrate(q))(DELTA+1)[0]/D))]:
        r=simulate(v,5.,.5)
        path=trace(v,5.,r,.05)
        x,y=walk(float(row['first_lon']),float(row['first_lat']),path[:,4],path[:,5],path[:,1])
        err=GEO.inv(*site,x,y)[2]
        rows.append(dict(case=name,after_second_s=r.t[-1]-DELTA,peak_KCAS=path[:,12].max(),
            max_n=path[:,9].max(),min_n=path[:,9].min(),end_lon=x,end_lat=y,miss_A_m=err))
    assert rows[0]['miss_A_m']<2.
    print(*[np.round(list(r.values())[1:],3) for r in rows],sep='\n')
    save('sensitivity',rows)
