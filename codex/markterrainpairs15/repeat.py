import run
import csv
from multiprocessing import Pool
def one(row):
    run.SEED=208570
    return run.one(row)
if __name__=='__main__':
    with open('data/pairs.csv') as f,Pool(3) as pool:
        results=pool.map(one,csv.DictReader(f))
    run.write('second.csv',run.summarize(results))
    run.write('second_sites.csv',[r[0] for r in results])
