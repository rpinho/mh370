from core import *
from scipy.ndimage import convolve
from ast import literal_eval
import io,pymupdf
# Inherit graticule controls from earlier registrations via literal constants.
q=W/'markearlymaps/src'
marks=literal_eval((q/'maps.py').read_text().split('fid=',1)[1].split('ll=np.array')[0])
marks['10']=[(133,23),(335,23),(537,27),(135,261),None,(530,266),(138,499),(330,499),(524,503)]
marks['18']=[(101,18),(253,18),(404,20),(103,191),None,(399,194),(105,364),(249,364),(394,367)]
# Earliest report added after inspecting six frozen panel results.
marks['1-28']=[(121,39),(319,39),(517,42),(123,271),None,(510,275),(126,503),(314,503),(503,507)]
geo=np.array([(x,y)for y in (-32,-34,-36)for x in (92,94,96)])
def utm(x,y):
    a,b=trk.transform(x,y)
    return (np.array([a,b]).T-[500000,6200000])*.001
def calibrate(grid,px,affine):
    X=grid-grid.mean(0)
    Y=px-px.mean(0)
    H=np.linalg.lstsq(X,Y,rcond=None)[0] if affine else np.diag((X*Y).sum(0)/(X*X).sum(0))
    return H,px.mean(0)-grid.mean(0)@H
def scale(grid,px,affine):
    H,t=calibrate(grid,px,affine)
    assert H[0,0]>0 and H[1,1]<0
    delta=[]
    for i in range(len(grid)):
        B,o=calibrate(np.delete(grid,i,0),np.delete(px,i,0),affine)
        delta.append(np.linalg.norm((grid[i]@B+o-px[i])@np.linalg.inv(B)))
    return H,t,max(delta)
def mask(im,t):
    color=np.linalg.norm(im.astype(float)-[170,208,195],axis=-1)<=t
    return color&(convolve(color.astype('i'),np.ones((3,3),int))>=5)
def points(pos,dim):
    x,y=np.rint(pos).astype(int).T
    assert x.min()>=0 and y.min()>=0 and x.max()<dim[1] and y.max()<dim[0]
    return y,x
def shifts(radius):
    a=np.arange(16)*np.pi/8
    return radius*np.stack([np.cos(a),np.sin(a)],axis=1)
def field(centers,dim,green,site):
    y,x=points(centers,dim)
    hits=green[y,x]
    return len(np.unique(y*dim[1]+x)),hits.mean(),hits[site].mean(),hits[~site].mean()
def translate(centers,dim,green,H,radius):
    # One common displacement across all points for each stress.
    val=[]
    for d in shifts(radius)@H:
        val.append(green[points(centers+d,dim)].mean())
    return min(val),max(val)
def main():
    x,y=centers('possible')
    grid=utm(x,y)
    sitein=sh.contains_xy(site(),x,y)
    candidates=utm(*np.array([[92.69278,-34.81045],[92.435,-35.87045],[92.460437,-35.803897],
                   [92.436994,-35.869275],[92.5,-35.85],[94.5,-33.12]]).T)
    rows=[];stress=[];detail=[]
    for name,loc in marks.items():
        if name=='1-28':
            src=W/'markshipdays/reports/extra-1.pdf'
            with pymupdf.open(src)as pdf:
                image=pdf.extract_image(28)['image']
            assert image in src.read_bytes()
            file=io.BytesIO(image)
        elif '-' in name:
            file=q/(name+'.jpeg')
            assert file.read_bytes() in (W/('markshipdays/reports/'+name[0]+'-46.pdf')).read_bytes()
            if name=='2-5':assert file.read_bytes() in (W/'markshipdays/reports/extra-4.pdf').read_bytes()
        else:
            file=W/'survey13'/(name+'.jpg')
            assert file.read_bytes()in(cap/('u'+name+'.pdf')).read_bytes()
        im=np.array(Image.open(file).convert('RGB'))
        g=utm(*geo[[z is not None for z in loc]].T)
        px=np.array([z for z in loc if z is not None])
        for mode in ('axes','affine'):
            H,t,err=scale(g,px,mode=='affine')
            cen=grid@H+t
            for thresh in (15,30,50):
                z=mask(im,thresh)
                # Secondary probe of the timing-only guaranteed witness.
                witness=utm(92.4070625,-35.8235625)@H+t
                hit=z[points(witness[None,:],z.shape)][0]
                nearest=np.linalg.norm((np.argwhere(z!=hit)[:,::-1]-witness)@np.linalg.inv(H),axis=1).min()
                detail.append([name,mode,thresh,*witness,int(hit),nearest])
                flags=z[points(candidates@H+t,z.shape)]
                val=field(cen,z.shape,z,sitein)
                rows.append([name,mode,thresh,len(px),err,abs(np.linalg.det(H))**-.5,*val,*flags.astype(int)])
                if thresh==30:
                    print(name,mode,'max LOO km',round(err,3),'pixels, fraction, site, beyond',np.round(val,4),flags.astype(int))
                    if mode=='axes':
                        for r in (3,6):
                            stress.append([name,r,*translate(cen,z.shape,z,H,r)])
    save('example','map fit threshold x y shade nearest_other_center_km',detail)
    save('charts','map fit threshold crosses max_loo_km km_px pixels fraction inside_site outside_site A SE early late south north',rows)
    save('shifts','map radius_km min_fraction max_fraction',stress)
if __name__=='__main__':main()
