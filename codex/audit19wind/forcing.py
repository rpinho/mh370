"""Read the five consecutive time blocks and the common axes."""
import numpy as np

def load():
    with np.load("wind.npz") as data:
        fields = dict(data)
    blocks = []
    for i in range(5):
        with np.load(f"ocean{i}.npz") as data:
            blocks.append(data["ocean"])
    fields["ocean"] = np.concatenate(blocks)
    assert fields["ocean"].shape == (117,341,621,2)
    return fields
