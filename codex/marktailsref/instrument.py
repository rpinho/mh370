"""Copy Model A within this private checkout. Only extend terminal reporting."""
from pathlib import Path
src=Path('src/model_a_3dof.py').read_text()
start='    energy_residual_rel: float'
end='        energy_residual_rel=energy_res,'
assert src.count(start)==src.count(end)==1
src=src.replace(start,'''    x_end: float
    y_end: float
    h_end: float
    chi_end: float
    gamma_end: float
''' +start).replace(end,'''        x_end=state[0],
        y_end=state[1],
        h_end=state[2],
        chi_end=state[5],
        gamma_end=state[4],
''' +end)
Path('src/tracked.py').write_text(src)
