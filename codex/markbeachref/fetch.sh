#!/bin/sh
set -eu
base=https://erddap.aoml.noaa.gov/gdp/erddap/tabledap/drifter_6hour_qc
curl -LsfS --max-time 30 "$base.das" -o ../attributes.das
curl -LsfS --max-time 240 "$base.csvp?ID,end_date,end_lat,end_lon,typedeath&time%3E=2005-01-01T00:00:00Z&latitude%3E=-42&latitude%3C=-18&longitude%3E=81&longitude%3C=109&distinct()" -o ../ends.csv
wc -l ../ends.csv
head ../ends.csv
curl -LsfS --max-time 90 "$base.csvp?ID,time,latitude,longitude,drogue_lost_date,typedeath&time%3E=2014-01-22T00:00:00Z&time%3C=2014-04-22T00:00:00Z&latitude%3E=-42&latitude%3C=-30&longitude%3E=81&longitude%3C=100" -o ../event6.csv
