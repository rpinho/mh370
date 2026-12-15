"""Negative controls. Observations after overspeed are not aircraft performance predictions."""
from solve import *
q=Model()
gamma=epochs(q,calibrate(q))(DELTA+q.transition)[0]/D
out=[]
for label,variant in [('recovery_straight',replace(q,turn=0)),('steep_straight',replace(q,glide=gamma,turn=0)),
                     ('steep_banked',replace(q,glide=gamma,recovery=.05,turn=30))]:
    hold=500
    r=simulate(variant,hold,1)
    d=trace(variant,hold,r,.1)
    bad=np.where((d[:,12]>=330)|(d[:,11]>=.85))[0]
    for name,site in SITES.items():
        a,b,obs,z=residual(variant,site,r)
        out.append(dict(case=label,site=name,required_z=z,first_us=obs[0],second_us=obs[1],
          first_speed_flag_s=(d[bad[0],0] if bad.size else ''),impact_s_math=r.t[-1],
          range_nm_math=GEO.inv(*a,*site)[2]/1852,peak_KCAS_math=d[:,12].max()))
    print(label,'speed flag s',out[-1]['first_speed_flag_s'],'required z by A B C W SE',np.round([v['required_z'] for v in out[-5:]],2))
csvout('negative.csv',out)
