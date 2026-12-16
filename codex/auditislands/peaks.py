from transfer import *
def study():
 d={s.code:raw(ob.read('records/'+s.code+'.mseed')[0],ob.UTCDateTime('2014-03-08'),5400,s.scale)for s in STATIONS[:4]}
 rows=[]
 for length in (5100,5200,5300,5400):
  e,spec=features({key:dict(a,vel=a['vel'][:round(a['fs']*length)])for key,a in d.items()})
  ncc=precompute_station_ncc_bank(e)
  for lat,theta,epoch in [(-29.,41.,1792.),(-29.5,42.,1862.),(-39.,43.,1550.)]:
   i=np.flatnonzero((G[0]==lat)&(G[2]==theta))[0]
   for k,s in enumerate(STATIONS[:4]):
    w=np.argmin(abs(np.array(TEMPLATE_CODA_WIDTHS_S)-(8.+.004*TT[1][i,k])))
    c=round((epoch+TT[0][i,k])*2);r=slice(c-6,c+7)
    n=ncc[k,w,r].max();z=e[k,r].max()
    rows.append(dict(length=length,origin=epoch,channel=s.code,ncc=n,z=z,pass_both=int(n>=.35 and z>=2.)))
 wr('peaks',rows)
if __name__=='__main__':study()
