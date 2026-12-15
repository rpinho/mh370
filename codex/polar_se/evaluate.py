from combine import *
def assess():
    test()
    raw=read('polar')+read('extended')
    assert len(raw)==44
    inputs=[dict(q,name=str(round(float(q['target']),3)),mode=q['case']) for q in raw]
    key=lambda q:(q['name'],q['mode'],q['product'])
    assert len(set(key(r) for r in inputs))==len(raw)//2
    evaluate(dict(inputs[0],name='reference',lon=92.435,lat=-35.87045))
    with ProcessPoolExecutor(3) as pool:
        results=list(pool.map(evaluate,inputs))
    rows=[]
    for j,r in enumerate(inputs):
        if r['engine']!='air':continue
        k=next(i for i,s in enumerate(inputs) if key(s)==key(r) and s['engine']=='ground')
        a,b=results[j],results[k]
        gap=max(abs(p['arrival_error']-q['arrival_error']) for p,q in zip(a,b))
        assert gap<.01,gap
        p=a[0]
        keep='schedule product mode hit screening_load jump burst range_km bearing off_direction fixed1485 required'.split()
        fit=r['passes']=='True' and p['burst']=='pass' and not p['jump'] and p['screening_load']==1
        se=abs(float(r['dt']))<.01 and float(r['miss_m'])<2
        t=np.array([v['arrival_error'] for v in a])
        rows.append(dict(**{x:p[x] for x in keep},flight_pass=int(fit),fit_both=int(fit and se),miss_m=float(r['miss_m']),delta_t=float(r['dt']),ocean=p['arrival_error'],min_s=t.min(),max_s=t.max(),matches=int((abs(t)<=2).sum()),max_difference=gap))
    write('times.csv',sum(results,[]));write('result.csv',rows)
if __name__=='__main__':assess()
