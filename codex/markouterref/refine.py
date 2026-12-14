from native import *
def extra():
    with rio.Env(GDAL_CACHEMAX=64000000),ExitStack() as s:
        ds=[s.enter_context(rio.open(p)) for p in paths]
        results=[]
        for r in csv.DictReader(open('base_extra.csv')):
            orig=np.array([float(r['lon']),float(r['lat'])])
            f,g=tests(ds,orig,False)
            d0,_=f(np.zeros(2))
            dr,x,y=g()
            final,_=tests(ds,np.array([x,y]),False)
            d=min(dr,final(np.zeros(2))[0])
            sep=G.inv(*orig,x,y)[2]
            # Require overlapping blank neighborhoods to assign the new point.
            connected=sep+1<d+d0
            l,b,u,t=ds[0].bounds
            outside=np.hypot(max(l-x,0,x-u)*83000,max(b-y,0,y-t)*109000)>120.1
            valid=connected and outside and d>120.01 and int(r['enclosed'])
            results.append(dict(**r,initial_m=round(d0,3),lon2=round(x,10),lat2=round(y,10),
                     lower_m=np.floor(d*100)/100,shift_m=round(sep,3),connected=int(connected),certified=int(valid)))
        write('base_refine',results)
        best=[]
        for cid in sorted(set(i['component'] for i in results)):
            q=[r for r in results if r['component']==cid]
            best.append(max(q,key=lambda i:(i['certified'],i['lower_m'])))
        write('base_peak',best)
if __name__=='__main__':extra()
