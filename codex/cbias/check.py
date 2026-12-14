import csv
a=list(csv.DictReader(open('results.csv')))
assert len(a)==len(set((r['model'],r['wind'],r['km'],r['early'])for r in a))==612
for mode,count,tc in [('bend_speed',47,29),('timings',36,51),('joint',46,46)]:
 s=[r for r in a if r['model']==mode]
 assert len(s)==204
 assert all(float(r['call_pair_max'])<=7 and float(r['all80_max'])>7 and float(r['seven_max'])<=7 for r in s)
 assert sum(float(r['call_means_max'])<=7 for r in s)==4*count
 assert sum(int(r['timing'])for r in s)==4*tc
 assert all(abs(float(r['conditional_sd'])-2.63105841)<1.e-7 for r in s)
print('Timing and epoch counts pass')
