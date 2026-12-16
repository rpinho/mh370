"""Check independent own-arc controls in the referee trial table."""
import csv
with open("referee_trials.csv", newline="") as f:
    trials = list(csv.DictReader(f))
for tag, hits in [("A_islands_pubarc",21),("E_all14",120)]:
    row, = [r for r in trials if r["tag"] == tag and r["positions"] == "rand"
            and r["amp"] == "5" and r["dur"] == "5.0" and r["search"] == "coarse_pub"
            and r["jitter"] == "0.0" and r["arc"] == "pub" and r["scramble"] == "0"]
    print(tag, row["hits"], row["n"])
    assert int(row["hits"]) == hits and int(row["n"]) == 120
