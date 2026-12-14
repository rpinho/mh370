import csv
def read(n):return list(csv.DictReader(open(n+'.csv')))
r=read('routes');g=read('grid');b=read('border')
assert len(r)==88 and len(g)==44 and len(b)==sum(int(i['rechecked'])for i in g)
assert max(float(z['gap_m']) for z in (r+b))<5
assert len(set((z['tag'],z['smooth'],z['out_kts'])for z in b))==len(b)
assert all(int(z['passes'])==0 for z in r if z['tag']=='reported')
assert sorted(int(z['out_kts'])for z in b if z['tag']=='reported' and z['passes']=='1')==[478,479,480,481]
assert all(float(z['call_max'])<7 and abs(float(z['t2041']))>29 and z['smooth']=='0'for z in b if z['tag']=='reported' and z['passes']=='1')
assert len(set(z['tag']for z in b if 'km' in z['tag'] and int(z['passes'])))==7
