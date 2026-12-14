from core import *
def main():
    d=vectors();p=geometry();z=proj(p)
    x,y=centers('witness');x0,y0=centers('possible')
    print('1005 bounds',p.bounds,'area km2',round(areakm(p),5))
    assert sh.contains_xy(p,x,y).all() and sh.contains_xy(p,x0,y0).all()
    print('Rectangular area vs longitude-latitude union',len(x0)*.000225*.000275/p.area)
    rows=[];links=[];examples=[]
    for k,g in d.items():
        qr=p&g
        sh.prepare(g)
        grid=qr.area/p.area
        w=sh.contains_xy(g,x,y).sum()
        ap=sh.contains_xy(g,x0,y0).sum()
        distance=z.distance(proj(g))
        rows.append([k,*g.bounds,areakm(g),grid,areakm(qr)/areakm(p),ap,w,distance])
        print(k,'witness',w,'possible fraction',round(grid,6),'dist km',round(distance,3))
        if k=='web18':assert w==1137939 and abs(grid-.9411742362808543)<1e-10
        if k=='other18':assert w==0 and abs(distance-22.82807132921617)<1e-5
        for name,u,v in [('A',92.69278,-34.81045),('SE',92.435,-35.87045),('early',92.460437,-35.803897),
                         ('late',92.436994,-35.869275),('1005_w',92.4070625,-35.8235625)]:
            a=sh.Point(u,v)
            tf=Transformer.from_crs(4326,f'+proj=aeqd +lon_0={u} +lat_0={v} +datum=WGS84 +units=km',always_xy=True)
            dist=sh.transform(sh.segmentize(g.boundary,.001),tf.transform,interleaved=False).distance(sh.Point(0,0))
            examples.append([name,k,dist*(-1 if g.covers(a)else 1)])
    for a,b in [('web18','sites'),('web18','progress'),('web18','other18'),('other18','CAP_outer'),('other18','CAP_band'),('other18','CAP_all')]:
        u,v=d[a],d[b];a1=areakm(u-v);a2=areakm(v-u)
        links.append([a,b,int(u.equals(v)),a1,a2,areakm(u&v),areakm(p&(u-v)),areakm(p&(v-u))])
        print(a,b,'symm diff km2',round(a1+a2,3))
    save('geometry','map west south east north area_km2 angular_fraction equal_area_fraction possible_center_count witness_count min_km',rows)
    save('comparisons','first second exact first_only_km2 second_only_km2 common_km2 first_only_local second_only_local',links)
    save('sentinels','name map signed_km',examples)
    rows=[]
    for leg in range(1,5):
        samples=archive(cap/f'sc{leg}.js')['data']['SEABED CONSTRUCTOR']
        for t,la,lo,*rest in samples:
            speed=rest[1]if len(rest)>=2 else None
            rows.append([leg,t,lo,la,speed])
    print('track records',len(rows),'unique times',len(set(r[1]for r in rows)))
    output=[]
    for mo in sorted(set(r[1][:7]for r in rows)):
        dates=[r for r in rows if r[1][:7]==mo]
        x,y=np.array([r[2:4]for r in dates]).T
        a=sh.intersects_xy(p,x,y)
        slow=np.array([isinstance(r[4],(int,float))and 0<=r[4]<=3 for r in dates])
        t=[r[1]for r,ok in zip(dates,a)if ok]
        output.append([mo,len(dates),len(t),sum(slow&a),len(set(w[:10]for w in t)),min(t,default=''),max(t,default=''),min(sh.distance(z,sh.points(*tr.transform(x,y))))])
    save('ship','month rows inside inside_numeric_0_3 dates first_utc last_utc nearest_km',output)
if __name__=='__main__':main()
