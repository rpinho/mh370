from plume import *
def read(name):return list(csv.DictReader(open(name+'.csv')))
def col(data,name):return np.array([float(r[name]) for r in data])
def audit():
    rev=read('reverse');fit=read('fit');value=read('response')
    assert len(rev)==18 and len(fit)==10 and len(value)==6
    pair=[i for i in rev if i['t']=='364.0' and float(i['k'])==.012]
    assert len(pair)==2
    x,y=np.c_[col(pair,'x'),col(pair,'y')]
    print('centroid shift km',tr.dist(x,y))
    for a,c in [(rev,'diameter'),(rev,'fine_m'),(rev,'reversal_m'),(fit,'max_fit_m'),(fit,'fine_m'),(fit,'geo_m'),(fit,'transfer_m'),(fit,'transfer_diameter')]:
        z=col(a,c)
        print(c,min(z),max(z))
        assert np.isfinite(z).all()
    assert max(col(fit,'geo_m'))<5 and max(col(fit,'fine_m'))<1
    assert max(col(fit,'max_fit_m'))<.1
    assert min(col(fit,'transfer_m'))>1000
    for tag in R:
        set1=[q for q in rev if q['tag']==tag and float(q['k'])==.012]
        print(tag, 'acquisition sensitivity',col(set1,'diameter'))
    assert abs(tr.dist(x,y)-10)<1
if __name__=='__main__':audit()
