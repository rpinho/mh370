from depend import *
import json
bmap=np.load('../../markmapblind/src/coverage.npz')
assert np.array_equal(bmap['lat_grid'],g.y) and np.array_equal(bmap['lon_grid'],g.x)
base=allm['independent']
p=priors['both','all']
delta=p*(base['plus']-base['strip'])
assert (delta<=1e-16).all()
nonsouth=N.astype(float)-S
out=[]
for key in ['epoch','wide_epoch','affine_epoch','hue_epoch']:
 for date,codes in zip(bmap['dates'],bmap[key]):
  for size,win in windows.items():
   counts=np.bincount(codes[win].ravel(),minlength=4)
   gains=[]
   for allowed in [[3],[3,1],[3,1,0],[0,1,2,3]]:
    q=base['strip']*p
    q[win]+=delta[win]*np.isin(codes[win],allowed)
    gains.append(100*(q*nonsouth).sum()/q.sum())
   out.append([key,date,size,*counts,*gains])
write('panels','rule date window outside ambiguous blue green shaded_pp plus_ambiguous_pp plus_unknown_pp all_pp',out)
for r in out:
 if r[1]==bmap['dates'][-1]:print(r[0],r[2],r[3:7],np.round(r[7:],4))
# Only change disagreements. Shaded centers allow 2018 outline or strip,
# unmarked centers remove the 2018 layer on disputed subcells only.
ans=[]
agree=np.minimum(z[2],z[3])
slope,old,strip,outline,near=z.astype(float)
old[windows['22']]=np.load('full22.npy')
slope=np.nan_to_num(slope)
a=old*.9/(1+np.exp((slope-15)/3.5));b=.85/(1+np.exp((slope-18)/4));c=near*.90/(1+np.exp((slope-18)/4))
L=score(a,b*agree,c,'independent').mean(2)
U=base['plus']
assert (U<=L+1e-14).all()
for key in ['epoch','wide_epoch','affine_epoch','hue_epoch']:
 final=bmap[key][-1]
 for name,pick in [('main',final),('ever',np.where((bmap[key]==3).any(0),3,final))]:
  for rule,mask in [('green',pick==3),('unknown',pick!=2),('north_favor',(pick==3)|((pick<2)&S)),('south_favor',(pick==3)|((pick<2)&N))]:
   post=g.normal(p*np.where(mask,U,L))
   ans.append([key,name,rule,post[S].sum(),post[N].sum(),(post*nonsouth).sum()*100])
write('disputed','registration date assignment south north gap_pp',ans)
print('dispute screen range',min(r[-1]for r in ans),max(r[-1]for r in ans))
gap=next(csv.DictReader(open('union_full_common.csv')))
src=list(csv.DictReader(open('../../simsmall/src/shapes.csv')))
for row in [x for x in csv.DictReader(open('union_full_common.csv'))if x['touches_edge']=='0'][:2]:
 x,y=float(row['lon']),float(row['lat'])
 r,=[k for k in src if k['adj']=='8'and abs(float(k['px'])-x)<1e-6 and abs(float(k['py'])-y)<1e-6]
 print('prior match',row['id'],r['n'],x,y)
