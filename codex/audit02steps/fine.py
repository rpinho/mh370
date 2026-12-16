from paired import *
cases=[(7,'HA08s',1024,15.625),(7,'HA08s',512,7.8125),(7,'HA08s',256,7.8125),(7,'HA08s',256,15.625),(0,'HA01',512,7.8125),(0,'HA08s',512,7.8125)]
if __name__=='__main__':
 with Pool(int(os.getenv('NPROC','4')))as pool,open('fine.csv','w')as f:
  for i,rows in enumerate(pool.imap(pair,cases)):
   if i==0:w=csv.DictWriter(f,list(rows[0]));w.writeheader()
   w.writerows(rows);f.flush();print(cases[i],[round(q['loss'],3)for q in rows],flush=True)
