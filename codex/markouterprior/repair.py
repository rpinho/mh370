from points import *
source=shape(geoms('seabed/dt.geojson')[0]['geometry'])
main=shape(geoms('marknewcoverage/src/phase2_sss_deeptow.geojson')[0]['geometry'])
print('identical Deep Tow source',s.equals_exact(source,main,1e-10))
g=source.buffer(0)
holes=np.array([Polygon(r)for p in parts(g)for r in p.interiors])
tree=s.STRtree(holes)
ext,_=domain()
area=areas_xy(s.intersection(holes,ext))
qty=area>=np.pi*120**2
print('buffer0 interior rings, in outer window, eligible',len(holes),sum(area>0),sum(qty))
rows=[]
for k,r in enumerate(read('south_maps/holes.csv')):
    p=Point(float(r['label_x']),float(r['label_y']))
    j,=tree.query(p,predicate='intersects')
    rows.append([r['name'],int(j+1),area[j],r['area_m2']])
save('repair_labels','name buffered_ring outer_m2 local_m2',rows)
print('Southern labels distinct repaired',len(set(r[1]for r in rows)))
keys,polys,tree=loadpolys()
dt=np.array([k.startswith('sss_deeptow-')for k in keys])
grp=[]
for j in np.flatnonzero(qty):
    p=holes[j]&ext
    ii=tree.query(p,predicate='intersects')
    ii=ii[dt[ii]]
    ii=ii[s.area(s.intersection(polys[ii],p))>0]
    q=p-s.union_all(polys[ii])
    grp.append([j+1,area[j],areas_xy(q),int(any(s.equals(p,polys[ii]))),'|'.join(sorted(keys[i]for i in ii))])
save('repair_large','buffered_ring outer_m2 outside_raw_m2 exact_equal positive_overlap',grp)
print('exact same large rings',sum(r[3]for r in grp),'large area outside raw m2',round(sum(r[2]for r in grp),2))
# Export alternative geometry without folding it into the primary map.
with open('repair_large.geojsonl','w')as f:
    for j in np.flatnonzero(qty):
        json.dump(dict(type='Feature',geometry=mapping(holes[j]&ext),properties={'id':'buffered-'+str(j+1)}),f,separators=(',',':'))
        f.write('\n')
