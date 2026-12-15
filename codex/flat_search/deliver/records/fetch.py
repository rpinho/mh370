"""Download official GA/AusSeabed 2017 bathymetry, then unpack 150 m raster. CSV replay uses compact subset instead."""
from pathlib import Path
import hashlib, zipfile, subprocess
url="https://files.ausseabed.gov.au/survey/Southern%20Indian%20Ocean%20(MH370)%20Bathymetry%202017%20150m.zip"
archive=Path('GA.zip')
if not archive.exists():
 subprocess.run(['curl','-fLsS','--retry','2','--max-time','180','--max-filesize','202911079',url,'-o','GA.partial'],check=True)
 Path('GA.partial').rename(archive)
print(hashlib.sha256(archive.read_bytes()).hexdigest(),archive)
with zipfile.ZipFile(archive) as z:
 print(z.read('metadata.txt'))
 grid=z.read('Southern_Indian_Ocean__MH370__Bathymetry_2017_150m_MSL_cog.tif')
 print(hashlib.sha256(grid).hexdigest(),'grid.tif')
 Path('grid.tif').write_bytes(grid)
