# Adversarial survey audit · 12 December 2026

**Verdict.** Keep these as data requests only. The clearance estimates reproduce at overview resolution. The greatest risk is inferring what an autonomous vehicle saw from a surface-vessel track or an apparent blank in a mosaic. I found a substantive ambiguity in one sonar product and a reversal in the preferred eastern lead under a plausible change in how Ocean Infinity uncertainty is represented.

## Two northern probes

These estimates use point-centred WGS84 azimuthal equidistant projections, piecewise straight segments joining hourly observations exactly one hour apart, and speed thresholds on implied speed. The high threshold includes transit. Distances measure kilometres to a reconstructed line, not live vessel position.

| Test position | 2018 below 8 km/h | 2018 below 50 km/h | 2025–Jan 2026 below 8 km/h | Nearest old sonar texture | Nearest Deep Tow / GoPhoenix footprint |
|---|---:|---:|---:|---:|---:|
| 34.81045°S 92.69278°E | 12.400 | 10.594 | 15.962 | 1.981 | 1.991 / 1.993 |
| 34.81773°S 92.70389°E | 13.274 | 11.836 | 15.749 | 0.965 | 0.972 / 0.977 |

Both have the same closest slow hourly segments beginning on 29 January 2018 at 20:00 UTC (Seabed Constructor) and 26 February 2025 at 05:00 UTC (Armada 78 06). The closest 2018 transit segment begins at 17:00 UTC on 29 January. The data place these sites between two reported survey edges. Both have zero Deep Tow overview values, but the second point sits in a native 512 × 512 tile compressed to **60,778 bytes**, unlike the 276-byte modal tile at the first. Its native tile almost certainly includes structure somewhere within roughly 2.6 km square. The exact point requires a native-pixel inspection. Neither point survives a conservative 2 km allowance around the old sonar texture. This allowance is a sensitivity test. It is distinct from an allowance around OI alone.

## Raster and projection checks

I independently parsed the four BigTIFF IFD chains with Python struct unpacking, inspected GeoKeys 1024, 1025 and 2048, checked tag 33922 origins and 33550 scales, decompressed deflate tiles around the leading five candidates, and measured distances using the WGS84 inverse geodesic instead of a projected KD tree. All four use EPSG:4326 with pixel-is-area registration. Their full overview 3 tile ranges are present in the downloaded prefixes. No full-resolution read is implied. I reproduced the five nearest Deep Tow pixel-centre distances as 6,683.3, 5,698.6, 5,687.6, 5,685.5 and 5,676.1 m, within one metre of the main table using rounded coordinates. No material georeferencing error emerged. These are approximately 40 m overview cells and about 100 m candidate-grid sampling, so quoted metre values support replication only. Ranking 5.699 versus 5.688 versus 5.676 km as meaningfully different is unwarranted.

**Mask error risk.** Only Deep Tow marks zero as nodata. DHJ declares 256 and the AUV and GoPhoenix products omit tag 42113. DHJ pixels at original ranks 2 and 3 (36.185°S 91.99722°E and 35.71682°S 92.64389°E) are zero inside the official WFS polygons. I obtained uniform zeros in 2,500 samples around each. Treating every value except declared nodata as present puts a DHJ cell centre within 6 m of each. That reading is also unsafe because extensive zeros can be padding. The team's later conservative WFS exclusion correctly removes both. For original ranks 1 and 5 DHJ is 256 and they lie outside DHJ polygons. Compressed byte count alone cannot certify a blank tile. In the first distance pass the 20 km cutoff leaves 79,562 samples with unbounded raster distance. All had zero remaining distance to the later masks, so this did not inflate the maximum.

**Search domain.** The 508,464 samples belong to the 12-of-16 reconstructed core only. Its bounds fit the sampled rectangle. “Global” in filenames refers to that model-selected region, not all plausible sites. The eastern 35.87045°S 92.435°E peak is only ~452 m inside the core boundary. Requiring 1 km clearance from this artificial boundary moves the 10 km expansion peak in the original raster-only analysis to 35.78773°S 92.54722°E. Clearance changes just 28 m. A distant point maximum can move with a practically negligible change in score.

## Falsification test using surface tracks

The 2018 polygon in the reconstruction comes from a traced search envelope with the previous ATSB polygon subtracted. Later OI polygons approximate ship movement using a separate rule. Extending both polygons by 10 km tests one family of errors only. Seabed Constructor came within 0.903 km of 35.87045°S 92.435°E on the interpolated track and 2.280 km under the slow threshold on 22 January 2018. The western peak has a 4.353 km slow-track clearance. This challenges claims of broad operational isolation, even though vessel proximity does not establish seabed coverage.

