from fetch import *
import re
s=Path('raw/cora').read_text()
d={}
for kind in ['adcp','radar-total','glider']:
 url=re.search('https://[^" ]*?mdl-native[^" ]*?my_'+kind+'[^" ]*?/history',s)[0]
 d[kind+'_index']=url.split('history')[0]+'index_history.txt'
 d[kind+'_platform']=url.split('history')[0]+'index_platform.txt'
 d[kind+'_files']=url.split('/native/')[0]+'?list-type=2&max-keys=1000&prefix=native/'+url.split('/native/')[1]
for nm,coords in [('local','54.5,-22.5,58.5,-19'),('control','48,-26,62,-16')]:
 d[nm+'_ncei']='https://www.ncei.noaa.gov/access/services/search/v1/datasets?text=ADCP&startDate=2014-03-01&endDate=2015-07-31&boundingBox='+','.join([coords.split(',')[j]for j in [3,0,1,2]])
 d[nm+'_datacite']='https://api.datacite.org/dois?query=ADCP&geo-bbox='+coords+'&page[size]=25'
 d[nm+'_noaa']='https://www.ncei.noaa.gov/erddap/search/advanced.json?page=1&itemsPerPage=500&searchFor=ADCP&minLon='+coords.split(',')[0]+'&minLat='+coords.split(',')[1]+'&maxLon='+coords.split(',')[2]+'&maxLat='+coords.split(',')[3]+'&minTime=2014-03-01T00:00:00Z&maxTime=2015-07-31T23:59:59Z'
if __name__=='__main__':run(d)
