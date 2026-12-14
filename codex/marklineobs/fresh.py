from gather import *
if __name__=='__main__':
 base='https://warehouse.ausseabed.gov.au/geoserver/ows?request=GetCapabilities&service='
 n='https://thredds.nci.org.au/thredds/fileServer/iy57/'
 a='https://catalogue.aodn.org.au/geonetwork/srv/eng/csw?service=CSW&version=2.0.2&request=GetRecords&elementSetName=summary&typeNames=csw:Record&resultType=results&constraintLanguage=CQL_TEXT&constraint_language_version=1.1.0&constraint=AnyText%20LIKE%20%27%25MH370%25%27'
 batch(dict(wfs=base+'WFS&version=2.0.0',wms=base+'WMS&version=1.3.0',nRead=n+'READ_ME.txt',nLicence='https://thredds.nci.org.au/thredds/fileServer/licenses/iy57_readme.txt',aodnQ=a,doiraw='https://api.datacite.org/dois/10.4225/25/5b0cd2b84a2dc'))
