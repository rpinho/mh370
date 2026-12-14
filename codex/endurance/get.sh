set -eu
for product in ncep.reanalysis ncep.reanalysis2; do
 url="https://psl.noaa.gov/thredds/dodsC/Datasets/$product/pressure/air.2014.nc.ascii?air[262:1:264][6:1:9][32:1:35][37:1:43]"
 curl --http1.1 -gfsSL --retry 2 --max-time 45 --max-filesize 30000 "$url" -o "$product.txt" &
done
wait
