from native import *
def check_pairs():
 for row in read('pairs'):
  n=row['n'];x=float(row['x']);y=float(row['y'])
  print('paired centroid',n,x,y,flush=True)
  row=check(n,x,y,600,False);assert row["nearest"]>120
if __name__=='__main__':check_pairs()
