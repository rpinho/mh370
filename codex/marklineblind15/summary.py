from phase import *
def take(name,variant,channel,**kwargs):
    return [r for r in table(name) if r['variant']==variant and r['channel']==channel
            and all(r[k]==v for k,v in kwargs.items())]
def num(t,key):return np.array([float(r[key]) for r in t])
for v in ['full','trim']:
    c=take('basis',v,'contrast',harmonic='4')
    p=num(c,'pitch_m')
    print(v,'brightness basis',np.percentile(p*4,[0,25,50,75,100]).round(1))
    print('4th harmonic prediction within 1% of band',
          (np.abs(p/num(take('band',v,'contrast'),'pitch_m')-1)<=.01).sum(),
          'within .1 of trough',(delta(num(c,'midpoint_phase'),.5)<=.1).sum())
    for m in ('0.5','1','2','3','4','5'):
        for ch in ['brightness','contrast']:
            t=take('basis',v,ch,harmonic=m)
            print(m,ch,'median power',round(np.median(num(t,'power')),5),
                  'positive',(num(t,'power')>0).sum(),'agreement',(num(t,'disagreement')<=.125).sum())
site=[]
for b,c,d,e,f in zip(take('signals','full','brightness'),take('signals','full','contrast'),
                     take('band','full','contrast'),take('band','trim','contrast'),
                     take('basis','full','brightness',harmonic='1')):
    assert len({q['i']for q in [b,c,d,e,f]})==1
    def signed(q,key):return float(q[key])%1-.5
    site.append([b['i'],b['j'],b['pitch_m'],c['pitch_m'],c['heading'],d['pitch_m'],d['heading'],
                 signed(d,'midpoint_phase'),signed(d,'phase_i'),signed(d,'phase_j'),
                 e['pitch_m'],signed(e,'midpoint_phase'),f['pitch_m']])
save('sites','i j bright_m contrast_m contrast_deg band_m band_deg mid_from_low i_from_low j_from_low trim_m trim_mid_from_low basis_m',site)
