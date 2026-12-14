from pathlib import Path
import csv,struct,zipfile,json,numpy as np
# Never infer payload offsets from the central-directory extra length.
for k,h,expected in [(0,0,92),(1,714459444,714459535)]:
 r=Path(f'../../surveygap/raw/parts/{h}-{h+1500000}').read_bytes()
 n,x=struct.unpack_from('<HH',r,26)
 meta=zipfile.ZipFile('../../surveygap/raw/z').infolist()
 assert h+n+x+30==expected==meta[k+1].header_offset-meta[k].compress_size
 if k==1:assert x==20 and h+n+30!=expected
def rows(n):return list(csv.DictReader(open(n+'.csv')))
assert len(rows('regions'))==648
assert len(rows('panels'))==72
assert len(rows('disputed'))==32
for row in rows('regions'):
 assert abs((float(row['north'])-float(row['south']))*100-float(row['gap_pp']))<1e-10
assert np.load('full22.npy').shape==(11,11,100)
assert np.load('full22.npy')[1:9,1:9].sum()==6389
assert np.load('full22.npy').sum()==11721
assert [int(x['missing_pixels'])for x in rows('union_full_common') if x['touches_edge']=='0'][:2]==[17226,15950]
assert len(json.load(open('interior.geojson'))['features'])==2
assert {int(x['green'])for x in rows('panels') if int(x['window'])<=22}=={0}
assert 'prior match 5038 C6' in Path('depend.log').read_text()
assert 'prior match 4680 C5' in Path('depend.log').read_text()
