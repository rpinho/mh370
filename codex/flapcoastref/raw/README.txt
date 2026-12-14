June 18, 2024, Shane Elipot

Addition of NCEI file for version 2.01, so that we now have

ncei/gdp_v2.00.nc  : File for version 2.00 officially distributed by NOAA (NCEI Accession 0248584 v1.1).
ncei/gdp_hourly.nc : File for version 2.01 officially distributed by NOAA (NCEI Accession 0248584 v2.2).

April 3, 2024, Shane Elipot

Addition of a zarr archive for the 6-hourly dataset

experimental/gdp6h_ragged_sep23.zarr

September 26, 2023, Shane Elipot

Addition of files for version 2.01 of the dataset. This new version adds new position, velocity, and SST-related variable estimates to previous version 2.00. Full release notes can be found at https://www.aoml.noaa.gov/phod/gdp/hourly_data.php.

New files:

latest/gdp-v2.01.nc
latest/gdp-v2.01.parquet
latest/gdp-v2.01.zarr/

December 14, 2022, Shane Elipot

README.txt               : this file
ncei/gdp_v2.00.nc        : this is the NetCDF file that is officially currently distributed by NOAA NCEI with doi:10.25921/x46c-3620. See https://doi.org/10.25921/x46c-3620.

latest/gdp_v2.00.nc        : this is the same as above but with corrections and additional metadata since the original submission of the dataset to NCEI. We recommend to use this file or its other formats below.
latest/gdp_v2.00.parquet   : same but as a parquet file (https://parquet.apache.org/docs/)
latest/gdp_v2.00.zarr/     : same but as a zarr store (https://zarr.readthedocs.io/en/stable/)

Questions about the dataset can be directed to selipot@miami.edu and Rick.Lumpkin@noaa.gov
