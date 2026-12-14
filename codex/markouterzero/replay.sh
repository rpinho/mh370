#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PROJ_NETWORK=OFF PYTHONDONTWRITEBYTECODE=1
GEO=${GEO:-<local>/agy_swarm_1213/mh370_armada_residual_map/.venv/bin/python}
shasum -a 256 -c INPUTS
"$GEO" -c 'import sys,numpy,rasterio,scipy,pyproj,PIL; print(sys.version,numpy.__version__,rasterio.__version__,scipy.__version__,pyproj.__version__,PIL.__version__)'
for script in archive tests census topology analyze controls; do
    "$GEO" "$script.py"
done
shasum -a 256 -c OUTPUTS
