from get import *
p=pathlib.Path('../raw')
d={}
for k in ['cdfull','cdall','cdccm','cap']:
 u=json.load(open(p/(k+'.record')))['url']
 d[k+'more']=u.replace('%24top=3','%24top=1000').replace('89,-38,95,-32','88,-39,96,-31')
d['bgridwide']=json.load(open(p/'bgrid.record'))['url'].replace('1:429','1:459')
batch(d)
