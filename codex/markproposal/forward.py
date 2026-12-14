"""Read standardized cruise residuals while executing upstream RK4."""
from unittest.mock import patch
import numpy as np

import src.engines as eng
from src.physics import NCEPAtmosphere, predict_bto_bfo

engine = eng.VectorizedRK4Engine(NCEPAtmosphere("ncep_r2_20140307_08.npz"))
obs = eng.ARCS_2_TO_7 + [eng.OBS_2314]
DATA = np.array([o.bto_us for o in obs if o.bto_us is not None] +
                [o.bfo_hz for o in obs if o.arc_id != 7])
SIGMA = np.array([o.sigma_bto_us for o in obs if o.bto_us is not None] +
                 [o.sigma_bfo_hz for o in obs if o.arc_id != 7])
LOW = np.array([-3.,89.5,172.,.76,300.])
WIDTH = np.array([8.5,8.,30.,.10,100.])
def forward(x, dt=.025):
    # class0 and 2b execute exactly the same steps to Arc 7.
    pred = []
    def capture(*args, **kwargs):
        result = predict_bto_bfo(*args, **kwargs)
        pred.append(result)
        return result
    with patch.object(eng, 'predict_bto_bfo', capture):
        r = engine.evaluate_batch('class0_ghost', LOW + WIDTH*x, dt_hr=dt)
    values = np.stack([p[0] for o,p in zip(obs,pred) if o.bto_us is not None] +
                      [p[1] for o,p in zip(obs,pred) if o.arc_id != 7], axis=1)
    resid = (values-DATA)/SIGMA
    np.testing.assert_allclose(np.square(resid).sum(1), r['chi2_total'], rtol=1e-12)
    return values, r
