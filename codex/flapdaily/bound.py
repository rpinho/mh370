from contour import *
def run():
 decode()
 c=sh.Polygon(transform(axes[116],T[4]))
 z=cumulative();q=extract(92)[0];p=sh.union_all([extract(i)[0]for i in [76,80,84,88,96]])
 props=dict(kind='post_hoc_CSIRO_southern_outline',dated=False,official_track=False,proposed_secondary_label='2014-04-01',POD=None)
 Path('undated.geojson').write_text(json.dumps(dict(type='Feature',properties=props,geometry=sh.geometry.mapping(sh.orient_polygons(c))))+'\n')
 rows=[]
 for cut in [-32,-34.5,-35]:
  a=z&sh.box(85,-41,100,cut)
  rows.append(dict(limit=cut,official_interval=area(a),in_apr1=area(a&q),in_other=area(a&p),in_csi=area(a&c),in_apr1_and_csi=area(a&c&q)))
 save('south',rows)
 out=[];ref=official()
 rng=np.random.default_rng(7015)
 # Per-vertex placement error of up to ±2 px on visually traced outline. Diagnostic, not probabilistic.
 for k in [0,3,4,5]:
  orig=np.array(T[k]);R=transform(axes[116],orig+rng.uniform(-2,2,(3000,4,2)))
  g=sh.polygons(R)
  U=sh.transform(sh.segmentize(g,.1),P.transform,interleaved=False)
  km=sh.area(U)*1e-6
  a=ref[k]['km2']
  out.append(dict(index=k,table=a,lower=min(km),upper=max(km),within5=np.mean(abs(km/a-1)<=.05),within10=np.mean(abs(km/a-1)<=.1),within20=np.mean(abs(km/a-1)<=.2)))
 save('vertex',out)
if __name__=='__main__':run()
