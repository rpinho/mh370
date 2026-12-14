from gather import *
import re
def arg(t):return 'https://warehouse.ausseabed.gov.au/geoserver/ows?request=GetFeature&service=WFS&version=2.0.0&typenames='+t+'&count=1&outputFormat=application/json'
names=re.findall(r'<Name>([^<>]*MH370[^<>]*)</Name>',(raw/'wfs').read_text())
if __name__=='__main__':
 batch({'feature'+str(i):arg(s) for i,s in enumerate(names)})
