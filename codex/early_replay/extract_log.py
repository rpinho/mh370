"""Optional independent extraction of relevant rows from the public Malaysian log."""
import re,datetime as dt,hashlib,subprocess
from early import save
from pathlib import Path
url='https://www.mot.gov.my/en/Laporan%20MH%20370/MH370%20Data%20Communication%20Logs.pdf'
def extract():
    import pymupdf
    pdf=Path('../log.pdf')
    if not pdf.exists():
        subprocess.run(['curl','--http1.1','-fsSL','--max-filesize','9000000','--max-time','120',url,'-o',str(pdf)],check=True)
    assert hashlib.sha256(pdf.read_bytes()).hexdigest()=='f6450fa13ae0da776f5fa7ba225acd7daf6f311f136f0f7207c3d4efe4fb8f9b'
    data=[]
    for j,page in enumerate(pymupdf.open(pdf)):
        chunks=re.split(r'7/03/2014 (\d+:\d+:\d+\.\d+)\n',page.get_text())
        for t,part in zip(chunks[1::2],chunks[2::2]):
            m=re.match(r'IOR-([TR](?:1200|600))[^\n]*\n.*?([0-9]{2,3})\n([0-9]{4,5})\n',part,re.S)
            if m:
                data.append(dict(page=j+1,t=t,ch=m[1],bfo=int(m[2]),bto=int(m[3]),continue_flag=int('Subsequent Signalling Unit' in part)))
    d=[q for q in data if '18:25'<=q['t']<='18:29']
    save('early_log',d)
    save('tarmac',[q for q in data if '16:00'<=q['t']<'16:30' and q['ch'] in ('R1200','T1200')])
    print(len(data),len(d))
if __name__=='__main__':extract()
