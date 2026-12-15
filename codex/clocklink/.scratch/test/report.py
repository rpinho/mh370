import csv
allrows=list(csv.DictReader(open('cases.csv')))
for k in ['proxy','B','D','V']:
 for dv in ['0','20','40']:
  for radius in [5,10]:
   a=[r for r in allrows if r['k']==k and r['dv']==dv and float(r['shift'])<=radius]
   b=[r for r in a if float(r['excess'])>0]
   c=[r for r in b if r.get('rate')]
   d=[r for r in c if float(r['rate'])<=1.5]
   e=[r for r in d if float(r['ratio'])<=2]
   f=[r for r in d if float(r['ratio'])<=1]
   print(k,dv,radius,*map(len,[a,b,c,d,e,f]),'best',min([float(r['ratio'])for r in d] or [-1]),'heading',sorted(set(r['bearing'] for r in e)))
   if e and radius==10:
    h=min(e,key=lambda r:float(r['ratio']))
    print('example',*[h[v] for v in ['bearing','az','shift','v0','v1','w','kind','sm','climb','rate','r25','r27','r28']])
