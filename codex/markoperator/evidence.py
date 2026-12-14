from measure import *
import hashlib,re
ship=Path('../../markshipdays/src')
def read_file(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def inventory():
    deck=pymupdf.open(nav/'operator.pdf')
    assert deck.extract_image(69)['image']==(nav/'hes69.jpeg').read_bytes()
    assert any(im[0]==69 for im in deck[11].get_images())
    assert read_file(nav/'operator.pdf')==read_file(Path('../../markinfill/hesling.pdf'))
    pages=[]
    for page in deck:
        text=' '.join(page.get_text().split())
        xrefs=' '.join(str(im[0]) for im in page.get_images() if im[0]!=1064)
        pages.append((page.number+1,text[:70],'MH370' in text,xrefs))
    csvout('slides.csv','page title MH370 images_excluding_background',pages)
    reports=[]
    for line in (ship/'reports.tsv').read_text().splitlines():
        n,f,sha,url=line.split()
        assert read_file(ship/f)==sha
        reports.append((int(n),ship/f))
    reports.extend([(10,Path('../../markinfill/fresh/data/u10.pdf')),(18,Path('../../marknewcoverage/src/u18.pdf'))])
    pages=[]
    for n,f in reports:
        doc=pymupdf.open(f)
        for page in doc:
            text=' '.join(page.get_text().split())
            hits=[len(re.findall(r,text,re.I)) for r in [r'AUV|autonomous underwater',r'launch',r'POI\b|\bpoint[s]? of interest',r'position',r'verified',r'\d{5,}']]
            pages.append([n,page.number+1,*hits])
    csvout('reports.csv','weekly page AUV launch POI position verified long_number',pages)
    pts=np.array(pyproj.Transformer.from_crs(32746,4326,always_xy=True).transform([503038.27,399289.58],[6082066.66,6093679.66])).T
    print('Report 2 hypothetical zone 46S, first northing corrected punctuation',pts.round(4).tolist(),'km to center',np.linalg.norm(kms(coords(pts)),axis=1).round(2))

def vessel():
    target=next(shape(f['geometry']) for f in json.load(open('../../markleverage/src/queries.geojson'))['features'] if f['properties']['name']=='full_common')
    total=[]
    for i in range(1,5):
        path=ship/f'sc{i}.js'
        assert read_file(path)==read_file(Path('../../markinfill/fresh/data')/path.name)
        q=json.JSONDecoder().raw_decode(path.read_text()[6:])[0]['data']['SEABED CONSTRUCTOR']
        total.extend(q)
    rows=[]
    for line in total:
        time,lat,lon,course,speed,*rest=line
        if sh.contains_xy(target,lon,lat):rows.append([time,lon,lat,course,speed])
    print('vessel rows',len(total),'inside',len(rows),'dates',sorted(set(row[0][:10]for row in rows)))
    csvout('vessel.csv','time lon lat course speed',rows)
def dedup():
    cv2.setRNGSeed(703)
    sift=cv2.SIFT_create()
    p,u=sift.detectAndCompute(images[1],None)
    q,v=sift.detectAndCompute(cv2.imread(str(nav/'records/proposal')),None)
    pairs=np.array([[p[m.queryIdx].pt,q[m.trainIdx].pt]for m,n in cv2.BFMatcher().knnMatch(u,v,2) if m.distance<.75*n.distance])
    H,f=cv2.findHomography(pairs[:,0].copy(),pairs[:,1].copy(),cv2.RANSAC,5)
    match=pairs[f.ravel()==1]
    errors=np.linalg.norm(cv2.perspectiveTransform(match[:,0:1].copy(),H)[:,0]-match[:,1],axis=1)
    print('2024 vs photo, SIFT ratio .75 RANSAC 5px inliers/initial',len(match),len(pairs),'span px',np.ptp(match[:,0],axis=0).round(1),'median error px',round(np.median(errors),2))
    assert len(match)>=20
def compare():
    w,yes,no=areas()
    s=next(p.findtext('.//{*}coordinates') for p in ET.parse('../../markgrid/src/raw/doc.kml').iterfind('.//{*}Placemark') if (p.findtext('{*}name') or '').startswith('Australia/China/Malaysia 2014-2017'))
    older_outline=Polygon([[float(t) for t in pair.split(',')[:2]] for pair in s.split()])
    assert older_outline.is_valid
    box=shape(json.load(open('../../marknewcoverage/src/phase2_sas_gophoenix.geojson'))['features'][0]['geometry'])
    assert box.equals(sh.envelope(box))
    print('GoPhoenix publisher polygon equals a box, skip as contact-level evidence')
    rows=[]
    for label,z in zip(['target','trace_and_outline','outline_only'],[w,yes,no]):
        ll=geo(z)
        older=sh.contains_xy(older_outline,*ll.T)
        print(label,'older footprint %',round(100*older.mean(),2))
        for j in [0,1]:
            L=np.array(json.load(open('fit.json'))[str([2019+j*5,'ETO'])])
            y=sample(L,j,z)[0]
            for i in [1,0]:
                part=y[older==i]
                if len(part):rows.append([label,2019+j*5,i,len(part),len(part)*[.04,.25][label!='target'],*fr(part)])
    csvout('overlap.csv','area year earlier_KML samples km2 older_pct OI_pct unknown_pct',rows)
if __name__=='__main__':
    inventory()
    vessel()
    dedup()
    compare()

def inside():
    from shapely.ops import transform
    s=next(p.findtext('.//{*}coordinates') for p in ET.parse('../../markgrid/src/raw/doc.kml').iterfind('.//{*}Placemark') if (p.findtext('{*}name') or '').startswith('Australia/China/Malaysia 2014-2017'))
    old=transform(prj.transform,Polygon([[float(t) for t in pair.split(',')[:2]] for pair in s.split()]))
    w,yes,no=areas()
    rows=[]
    for area,z in zip(['target','trace_and_outline','outline_only'],[w,yes,no]):
        for margin in [2,5,10]:
            sub=z[sh.contains_xy(old.buffer(-margin),*z.T)]
            if not len(sub):continue
            for j in [0,1]:
                L=np.array(json.load(open('fit.json'))[str([2019+j*5,'ETO'])])
                y=sample(L,j,sub)[0]
                rows.append([area,2019+j*5,margin,len(y),len(y)*[.04,.25][area!='target'],*fr(y)])
    csvout('interior.csv','area year erosion_km samples km2 older_pct OI_pct unknown_pct',rows)
if __name__=='__main__':inside()
