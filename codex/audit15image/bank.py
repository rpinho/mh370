from route import *
tag='image_35.6S'
with open('bank.csv','w') as f:
 w=csv.writer(f);w.writerow('duration sampling_s begin end min max fraction_above_25p01'.split())
 for dur in (0,180):
  for spacing in (.25,.125):
   diagnostics=[]
   out=run(tracks[tag],dur,*fix[tag,dur],10,exitshift=3 if not dur else -1,diagnostics=diagnostics,spacing=spacing)
   for row in diagnostics:w.writerow([dur,spacing,*row])
   print(dur,spacing,np.round(out[:6],5),len(diagnostics),np.round(np.array(diagnostics)[:,3],4))
