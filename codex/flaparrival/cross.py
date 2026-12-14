from coast import *
def load(path):
 return list(csv.DictReader(open(path)))
ref={(r['scenario'],int(r['group'])):int(r['hit50'])for r in load('../../flapwestref/src/results.csv')}
names=['A','SE','index12062','ref','south','north','T03','Tetrick','Q']
base={(r['case'],names.index(r['site'])):r for r in load('westcounts.csv')if r['shore']=='main'and r['km']=='50' and r['day']=='270'}
check={(r['case'],int(r['group']),r['wet']):int(r['hit'])for r in load('shorecheck.csv')if r['mode']=='mainland'and r['km']=='50' and r['day']=='270'}
out=[]
for k,v in sorted(ref.items()):
 r=base[k]
 assert int(r['lower'])<=v<=int(r['upper'])
 out.append([*k,names[k[1]],int(r['hits']),v,check[k+('0',)],check[k+('1',)],int(r['missed_censored'])])
assert len(out)==108
save('check270','scenario index site gridded referee segment offshore missed_censored',out)
print('segments',sum(r[4]==r[5]for r in out),'raw',sum(r[3]==r[4]for r in out),'max',max(abs(r[3]-r[4])for r in out))
print('wet',sum(r[5]!=r[6]for r in out))
for r in out:
 if r[1]<2 and r[0].split('-')[-1]in ('wave','replica','wind'):print(r)
for q in load('rates.csv'):
 if q['metric']=='hit' and q['grid'] in ['native','coarse']:
  assert int(q['positive'if q['grid']=='native'else 'negative'])==12
