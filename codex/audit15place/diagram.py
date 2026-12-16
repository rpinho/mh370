import csv,math
rows=[{k:float(v)for k,v in r.items()}for r in csv.DictReader(open('best.csv'))]
blue='#19456c';teal='#057467';dim='#526479';gray='#d1dae3'
s=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 600" width="1080" height="600"><title>Eight of 24 nearby points also pass</title><rect width="1080" height="600" rx="15" fill="#fbfcfe"/>']
def label(x,y,t,n=16,c=dim,w=400,anchor='start'):
 s.append(f'<text x="{x}" y="{y}" font-size="{n}" fill="{c}" font-weight="{w}" font-family="Helvetica Neue,Arial,sans-serif" text-anchor="{anchor}">{t}</text>')
def circle(x,y,r,c,b='none',stroke=1):
 s.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" fill="{c}" stroke="{b}" stroke-width="{stroke}"/>')
label(42,40,'MH370    /    STUDY 15    /    PRIVATE MODEL CHECK',14,teal,700)
label(42,84,'Eight nearby points fit at least as well as the reported light',31,blue,700)
x,y=271,325
for rad in [46.5,93,186]:circle(x,y,rad,'none',gray,1.3)
for a in range(0,360,45):
 u,v=math.sin(math.radians(a)),-math.cos(math.radians(a))
 s.append(f'<path d="M{x} {y} l{186*u} {186*v}" stroke="{gray}"/>')
 label(x+214*u,y+213*v+5,['N','NE','E','SE','S','SW','W','NW'][a//45],14,dim,600,'middle')
for q in rows:
 a=math.radians(q['angle']);r=62*q['km'];ok=q['tight_us']<=30
 xx=x+r*math.sin(a);yy=y-r*math.cos(a)
 if r:circle(xx,yy,10,teal if ok else '#fbfcfe',teal if ok else '#91a0ae',2)
 else:s.append(f'<rect x="{x-10}" y="{y-10}" width="20" height="20" fill="{blue}" transform="rotate(45 {x} {y})"/>')
label(549,157,'Satellite timing error after refitting',23,blue,700)
label(549,194,'Distance',16,dim,600);label(746,194,'Passed',16,dim,600);label(890,194,'Lowest RMS',16,dim,600)
for i,r in enumerate([0,.75,1.5,3]):
 sub=[q['tight_us']for q in rows if q['km']==r];tot=sum(v<=30 for v in sub)
 yy=233+43*i
 label(549,yy,'Reported light' if r==0 else f'{r:g} km',19,blue,500)
 label(746,yy,f'{tot} of {len(sub)}',19,teal if r else blue,600)
 label(890,yy,f'{min(sub):.3f} µs',19,blue)
s.append('<path d="M549 206 H1028 M549 386 H1028" stroke="#d1dae3"/>')
label(549,423,'Each fit used the same timing adjustments.',17,dim)
label(549,449,'The cutoff was 30 µs. At 31 µs, 15 of the',17,dim)
label(549,475,'24 nearby points passed.',17,dim)
circle(561,516,8,teal);label(580,521,'Passed',15);circle(670,516,8,'white','#91a0ae',2);label(690,521,'Missed cutoff',15)
s.append('<rect x="823" y="509" width="14" height="14" fill="#19456c" transform="rotate(45 830 516)"/>')
label(849,521,'Reported light',15)
label(42,576,'Displacements are relative to the light at 18:55:37 UTC. These points test the model and do not represent additional sightings.',15,dim)
open('controls.svg','w').write(''.join(s)+'</svg>')
