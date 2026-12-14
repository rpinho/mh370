import hashlib,io,json,zipfile,zlib
from pathlib import Path
root=Path('../../turncomplete/raw')
dhj=root/'dhj_full.tif'
gp=Path('../../surveygap/raw/gp.tif')
def validate():
    obj=zlib.decompressobj(-15)
    pieces=[Path(s.split()[1]) for s in Path('INPUTS').read_text().splitlines() if '/parts/' in s]
    raw=b''.join(obj.decompress(f.read_bytes()) for f in pieces)
    assert obj.eof and not obj.unused_data
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        t,m=z.namelist()
        assert z.read(t)==dhj.read_bytes()
        assert z.read(m)==Path('raw/archive.txt').read_bytes()
        print('Archive reconstruction identical',t,z.read(m).decode())
    a=json.loads(Path('raw/dc5').read_text())['data']['attributes']
    assert a['url']==Path('raw/archive.txt').read_text()
    print(a['titles'][0]['title'],a['doi'])
if __name__=='__main__':validate()
