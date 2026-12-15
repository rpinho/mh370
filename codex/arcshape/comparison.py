import csv
from pathlib import Path
import numpy as np
for first,second in [('reference.csv','replay.csv'),('original.csv','tests.csv')]:
    a,b=[list(csv.DictReader(Path(k).open())) for k in [first,second]]
    assert len(a)==len(b)==(9 if first=='reference.csv' else 8)
    for x,y in zip(a,b):
        assert x.keys()==y.keys()
        for k in x:
            if x[k] in ['True','False']:assert x[k]==y[k]
            else:assert abs(float(x[k])-float(y[k]))<1e-4,(k,x[k],y[k])
    print(len(a),'numerical comparisons passed for',second)
