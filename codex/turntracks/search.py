from final_fetch import *
u={f'Au{n}':urls3['Aust1']+f'&start={n}' for n in [100,200,300]}
u.update(csw2=urls3['csw'].replace('%25MH370%25','*MH370*'),csw3=urls3['csw'].replace('AnyText%20LIKE%20%27%25MH370%25%27','AnyText%20LIKE%20%27MH370%27'))
if __name__=='__main__':run(u)
