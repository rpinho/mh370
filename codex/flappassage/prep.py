import gzip,shutil
def prep():
 with open('../all.csv','rb')as f,gzip.GzipFile(filename='raw/gdp.csv.gz',mode='wb',compresslevel=6,mtime=0)as g:shutil.copyfileobj(f,g)
if __name__=='__main__':prep()
