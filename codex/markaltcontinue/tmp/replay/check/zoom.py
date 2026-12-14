from link import *
def sweep():
    rows=[]
    for roll in [1.8,2.25]:
        for angle in [.07,.10,.13,.16]:
            for seconds in [25,40,55,70,85]:
                for sink in [.05,.08,.12,.16]:
                    out,fn=profile(roll=roll,hold=500,step=.75,zoom=(angle,seconds,sink))
                    if out.get('contact',False):
                        T=np.linspace(0,out['duration'],2001)
                        X=fn(T)
                        force=norm(X[:,6:8],axis=1)
                        rows.append({**out,'angle':angle,'plateau':seconds,'sink':sink,
                            'force_g':force.max()/G,'minL':X[:,7].min(),'peak':X[:,2].max(),
                            'minV':X[:,3].min(),'lowSeconds':(X[:,2]<100).mean()*out['duration']})
    write('zoom',rows)
    for z in sorted(rows,key=lambda r:-r['dist'])[:4]:print(z)
if __name__=='__main__':sweep()
