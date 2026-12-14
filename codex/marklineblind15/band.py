from analyze import *
def bandpeak(score):
    k=freq[(N*binm/freq>=360)&(N*binm/freq<=440)]
    a,b=np.unravel_index(score[:,k].argmax(),(len(headings),len(k)))
    return a,k[b]
def common():
    pairs=geometry()
    allmid=np.vstack([x[1]for x in pairs.values()])
    rows=[];harm=[];profiles=[];sides=[];grid=[]
    with rasterio.open('../../surveygap/raw/gp.tif') as src:
        for i,(j,c,a,b)in pairs.items():
            xy=offsets(c,a,b)
            col,row=(~src.transform)*tuple(c)
            grid.append([i,col,row])
            for variant in ['full','trim']:
                X,Y,M,vals=patch(src,c,allmid,4 if variant=='full'else 5,variant=='trim')
                field=spectrum(X,Y,M,vals)
                z=field[:,1]
                ii,k=bandpeak(cross(z))
                theta=headings[ii]
                pitch=N*binm/k
                pts=xy@uv(theta)
                for side in [0,1]:
                    a0,k0=bandpeak(abs(z[side])**2)
                    v=z[:,a0,k0]
                    sides.append([i,variant,'contrast',side,headings[a0],N*binm/k0,*abs(v),phase(v[side]),phase(v[1-side]),delta(*phase(v))])
                for channel,y in zip(['brightness','contrast'],np.moveaxis(field,1,0)):
                    for mult in (1,2,4):
                        f=int(round(k/mult))
                        v=y[:,ii,f]
                        harm.append([i,variant,channel,str(mult)+'x',theta,N*binm/f,cross(v),*abs(v),phase(v.mean()),delta(*phase(v))])
                    v=y[:,ii,k]
                    p=phase(v.mean())
                    r=p+pts/pitch
                    rows.append([i,j,*c,variant,channel,theta,pitch,cross(v),p,delta(*phase(v)),*pts,*(r%1)])
                # Unshifted and unfolded exterior transect, with width 1/20 cycle
                d=(X*uv(theta)[0]+Y*uv(theta)[1])/pitch
                for side in [-1,1]:
                    idx=np.rint(20*d[M==side]).astype(int)+130
                    q=(idx>=0)&(idx<=260)
                    n=np.bincount(idx[q],minlength=261)
                    means=[np.bincount(idx[q],v[M==side][q],minlength=261)/np.maximum(n,1) for v in vals]
                    for u in range(261):
                        profiles.append([i,variant,side,(u-130)/20,n[u],means[0][u],means[1][u]])
                print(i,variant,theta,round(float(pitch),2),round(float(p),4),flush=True)
    save('band','i j lon lat variant channel heading pitch_m power midpoint_phase side_disagreement across_i across_j phase_i phase_j',rows)
    save('multiples','i variant channel option heading pitch_m power sw_amp ne_amp midpoint_phase side_disagreement',harm)
    save('band_sides','i variant channel train_side heading pitch_m sw_amp ne_amp train_phase holdout_phase disagreement',sides)
    save('profiles','i variant side cycles n brightness contrast',profiles)
    save('grid','i column row',grid)
if __name__=='__main__':common()
