from gather import *
def getq(q,k,m=10000):
 u='https://warehouse.ausseabed.gov.au/geoserver/ows?request=GetFeature&service=WFS&version=2.0.0&typenames=ausseabed:MARINEDATAREGISTER_'+k+'_INDEX&outputFormat=application/json&propertyName=NAME,SUBMITTED_NAME,GAID,NEWGAID,DATA_TYPES,DATA_URL,META_URL,EMBARGO'+(',SURVEYID'if k=='ACQUISITIONS' else '')+'&count='+str(m)
 return u+('&CQL_FILTER='+requests.utils.quote(q)if q else '')
if __name__=='__main__':
 batch({'reg'+k:getq("NAME ILIKE '%MH370%' OR SUBMITTED_NAME ILIKE '%MH370%' OR META_URL LIKE '%120962%'",k)for k in ('COMPILATIONS','ACQUISITIONS')})
