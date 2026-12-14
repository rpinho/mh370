from pathlib import Path
from csv import DictReader
def rows(k):return list(DictReader(open(k+'.csv')))
r=rows('refined')
assert len(r)==66 and sum(int(t['n'])for t in r)==23760
assert all(int(t['flips100'])==0 and float(t['max_error_m'])<.021 for t in r)
assert sum(int(t['dense_flips'])for t in rows('central'))==7
sel=[t for t in rows('paired') if (t['spacing'],t['altitude'],t['target'],t['slant'])==('1700','100','0','1')]
assert len(sel)==22 and [(r['site'],r['n'],r['both'])for r in sel if int(r['both'])]==[('13102','1926','608')]
assert len(rows('headings'))==5
assert all(t['max10']==t['max10c']=='0' for t in rows('headings'))
assert [sum(int(t['both'])>0 for t in rows('attack')if t['offset_m']==d)for d in ['50','100','250','500','1000']]==[24,24,13,15,6]
print('Refined profiles and paired controls verified.')
