import csv,re,unicodedata
def load(file):
 with open(file,newline='',encoding='utf8')as f:return list(csv.DictReader(f))
reg=load('register.csv');v=load('input.csv')
assert [int(r['item']) for r in reg]==list(range(1,33)) and len(v)==10
def key(s):return re.sub('[^a-z]','',unicodedata.normalize('NFD',s.lower()))
for z in v:
 date=[r['item'] for r in reg if r['nominal_find']==z['date']]
 local=[r['item']for r in reg if r['nominal_find']==z['date'] and key(r['region'])==key(z['region'])]
 print(z['id'],z['date'],date,local,z['possible_official_ids'])
z=v[-1]
assert z['id']=='D10' and z['date']=='2016-04-22' and key(z['place']).startswith('naturesvalley')
assert not any('nature' in key(r['location'])and 'valley' in key(r['location'])for r in reg)
assert not date and not local and not z['possible_official_ids']
print('South African register rows',[(r['item'],r['nominal_find'])for r in reg if r['region']=='South Africa'])
