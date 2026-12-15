from pathlib import Path
from tracks import sha,files
from audit import table
from sources import urls
import hashlib
src={'2017c.pdf':urls['2017c.pdf'],'2018.pdf':urls['2018.pdf'],'ais-snapshot.json':'https://mh370map.com/api/live'}
for key,layer in [('p2','MH370_Phase_2_contacts'),('loc','Contact_Locations')]:
 src[key+'.geojson']='https://services1.arcgis.com/wfNKYeHsOyaFyPw3/arcgis/rest/services/'+layer+'/FeatureServer/0/query?where=1%3D1&outFields=*&outSR=4326&f=geojson'
for file in files:
 src[file+'.js']=f'https://raw.githubusercontent.com/trise5631/trise5631.github.io/{sha}/{file}.js'
def record(n,u):
 p=Path(n) if Path(n).is_file() else Path('../seabed')/n
 return dict(file=n,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),url=u)
if __name__=='__main__':table('sources.csv',[record(n,u) for n,u in src.items()])
