"""Lossless waveform input, per-channel time stamps in integer nanoseconds."""
import numpy as np,obspy as o,sys,hashlib,json
from pathlib import Path
def waveform(path):
 with np.load(str(path)+'.npz',allow_pickle=False)as d:
  net,sta,loc,chan=str(d['key']).split('.')
  head=dict(network=net,station=sta,location=loc,channel=chan,starttime=o.UTCDateTime(ns=int(d['ns'])),sampling_rate=float(d['hz']))
  return o.Stream([o.Trace(data=d['samples'],header=head)])
if __name__=='__main__':
 hashes={}
 for p in sorted(Path(sys.argv[1]).glob('*.mseed')):
  v=o.read(str(p))
  assert len(v)==1 and not v.get_gaps()
  t=v[0]; f=Path('data')/p.name
  np.savez_compressed(str(f)+'.npz',samples=t.data,key=t.id,ns=t.stats.starttime.ns,hz=t.stats.sampling_rate)
  w=waveform(f)[0]
  assert np.array_equal(t.data,w.data) and t.id==w.id and t.stats.starttime.ns==w.stats.starttime.ns and t.stats.endtime.ns==w.stats.endtime.ns
  hashes[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
 assert len(hashes)==14
 Path('recording_hashes.json').write_text(json.dumps(hashes,indent=2)+'\n')
