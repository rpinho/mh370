import os
import sys, json, numpy as np
W="."
sys.path.insert(0,os.environ["MODEL"])
from src.grid import AnalysisGrid
from src.loaders import TerrainLayers
from src.models import run_model_b, run_model_c
b=np.load(W+"/out/base.npz"); L=np.load(W+"/out/lattice.npz"); N=np.load(W+"/out/native.npz")
area=b["area"]; prior=b["prior"]; pl=b["pl"]; ad=np.abs(b["arc_dist"])
lon2,lat2=np.meshgrid(b["lons"],b["lats"])
grid=AnalysisGrid(lats=b["lats"],lons=b["lons"],lat2d=lat2,lon2d=lon2,cell_area_km2=area,transform=None,arc_dist_km=b["arc_dist"],arc_lat=b["arc_lat"],
    corridor_25nm=ad<=25*1.852,corridor_40nm=ad<=40*1.852,corridor_60nm=ad<=60*1.852)
c40=grid.corridor_40nm
def run(p90,tri,valid=None):
    valid=b["valid"] if valid is None else valid
    t=TerrainLayers(depth_mean=b["depth"],slope_mean=b["slope_mean"],slope_p90=p90,slope_max=p90,tri_mean=tri,valid_mask=valid)
    B=run_model_b(prior,grid,t,b["sss"],b["sas"],b["outer"],b["oi18"],b["arm"]); C=run_model_c(prior,pl,grid,t,b["sss"],b["sas"],b["outer"],b["oi18"],b["arm"])
    return B,C
def top1(post):
    d=np.where(c40,post/area,0.0); pos=d>0
    q=np.quantile(d[pos],0.99); cnt=(d>=q)&c40
    idx=np.flatnonzero(pos); o=idx[np.argsort(d.ravel()[idx])[::-1]]; ca=np.cumsum(area.ravel()[o]); n=int(np.searchsorted(ca,0.01*ca[-1]))+1
    am=np.zeros(d.size,bool); am[o[:n]]=True
    return cnt,am.reshape(d.shape)
B0,C0=run(b["slope_p90"],b["tri"]); base={"B":B0,"C":C0}; t0={k:top1(v.posterior) for k,v in base.items()}
assert np.allclose(B0.posterior,b["postB"]) and np.allclose(C0.posterior,b["postC"])
def cls(x): return np.digitize(x,[5.0,15.0])
def lead(p): q=p[0]; return {k:q[k] for k in ("centroid_lat","centroid_lon","area_km2","posterior_mass","pocket_type")}
def compare(p90,tri,ref=None,sel=None,label=""):
    """ref=(p90,tri) reference terrain (default published). sel = replaced cells."""
    rp,rt=(b["slope_p90"],b["tri"]) if ref is None else ref
    RB,RC=(B0,C0) if ref is None else run(rp,rt); rT=t0 if ref is None else {"B":top1(RB.posterior),"C":top1(RC.posterior)}
    NB_,NC_=run(p90,tri); out={"label":label}
    for k,R,M in (("B",RB,NB_),("C",RC,NC_)):
        cnt0,ar0=rT[k]; cnt1,ar1=top1(M.posterior)
        out[k]={"rem_mass_ref":round(R.remaining_prior_mass,5),"rem_mass_new":round(M.remaining_prior_mass,5),
            "TV":round(float(0.5*np.abs(R.posterior-M.posterior).sum()),5),
            "top1pct_cells_ref":int(cnt0.sum()),"top1pct_cells_kept":int((cnt0&cnt1).sum()),"top1pct_retained_count":round(float((cnt0&cnt1).sum()/cnt0.sum()),4),
            "top1pct_area_ref_km2":round(float(area[ar0].sum()),1),"top1pct_retained_area":round(float(area[ar0&ar1].sum()/area[ar0].sum()),4),
            "top1pct_ref_cells_in_replaced_set":(int((cnt0&sel).sum()) if sel is not None else None),
            "lead_ref":lead(R.pockets),"lead_new":lead(M.pockets),
            "top10_pockets_matched_by_centroid(<0.1deg)":int(sum(any(abs(p["centroid_lat"]-q["centroid_lat"])<0.1 and abs(p["centroid_lon"]-q["centroid_lon"])<0.1 for q in M.pockets) for p in R.pockets))}
    if sel is not None:
        s=sel&c40; m=np.zeros((3,3)); np.add.at(m,(cls(rp[s]),cls(p90[s])),area[s]); out["slope_class_area_km2 ref(rows)xnew(cols) in ±40NM"]=np.round(m,0).tolist()
        out["cells_changing_class"]=int((cls(rp[s])!=cls(p90[s])).sum()); out["cells_in_set_±40NM"]=int(s.sum()); out["frac_cells_changing_class"]=round(float((cls(rp[s])!=cls(p90[s])).mean()),4)
        out["area_frac_by_class_ref"]=[round(float(x),4) for x in m.sum(1)/m.sum()]; out["area_frac_by_class_new"]=[round(float(x),4) for x in m.sum(0)/m.sum()]
        out["mean_p90_ref_new"]=[round(float(rp[s].mean()),3),round(float(p90[s].mean()),3)]; out["mean_tri_ref_new"]=[round(float(rt[s].mean()),3),round(float(tri[s].mean()),3)]
    return out
