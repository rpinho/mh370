from ocean import read
from pathlib import Path
import re
read(re.search('href="(https:[^"]*20140424T1842[0-9]*.L1A.nc)"',Path('O114.html').read_text())[1])
