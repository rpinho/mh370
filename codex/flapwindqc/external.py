from meta import *
from native import raw
import re
docs.update({'list2014':'https://gdex.ucar.edu/datasets/d090000/filelist/62014','psl29':'https://psl.noaa.gov/cgi-bin/mddb2/mddb2.py?action=getDataset&datasetID=29','table5':'https://codes.ecmwf.int/grib/format/grib1/ctable/5/','table4':'https://codes.ecmwf.int/grib/format/grib1/ctable/4/','section1':'https://codes.ecmwf.int/grib/format/grib1/sections/1/'})
docs.update({k+'GRDhag.10.1405':'https://data.gdex.ucar.edu/d090000/2D/2014/'+k+'GRDhag.10.1405'for k in 'UV'})
key=['rncep','psl29','table4','table5','section1','list2014','UGRDhag.10.1405','VGRDhag.10.1405']
for m in (4,6):
 for k in 'UV':
  f=k+'GRDhag.10.140'+str(m)
  docs[f]='https://data.gdex.ucar.edu/d090000/2D/2014/'+f
  key.append(f)
if __name__=='__main__':
 for k in key:
  if not(raw/k).exists():save(k)
  if 'GRDhag' in k:assert docs[k] in (raw/'list2014').read_text()
 print('Source references verified')
