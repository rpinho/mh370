import os
"""Independent terrain variants: (I) GA bilinear on the published tile lattice; (II) native GA EPSG:3857 with physical spacing."""
import sys, glob, numpy as np, rasterio
from scipy.ndimage import minimum_filter
W="."
sys.path.insert(0,os.environ["MODEL"])
from src.loaders import compute_native_slope_and_tri
S=os.environ["TILES"]
A=6378137.0; E2=0.00669437999014
LAT_MAX=-32.0; LON_MIN=85.5; RES=0.01; NY,NX=700,1200; NB=240; BW=0.25
Z=np.load(W+"/out/ga_win.npy"); r0,c0,Tc,Tf=np.load(W+"/out/ga_win_meta.npy"); r0=int(r0); c0=int(c0)
H,Wd=Z.shape
def merc_y(lat): return A*np.log(np.tan(np.pi/4+np.deg2rad(lat)/2))
def inv_merc(y): return np.rad2deg(2*np.arctan(np.exp(y/A))-np.pi/2)
def ga_bilinear(lon,lat):
    fx=(A*np.deg2rad(lon)-Tc)/150-0.5-c0; fy=(Tf-merc_y(lat))/150-0.5-r0
    j0=np.floor(fx).astype(int); i0=np.floor(fy).astype(int); tx=fx-j0; ty=fy-i0
    ok=(i0>=0)&(i0<H-1)&(j0>=0)&(j0<Wd-1); i0c=np.clip(i0,0,H-2); j0c=np.clip(j0,0,Wd-2)
    v=(1-ty)*(1-tx)*Z[i0c,j0c]+(1-ty)*tx*Z[i0c,j0c+1]+ty*(1-tx)*Z[i0c+1,j0c]+ty*tx*Z[i0c+1,j0c+1]
    return np.where(ok,v,np.nan)
def p90_from_hist(h):
    cdf=np.cumsum(h,axis=1); tot=cdf[:,-1]; th=np.ceil(0.90*tot); b=np.argmax(cdf>=th[:,None],axis=1)
    return np.where(tot>0,(b+0.5)*BW,np.nan)
def binidx(s): return np.clip((s/BW).astype(np.int64),0,NB-1)

def plane_guard():
    # analytic plane on a synthetic 3857-like grid at lat -35.5 : z = a*X + b*Y (metres)
    lat=-35.5; phi=np.deg2rad(lat); dx=150*np.cos(phi)/np.sqrt(1-E2*np.sin(phi)**2); dy=150*np.cos(phi)*(1-E2)/(1-E2*np.sin(phi)**2)**1.5
    a,b=0.08,-0.05; ii,jj=np.mgrid[0:40,0:40]; z=a*jj*dx+b*(-ii)*dy
    out={}
    for name,(s,t) in native_variants(z,np.full((40,1),dx),np.full((40,1),dy)).items():
        out[name]=(float(np.nanmax(np.abs(s[5:-5,5:-5]-np.rad2deg(np.arctan(np.hypot(a,b)))))),float(np.nanmean(t[5:-5,5:-5])))
    return out,dx,dy

def sh(z,di,dj):
    o=np.full_like(z,np.nan); h,w=z.shape
    ys=slice(max(-di,0),h-max(di,0)); yt=slice(max(di,0),h-max(-di,0)); xs=slice(max(-dj,0),w-max(dj,0)); xt=slice(max(dj,0),w-max(-dj,0))
    o[ys,xs]=z[yt,xt]; return o
def horn_from_nb(nb,z,stepx,stepy):
    dzdx=((nb[(-1,1)]+2*nb[(0,1)]+nb[(1,1)])-(nb[(-1,-1)]+2*nb[(0,-1)]+nb[(1,-1)]))/(8*stepx)
    dzdy=((nb[(1,-1)]+2*nb[(1,0)]+nb[(1,1)])-(nb[(-1,-1)]+2*nb[(-1,0)]+nb[(-1,1)]))/(8*stepy)
    s=np.rad2deg(np.arctan(np.hypot(dzdx,dzdy)))
    sq=0
    for k,v in nb.items(): sq=sq+(v-z)**2
    return s,np.sqrt(sq/8.0)
