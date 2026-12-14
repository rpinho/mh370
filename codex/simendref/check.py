from core import *
def rows(name):return list(csv.DictReader(open(name+'.csv')))
def inspect():
 q=rows('sectors');d=rows('certificate')
 for cal in ['A','B','both']:
  for shift in (-500,0,500):
   for tail in [5000,10000]:
    near=[r for r in q if r['cal']==cal and int(r['shift'])==shift and int(r['tail'])==tail]
    can={int(r['case'])for r in near if int(r['count'])>0}
    pre=[r for r in d if r['scale']=='1'and r['gate']=='both'and int(r['offset'])==shift and r['cal']==cal and float(r['tail_m'])<=tail]
    pres={int(r['case'])for r in pre}
    assert pres<={4,5,10}
    margin=min((float(r['margin'])for r in near),default=None)
    print(cal,shift,tail,'after prefilter',sorted(pres),'sectors',sum(int(r['tested'])for r in near),'passing',sorted(can),'minimum margin',margin)
    if cal in ['B','both']or tail==5000:assert not can
 # first broad filter and every sector omission query
 A=rows('optimized')
 for r in A:
  if int(r['shift'])==0:assert float(r['clk'])>0 or float(r['hz'])>0
  else:assert float(r['hz'])<0 and float(r['clk'])<0
 v=rows('requirements')
 for k in [3,4,5,6,10]:
  u=[r for r in v if int(r['k'])==k and float(r['scale'])==1.25]
  assert max(float(r['tailmax'])for r in u)<2000 and min(float(r['tailmax'])for r in u)>=0
 print('tail 1.25x checks and shift examples consistent')
if __name__=='__main__':inspect()
