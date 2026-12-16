import os
import numpy as np, json
W="."
z=np.load(W+"/out/base.npz"); g={k:z[k] for k in z.files}
area=g["area"]; prior=g["prior"]; pl=g["pl"]; ny,nx=prior.shape
c40=np.abs(g["arc_dist"])<=40*1.852; c60=np.abs(g["arc_dist"])<=60*1.852
corr=c40&g["valid"]; covered=g["p2any"]|g["oi18"]|g["arm"]
out={}
# ---------- (c) exact conditional recovery
cf=np.flatnonzero(c40)
def topflags(post,frac):
    v=post.ravel()[cf]; o=np.argsort(v)[::-1]; a=area.ravel()[cf][o]; ca=np.cumsum(a)
    n=int(np.searchsorted(ca,frac*a.sum()))+1; f=np.zeros(post.size,bool); k=cf[o[:n]]; k=k[post.ravel()[k]>0]; f[k]=True; return f
posts={"A":g["postA"],"B":g["postB"],"C":g["postC"]}
# oracle rankers
gens={"prior*S_C (published generator)":prior*g["survC"],"prior*S_B":prior*g["survB"],"prior*pl*S_C (C's own posterior)":prior*pl*g["survC"]}
rankers=dict(posts); rankers["oracle prior*S_C"]=prior*g["survC"]; rankers["prior only (no search info)"]=prior.copy()
sp=g["slope_p90"]
regimes={"steep(p90>15)":corr&(sp>15),"flat(p90<5)":corr&(sp<5),"mid(5-15)":corr&(sp>=5)&(sp<=15),"all valid ±40NM":corr,
         "steep & covered":corr&(sp>15)&covered,"steep & uncovered":corr&(sp>15)&~covered}
rec={}
for gn,gw in gens.items():
    rec[gn]={}
    for rn,rm in regimes.items():
        idx=np.flatnonzero(rm); w=gw.ravel()[idx]; w=w/w.sum()
        d={"n_cells":int(idx.size),"frac_in_covered":float((w*covered.ravel()[idx]).sum())}
        for frac in (0.10,0.20):
            for mn,mp in rankers.items():
                d[f"top{int(frac*100)}_{mn}"]=float((w*topflags(mp,frac).ravel()[idx]).sum())
        rec[gn][rn]=d
out["recovery_exact"]=rec
# MC sd of published 1000-trial estimate
p=rec["prior*S_C (published generator)"]["steep(p90>15)"]
out["mc_se_1000"]={k:float(np.sqrt(v*(1-v)/1000)) for k,v in p.items() if k.startswith("top20")}
# reproduce published draws exactly (seed order: flat then steep)
rng=np.random.default_rng(20261213)
def draw(idx,n):
    w=prior.ravel()[idx]*g["survC"].ravel()[idx]; w=w/w.sum(); return rng.choice(idx,size=n,replace=True,p=w)
