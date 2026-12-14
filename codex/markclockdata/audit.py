"""Independent integer-time and dynamic programming validation on pypdf text."""
import csv
from collections import Counter
from itertools import combinations
def parse():
    rows=[]
    for text in open('tmp/rows.txt'):
        _,day,t,ch,unit,kind,code,hz,_=text.split()
        if kind!='R' or not t.startswith('16:') or t>='16:27:31.000':continue
        ms=int(t[3:5])*60000+int(t[6:8])*1000+int(t[9:])
        rows.append((ms,ch,unit,code,int(hz)))
    assert rows==sorted(rows)
    return rows
def selected(x,y,strict=True):
    return 6000<=y[0]-x[0]<=10000 and x[1:4 if strict else 3]==y[1:4 if strict else 3]
def validate(rows,strict):
    n=len(rows)
    best=[0]
    freq=Counter()
    for j in range(n):
        val=best[j]
        for i in range(j):
            if selected(rows[i],rows[j],strict):
                freq[rows[j][4]-rows[i][4]]+=1
                val=max(val,1+best[i])
        best.append(val)
    return sum(freq.values()),best[-1],sum(v for d,v in freq.items() if abs(d)>1)
def contrasts(rows):
    same=[x for x in rows if 394906<=x[0]<=431906]
    assert len(same)==27
    checks=[]
    for a,b,c,d in combinations(same,4):
        if selected(a,b) and selected(c,d) and a[1:4]==c[1:4]:
            checks.append((abs(a[4]+b[4]-c[4]-d[4])/2,(a,b,c,d)))
    assert len(checks)==62 and max(t[0] for t in checks)==2.5
    assert min(max(z for z,four in checks if q not in four) for q in same)==1.5
    assert any([q[0] for q in v]==[406906,413406,419406,425906] and [q[4] for q in v]==[86,87,89,89] for z,v in checks)
    print('Independent 4-tuple census verified',len(checks),'maximum',max(t[0] for t in checks),'Hz')
def audit():
    rows=parse()
    assert len(rows)==48
    stats={r['sample']:r for r in csv.DictReader(open('summaries.csv'))}
    for t,start in [('pre',0),('after1',60000),('after6',360000)]:
        for mode,strict in [('same',False),('same_code',True)]:
            key=t+'/all/6to10/RR/'+mode
            check=validate([q for q in rows if q[0]>=start],strict)
            ref=tuple(int(stats[key][x]) for x in ('n','disjoint','abs_gt1'))
            assert check==ref
            print(key,check)
    contrasts(rows)
    # Printed 88 Hz calibration value agrees with average of the two last R bursts but not any unique 16:30 epoch.
    assert not any('16:30:' in line for line in open('tmp/rows.txt'))
    q=[r for r in csv.DictReader(open('messages.csv')) if r['kind']=='R' and r['utc'].startswith('16:29:')][-2:]
    assert [int(r['hz']) for r in q]==[87,89]
if __name__=='__main__':audit()
