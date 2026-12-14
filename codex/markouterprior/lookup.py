"""Run in this folder with longitude latitude or a lon,lat CSV on standard input."""
from points import *
import sys
def lookup(queries):
    keys,polys,tree=loadpolys()
    anchors=list(csv.DictReader(open('anchors.csv')))
    lon,lat=np.array([[float(r['lon']),float(r['lat'])]for r in anchors]).T
    ext,gp=domain()
    for x,y in queries:
        p=Point(x,y)
        covers=sorted(keys[i]for i in tree.query(p,predicate='intersects'))
        d=geo.inv(np.full_like(lon,x),np.full_like(lat,y),lon,lat)[2]
        i=d.argmin()
        yield [x,y,int(ext.contains(p)),'|'.join(covers),anchors[i]['key'],anchors[i]['tag'],
               round(d[i],2),'|'.join(anchors[j]['key']for j in np.argsort(d)if d[j]<=2000)]
if __name__=='__main__':
    argv=sys.argv[1:]
    if argv:
        if len(argv)!=2:sys.exit('expected longitude latitude')
        q=[tuple(map(float,argv))]
    else:q=((float(r['lon']),float(r['lat']))for r in csv.DictReader(sys.stdin))
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('lon lat in_outer covers nearest_key nearest_tag nearest_m keys_2km'.split())
    out.writerows(lookup(q))
