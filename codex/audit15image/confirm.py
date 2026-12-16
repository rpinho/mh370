from route import *
tag='image_35.6S'
rows=list(csv.DictReader(open('conservative.csv')))
assert len(rows)==41
best=min(rows,key=lambda r:float(r['bto_rms']))
args=[float(best[k])for k in ['entry_delay_s','additional_leg_s']]
with open('bank_limited.csv','w')as f:
 w=csv.writer(f);w.writerow('duration sampling_s begin end min max fraction_above_25p01'.split())
 for spacing in (.25,.125):
  diag=[]
  out=run(tracks[tag],180,*args,10,exitshift=float(best['exit_shift_s']),command=24.4,diagnostics=diag,spacing=spacing)
  for row in diag:w.writerow([180,spacing,*row])
  assert len(diag)==7 and max(y[3] for y in diag)<25
  assert abs(float(best['bto_rms'])-out[1])<.001 and out[1]<30
  print('peak',max(y[3] for y in diag),'full metrics',out[:6])