I additionally required clearance from reconstructed slow 2018 tracks. For all 74,435 positive-clearance samples of the conservative WFS run, I took the minimum of existing clearance and nearest slow-track distance less an analyst-chosen margin. A 5 km margin puts the maximum at 35.94045°S 92.34056°E with 5.62 km remaining. A 10 km margin moves it to 35.91409°S 92.33056°E with 2.83 km. Every sample is within 21.74 km of a slow segment. A 25.2 km margin, the reconstruction's broad reach parameter, would wipe out all samples. This is an intentionally aggressive sensitivity check beyond the mapped envelope. It cannot establish AUV reach or coverage. The new 5 km winner lies just 1.75 km from a transit segment. A different speed rule changes the ranking again.

The [source tracking files](https://github.com/trise5631/trise5631.github.io/tree/3e88c149b2a5e3a6bc64f89bc598e380b1e4585f) used here end on **28 January 2026**. The name phase3.js does not imply December 2026 operations. [Bernama reports that a fresh search was scheduled from 6 December](https://web26.bernama.com/en/general/news.php?id=2645596). Later coverage must stay unknown. Request line navigation, usable swaths and reacquisition records, particularly from the 2018 and 2026 missions, before calling any place unsurveyed.

## Reproduce additional checks

From work/seabed after the team's replay, run the following Python with pyproj, NumPy and Shapely 2. Use original [Geoscience Australia Phase 2 data](https://pid.geoscience.gov.au/dataset/ga/120969), Governments of Australia, Malaysia and the People's Republic of China, 2018, and the linked CAPTION files. The following snippet replays the point and slow-track sensitivity tests.

```python
from globalcheck import *
from datetime import datetime
for x,y in [(92.69278,-34.81045),(92.70389,-34.81773),(92.435,-35.87045),(91.24056,-35.69682),(92.34056,-35.94045)]:
 t=pyproj.Transformer.from_crs(4326,f'+proj=aeqd +lat_0={y} +lon_0={x} +datum=WGS84 +units=m',always_xy=True)
 for group in ['sc','phase']:
  rows_all=[]
  for j in range(1,5 if group=='sc' else 4):
   d=json.JSONDecoder().raw_decode(Path(f'{group}{j}.js').read_text().split('(',1)[1])[0]['data']
   for k,rows in d.items():
    for r,b in zip(rows,rows[1:]):
     v,w=(datetime.strptime(z[0],'%Y-%m-%d %H:%MZ') for z in (r,b))
     if (w-v).total_seconds()!=3600 or abs(r[1]+35)>4 or abs(r[2]-92)>5:continue
     g=s.LineString([t.transform(r[2],r[1]),t.transform(b[2],b[1])])
     rows_all.append([round(g.distance(s.Point(0,0))/1000,4),round(g.length/1000,4),r[0],k])
  print(x,y,group,min(q for q in rows_all if q[1]<8),min(q for q in rows_all if q[1]<50))
f=np.load('dist_wfs.npz')
t=project()
lines=[]
for j in range(1,5):
    d=json.JSONDecoder().raw_decode(Path(f'sc{j}.js').read_text().split('(',1)[1])[0]['data']
    for k,rows in d.items():
        for r,b in zip(rows,rows[1:]):
            v,w=(datetime.strptime(z[0],'%Y-%m-%d %H:%MZ') for z in (r,b))
            if (w-v).total_seconds()!=3600 or abs(r[1]+35)>4 or abs(r[2]-92)>5:continue
            g=s.LineString([t.transform(r[2],r[1]),t.transform(b[2],b[1])])
            if g.length<8000:lines.append(g)
keep=np.where((f['geo']>0)&(f['later']>0))[0]
idx,dm=s.STRtree(lines).query_nearest(s.points(f['p'][keep]),return_distance=True,all_matches=False)
dist=np.zeros(len(keep))
dist[idx[0]]=dm/1000
print(len(keep),dist.max())
for r in [0,5,10,25.2]:
    v=np.minimum(f['geo'][keep],np.minimum(f['later'][keep],dist-r))
    i=np.argmax(v)
    ix=keep[i]
    print(r,np.max(v),f['lon'][ix],f['lat'][ix],dist[i])
```
