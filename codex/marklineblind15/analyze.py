from spectral import *
def offsets(c,a,b):
    az,_,r=geod.inv(*np.broadcast_arrays(*c,[a[0],b[0]],[a[1],b[1]]))
    return np.c_[np.sin(np.deg2rad(az)),np.cos(np.deg2rad(az))]*r[:,None]
def estimate():
    pairs=geometry()
    allmid=np.vstack([x[1]for x in pairs.values()])
    rows=[];options=[];trials=[];masks=[]
    with rasterio.open('../../surveygap/raw/gp.tif') as src:
        for i,(j,c,a,b)in pairs.items():
            xy=offsets(c,a,b)
            for variant in ['full','trim']:
                X,Y,M,vals=patch(src,c,allmid,4 if variant=='full'else 5,variant=='trim')
                masks.append([i,variant,(M==-1).sum(),(M==1).sum(),np.min(abs((X+Y)[M!=0]/np.sqrt(2)))])
                field=spectrum(X,Y,M,vals)
                for channel,z in zip(['brightness','contrast'],np.moveaxis(field,1,0)):
                    score=cross(z)
                    ii,k=peak(score)
                    w=z[:,ii,k]
                    theta=headings[ii]
                    pitch=N*binm/k
                    phase0=phase(w.mean())
                    pts=xy@uv(theta)
                    phi=phase0+pts/pitch
                    rows.append([i,j,*c,variant,channel,theta,pitch,score[ii,k],phase0,delta(phase(w[0]),phase(w[1])),*pts,*(phi%1)])
                    for side in [0,1]:
                        a0,k0=peak(abs(z[side])**2)
                        v=z[:,a0,k0]
                        trials.append([i,variant,channel,side,headings[a0],N*binm/k0,*abs(v),phase(v[side]),phase(v[1-side]),delta(*phase(v))])
                    for kind,ix in [('double_pitch',int(round(k/2))),('single',k),('half_pitch',2*k)]:
                        v=z[:,ii,ix]
                        options.append([i,variant,channel,kind,theta,N*binm/ix,score[ii,ix],*abs(v),phase(v.mean()),delta(*phase(v))])
                    residual=score.copy()
                    u=np.array([uv(t)for t in headings])
                    for rank in range(2):
                        q0=ii if rank==0 else ai
                        q1=k if rank==0 else af
                        distance=np.linalg.norm(u[:,None,:]*np.arange(len(z[0,0]))[None,:,None]-u[q0]*q1,axis=-1)
                        residual[distance<16]=-np.inf
                        ai,af=peak(residual)
                        v=z[:,ai,af]
                        options.append([i,variant,channel,'alt'+str(rank+1),headings[ai],N*binm/af,score[ai,af],*abs(v),phase(v.mean()),delta(*phase(v))])
                    if variant=='full':print(i,channel,round(float(theta),1),round(float(pitch),1),round(float(phase0),3),round(float(score[ii,k]),4),flush=True)
    save('signals','i j lon lat variant channel heading pitch_m power midpoint_phase side_disagreement across_i across_j phase_i phase_j',rows)
    save('alternatives','i variant channel option heading pitch_m power sw_amp ne_amp midpoint_phase side_disagreement',options)
    save('sides','i variant channel train_side heading pitch_m sw_amp ne_amp train_phase holdout_phase disagreement',trials)
    save('masks','i variant southwest northeast closest_along_m',masks)
if __name__=='__main__':estimate()
