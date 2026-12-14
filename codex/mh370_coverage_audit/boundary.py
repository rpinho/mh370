"""Run with numpy, shapely>=2.1, pyproj. Downloads GeoJSON from arniXIII's v1.2 reconstruction."""
import shapely as s,numpy as np,pyproj,json,urllib.request as u,csv
from pathlib import Path
commit='56af9a46c34eb6349385c6e5fbec6ea43a856124'
def get(k):
 p=Path(k+'.geojson')
 if not p.exists():u.urlretrieve('https://raw.githubusercontent.com/arniXIII/mh370/'+commit+'/out/'+p.name,p)
 return [(f['properties'],s.make_valid(s.geometry.shape(f['geometry']))) for f in json.loads(p.read_text())['features']]
top=[g for a,g in get('posterior_runs') if a['layer']=='top']
assert len(top)==16
print(top[0].bounds, list(top[0].geoms[0].exterior.coords)[:3])
X,Y=np.meshgrid(np.arange(8402,10500,4)/100,np.arange(-4202,-1999,4)/100)
n=sum(s.contains_xy(g,X,Y).astype(int) for g in top)
x,y,v=X[n>=10],Y[n>=10],n[n>=10]
t=pyproj.Transformer.from_crs(4326,'+proj=laea +lon_0=94 +lat_0=-34 +datum=WGS84 +units=m',always_xy=True)
def proj(g):return s.transform(g,t.transform,interleaved=False)
cells=proj(s.box(x-.02,y-.02,x+.02,y+.02))
a=s.union_all([proj(g) for _,g in get('atsb_coverage')])
o={d['layer']:proj(g) for d,g in get('oi_coverage')}
b=s.union_all([o['oi2025p'+str(i)] for i in range(3)])
cover=s.union_all([a,b,o['oi2018']])
area=s.area(cells)/1e6
dist=s.distance(cells,cover)/1000
for q in [10,12,14,16]:
 m=v>=q
 print('votes',q,'total',round(area[m].sum()),'outside km2',round(s.area(s.difference(s.union_all(cells[m]),cover))/1e6),'whole cells clear at 0,2,5,10km', [round(area[m&(dist>d)].sum()) for d in [0,2,5,10]])
for j in np.argsort(-dist*(v>=12))[:4]:print(x[j],y[j],v[j],dist[j])
with open('audit.csv','w') as f:
 w=csv.writer(f);w.writerow(['lon','lat','runs_of_16','cell_km2','min_clearance_km']);w.writerows(zip(x,y,v,area,dist))
core=s.union_all(cells[v>=12])
assert abs(core.area-proj(next(g for d,g in get('posterior_runs') if d['layer']=='core')).area)<core.area*.002
gap=proj(next(g for d,g in get('oi2018_gaps') if d['layer']=='gap2018'))
for name,mask in [('full footprint',cover),('allow inferred gaps',s.union_all([a,b,o['oi2018'].difference(gap)]))]:
 window=mask.intersection(core.envelope.buffer(15000))
 for km in [0,1,2,3,5,10]:
  remain=core.difference(window.buffer(km*1000))
  print(name,km,round(remain.area/1e6,2))
from shapely.ops import polylabel
inv=pyproj.Transformer.from_crs(t.target_crs,4326,always_xy=True)
# Rank continuous fragments, discarding tiny slivers. Positions describe geometry only.
for km in (0,2):
 left=core.difference(cover.buffer(km*1000))
 pieces=sorted(s.get_parts(left),key=lambda g:-g.area)
 print(km,len(pieces),'fragments over 1 km2:',sum(g.area>1e6 for g in pieces))
 for g in pieces[:4]:
  q=polylabel(g,tolerance=50)
  print('area',round(g.area/1e6,1),'interior radius',round(q.distance(g.boundary)/1000,2),'center',np.round(inv.transform(q.x,q.y),2))
