from route import *
tag='image_35.6S'
d=tracks[tag]
with open('exit.csv','w')as f:
 w=csv.writer(f);w.writerow('duration exit_shift_s miss_m bto_rms bfo_rms fuel_proxy arc7_lat arc7_lon'.split())
 for dur in (0,180):
  for z in range(-10,11):
   res=run(d,dur,*fix[tag,dur],60,exitshift=z)
   w.writerow([dur,z,*res[:6]])
   print(dur,z,*np.round(res[1:5],4),flush=True)
