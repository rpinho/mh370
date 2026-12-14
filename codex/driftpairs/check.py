import numpy as np,datetime as dt,sqlite3,csv
from run import SITES
from drift import load,sample
def read(f):
 return list(csv.DictReader(open(f+'.csv')))
def census():
 n=0
 obs=read('observed');orig=read('ids')
 for x in [110,104]:
  con=sqlite3.connect(':memory:')
  con.execute('CREATE TABLE d(i text,t text,y real,x real,l text,c integer,a real,b real,e text,p text,primary key(i,t))')
  raw=csv.reader(open('gate%d.csv'%x))
  next(raw);next(raw)
  con.executemany('INSERT INTO d VALUES(?,?,?,?,?,?,?,?,?,?)',raw)
  unique=con.execute('SELECT i,min(t) FROM d GROUP BY i').fetchall()
  assert set(unique)=={(r['ID'],r['time']) for r in orig if int(r['x'])==x}
  print('original records, keys, metadata mismatches among days or coordinates',x,con.execute('SELECT count(*) FROM d').fetchone()[0],len(unique),con.execute('SELECT count(DISTINCT i) FROM d WHERE (length(e)>0 AND (t>e OR abs(a)>90 OR abs(b)>180)) OR p>t').fetchone()[0])
  for r in obs:
   if int(r['x'])!=x:continue
   g=r['group'];end=int(r['window'])
   off="(p!='' AND l>='1971' AND p<=l AND l<=t)"
   modifier={'off':off,'other':'NOT '+off,'south':off+' AND y< -28.5','all':'1','later':off+" AND t>='2018'",'sept_oct':off+" AND strftime('%m',t) IN ('09','10')"}[g]
   sql=f"""WITH z AS (SELECT d.*,julianday(e)-julianday(t) dt, row_number() over (partition by i order by t) rk FROM d)
   SELECT count(*),sum(c=1 AND b BETWEEN 110 AND 122 AND a BETWEEN -36 AND -20 AND dt BETWEEN 0 AND {end}),
   sum(dt IS NULL OR dt<0 OR (dt<={end} AND c<>1)) FROM z WHERE rk=1 AND {modifier}"""
   rr=con.execute(sql).fetchone()
   assert tuple(int(r[col])for col in ['n','wa','unknown'])==tuple(v or 0 for v in rr),(r,rr)
   n+=1
 print('independent SQL summaries',n)
def models():
 data=np.load('points.npz')
 g=load('ocean.npz')[0]
 n=0
 counts={}
 for case in data:
  a=data[case]
  for site,z in zip(SITES,a):
   x,y,d,c,r,e,l,gt=z[:,:8].T
   j=np.rint((y-g.y0)/g.dy).astype(int)
   k=np.rint((x-g.x0)/g.dx).astype(int)
   dry=c==2
   assert np.isnan(g.values[0,j[dry],k[dry],0]).all()
   within=np.maximum(abs(x-116)/6,abs(y+28)/8)<=1
   for t in [180,298,365,508]:
    stop=(d<=t)&dry&within
    counts[case,site,t]=[sum(stop),sum(gt<=t),sum(stop&(gt<=t))]
    n+=1
 for line in read('outputs'):
  assert [int(line[k])for k in ['wa','gate','both']]==counts[line['case'],line['site'],int(line['day'])]
 print(n,'verified rows and stops')
 n=0
 for row in read('reports'):
  k,d,r,s,q,m,side,nmin=list(row.values())
  a,b=[counts[k,j,int(d)][0]/4096 for j in (r,s)]
  if a==b:
   assert side=='tie' and nmin=='undefined'
   continue
  assert side==(r if a<b else s)
  m,nmin=int(m),int(nmin)
  def miss(p):return (1-p)+p*(1-float(q))**m
  z=max(miss(a),miss(b))/min(miss(a),miss(b))
  assert z**(nmin/m)>=9.9999999 and z**(nmin/m-1)<10.0000001
  n+=1
 print(n,'independent discrete threshold checks')
if __name__=='__main__':
 models();census()
