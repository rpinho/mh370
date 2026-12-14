import glob,csv,itertools
from collections import defaultdict
from datetime import datetime,timedelta
from lattice import *
zero=datetime(2014,1,1)
def fmt(t):
    return (zero+timedelta(hours=t)).isoformat(timespec='minutes')
def load():
    tracks=[]
    skipped=0
    for f in sorted(glob.glob('../../aisphase/regions/*.csv')):
        rows=defaultdict(set)
        for r in csv.DictReader(open(f)):
            x,y=float(r['LON']),float(r['LAT'])
            if not (92<x<96 and -36<y<-32):continue
            s=r['TIMESTAMP']
            if ':' not in s:
                skipped+=1;continue
            t=datetime.strptime(s,'%d/%m/%Y %I:%M:%S %p' if s.endswith(('AM','PM')) else '%d/%m/%Y %H:%M:%S')
            rows[r['CRAFT_ID']].add(((t-zero).total_seconds()/3600,x,y,float(r['SPEED']),float(r['COURSE'])))
        for series in rows.values():
            tracks.append(np.array(sorted(series)))
    print('regional reports',sum(map(len,tracks)),'date-only skipped',skipped)
    return tracks
def crossings(tr,en,deg,gap):
    t=tr[:,0]
    x,y=rotate(en,deg)
    dx,dy,dt=np.diff(x),np.diff(y),np.diff(t)
    speed=np.hypot(dx,dy)/1852/np.maximum(1.e-8,dt)
    angle=np.rad2deg(np.arctan2(dy,dx))
    valid=(abs(wrap(angle))<=10)&(speed>=1.3)&(speed<=2.4)&(dt>0)&(dt<=gap)
    hit=valid&((x[1:]>0)!=(x[:-1]>0))
    for j in np.flatnonzero(hit):
        if not any(0<=q<len(valid) and valid[q] and dx[q]*dx[j]>0 for q in [j-1,j+1]):continue
        a=-x[j]/dx[j]
        z=y[j]+a*dy[j]
        if abs(z)>7000:continue
        yield round(z,2),fmt(t[j]+a*dt[j]),round(dt[j],4),round(speed[j],3),round((angle[j]+deg)%360,2)
def main():
    tracks=load()
    scores=np.vstack(tracks)
    where=(scores[:,3]>=1.3)&(scores[:,3]<=2.4)&(scores[:,4]>=0)&(scores[:,4]<360)
    pts=scores[where]
    print('slow',len(pts))
    fits=list()
    en_all=[]
    for lat,lon in centers():
        en=project(lat,lon,pts[:,1],pts[:,2])
        en_all.append(en)
    dist=np.linalg.norm(en_all,axis=2)
    free=dist.min(0)>2000
    with open('fit.csv','w') as out,open('surface.csv','w') as out2:
        lines=csv.writer(out,lineterminator='\n')
        lines.writerow('id reports mode fitted pitch offset strength lanes alt_pitch alt_strength accept error_deg sep_cross ratio left_m right_m closest_primary_m'.split())
        crosses=csv.writer(out2,lineterminator='\n')
        crosses.writerow('id gap_limit offset_m time gap_h speed heading'.split())
        for j,((lat,lon),en,r) in enumerate(zip(centers(),en_all,targets()),1):
            use=free&(dist[j-1]<=15000)
            if use.sum()==0:
                lines.writerow([j,0]);continue
            deg=mode(pts[use,4])
            aligned=use&(abs(wrap(pts[:,4]-deg))<=10)
            nd=int(aligned.sum())
            angle,p,phase,strength,lanes,p2,s2=fit(en[aligned],deg)
            accepted=int(nd>=20 and strength>=.5 and lanes>=4)
            error=wrap(float(r['az'])-angle-90)
            cross_span=np.cos(np.deg2rad(error))*float(r['dist'])
            axis=angle if accepted else deg
            nearest=''
            for lim in (2.5,3.5):
                matches=[]
                for tr in tracks:
                    if len(tr)<3 or (np.abs(tr[:,2]-lat)>.3).all() or (np.abs(tr[:,1]-lon)>.4).all():continue
                    xx=project(lat,lon,tr[:,1],tr[:,2])
                    matches+=list(crossings(tr,xx,axis,lim))
                matches.sort(key=lambda v:abs(v[0]))
                for z in matches:crosses.writerow([j,lim,*z])
                if matches and lim==2.5:nearest=matches[0][0]
            vals=(j,nd,deg,angle,p,phase,strength,lanes,p2,s2,accepted,error,cross_span,cross_span/p,
                -phase-cross_span/2,-phase+cross_span/2,nearest)
            lines.writerow([round(x,7) if isinstance(x,float) else x for x in vals])
if __name__=='__main__':main()
