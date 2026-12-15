from fetch import *
def src(year,v):
 return root+f'BRAN{year}/daily/ocean_{v}_2014_03.nc'
axes='.ascii?Time,average_T1,average_T2,st_ocean[0:1:3],st_edges_ocean[0:1:3],xu_ocean[0:300:3500],yu_ocean[0:100:1499]'
if __name__=='__main__':
 batch({'axes':src('2020','u')+axes,'v.das':src('2020','v')+'.das','b23.dds':src('2023','u')+'.dds','b23.das':src('2023','u')+'.das','b23.axes':src('2023','u')+axes, 'license.txt':base+'fileServer/gb6/BRAN/BRAN2020/license.txt'})
