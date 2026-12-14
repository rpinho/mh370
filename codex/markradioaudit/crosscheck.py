from model import *
def output(name):return list(csv.DictReader(open(name+'.csv')))
assert len(output('differences'))==120 and all(float(r['independent'])<float(r['original'])for r in output('differences'))
assert len(output('direct'))==8
for r in output('direct'):
    assert float(r['timing_max'])<1 and -28<float(r['err1'])<18 and -28<float(r['err0'])<18
    if r['ep']=='linear':
        q=next(s for s in output('stress') if s['id']==r['id'] and s['height']==r['height'] and s['method']=='pch' and s['sign']=='1')
        if q['angle']==r['theta'] and q['time']==r['time']:
            assert abs(float(q['F0L'])-float(r['F0']))<1e-5
pull=[r for r in output('gates') if r['kind']=='pull']
assert len(pull)==96 and all(float(r['sector_difference'])<132 and int(r['survivors'])==0 for r in pull)
assert all(int(r['survivors'])==0 for r in output('gates') if r['contact_or_tail']=='2000')
assert len(output('tiles'))==4 and all(int(r['count'])==101 and float(r['upper_Hz'])<132 for r in output('tiles'))
assert not any(int(r['remaining']) for r in output('differences') if r['method']!='s1' or r['case']!='4' or r['id']=='1357')
print('all keyed checks passed')
