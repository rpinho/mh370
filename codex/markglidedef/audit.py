"""Offline conditional-weight audit. Python 3.10+, standard library only."""
import ast
import hashlib
import json
import math
import random
import struct
import zipfile
from pathlib import Path
from statistics import NormalDist

for row in Path("SHA256SUMS").read_text().splitlines():
    h, name = row.split("  ")
    assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == h


def vector(z, name):
    """Read pinned C-order NPY v1 arrays, never unpickle."""
    data = z.read(name + ".npy")
    assert data[:8] == b"\x93NUMPY\x01\x00"
    start = 10 + int.from_bytes(data[8:10], "little")
    hdr = ast.literal_eval(data[10:start].decode("ascii"))
    assert not hdr["fortran_order"]
    fmt = {"<f8":"<d", "<f4":"<f", "<U18":"<72s", "|b1":"<?"}[hdr["descr"]]
    a = [x for x, in struct.iter_unpack(fmt, data[start:])]
    assert len(a) == math.prod(hdr["shape"])
    if fmt == "<72s":
        return [x.decode("utf-32-le").rstrip("\0") for x in a]
    return a


def missed_b(q, a, b):
    return q*b / ((1-q)*a + q*b)


def controls(n=5000):
    rng = random.Random(20261213)
    errors, rejects, injected = [], 0, 0
    for _ in range(n):
        q = rng.uniform(.01,.99)
        rows = [[rng.expovariate(1) for _ in range(8)] for j in range(2)]
        rows = [[v/sum(row) for v in row] for row in rows]
        miss = [rng.uniform(.01,.99) for _ in range(8)]
        a,b = [sum(x*y for x,y in zip(row,miss)) for row in rows]
        truth = sum(q*x*y for x,y in zip(rows[1],miss)) / sum(
            ((1-q)*x + q*y)*z for x,y,z in zip(*rows,miss))
        errors.append(abs(truth - missed_b(q,a,b)))
        assert abs(missed_b(q,a,a)-q)<1e-12
        assert abs(missed_b(1-q,b,a)-(1-truth))<1e-12
        assert (truth>.5)==(q>a/(a+b))
        # Permuting the miss surface usually breaks a cellwise replay.
        shuffled=miss[:]
        rng.shuffle(shuffled)
        if shuffled==miss:
            shuffled.reverse()
        p=[(1-q)*x+q*y for x,y in zip(*rows)]
        def post(m):
            r=[x*y for x,y in zip(p,m)]
            return [x/sum(r) for x in r]
        rejects += max(abs(x-y) for x,y in zip(post(miss),post(shuffled)))>1e-8
        k=rng.randrange(len(miss))
        miss[k]=0.
        injected += post(miss)[k]==0.
    assert max(errors)<1e-12 and rejects==injected==n
    return dict(trials=n, scrambled_rejected=rejects, full_detection_zeroed=injected,
                max_error_under_1e_12=True)


result = dict(controls=controls())
report = json.loads(Path('raw/master_grid_results.json').read_text())
with zipfile.ZipFile("raw/master_grid_2x2nm.npz") as z:
    p, pod, post = [vector(z,n) for n in ("prior_base","pod_total_ind","post_base")]
assert len(p)==len(post)==len(pod)==47300
assert all(0<=v<=1 for row in [p,pod,post] for v in row)
surv=[x*(1-y) for x,y in zip(p,pod)]
s=math.fsum(surv)
err=max(abs(x/s-y) for x,y in zip(surv,post))
assert err<1e-8 and round(1-s/math.fsum(p),4)==report["variant_p_det_totals"]["01_baseline_75A_25B_t3_indPOD"]
result["grid"]=dict(cells=len(p), max_abs_cell_error=round(err,14), p_detected=round(1-s/math.fsum(p),9))
det=report["variant_p_det_totals"]
a,b=1-det["04_fork_100A_0B"],1-det["05_fork_0A_100B"]
result["from_rounded_detection_rates"]=dict(
    B_over_A_miss_ratio=round(b/a,6),
    q_for_B_majority=round(a/(a+b),7),
    B_share_by_q={str(q):round(missed_b(q,a,b),7) for q in (0,.01,.05,.1,.15,.25,.4,.5,1)})
assert abs(100*missed_b(.25,a,b)-report["post_search_fork_split_baseline"]["post_search_fork_b_pct"])<.02
assert missed_b(.1,a,b)<.5<missed_b(.25,a,b)
with zipfile.ZipFile("raw/viable_endpoints.npz") as z:
    cls, chi, searched, lat = [vector(z,n) for n in ("model_class","chi2_red","is_searched","end_lat")]
groups=("class2a_full_glide","class2b_rec_glide")
ids=[i for i,c in enumerate(cls) if c in groups]
assert len(ids)==5729 and all(-36.5<=lat[i]<=-28 for i in ids)
cmin=min(chi[i] for i in ids)
w={i:math.exp(max(-30,-6*(chi[i]-cmin))) for i in ids}
tot=math.fsum(w.values())
by_class={}
for g in groups:
    indices=[i for i in ids if cls[i]==g]
    f=math.fsum(w[i] for i in indices)/tot
    by_class[g]=dict(count=len(indices), marked_searched=sum(searched[i] for i in indices),
                     before_jitter_and_drift=round(f,8), if_class_duplicated=round(2*f/(1+f),8))
    assert 0<by_class[g]["marked_searched"]<len(indices)
result["B_pool"]=by_class
eof=json.loads(Path("raw/eof_energy_bounds.json").read_text())["mc_envelope_model_a_ncep"]
result["A_cross_arc_before_drift"]={}
for scenario, sigma in (("spiral_dive",5.6), ("rat_only_glide",14)):
    d=eof[scenario]["cross_arc"]
    law=NormalDist(d["p50_nm"],sigma)
    result["A_cross_arc_before_drift"][scenario]=dict(
        source_p05_p50_p95_nm=[d[k] for k in ("p05_nm","p50_nm","p95_nm")],
        grid_normal_p05_p50_p95_nm=[round(law.inv_cdf(q),4) for q in (.05,.5,.95)],
        grid_normal_probability_above_source_p95=round(.5*math.erfc((d["p95_nm"]-law.mean)/(sigma*math.sqrt(2))),15))
assert result["A_cross_arc_before_drift"]["rat_only_glide"]["grid_normal_probability_above_source_p95"]<1e-8
print(json.dumps(result,indent=2,sort_keys=True))