def sub(new,sel,old): return np.where(sel,new,old)
v=b["valid"]; no=L["small_n_o"]; npair=L["small_n_p"]; na=N["n_all"]
fl=np.where(no>0,npair/np.maximum(no,1),0); f3=np.where(na>0,N["n3"]/np.maximum(na,1),0); f7=np.where(na>0,N["n7"]/np.maximum(na,1),0)
sets={"A80 (>=80% lattice pairs & >=80% native 3x3)":v&(fl>=0.8)&(f3>=0.8),
      "A100 (100% both)":v&(fl>=1)&(f3>=1),
      "S strict (all depth+slope samples paired & 7x7 at every native centre)":v&(fl>=1)&(L["small_nd_p"]==L["small_nd_o"])&(f7>=1)}
R={"support":{}}
tot40=int((v&c40).sum())
R["support"]["valid cells ±40NM"]=tot40; R["support"]["prior mass on valid ±40NM"]=round(float(prior[v&c40].sum()),4)
for k,s in sets.items():
    R["support"][k]={"cells_±40NM":int((s&c40).sum()),"frac_of_valid_±40NM":round(float((s&c40).sum()/tot40),4),"prior_mass":round(float(prior[s].sum()),4),
        "postB_mass":round(float(B0.posterior[s].sum()),4),"postC_mass":round(float(C0.posterior[s].sum()),4),
        "B_top1pct_cells_inside":int((t0["B"][0]&s).sum()),"C_top1pct_cells_inside":int((t0["C"][0]&s).sum()),"of":[int(t0["B"][0].sum()),int(t0["C"][0].sum())]}
R["support"]["missingness"]={"lattice slope samples total":int(no.sum()),"paired":int(npair.sum()),"valid cells with zero GA pairs (±40NM)":int((v&c40&(npair==0)).sum()),
   "valid cells with partial (0<f<0.8)":int((v&c40&(fl>0)&(fl<0.8)).sum()),"cell mean |depth dev| median/p90/max over A80 (m)":[round(float(x),2) for x in np.percentile(L["small_dabs"][sets["A80 (>=80% lattice pairs & >=80% native 3x3)"]],[50,90,100])]}
# --- substitution vs published (plan.md)
R["vs_published"]={}
for k,s in sets.items():
    d={}
    d["control: published values on paired samples only"]=compare(sub(L["small_p90_op"],s,b["slope_p90"]),sub(L["small_tri_op"],s,b["tri"]),sel=s)
    d["GA resampled on published ~200 m lattice"]=compare(sub(L["small_p90_g"],s,b["slope_p90"]),sub(L["small_tri_g"],s,b["tri"]),sel=s)
    d["GA native, physical spacing (~122 m), 3x3"]=compare(sub(N["p90_n3"],s,b["slope_p90"]),sub(N["tri_n3"],s,b["tri"]),sel=s)
    d["GA native, NOMINAL 150 m spacing (uncorrected)"]=compare(sub(N["p90_n3nom"],s,b["slope_p90"]),sub(N["tri_n3"],s,b["tri"]),sel=s)
    R["vs_published"][k]=d
