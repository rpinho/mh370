import numpy as np, struct, csv, re
from fetch import tasks,inputs,dt,Path
def binary(b,name):
    head,b=b.split(b'Data:\n')
    assert name.encode() in head and b'Int16 poc[lat = 240][lon = 1080]' in head
    def take(t,n):
        nonlocal b
        assert struct.unpack('>ii',b[:8])==(n,n)
        val=np.frombuffer(b,t,n,8)
        b=b[8+val.nbytes:]
        return val
    a=take('>i4',259200).reshape((240,1080))
    y=take('>f4',240);x=take('>f4',1080)
    assert len(b)==0
    np.testing.assert_allclose(x,69+(np.arange(1080)+.5)/24,rtol=0,atol=.00002)
    np.testing.assert_allclose(y,-33-(np.arange(240)+.5)/24,rtol=0,atol=.00002)
    return a
def masked(a):return np.isfinite(a)&(a!=-32767)&(a>=-32000)&(a<=-27000)
def calc(y,d):
    name,root,start,end=inputs(y,d);base=f'../raw/{y}{d:03}.'
    raw=Path(base+'das').read_text()
    for key,expected in [('product_name',name),('processing_version',version(y)),('temporal_range','8-day'),('units','mg m^-3'),('platform','Aqua'),('instrument','MODIS')]:
        assert f'String {key} "{expected}";' in raw
    for key,num in [('_FillValue',-32767),('valid_min',-32000),('valid_max',-27000)]:
        assert f'Int16 {key} {num};' in raw
    gain,offset=[np.float32(re.search('Float32 '+k+r' ([.0-9]+);',raw)[1]) for k in ['scale_factor','add_offset']]
    assert gain==np.float32(.2) and offset==6400
    first,last=[re.search('String time_coverage_'+k+' "([^"]+)";',raw)[1] for k in ['start','end']]
    assert dt.date.fromisoformat(first[:10])==start-dt.timedelta(days=int(y>=2022)) and dt.date.fromisoformat(last[:10])==end+dt.timedelta(days=1)
    a=binary(Path(base+'dods').read_bytes(),name)
    return np.where(masked(a),a.astype(float)*float(gain)+float(offset),np.nan)
def version(y):
    return 'R2022.0' if y<2021 else ('R2022.0.1' if y==2021 else 'R2022.0.3')
