from masks import *
def holes():
 d=sh.geometry.shape(read('seabed/dt.geojson')[0]['geometry']).buffer(0)
 edges=[r for r in csv.DictReader(open('edges.csv')) if r['layer']=='DeepTow']
 polys=[sh.Polygon(r) for p in sh.get_parts(d) for r in p.interiors]
 tree=sh.STRtree(polys);out=[]
 for row in edges:
  x,y=float(row['lon']),float(row['lat'])
  p=sh.Point(x,y)
  closest=polys[tree.nearest(p)]
  g=sh.transform(closest,project(x,y).transform,interleaved=False)
  a,b,c,e=g.bounds
  out.append(dict(name=row['name'],offset_m=round(g.distance(sh.Point(0,0)),3),width_m=round(c-a,2),height_m=round(e-b,2),area_m2=round(g.area,1),label_x=closest.representative_point().x,label_y=closest.representative_point().y))
 save('holes',out)
if __name__=='__main__':holes()
