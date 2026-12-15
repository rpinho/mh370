from test import *
# Each .dods includes time, latitude and longitude plus one packed surface variable. 0.1 degree grid.
sl='[6:1:23][0:1:0][349:1:449][869:1:1009]'
queries={f'{year}_{v}.dods':src(year,v)+'.dods?'+v+sl for year in [2020,2023] for v in ['u','v']}
queries['b23v.das']=src(2023,'v')+'.das'
queries['license23.txt']=base+'fileServer/gb6/BRAN/BRAN2023/license.txt'
if __name__=='__main__':batch(queries)
