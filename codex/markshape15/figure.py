from pathlib import Path
from analysis import *
def rows(name):return list(csv.DictReader(open(name+'.csv')))
def figure():
    pts=centers()
    shape={(int(r['id']),r['case']):r for r in rows('shape')}
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1060" height="490" viewBox="0 0 1060 490">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<g font-family="Helvetica,Arial,sans-serif" fill="#173247" font-size="14">']
    def text(x,y,label,size=14,weight=400):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{label}</text>')
    text(22,33,'Four pairs of gaps in the GP image mosaic',23,700)
    text(22,57,'North is up. Pale blue indicates a recorded value. Dark blue indicates missing pixels. Each panel spans 2 km.')
    text(22,80,'Orange marks the centroids and midpoint. The dashed line follows the surrounding image texture.')
    with rasterio.open(files[0]) as d:
        for n,row in enumerate(rows('aligned')):
            i,j=int(row['a']),int(row['b'])
            def cen(k):
                r=shape[k,'base']
                return pts[k]+np.array([float(r['east_m']),float(r['north_m'])])/step(pts[k])
            a,b=cen(i),cen(j)
            az,_,length=geo.inv(*a,*b)
            c=np.array(geo.fwd(*a,az,length/2)[:2])
            axis=np.arange(-1000,1001,5.)
            im=patch(d,c,axis,0)
            missing=((im==0)|(im==256)).astype('uint8')
            x0=22+n*260
            text(x0,113,f'{i} / {j}',18,700)
            parts.append(f'<g transform="translate({x0+118} 245) scale(0.118)"><rect x="-1000" y="-1000" width="2000" height="2000" fill="#cae3eb"/>')
            paths=[]
            for cnt in cv.findContours(missing,cv.RETR_LIST,cv.CHAIN_APPROX_SIMPLE)[0]:
                if len(cnt)<3:continue
                points=(cnt.reshape(-1,2)-200)*[5,-5]
                paths.append('M'+' '.join(f'{x},{y}'for x,y in points)+'Z')
            parts.append('<path d="'+' '.join(paths)+'" fill-rule="evenodd" fill="#173247"/>')
            u=unit(float(row['stripe_az']))*[1,-1]
            mx=1000/max(abs(u))
            for distance in np.arange(-mx,mx-45,76):
                x,y=distance*u
                xe,ye=(distance+45)*u
                parts.append(f'<path d="M{x:.1f},{y:.1f} L{xe:.1f},{ye:.1f}" stroke="#496776" stroke-width="13"/>')
            for t in [-.5,0,.5]:
                x,y=unit(az)*[length*t,-length*t]
                parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="28" fill="#e86e27" stroke="white" stroke-width="7"/>')
            parts.append('</g>')
            text(x0,389,f"Cross spacing {float(row['cross_m']):.0f} m")
            text(x0,410,f"Along offset {abs(float(row['along_offset_m'])):.0f} m")
            text(x0,431,f"Shared length {row['common_m']} m")
    parts.append('<path d="M22,455 v6 h59 v-6" stroke="#173247" fill="none" stroke-width="2"/>')
    text(92,466,'500 m')
    text(282,466,'Lengths use the texture direction. These image gaps do not establish which passes produced them.',13)
    Path('profiles.svg').write_text('\n'.join(parts+['</g></svg>'])+'\n')
if __name__=='__main__':
    figure()
    import xml.etree.ElementTree as et
    assert len(et.parse('profiles.svg').findall('.//{*}circle'))==12
