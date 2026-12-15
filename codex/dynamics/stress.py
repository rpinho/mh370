"""Retune the bank-hold interval only. A failed bracket is not a proof of exclusion."""
from solve import *
def trial(label,q,z=0,bracket=(0,77)):
    name='A'
    site=SITES[name]
    try:
        hold=fit(q,name,bracket,z)
    except ValueError:
        hold=None
    row=dict(case=label,z_target=z,**asdict(q),hold='',duration='',KCAS='',M='',n_min='',n_max='',CL_max='',
             first_us='',second_us='',first_Hz='',second_Hz='',max_roll='',final_heading='',status='no_bracket',
             pre_M='',pre_BTO='',pre_BFO='',pre_KCAS='',pre_CLmax='',pre_nmin='',pre_OK='')
    if hold is None:return row
    s,r,d=summarize(q,name,hold)
    row.update(hold=hold,duration=s['t_impact_s'],KCAS=s['max_KCAS'],M=s['max_M'],n_min=s['min_n'],n_max=s['max_n'],CL_max=s['max_CL'],
         first_us=s['first_us'],second_us=s['second_us'],first_Hz=s['first_Hz'],second_Hz=s['second_Hz'],
         max_roll=s['max_roll_deg_s'],final_heading=s['final_heading_deg'],status='terminal_pass' if s['screen'] else 'terminal_flag')
    if q.heading==180:
        a=(s['first_lon'],s['first_lat'])
        x,y,h,v,bt,bf,mach=previous(q,*a,3.7)
        p=atmos(h)[0]
        qc=p*((1+.2*mach**2)**3.5-1)
        cas=340.294*m.sqrt(5*((1+qc/101325)**(2/7)-1))/K
        *_,pr,angle=pre(q,3.7)
        arr=np.array([aero(q,*pr.sol(t)[:2],*angle(t),0) for t in np.linspace(-120,0,241)])
        row.update(pre_M=mach,pre_BTO=bt,pre_BFO=bf,pre_KCAS=cas,pre_CLmax=arr[:,1].max(),pre_nmin=arr[:,0].min(),
                   pre_OK=bool(mach<.85 and cas<330 and abs(bt-18040)<29 and abs(bf-252)<7 and arr[:,1].max()<1.2 and arr[:,0].min()>.1))
    return row
def stress():
    base=Model()
    family=dict(baseline={},mass180={'mass':180000},openap={'cd0':.024,'k':.047},highdrag={'cd0':.039},
        fast={'tas':400},veryfast={'tas':430},cruise={'tas':473},slow={'tas':320},
        rolling={'transition':3},recover15={'recovery':15},recover45={'recovery':45},recover70={'recovery':70},
        high={'h':11000},low={'h':8000},lower={'h':6000},bank20={'turn':20},bank40={'turn':40},
        mild_drift={'drift1':35,'drift2':25},strong_drift={'drift1':90,'drift2':70},
        eastward={'east':15},westward={'east':-15},southward={'north':-15},northward={'north':15},
        atsbslope={'slope':.017},steeper={'glide':7.},steeper8={'glide':8.})
    rows=[]
    for label,params in family.items():
        top=112 if label=='bank20' else 60 if label=='bank40' else 77
        row=trial(label,replace(base,**params),bracket=(0,top))
        rows.append(row)
        print(label,row['status'],str(row['hold'])[:5],str(row['KCAS'])[:6],row['pre_OK'],flush=True)
        csvout('sensitivity.csv',rows)
    for label,z,br in [('plus1',1,(0,77)),('minus1',-1,(0,77)),('late',0,(77,145))]:
        rows.append(trial(label,base,z,br))
        csvout('sensitivity.csv',rows)
if __name__=='__main__':stress()
