import json
from pathlib import Path
def table():
 out=json.loads(Path('summary.txt').read_text().split('\n',2)[2])
 print('index,longitude,latitude')
 for x in out:
    a,b=x['centroid_deg']; print(f"{x['id']},{a:.7f},{b:.7f}")
if __name__=='__main__':table()
