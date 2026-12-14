from lattice import *
from scipy.cluster.hierarchy import fclusterdata
from scipy.spatial.distance import pdist
import itertools
def read(name):return list(csv.DictReader(open(name+'.csv')))
def main():
    fit=read('fit')
    assert all(int(i['accept']) for i in fit)
    p,phase,span,err=np.array([[float(i[k]) for i in fit] for k in ('pitch','offset','sep_cross','error_deg')])
    near=np.array([float(i['nearest_m']) for i in targets()])<2500
    # Distance in metres in a common local projection.
    center=centers()
    xy=project(-34,94,center[:,1],center[:,0])
    rnd=np.random.default_rng(12421)
    N=65536
    with open('null.csv','w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('cut_km sample n clusters phase_cos quarter_err adjacent_err midpoint_adj_p quarter_adj_p angle_err rotated_p'.split())
        for cutoff in (15,30):
            cluster=fclusterdata(xy,cutoff*1000,criterion='distance',method='single')
            print(cutoff,cluster)
            for name,use in [('all',np.ones(len(p),bool)),('outside',~near),('near',near),('remove_13_cluster',cluster!=cluster[12])]:
                z=phase[use]/p[use]
                dist=span[use]/p[use]
                _,inv,counts=np.unique(cluster[use],return_inverse=True,return_counts=True)
                weight=1./(len(counts)*counts[inv])
                def aggregate(x):return np.sum(x*weight,axis=-1)
                def scores(x):
                    return aggregate(np.cos(TAU*x)),aggregate((abs(x+dist/2-.25)+abs(x-dist/2+.25))/2)
                ref=scores(z)
                # Nearest adjacent lines centered on their shared boundary.
                a=wrap(z+.5,1.)
                adjacent=aggregate((abs(a+dist/2-.5)+abs(a-dist/2+.5))/2)
                shifted=wrap(z+rnd.uniform(-.5,.5,(N,len(counts)))[:,inv],1.)
                C,Q=scores(shifted)
                tilt=aggregate(abs(wrap(err[use]+rnd.uniform(-90,90,(N,len(counts)))[:,inv])))
                angle=aggregate(abs(err[use]))
                def tail(v,k=2):return min(1,k*(1+v.sum())/(1+N))
                v=(cutoff,name,len(z),len(counts),*ref,adjacent,tail(C>=ref[0]),tail(Q<=ref[1]),angle,tail(tilt<=angle,1))
                w.writerow([round(i,8) if isinstance(i,float) else i for i in v])
    for lim in ('2.5','3.5'):
        hits=[j for j in read('surface') if j['gap_limit']==lim]
        print('crossings',lim,len(hits),'within 100m',[(j['id'],j['time']) for j in hits if abs(float(j['offset_m']))<100])
        a=np.array([float(j['offset_m']) for j in hits])
        print('within 100m of fitted line',np.mean(abs(wrap(a-phase[[int(j['id'])-1 for j in hits]],p[[int(j['id'])-1 for j in hits]]))<100))
if __name__=='__main__':main()