OFFS=[(a,b) for a in (-1,0,1) for b in (-1,0,1) if (a,b)!=(0,0)]
def nb_int(z,k): return {(a,b):sh(z,a*k,b*k) for a,b in OFFS}
def nb_200(z,dx,dy):
    ty=200.0/dy-1.0; tx=200.0/dx-1.0   # column vectors per row, 0<t<1
    out={}
    for a,b in OFFS:
        wa=[(1,1.0)] if a==0 else [(1,1-ty),(2,ty)]; wb=[(1,1.0)] if b==0 else [(1,1-tx),(2,tx)]
        v=0
        for ka,wA in wa:
            for kb,wB in wb: v=v+wA*wB*sh(z,a*ka,b*kb)
        out[(a,b)]=v
    return out
def smooth(z):
    z1=(sh(z,-1,0)+2*z+sh(z,1,0))/4; return (sh(z1,0,-1)+2*z1+sh(z1,0,1))/4
def native_variants(z,dx,dy):
    v={}
    for tag,zz in (("raw",z),("sm",smooth(z))):
        v[tag+"1"]=horn_from_nb(nb_int(zz,1),zz,dx,dy)
        v[tag+"200"]=horn_from_nb(nb_200(zz,dx,dy),zz,200.0,200.0)
        v[tag+"2"]=horn_from_nb(nb_int(zz,2),zz,2*dx,2*dy)
    # nominal (uncorrected 150 m) spacing, 1 interval
    v["nom150"]=horn_from_nb(nb_int(z,1),z,150.0,150.0)
    return v

