from slicecheck import *
def run(name):
 d=Path('../slices')
 if (d/name).exists()and valid(name,(d/name).read_bytes()):return
 n=calendar.monthrange(int(name[1:5]),int(name[-2:]))[1]
 for start in range(0,n,5):chunk(name,start,min(start+4,n-1))
 join(name)
with concurrent.futures.ThreadPoolExecutor(3)as pool:
 list(pool.map(run,sys.argv[1:]))
