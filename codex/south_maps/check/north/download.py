from archive import Remote
def fetch(i):
 start,size=[(216000000,21000000),(714459444+1027000000,21000000),(4911292468+33000000,20000000),(5073699403+578000000,30000000)][i]
 r=Remote()
 r.seek(start)
 return r.read(size)
if __name__=='__main__':
 for i in [1,0,2]:print(i,len(fetch(i)),flush=True)
