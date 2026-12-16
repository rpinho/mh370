"""Additional bound requiring simulated position at the last range north of or on 36 S."""
import reach
from reach import *
after=tr.hms_to_sec(19,30,0)
# Latest possible commanded exit at 18:40:20 + 44 min. No more than 180 degrees left to turn.
vmax=.845*sqrt(GAMMA_AIR*R_AIR*260.)
turn=np.pi*vmax/(G0*np.tan(np.radians(25.)))
assert tr.hms_to_sec(18,40,20)+44*60+turn+60<after
assert atm.air.min()>203.
# Direction of track within 6 degrees of south after the exit turn
vmin=.790*sqrt(GAMMA_AIR*R_AIR*203.)
wind=np.hypot(np.max(abs(atm.uwnd)),np.max(abs(atm.vwnd)))
# Ground speed >= TAS minus wind by triangle inequality
south_min=(vmin-wind)*np.cos(np.radians(6.))
assert south_min>145.
ordinary=reach.min_lat
def course(t):
 # Minimum reached latitude on the whole prefix through t. For t >= 19:30
 # the older values are all above ordinary(after).
 if t<=after:return ordinary(t)
 return max(ordinary(t),min(ordinary(after),-36.+np.degrees(145.*(last-t)/(tr.R_EARTH_MEAN_KM*1000))))
if __name__=='__main__':
 print('exit cap',turn,'speed floor',south_min)
 reach.min_lat=course
 rows=[];control=[]
 for spec in [('initial',310,350,.790,.845,tr.hms_to_sec(18,34,0)),('refine',320,338,.805,.835,tr.hms_to_sec(18,36,0))]:
  z,q=refine_bound(*spec);rows.extend(z);control.extend(q)
 wr('south',rows);wr('south_weather',control)
