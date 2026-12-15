from cat import *
u={f'index{d}{i}':root+f'GRIDDED/L3OS/RE08/MIR_CSF2Q{d}/2014/{i:03}/' for d in 'AD' for i in range(67,74)}
batch(u)
v={}
for name,url in u.items():
 z=re.findall('href="(SM_RE08_MIR_CSF2Q[^/"]+.tgz)"',(p/name).read_text());assert len(z)==1
 v['daily'+name[-3:]]=url+z[0]
batch(v)
