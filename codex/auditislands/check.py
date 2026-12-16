from summarize import *
noise=read('noise');t=read('trials');a=read('changes');s=read('shifted')
assert len(noise)==65 and len(set(k['day']for k in noise))==9
assert len(a)==5 and all(float(i['err_t'])>150 and i['hint']=='0'for i in a)
assert len(s)==2080 and set(Counter(map(key,s)).values())=={32}
assert all(float(i['score'])<limit for i in read('target'))
assert all((float(i['score'])>limit)==bool(int(i['passed'])) for i in noise+s+t)
assert len(set((i['day'],i['hour'],i['mode'],i['snr'])for i in t))==585
for x in noise+s:
 assert float(x['score'])>=0.
print('noise',[(x['day'],x['hour']) for x in noise if x['passed']=='1'])
print('shifted',Counter(key(i)for i in s if i['passed']=='1'))
print('shifted max',max(float(i['score'])for i in s))
print('shifted n',sum(int(i['passed'])for i in s))
for b in (0,1):
 occ=[x for x in noise if int(x['passed'])==b]
 hits=[sum(int(i['passed']) for i in s if key(i)==key(x))for x in occ]
 print('by observed crossing',b,len(occ),sum(hits),max(hits))
