from route import *
def main():
 data=list(csv.DictReader(open('hidden.csv')))
 maxima={}
 for k in KEYS:
  rows=[r for r in data if r['period']==k and r['include']=='core']
  p,t,tau,h=load(k)
  dd=[];med=[];scores=[]
  for row in rows:
   i=int(row['row'])
   # Independent npts algorithm, directly from calendar times.
   assert t[i]-t[i-1]==t[i+1]-t[i]==dt.timedelta(hours=h)
   M=G.npts(*p[i-1],*p[i+1],1)[0]
   true=G.inv(*p[i],*M)[2]
   dd.append(abs(true-float(row['d_m'])))
   med.append(true);scores.append(abs(float(row['sph_m'])-true))
  maxima[k]=max(med)
  print(k,len(rows),round(max(dd),8),round(max(scores),4),round(max(med),3))
  assert max(dd)<1e-5
 data=[r for r in data if r['include']=='core']
 print('screen upper bounds')
 for k,period in [('November',['N']),('December',['D']),('both',['D','N']),('December2hr',['D0','D1']),('January',['J']),('A78',['phase1','phase2']),('2018',KEYS[:4])]:
  for j in [None,497,562]:
   speed=0 if not j else float(ell(J[j],J[j+1]))
   for region in [None,'1']:
    rows=[r for r in data if r['period']in period and (not j or abs(float(r['kn'])-speed)<=.5) and (not region or r['area']==region)]
    values=np.array([float(r['d_m'])for r in rows])
    print(k,j,region,len(values),*([] if not len(values)else [*map(float,np.quantile(values,[.5,.9,1]).round(1)),int(sum(values>2475)),int(sum(values>8854))]))
 for k in ['J','D','Dec2h']:
  sample=[float(r['median']) for r in csv.DictReader(open('daily.csv'))if r['period']==k and r['category']=='all']
  print('leave a day out',k,min(sample),max(sample))
if __name__=='__main__':main()
