from geo import *
from features import view
import shapely as shp,json
from shapely.geometry import shape
from scipy.ndimage import label
from scipy.spatial import cKDTree
def outlines(n):return [shape(q['geometry']) for q in json.load(open(n+'.geojson'))['features']]
def inside(t,x,y):
 shp.prepare(t);return shp.contains_xy(t,x,y)
def geometry():
 z=outlines('areas');o=outlines('oi_coverage');a=outlines('atsb_coverage')
 return (shp.union_all(z[:6]+a),shp.union_all(z[6:11]+[z[25]]+[o[i]for i in [0,2,3,6]]),z[1],shp.union_all(z[11:13]+[o[1]]))