# --- scale contrast on S relative to native 1-interval
s=sets["S strict (all depth+slope samples paired & 7x7 at every native centre)"]
ref=(sub(N["p90_raw1"],s,b["slope_p90"]),sub(N["tri_raw1"],s,b["tri"]))
def T(pn,tn): return sub(N["p90_"+pn],s,b["slope_p90"]),sub(N["tri_"+tn],s,b["tri"])
sc={}
sc["200 m bilinear offset: slope+TRI"]=compare(*T("raw200","raw200"),ref=ref,sel=s)
sc["2-interval offset: slope+TRI"]=compare(*T("raw2","raw2"),ref=ref,sel=s)
sc["diag slope only (200 m slope, 1-int TRI)"]=compare(*T("raw200","raw1"),ref=ref,sel=s)
sc["diag slope only (2-int slope, 1-int TRI)"]=compare(*T("raw2","raw1"),ref=ref,sel=s)
sc["diag raw TRI only (1-int slope, 200 m TRI)"]=compare(*T("raw1","raw200"),ref=ref,sel=s)
sc["diag raw TRI only (1-int slope, 2-int TRI)"]=compare(*T("raw1","raw2"),ref=ref,sel=s)
sc["smoothed 1-interval"]=compare(*T("sm1","sm1"),ref=ref,sel=s)
refs=T("sm1","sm1")
sc["SMOOTHED ref: 200 m slope+TRI"]=compare(*T("sm200","sm200"),ref=refs,sel=s)
sc["SMOOTHED ref: 2-int slope+TRI"]=compare(*T("sm2","sm2"),ref=refs,sel=s)
sc["SMOOTHED ref: diag slope only (200 m)"]=compare(*T("sm200","sm1"),ref=refs,sel=s)
sc["SMOOTHED ref: diag raw TRI only (200 m)"]=compare(*T("sm1","sm200"),ref=refs,sel=s)
sc["resampling: GA on published lattice vs native 200 m offset (ref=native 200 m)"]=compare(sub(L["small_p90_g"],s,b["slope_p90"]),sub(L["small_tri_g"],s,b["tri"]),ref=T("raw200","raw200"),sel=s)
sc["resampling: GA on published lattice vs native 1-int (ref=native 1-int)"]=compare(sub(L["small_p90_g"],s,b["slope_p90"]),sub(L["small_tri_g"],s,b["tri"]),ref=ref,sel=s)
sc["published GMRT lattice vs native 1-int (ref=native 1-int)"]=compare(b["slope_p90"],b["tri"],ref=ref,sel=s)
R["scale_contrast_on_S"]=sc
# --- wide export
vw=L["wide_n_o"]>0
tw=TerrainLayers(depth_mean=b["depth"],slope_mean=b["slope_mean"],slope_p90=L["wide_p90_o"],slope_max=L["wide_p90_o"],tri_mean=L["wide_tri_o"],valid_mask=vw)
R["wide_export"]={"valid cells small/wide":[int(v.sum()),int(vw.sum())],"valid ±40NM small/wide":[int((v&c40).sum()),int((vw&c40).sum())],
  "max |p90 wide-small| on small-valid":float(np.nanmax(np.abs(L["wide_p90_o"][v]-b["slope_p90"][v]))),"cells p90 differ":int((L["wide_p90_o"][v]!=b["slope_p90"][v]).sum()),
  "cmp":compare(np.where(vw,L["wide_p90_o"],np.nan),np.where(vw,L["wide_tri_o"],np.nan),sel=vw&~v)}
vm=L["mask_n_o"]>0
R["mask_export"]={"valid cells":int(vm.sum()),"slope samples mask/wide":[int(L["mask_n_o"].sum()),int(L["wide_n_o"].sum())],
  "small-valid ±40NM cells with zero masked(high-res) samples":int((v&c40&~vm).sum()),"of":tot40,
  "small-valid ±40NM cells fully high-res (mask n == wide n)":int((v&c40&(L["mask_n_o"]==L["wide_n_o"])).sum()),
  "prior mass in small-valid cells w/o any high-res sample":round(float(prior[v&~vm].sum()),4),
  "B top1% cells w/o any high-res sample":int((t0["B"][0]&~vm).sum()),"C top1% cells w/o any high-res sample":int((t0["C"][0]&~vm).sum())}
json.dump(R,open(W+"/out/terrain_models.json","w"),indent=1)
def show(d,ind=0):
    for k,x in d.items():
        if isinstance(x,dict) and k not in("B","C"): print(" "*ind+str(k)+":"); show(x,ind+2)
        else: print(" "*ind+str(k)+": "+json.dumps(x))
show(R)
