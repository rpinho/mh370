import numpy as np,csv,os
from src import loaders as l,models
from src.grid import build_grid
from pathlib import Path
from tempfile import TemporaryDirectory
q=dict(np.load('fixed.npz'))
g=build_grid(q['arc'].tolist())
def terrain(folder):
 with TemporaryDirectory(dir='.')as root:
  out=Path(root)/'raw'
  out.mkdir()
  (out/'ausseabed').symlink_to(Path(folder).resolve(),target_is_directory=True)
  return l.load_ausseabed_terrain(root,g)
a=terrain('../auditterrain/small');b=terrain('../auditterrain/wide')
def mix(mask):
 return l.TerrainLayers(**{k:np.where(mask,getattr(b,k),getattr(a,k))for k in vars(a)})
v=a.valid_mask;w=b.valid_mask
cov=q['any']|q['oi']|q['later']
rows=[];base={};parts=[];old={}
refs=list(csv.DictReader(open('published.csv')))
from scipy.ndimage import label
for name,t in [('published',a),('fill',mix(~v&w)),('overlap',mix(v&w)),('wide',b)]:
 row={}
 for nm,m in [(25,g.corridor_25nm),(40,g.corridor_40nm),(60,g.corridor_60nm)]:
  weights=g.cell_area_km2
  row[f'missing{nm}']=100*weights[m&~t.valid_mask].sum()/weights[m].sum()
  row[f'km{nm}']=weights[m&~t.valid_mask].sum()
 args=(g,t,q['sss'],q['sas'],q['outer'],q['oi'])
 for code,f,init,ref,target in [('B',models.run_model_b,[q['prior']],.25508,12.14),('C',models.run_model_c,[q['prior'],q['pl']],.27571,9.79)]:
  pre=f(*init,*args,np.zeros_like(cov))
  post=f(*init,*args,q['later'])
  s=post.posterior
  if name=='published':
   print(code,post.remaining_prior_mass,s[cov&~t.valid_mask].sum()*100,flush=True)
   assert round(post.remaining_prior_mass,5)==ref
   assert round(float(s[cov&~t.valid_mask].sum()*100),2)==target
   base[code]=s.copy()
  rec=dict(case=name,model=code,**row,pre=pre.remaining_prior_mass,post=post.remaining_prior_mass,reduction=100*(1-post.remaining_prior_mass/pre.remaining_prior_mass),covered=s[cov].sum()*100,missing_share=s[cov&~t.valid_mask].sum()*100,flat=s[cov&t.valid_mask&(t.slope_p90<5)].sum()*100,moderate=s[cov&(t.slope_p90>=5)&(t.slope_p90<15)].sum()*100,steep=s[cov&(t.slope_p90>=15)].sum()*100,tv_pct=50*abs(s-base[code]).sum(),old_missing_mass=s[cov&~v].sum()*100)
  rows.append(rec)
  if name=='published':
   rs=[r for r in refs if r['model'].startswith('Model_'+code)]
   assert len(rs)==len(post.pockets)
   for reference,now in zip(rs,post.pockets):
    for field in ('centroid_lat','centroid_lon','posterior_mass','area_km2'):
     assert float(reference[field])==now[field],field
  for pocket in post.pockets:
   parts.append(dict(case=name,model=code,rank=pocket['rank'],mass=pocket['posterior_mass'],area=pocket['area_km2'],latitude=pocket['centroid_lat'],longitude=pocket['centroid_lon'],type=pocket['pocket_type']))
  if name=='published':old[code]=s
  d=s/g.cell_area_km2;d0=old[code]/g.cell_area_km2
  def region(d):
   m=g.corridor_40nm&(d>0)
   return m&(d>=np.quantile(d[m],.99))
  aa=region(d);bb=region(d0)
  rec.update(top1_retained_pct=100*(aa&bb).sum()/bb.sum(),top1_new_old_missing_pct=100*(aa&~bb&~v).sum()/max((aa&~bb).sum(),1))
with open('pockets.csv','w')as f:
 w=csv.DictWriter(f,list(parts[0]));w.writeheader();w.writerows(parts)
with open('residual.csv','w')as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader()
 for row in rows:w.writerow({k:(round(float(v),6)if not isinstance(v,str)else v)for k,v in row.items()})
