from run import *
rows=list(csv.DictReader(open('predictions.csv')))
i=list(csv.DictReader(open('independent.csv')))
assert len(i)==61
def pt(r):return float(r['lon']),float(r['lat'])
diff=[]
for r in i:
 a=next(q for q in rows if q['id']==r['id']and q['model']==r['model'] and float(q['wind'])==.012)
 diff.append(km(pt(a),pt(r)))
print('61 secondary solver comparisons, median and max km:',round(np.median(diff),5),round(max(diff),5))
assert max(diff)<.15
assert {r['id'] for r in rows if float(r['failed_step_h'])>=0}=={'60349','39288'}
assert all(r['model']=='H' and float(r['wind'])==.03 for r in rows if float(r['failed_step_h'])>=0)
assert not any(int(r['refined_changes']) for r in csv.DictReader(open('summary.csv')))
