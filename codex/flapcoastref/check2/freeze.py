from discover import *
import hashlib
def manifest():
 ids,u,n=scan()
 assert ids==subset_ids and n==10681
 for k in sources:u.update(source(k)[1])
 u.update(data);u.update({k:v for k,v in info.items()if k.endswith('.das')})
 u.update({'dascsv':base+'files/drifter_hourly_qc/.csv',
 'gsh.zip':'https://ftp.soest.hawaii.edu/gshhg/gshhg-shp-2.3.7.zip',
 'osmc.das':base+'tabledap/OSMC_RealTime.das'})
 for k,area in [('osmc.csv','&latitude>=-21.6&latitude<=-21.2&longitude>=55.4&longitude<=56.2'),('osmcbg.csv','&latitude>=-23&latitude<=-18&longitude>=54&longitude<=59')]:
  u[k]=base+'tabledap/OSMC_RealTime.csv?platform_code,platform_type,time,latitude,longitude&time>=2014-09-18T18:00:00Z&time<=2014-09-19T12:00:00Z'+area
 with open('manifest.csv','w')as fp:
  w=csv.writer(fp,lineterminator='\n');w.writerow(['name','sha256','bytes','url'])
  for k,url in sorted(u.items()):
   b=(Path('raw')/k).read_bytes()
   w.writerow([k,hashlib.sha256(b).hexdigest(),len(b),url])
 print('Number of inputs',len(u))
if __name__=='__main__':manifest()
