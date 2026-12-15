"""Read points manually or by color components in the archived April 2022 issue, separate from later PDF text."""
from figure import *
from measure import *
def wide():
 tr=pyproj.Transformer.from_crs(4326,32745,always_xy=True)
 X,Y=tr.transform(95.3,-33.177)
 xx=np.array([311,694,1078]);yy=np.array([108,468,829])
 def fn(beta):
  x0,y0,sx,sy=beta
  lon=tr.transform(X+(xx-x0)*sx,np.full(3,Y+(y0-32.5)*sy),direction='INVERSE')[0]
  lat=tr.transform(np.full(3,X+(63.5-x0)*sx),Y+(y0-yy)*sy,direction='INVERSE')[1]
  return np.r_[460*(lon-95-np.arange(-1,2)*5/6),540*(lat+32+2/3+np.arange(3)*2/3)]
 sol=least_squares(fn,[800,437,210,210]);x0,y0,sx,sy=sol.x
 def pos(i,j):return tr.transform(X+(i-x0)*sx,Y+(y0-j)*sy,direction='INVERSE')
 return dict(zone=45,x0=round(x0,3),y0=round(y0,3),sx=round(sx,4),sy=round(sy,4),rms_px=round(np.mean(sol.fun**2)**.5,4),center_dx_px=round(x0-800.9,2),center_dy_px=round(y0-439.7,2)),pos
def points():
 fwide,wp=wide();fine,fp=fit(45)
 save('calibration',[fit(k)[0] for k in range(43,49)]+[fwide])
 out=[]
 # Figure 2 yellow centroid and label. GA_01/03 are very close to the red center.
 for k,(x,y) in enumerate([(798.7,433.8),(773.9,429.4),(842.6,433.5),(750.5,410.9),(848.9,467.7),(869.6,473.4),(896.2,435.4),(697.4,487),(981.2,363.1),(638.1,571.6),(483.4,580.1)],1):
  lon,lat=wp(x,y)
  out.append(dict(kind='possible_manmade' if k in [3,4,11] else 'geological',id='GA_%02d'%k,u=x,v=y,lon=lon,lat=lat))
 # Figure 3 symbol groups. Exclude tiny color components below 8 pixels.
 for code,pts in [('new',[(1272.7,48.8),(1063.5,234),(812.5,414.8),(818.2,433.8),(494.,688.),(500.4,695.),(506.1,707.8),(479.7,730.8),(421,781.9),(378.8,819.9)]),('shadow',[(571.2,437)]),('LPD',[(1186.7,22.2),(1059.6,133.4),(1011.7,175.5),(954.2,225.6),(883.3,288.1),(847.1,319.7),(817.1,345.8),(760.2,395.8),(656,487.3),(631.3,509.2),(592.2,543.5),(549.4,580.8),(491.5,631.7),(361.4,745.9)])]:
  for j,(x,y) in enumerate(pts):
   lon,lat=fp(x,y)
   out.append(dict(kind=code,id=code+str(j+1),u=x,v=y,lon=lon,lat=lat))
 return out
if __name__=='__main__':
 print(wide()[0])
 for r in points():
  print(r['id'],round(r['lon'],5),round(r['lat'],5),round(geo.inv(cx,cy,r['lon'],r['lat'])[2]/1852,2))
