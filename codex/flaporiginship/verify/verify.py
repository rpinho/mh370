import csv, re, json, datetime as dt
from pathlib import Path
source=Path('source')
track=list(csv.DictReader((source/'fncm.csv').open()))
assert len(track)==1418
print("input",len(track),track[0],track[-1])
catalogue=json.loads((source/'datacite_2014.json').read_text())
assert catalogue['meta']['total']==len(catalogue['data'])
ships=[row['attributes'] for row in catalogue['data'] if "Atalante" in str(row['attributes']['titles'])]
def overlaps(box):
    return all(box["westBoundLongitude"]<=round(float(x["longitude"]),1)<=box["eastBoundLongitude"]
        and box["southBoundLatitude"]<=round(float(x["latitude"]),1)<=box["northBoundLatitude"] for x in track)
hits=[s['doi'] for s in ships if any(overlaps(b['geoLocationBox']) for b in s['geoLocations'])]
print('DataCite 2014 publications, Atalante, boxes covering all positions rounded to 0.1 deg',len(catalogue['data']),len(ships),hits)
assert hits==['10.17600/14001100']
page=(source/'14001100.html').read_text()
for key in ('31/10/2014 - 04/12/2014','Port of return : Saint-Denis (Réunion)','Port of departure : Maputo','GPS différentiel','WGS84'):
    assert key in page
for row in re.findall(r'<tr>(.*?)</tr>',page,re.S):
    if re.search(r'value="(?:215118_1|215119_[12]|208062_1)"',row):
        print(' '.join(re.sub('<[^>]*>',' ',row).split()))
        assert 'Restricted access' in row
for day in [1,2,3]:
    files=sorted(set(re.findall(r'\w+_D2014120'+str(day)+r'_T\d{6}\.nav',page)))
    print('nav filenames, by day',day,len(files),files[0],files[-1])
rows=[[y.strip() for y in re.findall(r'<TD>(.*?)</TD>',x)] for x in (source/'total.html').read_text(encoding='latin1').splitlines() if '<TD>' in x]
dated=[r for r in rows if r[2]<='2014/12/03' and r[3]>='2014/12/01']
print('JASADCP',len(rows),'Atalante starts',[r[2] for r in rows if "ATALAN" in r[1]])
print('JASADCP date overlaps',len(dated),sorted(set(tuple(r[1:6]) for r in dated)))
assert not re.search('atalan|FNCM|PAMELA',(source/'codas.html').read_text(),re.I)
import numpy as np,netCDF4 as nc
for f in sorted(source.glob('DM*.nc')):
    with nc.Dataset(f) as d:
        t=d['DAYD'][:]
        assert d['REFERENCE_DATE_TIME'][:].tobytes()==b'19500101000000'
        print('FRESH',d.SHIP_CALL_SIGN,len(t),[str(dt.datetime(1950,1,1)+dt.timedelta(days=float(v))) for v in (t.min(),t.max())])
from collections import defaultdict
tt=np.array([(dt.datetime.fromisoformat(x['time'])-dt.datetime(2014,12,1,tzinfo=dt.timezone.utc)).total_seconds() for x in track])
xy=np.array([[float(x['longitude']),float(x['latitude'])] for x in track])
assert np.all(np.diff(tt)>0)
matches=defaultdict(list)
for line in (source/'box.txt').read_text().splitlines():
    if not line[8:12].strip():continue
    t=(int(line[6:8])-1)*86400+36*int(line[8:12])
    if tt[0]<=t<=tt[-1]:
        matches[line[34:43].strip()].append((t,int(line[17:23])/100,int(line[12:17])/100))
def distance(rows):
    t,x,y=np.array(rows).T
    dx=np.radians(x-np.interp(t,tt,xy[:,0]))
    a,b=np.radians(y),np.radians(np.interp(t,tt,xy[:,1]))
    return 12742*np.arcsin(np.sqrt(np.sin((a-b)/2)**2+np.cos(a)*np.cos(b)*np.sin(dx/2)**2))
for key,rows in sorted(matches.items()):
    ds=distance(rows)
    print('ICOADS id, n, km min median max',key,len(rows),np.round(np.quantile(ds,[0,.5,1]),3))
# Selected retrospectively. Scrambling tests matching logic, not significance.
rng=np.random.default_rng(124579)
for key,limit in [('4069',1.),('BATFR53',8.)]:
    rows=np.array(matches[key])
    assert len(rows)==42 and max(distance(rows))<limit
    nulls=signals=0
    for _ in range(2000):
        r=rows.copy()
        rng.shuffle(r[:,0])
        nulls+=int(max(distance(r))<limit)
        r=rows.copy()
        for k in [1,2]:
            r[:,k]=np.interp(r[:,0],tt,xy[:,k-1])+rng.uniform(-.005,.005,len(r))
        signals+=int(max(distance(r))<limit)
    print(key, 'UTC first/last', [str(dt.datetime(2014,12,1)+dt.timedelta(seconds=float(t))) for t in [min(rows[:,0]),max(rows[:,0])]],'null passes, synthetic recoveries per 2000', nulls,signals)
    assert nulls==0 and signals==2000