fl=draw(np.flatnonzero(corr&(sp<5)),1000); st=draw(np.flatnonzero(corr&(sp>15)),1000)
out["reproduced_published_steep_top20"]={m:float(topflags(posts[m],0.2)[st].mean()) for m in "ABC"}
out["reproduced_published_flat_top20"]={m:float(topflags(posts[m],0.2)[fl].mean()) for m in "ABC"}
# paired B-vs-C on same draws
tb=topflags(posts["B"],0.2)[st]; tc=topflags(posts["C"],0.2)[st]
out["paired_steep_draws"]={"both":int((tb&tc).sum()),"B_only":int((tb&~tc).sum()),"C_only":int((~tb&tc).sum()),"neither":int((~tb&~tc).sum())}
# ---------- (d) cross-track translations
SB=g["survB"]; obs=float((prior*SB).sum()); out["obs_rem_B"]=obs
p_ds=prior.reshape(ny//2,2,nx//2,2).sum(axis=(1,3)); s_ds=SB.reshape(ny//2,2,nx//2,2).mean(axis=(1,3)); obs_ds=float((p_ds*s_ds).sum())
out["obs_rem_B_ds"]=obs_ds
dx_ds=np.concatenate([np.arange(-45,-10),np.arange(11,46)]); dy_ds=np.arange(-50,51)
full=np.array([[float((p_ds*np.roll(np.roll(s_ds,sy,0),sx,1)).sum()) for sx in dx_ds] for sy in dy_ds])
def summ(v,o):
    v=np.asarray(v).ravel(); return {"n":int(v.size),"n_le_obs":int((v<=o).sum()),"frac_le_obs":float((v<=o).mean()),"p_plus1":float(((v<=o).sum()+1)/(v.size+1)),"mean":float(v.mean()),"sd":float(v.std()),"min":float(v.min()),"max":float(v.max())}
out["shift_ds_full2D_7070"]=summ(full,obs_ds)
out["shift_ds_dy0_70"]=summ(full[50],obs_ds)
out["shift_ds_dy0_values_le_obs"]=[int(x) for x in dx_ds[full[50]<=obs_ds]]
# by sign of dx
out["shift_ds_west(dx<0)"]=summ(full[:,dx_ds<0],obs_ds); out["shift_ds_east(dx>0)"]=summ(full[:,dx_ds>0],obs_ds)
# where are the le-obs shifts
iy,ix=np.nonzero(full<=obs_ds); out["shift_ds_le_obs_dx_range"]=[int(dx_ds[ix].min()),int(dx_ds[ix].max())] if ix.size else None
out["shift_ds_le_obs_dy_range"]=[int(dy_ds[iy].min()),int(dy_ds[iy].max())] if iy.size else None
out["shift_ds_le_obs_dx_hist"]={int(k):int(v) for k,v in zip(*np.unique(dx_ds[ix],return_counts=True))}
# reproduce published MC
null=np.empty(1000)
for k in range(1000):
    sx=int(rng.choice(dx_ds)); sy=int(rng.choice(dy_ds)); null[k]=float((p_ds*np.roll(np.roll(s_ds,sy,0),sx,1)).sum())
out["shift_published_MC_repro"]=summ(null,obs_ds)
# strip perm published repro (uses same rng stream)
sh=25; ns=ny//sh
spr=np.array([prior[i*sh:(i+1)*sh].sum() for i in range(ns)])
ssv=np.array([(prior[i*sh:(i+1)*sh]*SB[i*sh:(i+1)*sh]).sum()/max(prior[i*sh:(i+1)*sh].sum(),1e-12) for i in range(ns)])
nl=np.array([float(np.sum(spr*ssv[rng.permutation(ns)])) for k in range(1000)])
out["strip_published_MC_repro"]=summ(nl,obs)
# full-resolution all dx incl. small, dy=0 (pure longitude translation), no wrap issue check
dxs=np.arange(-300,301); v=np.array([float((prior*np.roll(SB,int(d),1)).sum()) for d in dxs])
out["fullres_dy0_curve"]={int(d):round(float(x),4) for d,x in zip(dxs[::10],v[::10])}
sel=(np.abs(dxs)>=21)&(np.abs(dxs)<=90); out["fullres_dy0_|dx|21-90_140"]=summ(v[sel],obs)
out["fullres_dy0_min_at_dx"]=int(dxs[np.argmin(v)]); out["fullres_dy0_min"]=float(v.min())
# full-res 2D complete set
dx_f=np.concatenate([np.arange(-90,-20),np.arange(21,91)]); dy_f=np.arange(-100,101)
ff=np.empty((dy_f.size,dx_f.size))
for i,sy in enumerate(dy_f):
    r=np.roll(SB,int(sy),0)
    for j,sx in enumerate(dx_f): ff[i,j]=float((prior*np.roll(r,int(sx),1)).sum())
out["shift_fullres_full2D_28140"]=summ(ff,obs)
# non-toroidal variant: shifted-in area is unsearched (S=1)
def shift_nowrap(S,sy,sx):
    o=np.ones_like(S); ys=slice(max(sy,0),ny+min(sy,0)); yt=slice(max(-sy,0),ny+min(-sy,0)); xs=slice(max(sx,0),nx+min(sx,0)); xt=slice(max(-sx,0),nx+min(-sx,0)); o[ys,xs]=S[yt,xt]; return o
fn=np.array([[float((prior*shift_nowrap(SB,int(sy),int(sx))).sum()) for sx in dx_f] for sy in dy_f[::4]])
out["shift_fullres_nowrap_2D(dy step4)"]=summ(fn,obs)
np.save(W+"/out/shift_ds_full.npy",full)
# ---------- (e) latitude strip permutation
def strips(prior_,S,sh=25):
    ns=ny//sh
    sp_=np.array([prior_[i*sh:(i+1)*sh].sum() for i in range(ns)])
    num=np.array([(prior_[i*sh:(i+1)*sh]*S[i*sh:(i+1)*sh]).sum() for i in range(ns)])
    return sp_,num
def perm_test(spr,ssv,obs,n=400000,seed=1):
    r=np.random.default_rng(seed); ns=len(spr)
    idx=np.argsort(r.random((n,ns)),axis=1); v=(spr[None,:]*ssv[idx]).sum(1); return summ(v,obs)
def cyc(spr,ssv,obs):
    v=np.array([np.sum(spr*np.roll(ssv,k)) for k in range(1,len(spr))]); return summ(v,obs),v
def ac1(x): x=x-x.mean(); return float((x[:-1]*x[1:]).sum()/(x*x).sum())
def strip_suite(prior_,tag,sh=25):
    spr,num=strips(prior_,SB,sh); ns=len(spr); o=float((prior_*SB).sum())
    pos=spr>0
    ssv0=np.where(pos,num/np.maximum(spr,1e-12),0.0)   # published: zero-mass strips -> survival 0
    d={"obs":o,"n_strips":int(ns),"n_zero_mass_strips":int((~pos).sum()),"zero_mass_strip_lat_tops":[round(-32-i*sh*0.01,2) for i in np.flatnonzero(~pos)],
       "strip_prior":[round(float(x),5) for x in spr],"strip_surv":[round(float(x),4) for x in ssv0]}
    d["published_form(zero-mass strips=0 survival)"]=perm_test(spr,ssv0,o)
    d["drop_zero_mass_strips"]=perm_test(spr[pos],ssv0[pos],o)
    # zero-mass strips given their corridor-area-weighted survival
    aw=np.array([(area[i*sh:(i+1)*sh]*SB[i*sh:(i+1)*sh])[c60[i*sh:(i+1)*sh]].sum()/max(area[i*sh:(i+1)*sh][c60[i*sh:(i+1)*sh]].sum(),1e-12) for i in range(ns)])
    ssv_aw=np.where(pos,ssv0,aw); d["zero_mass_strips_area_weighted_surv"]=perm_test(spr,ssv_aw,o); d["area_weighted_surv_of_zero_strips"]=[round(float(x),4) for x in aw[~pos]]
    d["zero_mass_strips_surv1"]=perm_test(spr,np.where(pos,ssv0,1.0),o)
    # tiny-mass strips (<0.1% prior)
    big=spr>1e-3; d["n_strips_prior>0.1%"]=int(big.sum()); d["drop_strips_prior<0.1%"]=perm_test(spr[big],ssv0[big],float((spr[big]*ssv0[big]).sum()))
    d["lag1_autocorr_surv_all"]=ac1(ssv0); d["lag1_autocorr_surv_pos"]=ac1(ssv0[pos]); d["lag1_autocorr_prior_pos"]=ac1(spr[pos])
    # lag-1 autocorr permutation p for survival among positive strips
    r=np.random.default_rng(3); x=ssv0[pos]; a0=ac1(x); d["lag1_perm_p_pos"]=float(np.mean([ac1(r.permutation(x))>=a0 for _ in range(20000)]))
    c_all,_=cyc(spr,ssv0,o); c_pos,vv=cyc(spr[pos],ssv0[pos],o); d["cyclic_shift_all"]=c_all; d["cyclic_shift_pos_only"]=c_pos
    # reflection + cyclic (dihedral) among positive
    xr=ssv0[pos][::-1]; v2=np.array([np.sum(spr[pos]*np.roll(xr,k)) for k in range(len(xr))]); d["dihedral_pos_only"]=summ(np.concatenate([vv,v2]),o)
    # block permutation: blocks of 2 and 4 strips among positive (trim)
    for bl in (2,4):
        m=(pos.sum()//bl)*bl; i0=np.flatnonzero(pos)[:m] if True else None
        P=spr[i0]; X=ssv0[i0].reshape(-1,bl); o2=float((P*ssv0[i0]).sum()); r=np.random.default_rng(5)
        v=np.array([(P*X[r.permutation(X.shape[0])].ravel()).sum() for _ in range(100000)]); d[f"block{bl}_perm_pos(trim {m})"]=summ(v,o2)
    return d
out["strip_original_digitization"]=strip_suite(prior,"orig")
out["strip_original_0.5deg"]=strip_suite(prior,"orig",50)
out["strip_original_0.1deg"]={k:v for k,v in strip_suite(prior,"orig",10).items() if not k.startswith("strip_")}
# second digitization
d2=json.load(open("inputs/dstg_fig10_3_digitised.json"))["with_bfo"]["pdf_table"]
t=np.array(d2); o=np.argsort(t[:,0]); t=t[o]
al=np.interp(g["arc_lat"],t[:,0],t[:,1],left=0,right=0); raw=al*np.exp(-0.5*(g["arc_dist"]/37.04)**2)*area; raw=np.where(c60,raw,0); prior2=raw/raw.sum()
np.save(W+"/out/prior2.npy",prior2)
out["second_digitization"]={"obs_rem_B":float((prior2*SB).sum()),"TV_prior_vs_prior2":float(0.5*np.abs(prior-prior2).sum()),
  "min_positive_along_density":float(t[:,1][t[:,1]>0].min())}
out["strip_second_digitization"]=strip_suite(prior2,"d2")
p2=prior2.reshape(ny//2,2,nx//2,2).sum(axis=(1,3)); o2=float((p2*s_ds).sum())
f2=np.array([[float((p2*np.roll(np.roll(s_ds,sy,0),sx,1)).sum()) for sx in dx_ds] for sy in dy_ds])
out["second_digitization"]["shift_ds_full2D_7070"]=summ(f2,o2); out["second_digitization"]["shift_ds_dy0_70"]=summ(f2[50],o2)
# recovery under second digitization requires re-running models: do B & C posteriors directly
jp=prior2*pl; jp/=jp.sum(); pB2=prior2*SB; pB2/=pB2.sum(); pC2=jp*g["survC"]; pC2/=pC2.sum()
r2={}
for rn in ("steep(p90>15)","all valid ±40NM"):
    idx=np.flatnonzero(regimes[rn]); w=(prior2*g["survC"]).ravel()[idx]; w/=w.sum()
    r2[rn]={"top20_B":float((w*topflags(pB2,0.2).ravel()[idx]).sum()),"top20_C":float((w*topflags(pC2,0.2).ravel()[idx]).sum())}
out["second_digitization"]["recovery_exact_gen_prior2*S_C"]=r2
json.dump(out,open(W+"/out/calibration.json","w"),indent=1)
def show(d,ind=0):
    for k,v in d.items():
        if isinstance(v,dict) and any(isinstance(x,dict) for x in v.values()): print(" "*ind+str(k)+":"); show(v,ind+2)
        else: print(" "*ind+str(k)+": "+(json.dumps({a:(round(b,4) if isinstance(b,float) else b) for a,b in v.items()}) if isinstance(v,dict) else str(v)))
show(out)
