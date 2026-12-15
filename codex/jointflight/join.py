from pathlib import Path
import csv,random,sys,hashlib,itertools
root=Path(sys.argv[1] if len(sys.argv)>1 else '..')
def read(p):return list(csv.DictReader((root/p).open()))
def flight(r):return r['w']+'_'+r['kind']
def index(rows,key):
 d={key(r):r for r in rows};assert len(d)==len(rows);return d
def stress():
 rng=random.Random(17612);names=list(itertools.product(['R1','R2'],['mach','tas'],[120,240],[0,1]))
 for j in range(2048):
  rows=[(v,rng.randrange(2**40)) for v in names];d=dict(rows);rng.shuffle(rows);assert index(rows,lambda a:a[0])=={k:(k,v)for k,v in d.items()}
  for case in [rows+[rng.choice(rows)],rows[1:]+[(rows[0][0],rows[0][1]+1)],rows[1:]+[(('R3',*rows[0][0][1:]),rows[0][1])]]:
   try:assert index(case,lambda a:a[0])=={k:(k,v)for k,v in d.items()}
   except AssertionError:continue
   raise ValueError('corruption missed')
 print('2048 permuted accepted, 6144 modified rejected')
stress()
a=[r for r in read('pressureearly/radio.csv')if r['mode']=='ray'];b=[r for r in read('pressurefuel/cost.csv')if r['step']=='2'];c=read('flowcurve/stress.csv')
radio=index(a,lambda r:(flight(r),r['sm']));fuel=index(b,lambda r:(r['case'],r['turn'],r['before']));cubic=index(c,lambda r:(r['case'],r['turn'],r['factor']))
assert [len(radio),len(fuel),len(cubic)]==[8,32,24]
primary=read('terminalfootprint/mapped.csv');bank=read('terminalfootprint/bankmap.csv');starts=read('terminalfootprint/starts.csv');states=[r for r in read('terminalpressure/narrow.csv')if r['narrow']=='1'];assert len(primary)==313 and len(bank)==36 and len(starts)==len(states)==143
for s,t in zip(starts,states):
 assert flight(s)==flight(t) and s['sec']==t['sec'] and abs(float(s['h'])-float(t['h1']))<.01
for r in primary+bank:
 s=starts[int(r['i'])];assert r['passed']=='1' and flight(s)==flight(r) and s['sec']==r['sec']
assert min(float(r['time']) for r in primary+bank)>88.557
with open('counts.csv','w')as f:
 w=csv.writer(f);w.writerow('sample cutoff tol flow method n_total n_sufficient image_blank outside_ATSB hard_deadline'.split())
 for label,rows in [('primary',primary),('selected',bank)]:
  for sec in sorted(set(r['sec'] for r in rows)):
   paths=[r for r in rows if r['sec']==sec]
   for tol in [29,29.01]:
    for scale,suffix in [('1',''),('0.97','97'),('0.94','94')]:
     for model in ['smooth','local','both']+(['curve','distance','all']if sec=='120'else []):
      def accepted(k,u):
       e=radio[k,u];g=fuel[k,u,sec];energy=[float(g[m+suffix]) for m in ('smooth','local')]
       if sec=='120':energy.extend(float(cubic[k,u,scale][m]) for m in ('curve','distance'))
       cond={'both':min(energy[:2]),'all':min(energy),**dict(zip(['smooth','local','curve','distance'],energy))}
       return max(abs(float(e[q])) for q in ('first','second'))<=tol and max(abs(float(e[q])) for q in ('freq1','freq2','allcall'))<=7 and cond[model]>=0
      hit=[r for r in paths if any(accepted(flight(r),u)for u in ['0','1'])]
      # Independent relational join over case labels using explicit feasibility lists.
      admissible=set()
      for e in a:
       if abs(float(e['first']))>tol:continue
       assert abs(float(e['second']))<29 and max(abs(float(e[q]))for q in ('freq1','freq2','allcall'))<7
       for g in b:
        if (g['case'],g['turn'],g['before'])!=(flight(e),e['sm'],sec):continue
        margins={m:float(g[m+suffix]) for m in ('local','smooth')}
        for h in c:
         if sec=='120'and (h['case'],h['turn'],h['factor'])==(g['case'],e['sm'],scale):margins.update({m:float(h[m]) for m in ('curve','distance')})
        models=['local','smooth']if model=='both'else list(margins)if model=='all'else [model]
        if all(margins[m]>=0 for m in models):admissible.add(g['case'])
      assert hit==[r for r in paths if flight(r) in admissible]
      if scale=='1':assert not hit
      w.writerow([label,sec,tol,scale,model,len(paths),len(hit),sum(r['display']=='0'for r in hit),sum(r['atsb']=='0'for r in hit),0])
