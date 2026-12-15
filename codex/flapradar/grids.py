from get import *
h='https://tds.hycom.org/thredds/dodsC/GLBv0.08/expt_53.X/data/2014.'
b='https://thredds.nci.org.au/thredds/dodsC/gb6/BRAN/BRAN2023/daily/ocean_salt_2014_03.nc.'
if __name__=='__main__':
 batch(dict(hinfo=h+'das',binfo=b+'das',bgrid=b+'dods?salt[6:1:14][0:1:0][329:1:429][849:1:989]',hgrid=h+'dods?salinity[516:1:580][0:1:0][977:1:1140][3325:1:3500]',capdoc='https://archive.podaac.earthdata.nasa.gov/podaac-ops-cumulus-docs/aquarius/open/docs/CAPv5/Aquarius-CAP-User-Guide-v5.0.pdf'))