if __name__=="__main__":
    pg,dx35,dy35=plane_guard(); print("plane guard (max slope err deg, mean TRI m) true slope",np.rad2deg(np.arctan(np.hypot(.08,.05))),"dx,dy@35.5S",dx35,dy35)
    for k,v in pg.items(): print("  ",k,v)
    res={}
    # ---------------- Part I : lattice
    for sub in ("small","wide","mask"):
        n_o=np.zeros(NY*NX,np.int32); n_p=np.zeros(NY*NX,np.int32); nd_o=np.zeros(NY*NX,np.int32); nd_p=np.zeros(NY*NX,np.int32)
        h_o=np.zeros((NY*NX,NB),np.uint8); h_op=np.zeros((NY*NX,NB),np.uint8); h_g=np.zeros((NY*NX,NB),np.uint8)
        t_o=np.zeros(NY*NX); t_op=np.zeros(NY*NX); t_g=np.zeros(NY*NX); d_o=np.zeros(NY*NX); d_g=np.zeros(NY*NX); dabs=np.zeros(NY*NX)
        absdev=[]; sl_o=[]; sl_g=[]; tr_o=[]; tr_g=[]; spac=[]
        for tif in sorted(glob.glob(f"{S}/{sub}/bathy_*.tif")):
            with rasterio.open(tif) as src:
                arr=src.read(1).astype(np.float64); rl,rt=src.res; b=src.bounds
            arr[(arr>=0)|(arr<-11000)]=np.nan
            h,w=arr.shape; lats=b.top-(np.arange(h)+.5)*rt; lons=b.left+(np.arange(w)+.5)*rl
            spac.append((rl*111319.49*np.cos(np.deg2rad(lats.mean())),rt*110946.26))
            lo2,la2=np.meshgrid(lons,lats); zg=ga_bilinear(lo2,la2)
            so,to=compute_native_slope_and_tri(arr,rl,rt,lats); sg,tg=compute_native_slope_and_tri(zg,rl,rt,lats)
            so=so.copy();to=to.copy()
            gi=np.floor((LAT_MAX-lats)/RES).astype(int); gj=np.floor((lons-LON_MIN)/RES).astype(int); gi2,gj2=np.meshgrid(gi,gj,indexing="ij")
            inb=(gi2>=0)&(gi2<NY)&(gj2>=0)&(gj2<NX); cell=gi2*NX+gj2
            vo=inb&np.isfinite(so)&np.isfinite(to); vp=vo&np.isfinite(sg)&np.isfinite(tg)
            vd=inb&np.isfinite(arr); vdp=vd&np.isfinite(zg)
            n_o+=np.bincount(cell[vo],minlength=NY*NX).astype(np.int32); n_p+=np.bincount(cell[vp],minlength=NY*NX).astype(np.int32)
            nd_o+=np.bincount(cell[vd],minlength=NY*NX).astype(np.int32); nd_p+=np.bincount(cell[vdp],minlength=NY*NX).astype(np.int32)
            np.add.at(h_o,(cell[vo],binidx(so[vo])),1); np.add.at(h_op,(cell[vp],binidx(so[vp])),1); np.add.at(h_g,(cell[vp],binidx(sg[vp])),1)
            t_o+=np.bincount(cell[vo],weights=to[vo],minlength=NY*NX); t_op+=np.bincount(cell[vp],weights=to[vp],minlength=NY*NX); t_g+=np.bincount(cell[vp],weights=tg[vp],minlength=NY*NX)
            d_o+=np.bincount(cell[vdp],weights=arr[vdp],minlength=NY*NX); d_g+=np.bincount(cell[vdp],weights=zg[vdp],minlength=NY*NX)
            dabs+=np.bincount(cell[vdp],weights=np.abs(arr[vdp]-zg[vdp]),minlength=NY*NX)
            absdev.append(np.abs(arr[vdp]-zg[vdp]).astype(np.float32)); sl_o.append(so[vp].astype(np.float32)); sl_g.append(sg[vp].astype(np.float32)); tr_o.append(to[vp].astype(np.float32)); tr_g.append(tg[vp].astype(np.float32))
        absdev=np.concatenate(absdev); sl_o=np.concatenate(sl_o); sl_g=np.concatenate(sl_g); tr_o=np.concatenate(tr_o); tr_g=np.concatenate(tr_g)
        print(f"[{sub}] lattice spacing m (dx,dy) per tile:",[(round(a,1),round(b,1)) for a,b in spac])
        print(f"[{sub}] depth pixels in grid {int(nd_o.sum())}, paired with GA {int(nd_p.sum())} ({nd_p.sum()/nd_o.sum():.4f}); slope samples {int(n_o.sum())} paired {int(n_p.sum())} ({n_p.sum()/n_o.sum():.4f})")
        print(f"[{sub}] |depth orig-GA| paired pixels: median {np.median(absdev):.2f} mean {absdev.mean():.2f} p90 {np.percentile(absdev,90):.2f} p99 {np.percentile(absdev,99):.2f} max {absdev.max():.1f}; frac<1m {(absdev<1).mean():.4f} frac>50m {(absdev>50).mean():.5f}")
        print(f"[{sub}] sample slope orig vs GA-lattice: mean {sl_o.mean():.3f} vs {sl_g.mean():.3f}; corr {np.corrcoef(sl_o,sl_g)[0,1]:.4f}; median|d| {np.median(np.abs(sl_o-sl_g)):.3f}; TRI mean {tr_o.mean():.2f} vs {tr_g.mean():.2f}")
        def cls(x): return np.digitize(x,[5,15])
        cm=np.zeros((3,3),np.int64); np.add.at(cm,(cls(sl_o),cls(sl_g)),1); print(f"[{sub}] sample-level slope class matrix orig(rows)<5,5-15,>15 x GA-lattice(cols):\n",cm)
        res[sub]=dict(n_o=n_o.reshape(NY,NX),n_p=n_p.reshape(NY,NX),nd_o=nd_o.reshape(NY,NX),nd_p=nd_p.reshape(NY,NX),
            p90_o=p90_from_hist(h_o).reshape(NY,NX),p90_op=p90_from_hist(h_op).reshape(NY,NX),p90_g=p90_from_hist(h_g).reshape(NY,NX),
            tri_o=(t_o/np.maximum(n_o,1)).reshape(NY,NX),tri_op=(t_op/np.maximum(n_p,1)).reshape(NY,NX),tri_g=(t_g/np.maximum(n_p,1)).reshape(NY,NX),
            dep_o=(d_o/np.maximum(nd_p,1)).reshape(NY,NX),dep_g=(d_g/np.maximum(nd_p,1)).reshape(NY,NX),dabs=(dabs/np.maximum(nd_p,1)).reshape(NY,NX))
        del h_o,h_op,h_g
    base=np.load(W+"/out/base.npz")
    v=base["valid"]; print("reproduce published terrain from 'small': p90 max|d|",np.nanmax(np.abs(res["small"]["p90_o"][v]-base["slope_p90"][v])),"tri max|d|",np.nanmax(np.abs(res["small"]["tri_o"][v]-base["tri"][v])),"valid equal",np.array_equal(res["small"]["n_o"]>0,v))
    np.savez_compressed(W+"/out/lattice.npz",**{f"{s}_{k}":a for s,d in res.items() for k,a in d.items()})
    # ---------------- Part II : native GA
    names=["raw1","raw200","raw2","sm1","sm200","sm2","nom150"]
    out={f"p90_{n}":np.full((NY,NX),np.nan) for n in names}; out.update({f"tri_{n}":np.full((NY,NX),np.nan) for n in names})
    out["p90_n3"]=np.full((NY,NX),np.nan); out["tri_n3"]=np.full((NY,NX),np.nan); out["p90_n3nom"]=np.full((NY,NX),np.nan)
    n_all=np.zeros((NY,NX),np.int32); n3=np.zeros((NY,NX),np.int32); n7=np.zeros((NY,NX),np.int32); dep=np.full((NY,NX),np.nan)
    cols=np.arange(Wd); lon=np.rad2deg((Tc+(c0+cols+0.5)*150)/A); gj=np.floor((lon-LON_MIN)/RES).astype(int)
    BR=50; samp_stats={n:[0.0,0.0,0] for n in names}
    for m0 in range(0,NY,BR):
        m1=min(m0+BR,NY); ra=max(int(np.floor((Tf-merc_y(LAT_MAX-m0*RES))/150))-r0-5,0); rb=min(int(np.ceil((Tf-merc_y(LAT_MAX-m1*RES))/150))-r0+5,H)
        z=Z[ra:rb].astype(np.float64); rows=np.arange(ra,rb); lat=inv_merc(Tf-(r0+rows+0.5)*150); phi=np.deg2rad(lat)[:,None]
        dx=150*np.cos(phi)/np.sqrt(1-E2*np.sin(phi)**2); dy=150*np.cos(phi)*(1-E2)/(1-E2*np.sin(phi)**2)**1.5
        gi=np.floor((LAT_MAX-lat)/RES).astype(int); gi2,gj2=np.meshgrid(gi,gj,indexing="ij")
        inb=(gi2>=m0)&(gi2<m1)&(gj2>=0)&(gj2<NX); lc=(gi2-m0)*NX+gj2; nc=(m1-m0)*NX
        fin=np.isfinite(z); ok3=minimum_filter(fin,size=3,mode="constant",cval=0)&inb; ok7=minimum_filter(fin,size=7,mode="constant",cval=0)&inb
        n_all[m0:m1]=np.bincount(lc[inb],minlength=nc).reshape(m1-m0,NX); n3[m0:m1]=np.bincount(lc[ok3],minlength=nc).reshape(m1-m0,NX); n7[m0:m1]=np.bincount(lc[ok7],minlength=nc).reshape(m1-m0,NX)
        cf=np.bincount(lc[inb&fin],minlength=nc); dep[m0:m1]=np.where(cf>0,np.bincount(lc[inb&fin],weights=z[inb&fin],minlength=nc)/np.maximum(cf,1),np.nan).reshape(m1-m0,NX)
        V=native_variants(z,dx,dy)
        def agg(s,t,ok):
            c=lc[ok]; hh=np.bincount(c*NB+binidx(s[ok]),minlength=nc*NB).reshape(nc,NB); cnt=np.bincount(c,minlength=nc)
            return p90_from_hist(hh).reshape(m1-m0,NX),np.where(cnt>0,np.bincount(c,weights=t[ok],minlength=nc)/np.maximum(cnt,1),np.nan).reshape(m1-m0,NX)
        for n in names:
            s,t=V[n]; assert np.isfinite(s[ok7]).all() and np.isfinite(t[ok7]).all(), n
            out[f"p90_{n}"][m0:m1],out[f"tri_{n}"][m0:m1]=agg(s,t,ok7)
            samp_stats[n][0]+=float(s[ok7].sum()); samp_stats[n][1]+=float(t[ok7].sum()); samp_stats[n][2]+=int(ok7.sum())
        out["p90_n3"][m0:m1],out["tri_n3"][m0:m1]=agg(*V["raw1"],ok3); out["p90_n3nom"][m0:m1],_=agg(*V["nom150"],ok3)
        print("band",m0,"rows",ra,rb,"dx,dy mid",float(dx[len(dx)//2,0]),float(dy[len(dy)//2,0]),flush=True)
    print("native sample means over 7x7-complete centres (slope deg, TRI m, n):")
    for n in names: print("  ",n,round(samp_stats[n][0]/samp_stats[n][2],4),round(samp_stats[n][1]/samp_stats[n][2],3),samp_stats[n][2])
    np.savez_compressed(W+"/out/native.npz",n_all=n_all,n3=n3,n7=n7,dep=dep,**out)
