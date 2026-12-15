"""Independent direct-grid test of projection bound, signal consistency and replay tolerances."""
from projection import *
def test():
    assert len(read('replay'))==108
    assert len(read('turns'))==len(read('projection'))==36
    assert len(read('reference'))==7 and max(abs(float(r['diff_Hz'])) for r in read('reference'))<1.4
    for r in read('replay'):
        assert abs(float(r['timing_delta_us']))<.001 and abs(float(r['peak_delta_Hz']))<1.e-5
        assert abs(float(r['call_delta_Hz']))<1.e-5 and abs(float(r['reach_delta_m']))<40
    for r in read('turns'):
        assert abs(float(r['delta28_us']))<1.e-4 and abs(float(r['delta39_Hz']))<1.e-5
    # Random-free polar grid. Include edge, all directions and zenith height sensitivity.
    for cap,rad in [(550,10),(500,0)]:
        length1=1852*(rad+cap*362.904/3600)
        angles,distances=np.meshgrid(np.arange(0,360,.25),np.linspace(0,length1,91))
        lons,lats,_=g.fwd(np.full(angles.size,radar[0]),np.full(angles.size,radar[1]),angles.ravel(),distances.ravel())
        for h in [0.,11470.115413384721]:
            err=bto(-1905.096,lons,lats,h)-12480
            ok=np.abs(err)<=58
            moves=ecef(lons[ok],lats[ok])-ecef(*radar)
            directions=[]
            for r in read('refined'):
                if int(r['speed'])!=cap:continue
                d=ecef(float(r['x39']),float(r['y39']))-ecef(float(r['x28']),float(r['y28']))
                directions.append(d/length(d))
            assert len(moves)>1000
            exact=(moves@np.array(directions).T).max(axis=0)
            relaxed=np.array([support(z,length1,h) for z in directions])
            print('speed',cap,'height',h,'included',len(moves),'min excess bound metres',round(min(relaxed-exact),2))
            assert np.all(relaxed>=exact)
    print('PASS')
if __name__=='__main__':test()
