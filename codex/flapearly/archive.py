from source import *
def save(name,rows):
 with open(name+'.csv','w')as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader()
  for r in rows:w.writerow({k:'%.10g'%v if isinstance(v,(float,np.floating))else v for k,v in r.items()})
def retrieve():
 out=[];pixels=[]
 for y in years:
  for d in doys:
   files=[Path('raw')/f'{y}_{d:03d}.{fmt}'for fmt in ('dods','das')]
   data,attr=[p.read_bytes() for p in files]
   a=attrs(attr);assert len(a)==10
   assert a['product_name'].encode() in data[:230] and a['product_name'] in url(y,d,'das')
   assert a['units']=='mg m^-3' and a['processing_version'].startswith('R2022')
   assert abs(float(a['scale_factor'])-.2)<1e-7 and float(a['add_offset'])==6400 and int(a['_FillValue'])==-32767
   assert (int(a['valid_min']),int(a['valid_max']))==(-32000,-27000)
   z,lat,lon=decode(data)
   if y==2014 and d==1:
    u,v,w=decode(Path('sample.dods').read_bytes(),(3048,3096,6456,6576))
    assert np.array_equal(u,z[48:96,120:240]) and np.array_equal(v,lat[48:96]) and np.array_equal(w,lon[120:240])
    raw=Path('axes.dods').read_bytes().split(b'Data:\n')[1]
    assert np.array_equal(lat,np.frombuffer(raw,'>f4',144,8)) and np.array_equal(lon,np.frombuffer(raw,'>f4',360,16+144*4))
   pixels.append(z)
   out.append(dict(year=y,doy=d,url=url(y,d,'dods'),sha256_dods=hashlib.sha256(data).hexdigest(),sha256_das=hashlib.sha256(attr).hexdigest(),**a))
 save('manifest',out)
 return np.array(pixels).reshape(22,8,144,360)
if __name__=='__main__':
 v=retrieve()
 print(np.sum((v<-32000)&(v!=-32767)),np.sum(v>-27000))
