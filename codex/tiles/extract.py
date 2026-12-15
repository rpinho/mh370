"""Recover GA 5 m visualization imagery at two recorded features using the northern replay utilities."""
import sys,json,hashlib,os
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here.parent/'north')
sys.path.insert(0,str(Path.cwd()))
import north
from north import locate,coords,idx,stitch,fetch,np
from archive import Remote
names=['FE0194','FE0196']
targets={f['properties']['CONTACT_RE']:f['geometry']['coordinates'] for f in json.loads((here/'p2.geojson').read_text())['features'] if f['properties']['CONTACT_RE'] in names}
def crop(i,name,start=None,length=None):
    coords.clear()
    coords['A']=targets[name]
    if start is not None:
        src=Remote();src.seek(start)
        buf=src.read(length);north.fetch=lambda _:buf
    else:north.fetch=fetch
    if i==3:
        import struct,collections
        raw=north.recover(north.fetch(i))
        r=north.Raster(i,0)
        key=idx(r,*targets[name])
        unq=collections.Counter(map(int,r.p[325]))
        off=collections.Counter()
        cand=np.flatnonzero((r.p[325]>3000)&(r.p[325]<270000))
        for j in cand[np.argsort(abs(cand-key))][:900]:
            n=int(r.p[325][j])
            if unq[n]!=1:continue
            sig=struct.pack('<I',n)+bytes([120])
            a=raw.find(sig)
            if a>65536 and raw.find(sig,a+1)==-1:off[int(r.p[324][j])-a-4]+=1
            if off and off.most_common(1)[0][1]>=8:break
        dx,count=off.most_common(1)[0]
        assert count>=8
        r.p[324]=r.p[324].astype('int64')-dx;r.data=raw
    else:r=locate(i)
    z,x,y=stitch(r,1050)
    print(name,i,z.shape,hashlib.sha256(z.tobytes()).hexdigest(),flush=True)
    np.savez_compressed(here/(name+'_'+str(i)+'.npz'),z=z,x=x,y=y)
if __name__=='__main__':
    crop(0,'FE0196')
    crop(0,'FE0194',204000000,18000000)
    crop(1,'FE0196')
    crop(1,'FE0194',1729459444,21000000)
    crop(2,'FE0194')
    crop(2,'FE0196')
    crop(3,'FE0194',5631699403,26000000)
    crop(3,'FE0196')
