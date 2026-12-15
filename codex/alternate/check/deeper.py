from subset import *
slice15='[6:1:17][2:1:3][389:1:469][949:1:1029]'
deep={f'{year}_{v}_15.dods':src(year,v)+'.dods?'+v+slice15 for year in [2020,2023] for v in ['u','v']}
spot={f'{year}_{v}.ascii':src(year,v)+'.ascii?'+v+'[7:1:8][0:1:0][393:1:394][921:1:922]' for year in [2020,2023] for v in ['u','v']}
if __name__=='__main__':batch(dict(**deep,**spot))
