from fetch import *
import csv
jobs=[(r['year']+r['doy'].zfill(3)+'_poc.das',r['url'].split('.dods')[0]+'.das')for r in csv.DictReader(open('../../flapprior/src/years.csv'))]
with cf.ThreadPoolExecutor(3)as ex:list(ex.map(fetch,jobs))
