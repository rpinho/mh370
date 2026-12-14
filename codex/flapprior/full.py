from control import *
rows=[]
for y in (2013,2014):
 for day in range(1,362,8):
  base=dt.date(y,1,1)+dt.timedelta(days=day-1)
  if day<65:
   p=Path(f'../../flapearly/src/raw/{y}_{day:03}.dods')
   b=p.read_bytes();header,data=b.split(b'Data:\n')
   assert b'Int16 poc[lat = 144][lon = 360]' in header
   pieces=[]
   for n,k in [(51840,'i'),(144,'f'),(360,'f')]:
    assert struct.unpack_from('>ii',data)==(n,n)
    pieces.append(np.array(struct.unpack_from('>'+str(n)+k,data,8)));data=data[8+4*n:]
   raw,lat,lon=pieces
   assert not data and np.allclose(lat[48:96],-37-(np.arange(48)+.5)/24,rtol=0,atol=3e-5)and np.allclose(lon[120:240],89+(np.arange(120)+.5)/24,rtol=0,atol=3e-5)
   x=raw.reshape(144,360)[48:96,120:240]
   x=np.where(x==-32767,np.nan,(x+32000)/5)
  else:
   r,=[r for r in csv.DictReader(open('years.csv'if day<105 else 'late.csv'))if int(r['year'])==y and int(r['doy'])==day]
   p=Path(r['file']);b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==r['sha256']
   x,c=unpack(b)
  assert base.strftime('%Y%m%d').encode()in b[:240]
  rows.append([base.isoformat(),float(avg(x)),np.isfinite(x).mean(),str(p),hashlib.sha256(b).hexdigest()])
with open('full.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow('start weighted coverage file sha256'.split());w.writerows(rows)
assert len(rows)==92
for gate in [0,.25,.5,.75,.9]:
 order=sorted([r[:3]for r in rows if r[2]>=gate and np.isfinite(r[1])],key=lambda z:-z[1])
 print(gate,1+[x[0]for x in order].index('2014-03-22'),len(order),order[:3])
 assert order[0][0]=='2014-03-22'
assert all(80<z[1]<82 for z in rows if '2014-02-10'<=z[0]<='2014-03-14')
