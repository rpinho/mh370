import sys,pypdf
def get(file):
 p=pypdf.PdfReader(file).pages[28]
 stack=[];mat=(1,0,0,1,0,0);cur=[];color=None
 for vals,op in p.get_contents().operations:
  if op==b'q':stack.append(mat)
  if op==b'Q':mat=stack.pop()
  a,b,c,d,e,f=mat
  if op==b'cm':
   h,i,j,k,l,m=map(float,vals)
   mat=a*h+c*i,b*h+d*i,a*j+c*k,b*j+d*k,a*l+c*m+e,b*l+d*m+f
  if op==b'SCN':color=list(vals)
  if op in (b'l',b'm'):
   x,y=map(float,vals);cur.append((a*x+c*y+e,b*x+d*y+f))
  if op==b'S':
   if cur:yield cur,color
   cur=[]
  if op==b'n':cur=[]
if __name__=='__main__':
 for i,(s,c) in enumerate(get(sys.argv[1])):
  x,y=zip(*s)
  if len(s)>8 or (max(x)-min(x)>300 or max(y)-min(y)>112)and min(y)<560:print(i,len(s),c,*(round(i,3)for i in [min(x),max(x),min(y),max(y)]))
