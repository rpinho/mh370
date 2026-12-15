from collect import *
def group(t):
 n,b,u=t
 for suffix,query in [('.das',''),('.dods','?'+b+'[3047:1:3096][6455:1:6576]'),('.ascii','?'+b+'[3048:1:3095][6456:1:6575]')]:
  fetch((n+suffix,u+suffix+query))
if __name__=='__main__':
 with cf.ThreadPoolExecutor(4) as pool:list(pool.map(group,inventory()))
