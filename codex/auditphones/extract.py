import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1])
d=json.loads(src.read_bytes())
print(hashlib.sha256(src.read_bytes()).hexdigest(),'results.json')
data={'weather':{},'cells':{}}
for st in ('HA01','SWAMS_T'):
 data['weather'][st]=d['weather_20140308'][st]
 for target,p in d['propagation'].items():
  q=p['stations'][st]
  table=data['cells'].setdefault(target,{})
  table[st]={'range_km':q['range_km'],'gain':q['array_gain_dB'],'frequencies':{}}
  for f,r in q['frequencies'].items():
   a=table[st]['frequencies'][f]={'depths':r['depths'],'snr':{}}
   for depth,scenario,eta in [('10m','high_speed_steep_1p5t','eta_1e-03'),('1000m','implosion_1000m_10m3','eta_1e-02')]:
    a['snr'][depth]=r['snr_scenarios'][scenario][eta]['snr_effective_dB']
   if st=='SWAMS_T':a['reported']=q['delta_snr_vs_HA01'][f]
Path('pairs.json').write_text(json.dumps(data,indent=2)+'\n')
