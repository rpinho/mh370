from pathlib import Path
import pymupdf,numpy as np
from PIL import Image
import io,csv
d=pymupdf.open('../raw/rep2.pdf')
im=np.array(Image.open(io.BytesIO(d.extract_image(d[16].get_images()[0][0])['image'])).convert('RGB'))
assert im.shape==(850,560,3)
mask=np.all(im==[255,0,255],axis=2)
# Read authored raster palette, y-up conversion by calibrated ticks.
for x in [56,125,195,264,334,403,473,543]:assert not im[18,x].any()
for y in [44,89,134,179,224,269,304,332,360,388,416,444,472]:assert not im[y,59].any()
# Independent visual registration on real genuine markers, pixel-centre uncertainty ~2.
# Low-wind overcrowding omits one overlapping triangle, avoid assigning to individual deployments.
marks=[('11.1',207,134,390,600),('11.1',223,123,373,602),('11.2',217,92,423,714),('11.2',230,90,386,712),('12.1',274,128,394,624),('12.1',293,105,404,645),('12.2',308,77,407,614),('12.2',370,58,436,646)]
weak=[(114,657),(131,649),(133,652),(140,650),(139,594)]
for _,x,u,v,w in marks:
 for y in [u,v,w]:assert mask[y-4:y+5,x-4:x+5].sum()>=10,(x,y)
for x,y in weak:assert mask[y-4:y+5,x-4:x+5].sum()>=10
angles=[(690-y)/2.8 for _,x,u,v,y in marks]
low=[(690-y)/2.8 for x,y in weak]
print('8 angles and 5 weak',angles,low,'means',np.mean(angles),np.mean(low))
# Leave 6th unresolved weak triangle within the visible cluster's min/max values.
print('mean sensitivity, unresolved label anywhere within visible weak wind angle span',[(sum(angles)+sum(low)+v)/14 for v in [min(low),max(low)]])
with open('plot.csv','w')as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['deployment','x_px','speed_y_px','wind_angle_y_px','relative_angle_y_px','wind_3m_m_s','speed_m_s','left_of_wind_deg','left_of_undrogued_deg'])
 for g,x,a,b,c in marks:w.writerow([g,x,a,b,c,round((x-56)*14/487,3),round((269-a)/900,4),round((416-b)/1.4,2),round((690-c)/2.8,2)])
 for x,c in weak:w.writerow(['13.x',x,'','',c,round((x-56)*14/487,3),'','',round((690-c)/2.8,2)])
# Exploratory slope diagnostic excluding crowded day 13, omit a deployment at a time.
rows=list(csv.DictReader(open('plot.csv')))[:8]
x,y=np.array([[float(a['wind_3m_m_s']),float(a['speed_m_s'])] for a in rows]).T
print('Excess over 0.012 times plotted wind',y-.012*x)
for i in range(5):
 keep=np.arange(8)//2!=i
 print('Drop',rows[2*i]['deployment'] if i<4 else 'none','slope intercept',np.polyfit(x[keep],y[keep],1))
