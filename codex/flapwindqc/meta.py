from fetch import *
docs={'noaa':'https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html','rncep':'https://search.r-project.org/CRAN/refmans/RNCEP/html/NCEP.interp.html','ncep':'https://www.cpc.ncep.noaa.gov/products/wesley/reanalysis.html','archive':'https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/','uc':'https://gdex.ucar.edu/datasets/d609000/','flux':'https://downloads.psl.noaa.gov/Datasets/ncep.reanalysis/surface_gauss/'}
def save(k):
 try:
  r=requests.get(docs[k],timeout=14);print(k,r.status_code,len(r.content),flush=True)
  if r.ok:(Path('../raw')/k).write_bytes(r.content)
 except Exception as e:print(e,flush=True)
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4)as e:list(e.map(save,docs))
