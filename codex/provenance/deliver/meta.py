from index import *
data=links['cedagrid']
source={'elev':data+'ice_surface_elevation/','tid':data+'type_identifier_grid/','meta':data+'metadata_GEBCO_2026.csv','sidtable':links['topex']+'sid_filelist_metadata.txt.V2.4','readsid':links['topex']+'README_V2.7.txt'}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(run,source.items()))
