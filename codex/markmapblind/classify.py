"""Independent color rules and calibration-free local support."""
from PIL import Image
import numpy as np
import scipy.ndimage as ndi
from panels import files,masks,bounds,samples,names
from registration import geofit

def palette(rgb,center):
    r,g,b=np.moveaxis(rgb,-1,0)
    # A training patch supplies the center, all channels in 8-bit digital numbers.
    green=(np.sum((rgb-center)**2,axis=-1)<=26**2)&(g-r>=19)&(g-b>=3)
    # Alternate hand thresholds via hue fraction within green-cyan with saturation limits.
    alt=(g>=170)&(g<=228)&(g-r>=0.09*g)&(g-r<=0.31*g)&(b-r>=0.28*(g-r))&(b-r<=0.98*(g-r))
    blue=(b-g>=9)&(g-r>=12)&(b>=125)&(g>=85)&(r>=57)&(r<=173)
    return green,alt,blue

def window(img,pts):
    return np.array([img[y-2:y+3,x-2:x+3] for x,y in pts])

def classify(k):
    rgb=np.asarray(Image.open('raw/'+files[k]).convert('RGB'),float)
    train,test,blue=samples[k]
    center=np.median(window(rgb,train),axis=(0,1,2))
    green,alt,ocean=palette(rgb,center)
    x,y,X,Y=bounds[k]
    frame=np.zeros_like(green)
    frame[y:Y+1,x:X+1]=True
    keep=frame.copy()
    for x,y,X,Y in masks[k]:keep[y:Y+1,x:X+1]=False
    # Exclude locally darkened ink, bold edges and ambiguous JPEG-affected transitions.
    lum=rgb.mean(2)
    keep&=(lum>ndi.gaussian_filter(lum,2)-16)
    green&=keep
    alt&=keep
    ocean&=keep&~ndi.maximum_filter(green|alt,3)
    return frame,green,alt,ocean,center

def control(k):
    frame,green,alt,ocean,center=classify(k)
    a,_,_=geofit(k)
    _,test,blue=samples[k]
    rng=np.random.default_rng(60401+k)
    # Challenge with synthetic fills, backgrounds, black ink, pale cream and pale grey.
    injected=np.repeat(np.array([[170,208,194],[80,133,169],[27,42,61],[232,225,210],[180,180,180]]),2048,axis=0)
    g,_,b=palette(injected+rng.normal(0,4,injected.shape),center)
    # Fully random relocation on finite frame versus observed held positives.
    ix=np.flatnonzero(frame)
    random_green=green.ravel()[rng.choice(ix,16384)].mean()
    # Grossly wrong NE, NW, SE, SW diagonal translation controls, censored at borders.
    xy=np.array(test)[None,:,:]+rng.choice([-1,1],(8192,1,2))*rng.integers(35,131,(8192,1,2))
    x,y=xy.reshape(-1,2).T
    ok=(y>=0)&(y<len(frame))&(x>=0)&(x<frame.shape[1])
    ii=np.ravel_multi_index((y[ok],x[ok]),frame.shape)
    ii=ii[frame.ravel()[ii]]
    wrong=green.ravel()[ii].mean()
    metrics=dict(test_green=window(green,test).mean((1,2)).tolist(),test_alt=window(alt,test).mean((1,2)).tolist(),
                 test_ocean=window(ocean,blue).mean((1,2)).tolist(),blue_to_green=window(green,blue).mean(),
                 green_to_blue=window(ocean,test).mean(),random_green=random_green,wrong_shift_green=wrong,
                 injected_green=g[:2048].mean(),injected_blue=b[2048:4096].mean(),
                 injected_false_green=g[2048:].mean(),injected_false_blue=b[4096:].mean(),
                 ref_rgb=center.tolist(),green_pixels=int(green.sum()),area_approx_km2=green.sum()/abs(np.linalg.det(a[:2])),
                 hue_area_approx_km2=alt.sum()/abs(np.linalg.det(a[:2])))
    return metrics

if __name__=='__main__':
 for k in range(9):
    c=control(k)
    print(names[k],c['test_green'],c['test_ocean'], np.round([c[t] for t in ['random_green','wrong_shift_green','injected_green','injected_false_green','area_approx_km2','hue_area_approx_km2']],4))
