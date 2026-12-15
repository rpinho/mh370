from get import *
p=pathlib.Path('../raw')
base='https://catalogue.dataspace.copernicus.eu/odata/v1/Products?%24top=3&%24count=true&%24filter='
t="ContentDate/Start ge 2014-03-08T00:00:00.000Z and ContentDate/Start lt 2014-03-15T00:00:00.000Z"
s=" and OData.CSC.Intersects(area=geography'SRID=4326;POLYGON((89 -38,95 -38,95 -32,89 -32,89 -38))')"
batch(dict(wide=json.load(open(p/'aq.record'))['url'].replace('89,-38,95,-32','88,-39,96,-31'),cdall=base+t+s,cdtest=base+t.replace('2014','2020')+s,cdccm=base+t+" and Collection/Name eq 'CCM'"+s,cdfull=base+t+" and Collection/Name eq 'CCM'",eoretry=json.load(open(p/'eo.record'))['url']))
