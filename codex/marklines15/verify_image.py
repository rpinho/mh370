from imagery import *
import imagery
def main():
    xy=project(-34,94,centers()[:,1],centers()[:,0])
    phases=np.arange(512)/512
    rnd=np.random.default_rng(417)
    with open('phasecheck.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id style peak100 line_half_delta phase_rank'.split())
        for style in ('intensity','texture'):
            vals=[]
            for j,r in enumerate(read('fit'),1):
                pp=np.load(f'tmp/p{j}_{style}.npz')
                z,b=pp['z'],pp['b']
                periods=np.arange(100,4001,10)
                imagery.freq=TAU/periods
                h=spectrum(z,b)[0]
                p=float(r['pitch'])
                off=float(r['offset'])
                diff=abs(wrap((x-off)/p-phases[:,None],1.))
                v=[]
                for zz,bb in zip(z,b):
                    def avg(mask):
                        weights=mask&bb
                        return ((weights*zz).sum(1)/weights.sum(1))
                    v.append(avg(diff<.0625)-avg(diff>.4375))
                v=np.mean(v,axis=0)
                assert abs(v[0]-np.subtract(*contrast(z,b,p,off)[[0,2]]))<1e-7
                vals.append(v)
                w.writerow([j,style,periods[h.argmax()],round(v[0],5),round((v>=v[0]).mean(),6)])
            v=np.array(vals)
            print(style,'positive',sum(v[:,0]>0),'median',np.median(v[:,0]).round(4))
            for cut in (15,30,1000):
                cl=fclusterdata(xy,cut*1000,criterion='distance',method='single')
                g=np.array([v[cl==i].mean(0) for i in np.unique(cl)])
                t=rnd.integers(512,size=(65536,len(g)))
                shifted=g[np.arange(len(g)),t].mean(1)
                print('clusters',len(g),'contrast',round(g[:,0].mean(),4),
                    'two-sided randomization',round((1+(abs(shifted)>=abs(g[:,0].mean())-1.e-8).sum())/65537,7))
if __name__=='__main__':main()
