from shared import *
q=np.load(data)
a=np.load('tmp/cohort.npz')['a']
x,y,u=q['lon'][a],q['lat'][a],q['undrogued'][a]
t=q['time_sec'][a].astype('datetime64[s]')
month=t.astype('datetime64[M]').astype(int)%12+1
cohort=list(csv.DictReader(open('cohort.csv')))
arc=np.array([float(r['km_arc']) for r in cohort])
records=np.genfromtxt('traces.csv',delimiter=',',names=True,dtype=None,encoding='utf8')
def summarize(rows,label,source):
    i=rows['cohort_index'];n=len(rows)
    if n==0:return None
    assert len(np.unique(i))==n
    Y=rows['year']
    D=np.column_stack([rows['winNE'],rows['winSW']])
    M=np.column_stack([rows['marginNE'],rows['marginSW']])
    static=np.column_stack([rows['staticNE'],rows['staticSW']])
    aliases=rows['sameNE']+rows['sameSW']
    W=D.mean(axis=1);margin=M.mean(axis=1)
    _,group=np.unique(Y,return_inverse=True);k=max(group)+1
    rng=np.random.default_rng(1250723)
    B=rng.multinomial(k,np.full(k,1/k),size=8192)
    total=B@np.bincount(group)
    def ci(w):
        return np.quantile((B@np.bincount(group,w))/total,[.025,.975])
    cnt=np.bincount((W*4).astype(int),minlength=5)
    return [str(rows['variant'][0]),int(rows['und'][0]),rows['day'][0],rows['km'][0],label,source,n,k,
         W.mean(),*ci(W),margin.mean(),*ci(margin),*D.mean(axis=0),static.mean(),aliases.sum(),(D==.5).sum(),*cnt,
         W.sum()/source,(W.sum()+source-n)/source]
def main():
    stats=[]
    for v in ['base','north','east','both','strict','leak']:
        for status in (1,0):
            mask=u==status
            for day in [30,90,180,360,510]:
                for km in [125,500]:
                    b=records[(records['variant']==v)&(records['und']==status)&(records['day']==day)&(records['km']==km)]
                    assert len(b)==sum((np.load('tmp/cohort.npz')['out'][:,[30,90,180,360,510].index(day)]>=0)&mask)
                    stats.append(summarize(b,'all',mask.sum()))
                    if v!='base':continue
                    for lab,part in [('middle',(y>=-38)&(y<=-32)),('season',(month>=2)&(month<=4)),
                      ('interior',(arc>=125)&(arc<=along[-1]-125))]:
                        sub=b[part[b['cohort_index']]]
                        if len(sub):stats.append(summarize(sub,lab,(mask&part).sum()))
                    for lab,part in [('stable',b['stable']==1),('WIO',(b['lon']<=66)&(b['lat']>=-38)&(b['lat']<=0))]:
                        if part.any():stats.append(summarize(b[part],lab,mask.sum()))
    write('performance','variant und day km subset entrants endpoints years choice low high mean_logmargin lm_low lm_high ne sw stationary alias_count tie_count lose2 low_split neutral high_split win2 missing_lo missing_hi',stats)
if __name__=='__main__':main()
