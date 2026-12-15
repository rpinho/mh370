from get import *
time='2014-03-08T00:00:00Z,2014-03-14T23:59:59Z'
bbox='89,-38,95,-32'
url='https://cmr.earthdata.nasa.gov/search/granules.json?short_name=AQUARIUS_L2_SSS_V5&page_size=200&temporal='+time
q='?bbox='+bbox+'&datetime='+time.replace(',','/')+'&limit=2'
batch(dict(aq=url+'&bounding_box='+bbox,allq=url,eo='https://eocat.esa.int/eo-catalogue/collections/Radarsat-2/items'+q,globalq='https://eocat.esa.int/eo-catalogue/collections/Radarsat-2/items?limit=2',esac='https://eocat.esa.int/eo-catalogue/collections?httpAccept=application%2Fjson',eodrs='https://www.eodms-sgdot.nrcan-rncan.gc.ca/wes/rapi/collections/Radarsat2',asf='https://api.daac.asf.alaska.edu/services/search/param?bbox='+bbox+'&start='+time.split(',')[0]+'&end='+time.split(',')[1]+'&output=geojson',cmr2='https://cmr.earthdata.nasa.gov/search/collections.json?keyword=*radarsat*&page_size=200'))
