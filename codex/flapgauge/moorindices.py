from fetch import *
from pathlib import Path
import re
base=re.search('https://[^" ]*?mdl-native[^" ]*?/history',Path('raw/multi').read_text())[0][:-7]
more={'fixed':base+'index_history.txt','fixed_platform':base+'index_platform.txt'}
if __name__=='__main__':run(more)
