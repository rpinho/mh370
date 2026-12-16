from pathlib import Path
import csv,datetime as dt
def read(n):
 with open(n,newline='') as f:return list(csv.DictReader(f))
def write(n,data):
 with open(n,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
names=['Reunion','Mauritius','Rodrigues','Madagascar_E','Mozambique','Tanzania_Pemba','South_Africa']
zone={'Réunion':0,'Mauritius':1,'Rodrigues':2,'Madagascar':3,'Mozambique':4,'Tanzania':5,'South Africa':6}
reg={int(r['item']):r for r in read('register.csv')}
ids=[i for i,r in reg.items() if r['category'] in ['confirmed','almost certain']]
assert ids==[1,2,3,4,5,6,10,16,19,22]
for i in ids:
 assert (dt.date.fromisoformat(reg[i]['nominal_find'])-dt.date(2014,3,8)).days==int(reg[i]['nominal_days'])
def groups():
 base=[(int(r['region_idx']),int(r['days']),r['leeway']) for r in read('input.csv')]
 def make(ids,photo=False,v='ml'):
  clas={1:'high_flaperon',2:'moderate',3:'low',4:'moderate',5:'low',6:'moderate' if v[0]=='m' else 'low',10:'moderate',16:'low',19:'moderate',22:'moderate' if v[1]=='m' else 'low'}
  return [(zone[reg[i]['region']],int(reg[i]['evidence_days' if photo and i==4 else 'nominal_days']),clas[i]) for i in ids]
 g={'original10':base,'original7':base[:6]+[base[7]],'omit_D10':base[:9],'matched7':make([1,2,3,4,5,10,19]),'confirmed3':make([1,10,19]),'registry10':make(ids),'photo10':make(ids,True)}
 for v in ['ll','lm','mm']:g['registry10_'+v]=make(ids,v=v)
 return g
