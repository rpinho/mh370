from stress import *
score_sweep()
reps()
grid, repeat = read('grid.csv'), read('repeats.csv')
for wind in ['ncep','metopa']:
    for cat in ['original10','registry10','photo10','omit_D10']:
        v = [r for r in grid if r['component']=='full_joint' and r['wind']==wind
             and r['lag']=='14' and r['catalog']==cat]
        assert len(v)==100
        wins = sum(float(r['band'])>0 for r in v)
        print(wind,cat,wins,'of 100, minimum log10 margin',min(float(r['band']) for r in v))
        if wind=='ncep':
            assert wins == dict(registry10=98,photo10=80).get(cat,100)
        elif cat!='photo10':
            assert wins==100
        if cat=='omit_D10': continue
        alt = [r for r in repeat if r['wind']==wind and r['index']!='0' and r['catalog']==cat]
        assert len(alt)==8
        lost = [(r['index'],r['panel'],float(r['band'])) for r in alt if float(r['band'])<=0]
        print('repeat losses of 8',wind,cat,lost)
        if cat=='original10': assert len(lost)==1
        if cat=='registry10': assert len(lost)==int(wind=='metopa')
