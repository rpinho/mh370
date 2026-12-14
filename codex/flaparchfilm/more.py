from fetch import *
from archive import historic
import time
extra={'actualdir':historic+'March23/','legacy11':historic+'February07/d11p1map1.mp4','legacy12':historic+'February08/d12p1map1.mp4','actual13':base+'March23/d13p1map1.mp4',
'pt':'https://arquivo.pt/textsearch?versionHistory=www.marine.csiro.au%2F~griffin%2FMH370%2Ffieldwork%2F&maxItems=50',
'common':'https://index.commoncrawl.org/CC-MAIN-2018-05-index?url=www.marine.csiro.au%2F~griffin%2FMH370%2Ffieldwork%2F*&output=json'}
if __name__=='__main__':
 for key in ['actualdir','legacy11','legacy12','pt','common','actual13']:
  one((key,extra[key]))
  time.sleep(1)
