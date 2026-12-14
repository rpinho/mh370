from core import *
d=vectors()
web=collect(ref/'areas.geojson','group','oi2018')
sites=collect(cap/'oi-2018-sites.geojson','kind','site')
assert len(web)==len(sites)==5
print('raw site equality',[a.equals(b) for a,b in zip(web,sites)])
print('envelope, prior and net coordinate counts',[sh.get_num_coordinates(d[n])for n in ('CAP_outer','CAP_ATSB','CAP_band','other18')])
# Post-hoc candidate simplifications. A match is not unique to a single threshold.
results=[]
for k in (0.,.0005,.001,.002,.003,.004,.005,.007,.009,.01,.011,.012,.015,.02):
    p=sh.union_all([a.simplify(k)for a in sites])
    h=d['CAP_band'].simplify(k)
    other=sh.set_precision(h,.001)
    results.append([k,sh.get_num_coordinates(p),int(p.equals(d['web18'])),areakm(p^d['web18']),
        sh.get_num_coordinates(other),int(other.equals(d['other18'])),areakm(other^d['other18']),areakm(h^d['other18'])])
assert all(a.simplify(.002).equals(b)for a,b in zip(sites,web))
band=d['CAP_band'].simplify(.01)
assert Polygon(np.round(sh.get_coordinates(band),3)).equals(d['other18'])
print('zero differences at',[(r[0],r[2],r[5])for r in results if r[2]or r[5]])
save('lineage','epsilon_deg web_n web_equal web_diff_km2 other_n other_equal other_diff_km2 other_before_round_km2',results)