cx,cy=t.transform(91.25,-35.68)
region=s.box(cx-25000,cy-16000,cx+25000,cy+16000)
def paths(g):
 out=[]
 for p in s.get_parts(g.intersection(region)):
  if p.geom_type!='Polygon':continue
  for ring in (p.exterior,*p.interiors):
   out.append('M'+' '.join('%.2f,%.2f'%((i-cx)/50+500,320-(j-cy)/50) for i,j in ring.coords)+'Z')
 return ''.join(out)
for name,m in [('ATSB',a),('OI18',o['oi2018']),('OI25',b)]:print(name,round(m.distance(s.Point(cx,cy))/1000,2))
html="""<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>MH370 | Survey boundaries</title>
<style>body{background:#071724;color:#eaf3fa;font:17px/1.5 system-ui;margin:4% auto;width:min(94%,960px)}h1{font:clamp(28px,4vw,46px) Georgia}button{background:#173950;color:white;border:0;padding:10px;margin:3px;font-size:16px;cursor:pointer}button.on{background:#ffc15e;color:#112233}svg{width:100%;background:#0b2436}a{color:#81e4f6}small{color:#afd0df}</style>
<small>MH370 &nbsp; / &nbsp; EXPLORATORY COVERAGE AUDIT &nbsp; / &nbsp; DEC 12, 2026</small>
<h1>How much depends on the survey edge?</h1>
<p>Two adjacent fragments near 35.68°S, 91.25°E. This map shows uncertainty about past searches. No sonar contact or wreckage has been identified here by this analysis.</p>
<div id="ctrl">Expand the reconstructed survey boundary by </div>
<p><b style="color:#ffc15e">Gold</b> marks the part of the model’s frequently selected area outside the expanded footprint. Blue shows reconstructed surveys, hatching shows the extra margin. Thin outlines show the model area.</p>
<svg viewBox="0 0 1000 640" xmlns="http://www.w3.org/2000/svg" fill-rule="evenodd"><defs><pattern id="h" width="9" height="9" patternUnits="userSpaceOnUse"><path d="M0,0L9,9" stroke="#63889e" stroke-width="3"/></pattern></defs>"""
html+='<path fill="#23587a" d="'+paths(cover)+'"/>'
for km in (0,1,2,3,5):
 m=window.buffer(km*1000)
 html+=f'<g id="m{km}"><path fill="url(#h)" d="{paths(m.difference(window))}"/><path fill="#ffc15e" d="{paths(core.difference(m))}"/></g>'
html+='<path stroke="white" stroke-width="1.5" fill="none" d="'+paths(core)+'"/>'
html+="""<path d="M38 593h200" stroke="white" stroke-width="4"/><text x="38" y="578" fill="white">10 km</text><text x="922" y="50" fill="white">N ↑</text></svg>
<p id="area"></p>
<p>Source model <a href="https://github.com/arniXIII/mh370/blob/56af9a46c34eb6349385c6e5fbec6ea43a856124/docs/results.md">arniXIII v1.2</a>, November 2026. The outlines combine grid cells in the top 10,000 km² in at least 12 of 16 related scenarios. The scenarios share assumptions and data. The masks include the full 2018 envelope and estimated 2025–January 2026 passes. December 2026 operations are excluded. Margins are sensitivity tests, not measured sonar ranges.</p>
<script>let figures=[1045,599,312,131,null,0.75];function show(k){document.querySelectorAll('svg g').forEach(g=>g.style.display=g.id==='m'+k?'':'none');document.querySelectorAll('button').forEach(b=>b.className=b.value==k?'on':'');document.getElementById('area').textContent='Across the entire model area, including regions outside this map, about '+figures[k]+' km² of 5,237 km² remains outside the footprint.'}for(let i of [0,1,2,3,5]){let b=document.createElement('button');b.textContent=i+' km';b.value=i;b.onclick=()=>show(i);document.getElementById('ctrl').appendChild(b)}show(2)</script>"""
Path('coverage.html').write_text(html)
