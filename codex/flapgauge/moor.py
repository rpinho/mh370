from fetch import *
import re
def body():
 more={'multi':'https://data.marine.copernicus.eu/product/INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030/description','nrt':'https://data.marine.copernicus.eu/product/INSITU_GLO_PHYBGCWAV_DISCRETE_MYNRT_013_030/services','mooring':'https://data.marine.copernicus.eu/product/INSITU_GLO_PHYBGCWAV_DISCRETE_NRT_013_030/description'}
 run(more)
 for n in more:
  f=Path('raw')/n
  if not f.exists():continue
  print(set(re.findall('https://[^" ]*?mdl-native[^" ]*',f.read_text())))
if __name__=='__main__':body()
