from stress import *
score_sweep();reps()
for w in ['ncep','metopa']:
 for c in ['original10','registry10','omit_D10']:
  v=[r for r in read('grid.csv')if r['component']=='full_joint'and r['wind']==w and r['lag']=='14'and r['catalog']==c]
  assert len(v)==100
  lost=[(r['flap'],r['angle'],r['panel'])for r in v if float(r['band'])<=0]
  print(w,c,len(v)-len(lost),lost)
  if w=='ncep':assert len(lost)==(2 if c=='registry10'else 0)
 alt=[r for r in read('repeats.csv')if r['wind']==w and r['index']!='0' and r['catalog']=='registry10']
 print('repeat losses',w,sum(float(r['band'])<=0 for r in alt),len(alt))
 assert len(alt)==8 and sum(float(r['band'])<=0 for r in alt)==(0 if w=='ncep'else 1)
