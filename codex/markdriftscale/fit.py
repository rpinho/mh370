from shared import *
Q={k:v for k,v in np.load(data).items()}
ids,t,x,y,u=(Q[k] for k in ['drifter_id','time_sec','lon','lat','undrogued'])
yr=t.astype('datetime64[s]').astype('datetime64[Y]').astype(int)+1970
C=np.load('tmp/cohort.npz')
a,out,stable,z,year=(C[k] for k in ['a','out','stable','z','year'])
fold=(year-2005)//5
lags=[1,3,6,12,17]

def make(f,strict,allids):
    select=np.ones(len(a),dtype=bool) if allids else fold==f
    if allids:return data,select,len(ids)
    hold=ids[a[select]]
    valid=~np.isin(ids,hold)
    if strict: valid&=(yr<2004+5*f)|(yr>2010+5*f)
    assert not np.intersect1d(ids[valid],hold).size
    q={k:v[valid] for k,v in Q.items()}
    if strict:
        # Remaining portions of a track cannot bridge the 7-year gap under max 35 days per transition.
        assert not np.any((yr[valid]>=2004+5*f)&(yr[valid]<=2010+5*f))
    file='tmp/train.npz'
    np.savez(file,**q)
    return file,select,int(valid.sum())

def alias(g,phase):
    rows=[]
    for d in [125,500]:
        s=np.arange(0.,along[-1]-d,1.)
        a,b=line(s),line(s+d)
        cell=g.coords_to_cell(a[1],a[0])
        rival=g.coords_to_cell(b[1],b[0])
        for key,sub in [('all',s>=0),('middle', (a[1]<=-32)&(b[1]>=-38))]:
            k=cell[sub]==rival[sub]
            rows.append([phase,d,key,sub.sum(),k.sum(),k.mean()])
    return rows

def main():
    stats=[];traces=[];al=[]
    for variant,dy,dx in [('base',0,0),('north',1,0),('east',0,1),('both',1,1),
                          ('strict',0,0),('leak',0,0)]:
        g=grid(dy,dx)
        if variant not in ('strict','leak'):al.extend(alias(g,variant))
        for f in range(1 if variant=='leak' else 4):
            src,sel,count=make(f,variant=='strict',variant=='leak')
            m=ModelAGDP.__new__(ModelAGDP)
            m.grid=g;m.step_days=30.
            ps=ModelAGDP._build_transitions(m,src)
            stat=ps[2]
            stats.append([variant,f,count,sel.sum(),stat['n_drog_pairs'],stat['n_undrog_pairs'],
                 stat['n_drog_cells_direct'],stat['n_undrog_cells_direct']])
            if variant=='leak':
                raw=ModelAGDP(data)
                assert np.array_equal(ps[0],raw.P_drog) and np.array_equal(ps[1],raw.P_undrog)
            for und in (0,1):
                I=np.where(sel&(u[a]==und))[0]
                P=ps[und]
                assert np.min(P)>=0 and np.max(abs(P.sum(1)-1))<1e-10
                start=g.coords_to_cell(z[I,:,1],z[I,:,0])
                assert min(start.flat)>=0
                H={}
                for j,lag in enumerate(lags):
                    obs=out[I,j]
                    H[lag]=kernel(g,np.stack((x[obs],y[obs]),1).astype(float))
                    H[lag][obs<0]=np.nan
                for lag,v,dens in step(P,start,H,lags):
                    j=lags.index(lag)
                    ix=out[I,j]
                    k=np.where(ix>=0)[0]
                    if not len(k):continue
                    scoreval=score(v)
                    assert not np.isnan(scoreval[k]).any()
                    # Selected check against dense row recursion at real data.
                    h=k[0]
                    e=np.eye(len(P))[start[h]]
                    for _ in range(lag):e=e@P
                    assert abs(e@H[lag][h]-v[h]).max()<1e-10
                    if variant=='base':
                        obsidx=ix[k]
                        obs=np.stack([x[obsidx],y[obsidx]],1).astype(float)
                        src1=z[I[k]]
                        dist=geo.inv(*src1.transpose(2,0,1),*np.broadcast_to(obs[:,None,:],src1.shape).transpose(2,0,1))[2]
                        motion=(dist[:,1:]>dist[:,:1]).astype(float)
                    for ii,b in enumerate(k):
                        i=I[b]; w=ix[b]
                        row=[variant,i,und,year[i],30*lag,int(stable[i,j]),float(x[w]),float(y[w])]
                        for z0,dst in [(0,125),(2,500)]:
                            pair=scoreval[b,z0:z0+2]
                            same=start[b,0]==start[b,z0+1:z0+3]
                            assert np.all(pair[same,0]==.5)
                            traces.append(row+[dst,*same.astype(int),*pair[:,0],*pair[:,1],
                                *(motion[ii,z0:z0+2] if variant=='base' else [None,None])])
            print(variant,f,'hold',int(sel.sum()),'train',count,'pairs',stat['n_undrog_pairs'],flush=True)
    write('alias','variant km group n aliases fraction',al)
    write('train','variant fold rows test_ids drogued_n undrogued_n drogued_cells undrogued_cells',stats)
    write('traces','variant cohort_index und year day stable lon lat km sameNE sameSW winNE winSW marginNE marginSW staticNE staticSW',traces)
if __name__=='__main__':main()
