from data import *
def scan():
 out=[]
 for uri in Path('coverage.txt').read_text().splitlines():
  p=raw(Path(uri).name)
  if not p.exists():print('missing',uri);continue
  with Dataset(p)as f:
   assert f['JULD'].units.lower().startswith('days since 1950-01-01'),uri
   j=f['JULD'][:];x=f['LONGITUDE'][:];y=f['LATITUDE'][:]
   ta=f['JULD_ADJUSTED'][:] if 'JULD_ADJUSTED'in f.variables else np.ma.masked_all(j.shape)
   def dates(t):
    hours=(t-(ref-epoch).days)*24
    return np.ma.filled((hours>=144)&(hours<576),False)
   m=np.flatnonzero((dates(j)|dates(ta))&np.ma.filled((abs(x)<999)&(abs(y)<91),False))
   d=[dist(x[i],y[i]) for i in m]
   out.append(dict(source=base+'dac/'+uri,n=len(d),inside=sum(v<=500 for v in d),nearest=min(d)if d else ''))
 print(len(out),sum(r['inside']>0 for r in out))
 assert len(out)==302 and sum(r["inside"]>0 for r in out)==4
 write('broader',out)
if __name__=='__main__':scan()
