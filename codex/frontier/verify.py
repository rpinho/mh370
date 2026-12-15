from turning import *
import csv
def main():
    worst=0
    for rate in [1,2,3,4,6]:
        for v in [0,200,473]:
            for a in np.arange(0,180.5,.5):
                def at(t):
                    c=cos(radians(max(a-rate*t,0.)))
                    return c*(500 if c>=0 else v)*1852/3600
                tbreaks=[s for s in [(a-90)/rate,a/rate] if 0<s<duration]
                integ=max(0,quad(at,0,duration,points=tbreaks)[0])
                worst=max(worst,abs(integ-reach(0,rate,a,v)))
    assert worst<1e-7
    print('Maximum quadrature discrepancy (m)',worst)
    m=dict(masks())
    rows=[]
    for name in ['strict','edge']:
        mask=m[name]
        q=Case()
        fine=examine(name,mask,q,-1,per=500,pitch=.02)
        baseline=examine(name,mask,q,-1)
        for v in [0,200]:
            def pick(r):return next(x for x in r if x[4]==3 and x[5]==v)
            x=pick(fine); y=pick(baseline)
            print(x,y,flush=True)
            assert abs(x[-1]-y[-1])<50
            # Test an additional 1 degree free change of initial direction and 2 kt extra speed.
            a=x[7]
            margin=x[-3]-reach(181,3,a,v,ceiling=502)
            assert margin>250
            rows.append([name,v,x[7],y[-1],x[-1],margin])
            print(rows[-1])
    save('robustness','mask floor_kt direction standard_m fine_m generous_m',rows)
    r=list(csv.DictReader(open('paths.csv')))
    good=[x for x in r if x['alt_m']=='10000' and x['heading']=='225' and x['z']=='-1' and x['rate_dps']=='3']
    assert len(good)==2 and all(float(x['miss_m'])<.01 and float(x['geodesic_miss_m'])<50 for x in good)
    s=list(csv.DictReader(open('straight.csv')))
    assert len(s)==225 and max(abs(float(x['projection_error_m'])) for x in s)<3
    print('225 straight tests and two turn examples passed')
if __name__=='__main__':main()
