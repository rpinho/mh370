import csv, math, re, statistics, struct
from pathlib import Path
from datetime import datetime,timedelta
def independently(path):
    z=path.read_text().splitlines()
    first=datetime.strptime(path.stem,'%Y%j')
    assert z[0]==f'Dataset: AQUA_MODIS.{first:%Y%m%d}_{first+timedelta(days=7):%Y%m%d}.L3m.8D.POC.poc.4km.nc'
    x=[float(tok)for tok in z[1].split(',')[1:]]
    assert len(x)==1082 and len(z)==244
    groups=[int((p-69)//5) if 69<p<114 else -1 for p in x]
    payload=path.with_suffix('.dods').read_bytes().split(b'Data:\n')[1]
    obs=[[]for _ in range(45)]
    rows=0
    for line in z[2:]:
        key,*v=line.split(',')
        lat=float(re.fullmatch(r'poc.poc\[poc.lat=([0-9.-]+)\]',key)[1])
        if not -43<lat<-33:continue
        i=9*int((-lat-33)//2)
        nums=[int(val) for val in v]
        assert len(nums)==1082
        assert tuple(nums[1:-1])==struct.unpack_from('>1080i',payload,8+rows*4320)
        for col,a in zip(groups,nums):
            if col!=-1:obs[i+col].append(a)
        rows+=1
    assert rows==240
    means=[];invalid=0
    for r in obs:
        assert len(r)==5760
        a=[k for k in r if -32000<=k<=-27000]
        invalid+=len(r)-len(a)-r.count(-32767)
        means.append((len(a),sum(a)/len(a)*struct.unpack('f',struct.pack('f',.2))[0]+6400 if a else None))
    assert invalid=={2013:3,2014:6,2015:1,2016:1}.get(first.year,0)
    return means
def verify():
    records=list(csv.DictReader(open('boxes.csv')))
    assert len(records)==990
    obs=[independently(p)for p in sorted(Path('../raw').glob('*.ascii'))]
    assert len(obs)==22
    total=0
    for r in records:
        j=int(r['year'])-2003;k=int(r['id'])
        n,m=obs[j][k]
        assert int(r['valid'])==n
        assert abs(m-float(r['mean']))<1e-8 if n else math.isnan(float(r['mean']))
        train=[g[k][1]for i,g in enumerate(obs)if i!=j and g[k][0]>=2880]
        if n>=2880 and len(train)>=15:
            assert abs(float(r['pct'])-100*(m/statistics.median(train)-1))<1e-8
            assert abs(float(r['z'])-(m-statistics.mean(train))/statistics.stdev(train))<1e-8
            assert int(r['temporal_rank'])==1+sum(v>m for v in train)
            total+=1
        else:
            assert r['temporal_rank']=='NA' and math.isnan(float(r['pct']))
    print('Independent check',len(records),'box-years;',total,'eligible changes, z values and ranks matched. Packed equal:',len(obs)*240*1080)
if __name__=='__main__':verify()
