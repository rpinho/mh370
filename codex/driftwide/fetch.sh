set -eu
curl --http1.1 --retry 2 --connect-timeout 12 --max-time 160 --compressed -fsSL 'https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc.csv?ID,time,latitude,longitude,drogue_lost_date,typedeath&time%3E=1990-01-01T00:00:00Z&time%3C=2024-12-31T18:00:00Z&latitude%3E=-41&latitude%3C=-36&longitude%3E=85&longitude%3C=91' -o ../wide.tmp
mv ../wide.tmp ../wide.csv
xz -c ../wide.csv > wide.csv.xz
