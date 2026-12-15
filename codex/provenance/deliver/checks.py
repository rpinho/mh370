from audit import *
import shapely as sh
def main():
 fs=json.load(open('register.json'))['features']
 labs,n=nd.label(changed,np.ones((3,3)))
 large=[labs==j for j in np.argsort(np.bincount(labs.ravel()))[::-1][1:4]]
 rows=[];maskdata={}
 for d in fs:
  if not d['properties']['LEGAL_CONSTRAINTS'].startswith('Creative Commons - Attribution 4.0'):continue
  m=sh.geometry.shape(d['geometry'])
  sh.prepare(m)
  a=d['properties']
  hits=sh.contains_xy(m,X,Y)
  r=dict(key=a['NEWGAID'],start=a['START_DATE'],name=a['NAME'],vessel=a['PLATFORM_NAMES'],tid=a['GEBCO_TID'],licence=a['LEGAL_CONSTRAINTS'],url=a['META_URL'],cells=hits.sum(),n_changed=(hits&changed).sum(),outside_1km=(hits&(gap>1)&(T==11)).sum(),cl1=(hits&large[0]).sum(),cl2=(hits&large[1]).sum(),cl3=(hits&large[2]).sum(),**{k:int(sh.contains_xy(m,x,y)) for k,(x,y) in loc.items()})
  rows.append(r)
  if hits.any():maskdata[r['key']]=hits
  print(r['key'],r['vessel'],m.is_valid,*list(r.values())[7:])
 table('register.csv',rows)
 np.savez_compressed('register.npz',**maskdata)
if __name__=='__main__':main()
