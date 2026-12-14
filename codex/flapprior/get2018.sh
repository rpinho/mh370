set -eu
base='https://upwell.pfeg.noaa.gov/erddap/griddap/erdMPOC8day'
curl -fgsSL --retry 2 --max-time 90 "$base.nc?poc[(2003-01-05):1:(2022-06-14)][(-37.02083):1:(-38.97917)][(89.02083):1:(93.97917)]" -o ../raw/early.nc
