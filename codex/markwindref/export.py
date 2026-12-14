import csv

import numpy as np
from scipy.special import softmax

from probe import items, lat, ref


def summarize(ll):
    return {
        "B": softmax(ll.sum(0)),
        "B_no_flaperon": softmax(ll[1:].sum(0)),
        "B_no_C1": softmax(ll[2:].sum(0)),
    }


def export(ll, cols=None):
    data = {
        "lat": lat,
        **summarize(ll),
        "A": np.asarray(ref["model_a_preregistered"]["combined_posterior"]),
    }
    for item, x in zip(items, ll):
        data["B_" + item.item_id] = softmax(x)
    if cols:
        data.update(cols)
    with open("nodes.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(data.keys())
        writer.writerows(zip(*data.values()))
    for k, p in summarize(ll).items():
        print(k, p @ lat, np.sqrt(p @ ((lat - p @ lat) ** 2)), lat[p.argmax()])
