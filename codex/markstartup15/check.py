"""Offline audit of historical restart evidence. No flight path inputs."""
from datetime import datetime
from itertools import product
import logging
from math import exp, isclose
from random import Random
import re
from pypdf import PdfReader

logging.getLogger("pypdf").setLevel(logging.ERROR)
holland = PdfReader("raw/holland.pdf")
h = [None] + [p.extract_text() for p in holland.pages]
ashton = PdfReader("raw/inmarsat.pdf")
assert "accurate BFO" in ashton.pages[14].extract_text()
assert "00:19:37" in ashton.pages[15].extract_text()
assert "2501 observed valid" in h[2] and "outlier was removed" in h[2]
assert "untrustworthy" in h[5] and "have been halved" in h[7]
assert "less than shown" in h[8] and "Internal study" in h[9]
assert "[0,6] Hz" in h[7] and "[17,136]" in h[7] and "17 and 130" in h[7]
events = re.findall(r"^Log-on (\d+) (.+?Z) Between (\d+) and (\d+) minutes(.*)$", h[7], re.M)
assert len(events)==7
print("Holland Table II | inferred off minutes, conditional on power loss")
for n, clock, lo, hi, note in events:
    print(n, clock, lo, hi, note.strip())
assert min(int(entry[2]) for entry in events[:6])==35
assert events[-1][-1].endswith('First point untrustworthy')

# Parse every SU record with log-on request or acknowledgement message code.
rx = []
fmt = "%d/%m/%Y %H:%M:%S.%f"
for idx, page in enumerate(PdfReader("raw/log.pdf").pages, 1):
    for line in page.extract_text().splitlines():
        if not re.search(r"R-Channel RX 0x(10|15)\b", line):
            continue
        day, time, channel, region, ges, unit, typ, direction, code, *_, bfo, bto = line.split()
        stamp = datetime.strptime(day+' '+time, fmt)
        rx.append((stamp, code, channel, int(bfo), idx))
assert len(rx)==10 and rx==sorted(rx)
pairs = [j for j, item in enumerate(rx) if item[1]=='0x10']
assert pairs==[1,8]
print("Public ground station log UTC | 2 requests, 8 acknowledgements")
for j in pairs:
    req, ack = rx[j:j+2]
    assert ack[1]=='0x15' and 'R600-' in req[2] and 'R1200-' in ack[2]
    dt = (ack[0]-req[0]).total_seconds()
    observed = req[3]-ack[3]
    print(req, ack, f"interval {dt:.3f} s, total observed drop {observed} Hz")
    assert (dt, observed)=={1:(7.040,-131),8:(8.027,184)}[j]
gap = (rx[8][0]-rx[7][0]).total_seconds()
assert gap==509.488
print(f"Last pre-request ACK to final request {gap:.3f} s (no power telemetry)")

# Manual Figure 8 registration checked against known event 7 and printed axis ticks.
im = holland.pages[6].images[0].image.convert("RGB")
assert im.size==(1200,900)
blue = lambda x,y: im.getpixel((x,y))==(0,0,255)
def mid(cols):
    return (min(cols)+max(cols))/2
x0, y0, pps, pph = 156, 159.5, (931-156)/200, (801-68)/160
xs = [x for x in range(173,196) if blue(x,159)]
ys = [y for y in range(748,772) if blue(155,y)]
est7 = ((mid(xs)-x0)/pps, (y0-mid(ys))/pph)
print("Fig.8 #7 control %.3f s, %.3f Hz" % est7)
assert abs(est7[0]-7.04)<.2 and abs(est7[1]+131)<.5

# Event 2 blue X at request. Read the unobscured descending segment.
rows = {}
for y in range(141,152):
    cols = [x for x in range(146,185) if blue(x,y)]
    assert len(cols)==5 and max(cols)-min(cols)==4
    rows[y] = mid(cols)
assert {x-y for y,x in rows.items()}=={24}
def extrapolate(y, a=0,b=0):
    x1,x2 = rows[141]+a,rows[151]+b
    return x1+(x2-x1)*(y-141)/10
est = (extrapolate(y0)-x0)/pps
print("Fig.8 #2 projected ACK %.3f s | apparent request %.3f Hz" % (est,(y0-132)/pph))
for jitter in [.5,1]:
    times = []
    for u,v,w,a,b in product([-1,1],repeat=5):
        origin=x0+.5*u
        scale=(931+.5*v-origin)/200
        times.append((extrapolate(y0+.5*w,a*jitter,b*jitter)-origin)/scale)
    print("  center jitter ±%.1f px gives %.3f..%.3f s (model sensitivity)" %
          (jitter,min(times),max(times)))
print(f"Constant-slope illustration only, 6 Hz / {est:.3f} s scaled to {dt:.3f} s = {6*dt/est:.3f} Hz")

# Cancellation and confounding, using differences of two one-burst errors.
def steady_difference(thermal_drop, e_req, e_ack):
    return observed - thermal_drop - (e_req-e_ack)
for low,high in [(0,0),(0,6),(-113,119)]:
    diffs=[steady_difference(d,u,v) for d,u,v in product([low,high],[-28,18],[-28,18])]
    print("Assumed thermal difference",low,high,"Hz -> nonthermal model difference",min(diffs),max(diffs),"Hz")
    assert (min(diffs),max(diffs))==(observed-high-46,observed-low+46)
assert (2*10-8)/2 == (2*6+0)/2 == 6
for tau in [60,150]:
    ack = 100*exp(-dt/tau)
    assert 17<=ack<=130
    print(f"Hypothetical tau {tau} s, request 100 Hz, ACK {ack:.3f} Hz, drop {100-ack:.3f} Hz")

rng = Random(15062026)
N = 16384
exceed = 0
for _ in range(N):
    d = rng.uniform(0,6)
    common = rng.uniform(17,130)
    e,f = rng.uniform(-28,18),rng.uniform(-28,18)
    by_burst = (rx[8][3]-common-d-e) - (rx[9][3]-common-f)
    assert 132<=by_burst<=230
    assert isclose(by_burst,steady_difference(d,e,f),abs_tol=1e-10)
    # Construct distinct latent thermal drops with the same adjusted ground datum.
    extra = rng.uniform(0,8)
    assert isclose((2*(d+extra)-2*extra)/2,d,abs_tol=1e-10)
    sample = [rng.random() for _ in range(7)]
    exceed += sample[-1]>max(sample[:-1])
print(f"Seeded controls {N}, next above max of six {exceed/N:.5f}, IID continuous benchmark {1/7:.5f}")
assert abs(exceed/N-1/7)<.015
