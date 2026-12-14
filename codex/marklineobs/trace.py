from old import *
def snap(name):
 t='https://web.archive.org/web/20220303032323/https://dapds00.nci.org.au/thredds/'
 if name.startswith('_'):return t+'fileServer/iy57/'+name[1:]
 if name.startswith('?'):return t+'catalog/iy57/catalog.html?dataset=iy57/'+name[1:]
 return t+'catalog/iy57/'+name+'/catalog.html'
def scan(studies):
 batch({k:snap(v) for k,v in studies.items()})
 for k in studies:
  if (raw/k).exists():
   l=links(k)
   print(k,len(l),l[:8])
if __name__=='__main__':
 scan(dict(nav='nav',gis='gis',dl='_File_Links.txt',rd='_READ_ME.txt',dli='?File_Links.txt',rdi='?READ_ME.txt',fm='documents/fugro_metadata_records',pr='platform_raw/Fugro_Equator',sss='sidescan/sss',ssas='sidescan/sas',sc='final_processed/sidescan'))
