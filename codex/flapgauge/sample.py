from queries import *
import xml.etree.ElementTree as ET
u={}
for kind in ['adcp','glider']:
 tree=ET.parse('raw/'+kind+'_files')
 for node in tree.findall('.//{*}Contents'):
  key=node.find('{*}Key').text
  if any(s in key for s in ['FABB','1800956','5800970','6800954']):
   u[key.split('/')[-1]]=d[kind+'_files'].split('?')[0]+'/'+key
if __name__=='__main__':run(u)
