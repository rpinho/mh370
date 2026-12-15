from get import *
import re
p=pathlib.Path('../raw')
root='https://data.catds.fr/cpdc/Ocean_products/'
def cat(k,folder):
 batch({k:root+folder})
 if (p/k).exists():
  print(k,re.findall('href="([^"]+)"',(p/k).read_text())[3:][:25])
if __name__=="__main__":
 cat('ocean','')
 cat('re7','RE07/')
