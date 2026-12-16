"""Repeat the extended command screen with the packaged Study 08 modules."""
import dataclasses, json
import b777_fuel as B
import trajectory_bto as T
A = './'
rows=sum([[json.loads(l) for l in open(A+f'fits{s}.jsonl')] for s in ('0','10','5','2.5','1.25')],[])
atm=B.RealAtmosphere2014(); igrf=T.IGRF2014Declination()
def sec(s):
    d,rest=s.split('T'); h,m,x=rest.rstrip('Z').split(':'); return (int(d)-7)*86400+int(h)*3600+int(m)*60+float(x)
END=float(T.BTO_ARC_TIMES_SEC[-1])
for total,trap,label in ((33854.44256,500,'table3'),(34135.6,500,'S08 burn on Boeing legs')):
    p=dataclasses.replace(B.DEFAULT_B777,fuel_1825_total_kg=total,unusable_fuel_kg=trap); out=[]
    for x in rows:
        if x['bto_rms_us']>60: continue
        a=T.integrate_trajectory(atm,igrf,x['mode'],x['steer_deg'],x['fl_cmd'],x['speed_mode'],x['mach_cmd'],sec(x['t_fmt_utc']),params=p)
        out.append((a.fuel_margin_kg,x['fl_cmd'],x['mach_cmd'],a.lat_arc7,a.bto_rms_us,a.bfo_rms_hz,(END-120-a.fuel_exhaustion_t_sec) if a.fuel_exhaustion_t_sec else None))
    assert len(rows) == 455 and len(out) == 203
    out.sort(reverse=True)
    st=[o for o in out if abs(o[0])<=1000 and o[5]<=12]
    print(label,'timing passes',len(out),'margin>=0:',sum(o[0]>=0 for o in out),'strict:',len(st),'strict lat range',min(o[3] for o in st),max(o[3] for o in st),'| exhaust at/after 00:17:29 among timing passes:',sum((o[6] is None) or o[6]<=0 for o in out))
    for o in out[:6]: print('   margin %.0f FL%.0f M%.4f lat %.2f bto %.1f bfo %.1f early_s %s'%(o[0],o[1],o[2],o[3],o[4],o[5],None if o[6] is None else round(o[6])))
    st.sort(reverse=True)
    print('   STRICT: n',len(st),'margin>=0:',sum(o[0]>=0 for o in st),'dry at/after 00:17:29:',sum((o[6] is None) or o[6]<=0 for o in st),'dry at/after 00:19:29:',sum(o[6] is None for o in st))
    for o in st[:5]: print('     strict margin %.0f FL%.0f M%.4f lat %.2f bto %.1f bfo %.1f early_s %s'%(o[0],o[1],o[2],o[3],o[4],o[5],None if o[6] is None else round(o[6])))

    if label == 'table3':
        assert len(st)==18 and sum(o[0]>=0 for o in out)==14
        assert max(o[0] for o in st)<0 and sum(o[6]<=0 for o in st)==1
        print('Strict exhaustion seconds before cutoff', min(o[6] for o in st),max(o[6] for o in st))
    else:
        assert sum(o[0]>=0 for o in st)==3
