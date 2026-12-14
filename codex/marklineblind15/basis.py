from analyze import *
def measure():
    pairs=geometry()
    allmid=np.vstack([x[1]for x in pairs.values()])
    out=[]
    with rasterio.open('../../surveygap/raw/gp.tif') as src:
        for i,(j,c,a,b)in pairs.items():
            for variant in ['full','trim']:
                X,Y,M,vals=patch(src,c,allmid,4 if variant=='full'else 5,variant=='trim')
                z=spectrum(X,Y,M,vals)
                score=cross(z[:,0])
                idx=freq[(N*binm/freq>=1400)&(N*binm/freq<=1800)]
                total=sum(score[:,idx*m]for m in (1,2,3))
                a0,b0=np.unravel_index(total.argmax(),total.shape)
                f=idx[b0]
                t=headings[a0]
                for ch,name in enumerate(['brightness','contrast']):
                    for m in [.5,1,2,3,4,5]:
                        k=int(round(f*m))
                        v=z[:,ch,a0,k]
                        out.append([i,variant,name,m,t,N*binm/k,cross(v),phase(v.mean()),delta(*phase(v))])
                print(i,variant,t,round(float(N*binm/f),1),round(float(phase(z[:,1,a0,f*4].mean())),4),flush=True)
    save('basis','i variant channel harmonic heading pitch_m power midpoint_phase disagreement',out)
if __name__=='__main__':measure()
