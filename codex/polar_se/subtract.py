from verify import *
def ablations():
    chosen=next(r for r in readfits() if r['case']=='minimal' and 504<r['end']<505)
    for phase in ['original','recovery_only','terminal_only','both','angle_only','bank_only','complete']:
        x=np.zeros(7)
        if phase in ['angle_only','complete']:x[3]=chosen['x'][3]
        if phase in ['bank_only','complete']:x[6]=chosen['x'][6]
        yield dict(case=phase,end=chosen['end'],x=x.tolist(),status='ablation',replace=phase),'R1','air'
if __name__=='__main__':
    gates()
    with ProcessPoolExecutor(4) as pool:
        rows=list(pool.map(verify_one,ablations()))
    write('remove.csv',rows)
