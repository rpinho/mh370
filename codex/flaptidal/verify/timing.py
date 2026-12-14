from tide import *
from scipy.io import netcdf_file
import itertools
with netcdf_file('raw/1901793_Dtraj.nc',mmap=False) as d:
    v=d.variables
    assert v['JULD'].units==b'days since 1950-01-01 00:00:00 UTC'
    print(v['JULD'].comment_on_resolution.decode())
    for r in rows:
        ix=np.flatnonzero((v['CYCLE_NUMBER'][:]==int(r['cycle']))&(v['LONGITUDE'][:]<180))
        assert len(ix)==2
        assert np.all(v['POSITION_QC'][ix]==b'1')
        assert np.all(v['MEASUREMENT_CODE'][ix]==703)
        assert np.array_equal(v['JULD'][ix],v['JULD_ADJUSTED'][ix])
        assert np.allclose(position(r,np.array([0.,1.])),np.column_stack((v['LATITUDE'][ix],v['LONGITUDE'][ix])),rtol=0,atol=1e-7)
        times=[dt.datetime(1950,1,1)+dt.timedelta(days=float(t)) for t in v['JULD'][ix]]
        assert max(abs((t-dt.datetime.fromisoformat(r[k])).total_seconds()) for t,k in zip(times,['start','end']))<1
        assert abs((times[1]-times[0]).total_seconds()-float(r['dt_s']))<1e-4
        center=predict(r)[0]
        errors=[]
        for a,b in itertools.product((0,-60,60),repeat=2):
            start,end=times[0]+dt.timedelta(seconds=a),times[1]+dt.timedelta(seconds=b)
            p=predict(dict(r,start=start.isoformat(),end=end.isoformat(),dt_s=(end-start).total_seconds()))[0]
            errors.append(abs(p-center).max())
        print('Cycle',r['cycle'],'raw-JULD vs supplied, max including endpoint shifts m/s','%.9f %.9f'%(errors[0],max(errors)))
