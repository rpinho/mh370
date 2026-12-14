from core import *
import re,statistics as st,hashlib,pymupdf,sys
from pathlib import Path
sha=dict(ashton='2ff0f10c1cf0bad299e5398ad9019a113963f6a5bd86b96bf4d04d330bc08028',logs='f6450fa13ae0da776f5fa7ba225acd7daf6f311f136f0f7207c3d4efe4fb8f9b',dst='37554ca5f0c0ef14fddb825748d9f9dc9059a26563f783a3e4dfafcd0ced91b2')
for k,d in sha.items():assert hashlib.sha256((Path('../raw')/(k+'.pdf')).read_bytes()).hexdigest()==d
def page(k,p):return ' '.join(pymupdf.open('../raw/'+k+'.pdf')[p-1].get_text().split()).replace('·','.').replace('−','-')
a=page('ashton',5);b=page('ashton',6);e=page('ashton',10)
assert 'GES (Perth) -2368.8 4881.1 -3342.0'in a and 'AES (KLIA) -1293.0 6238.3 303.5'in a
for ts,pos,vel in [('00:10:00',p0,v0),('00:20:00',p1,v1)]:
 assert tuple(map(float,e.split(ts)[1].split()[:6]))==pos+vel
assert '4600' in page('ashton',7)and '12520 and 18400'in page('ashton',7)
raw=page('logs',41)
assert '00:19:29.416 IOR-R600' in raw and '182 23000'in raw and '00:19:37.443 IOR-R1200'in raw and '-2 49660'in raw
assert '00:19:29 R600 Y 63' in page('dst',100) and '00:19:37 Anomalous R1200 Y 43'in page('dst',100)
assert '7,820' in page('dst',39)and '7,812.5'in page('dst',40)
prior=page('logs',39)
assert '142 17120'in prior and '273 51700'in prior and 17120-4600==12520 and 51700-5*7820==12600
assert min(range(10),key=lambda n:abs(49660-n*7820-R1))==4
assert B==-495679 and R1==18400 and R2==18380
l=re.findall(r'16:(\d+):00 (\d+\.\d) (\d+\.\d) (\d+\.\d) (\d+\.\d) (\d+\.\d)',a)
r=re.findall(r'16:(\d+):(\d+) (\d+) (\d+) (\d+) (-\d+) (\d+) (-?\d+\.\d)',b)
assert len(l)==7 and len(r)==17
samples=[tuple(map(float,row[1:4]))for row in l]
errors=[abs(m.dist(endpoint,s)-float(row[j]))for s,row in zip(samples,l)for j,endpoint in [(4,G),(5,K)]]
assert max(errors)<0.1
published=[float(x[5])for x in r];assert round(st.mean(published))==B
recalc=[]
for minute,second,bto,path,delay,bias,pred,err in r:
 assert int(bto)-int(delay)==int(bias)
 assert abs((float(bto)-B)*C-int(pred))<.8
 u=(int(minute)*60+int(second))/300
 i=int(u)
 table=[x+(y-x)*(u-i)for x,y in zip(samples[i],samples[i+1])]
 recalc.append(float(bto)-2*(m.dist(G,table)+m.dist(K,table))/C)
print('14 published distances max mismatch km',max(errors),'17 published biases mean us',st.mean(published),'interpolated mean us',st.mean(recalc),'empirical stdev',st.stdev(recalc))
assert abs(st.mean(recalc)-B)<2
