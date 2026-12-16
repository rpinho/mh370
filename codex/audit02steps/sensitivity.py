from experiment import *
if __name__=='__main__':
 q=sys.argv[1]
 if q=='depth':run(q,[(250,512,2.),(125,512,2.)])
 if q=='edge':run(q,[(k,n,2.)for k,n in ((62.5,256),(62.5,512),(250,1024),(125,1024),(62.5,1024))]+[(125,512,1.),(125,512,.5),(125,512,.25)],[(0,s) for s in a.STATIONS])
