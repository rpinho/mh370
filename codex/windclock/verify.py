from combine import *
def verify():
    q=read('summary');p=read('combined');agree=read('agreement')
    assert len(agree)==12 and len(q)==18 and len(p)==600
    print('integrator time disagreement',max(float(r['max_s']) for r in agree))
    assert min(float(r['missing_km']) for r in p)>0
    print('gaps km',min(float(r['missing_km']) for r in p),max(float(r['missing_km']) for r in p))
    assert all(float(r['max_scale_error'])<.05 for r in q)
    nojump=[r for r in q if r['jump']=='0' and r['mode']!='calm']
    assert len(nojump)==6
    assert all(r['screening_load']=='0' and int(r['matches'])==0 for r in nojump)
    assert all(r['burst']=='pass' for r in nojump if r['mode']=='early')
    shifts=[]
    for r in p:
        if r['solver']!='air':continue
        now=float(r['arrival_error']);delta=float(r['change_from_SE'])
        before=now-delta
        assert abs(float(r['hit'])+float(r['range_km'])*1000/float(r['required'])-1828.584)<.00001
        assert abs(before-(float(r['hit'])+prior[r['tag'],int(r['n']),int(r['offset'])]-1828.584))<.00001
        if r['mode']=='calm':continue
        shifts.append(dict(schedule=r['schedule'],product=r['product'],mode=r['mode'],tag=r['tag'],n=r['n'],offset=r['offset'],se_error=before,endpoint_error=now,
            fixed=int(abs(before)<=2),actual=int(abs(now)<=2),change=delta))
    print('number of 2s matches applying SE times and recomputing',sum(r['fixed'] for r in shifts),sum(r['actual'] for r in shifts))
    print('changed',sum(r['fixed']!=r['actual'] for r in shifts),len(shifts),'shift range',min(r['change'] for r in shifts),max(r['change'] for r in shifts))
    write('shift.csv',shifts)
if __name__=='__main__':verify()
