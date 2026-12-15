import subprocess,pathlib,concurrent.futures
links={'topex':'https://topex.ucsd.edu/pub/srtm15_plus/', 'archives':'https://topex.ucsd.edu/pub/archive/srtm15/', 'old':'https://topex.ucsd.edu/pub/archive/srtm15/V2/', 'ceda':'https://data.ceda.ac.uk/bodc/gebco/global/gebco_2026','cedagrid':'https://dap.ceda.ac.uk/bodc/gebco/global/gebco_2026/', 'gebsrc':'https://www.gebco.net/about-us/acknowledgements/our-data-contributors','gebdoc':'https://www.gebco.net/data-products-gridded-bathymetry-data/gebco2026-grid'}
def run(x):
 k,v=x
 p=pathlib.Path(k+'.html')
 if not p.exists():subprocess.run(['curl','-fsSL','--max-time','25','--max-filesize','4000000',v,'-o',str(p)])
 if p.exists(): print(k,p.stat().st_size,flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(5) as pool:list(pool.map(run,links.items()))
