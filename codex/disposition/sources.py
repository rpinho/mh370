import concurrent.futures, subprocess,pathlib,hashlib
urls={
'2017c.pdf':'https://libraryonline.erau.edu/online-full-text/ntsb/miscellaneous-reports/Operational-Search-for-MH370-3-October-2017.pdf',
'GP.pdf':'https://mh370.radiantphysics.com/wp-content/uploads/2023/10/Contact-Investigation-Report-GP-merged.pdf',
'Iannello.html':'https://mh370.radiantphysics.com/2023/',
'2025.html':'https://mh370.radiantphysics.com/2025/03/09/is-armada-7806-returning-to-the-mh370-debris-field/',
'2026.html':'https://mh370.radiantphysics.com/2026/01/01/the-search-for-mh370-continues-into-2026/',
'2022.pdf':'https://www.atsb.gov.au/sites/default/files/2024-02/mh370-data-review-2022-final-report-v2.pdf',
'2022b.pdf':'https://www.atsb.gov.au/sites/default/files/media/5781197/mh370-data-review-2022-final-report-v2.pdf',
'2017.pdf':'https://www.atsb.gov.au/sites/default/files/media/5773565/operational-search-for-mh370_final_3oct2017.pdf',
'2017b.pdf':'https://www.atsb.gov.au/media/5773565/operational-search-for-mh370_final_3oct2017.pdf',
'2018.pdf':'https://www.mot.gov.my/en/MH370%20Investigation%20Report/01-Report/MH370SafetyInvestigationReport.pdf',
'class.html':'https://www.atsb.gov.au/publications/educational-fact-sheet/2022/aviation/mh370-sonar-contacts',
}
def task(p):
 if pathlib.Path(p).exists():return
 r=subprocess.run(['curl','-sSL','--max-time','45','--max-filesize','100000000','-w','%{response_code} %{size_download}','-o',p+'.temp',urls[p]],capture_output=True)
 print(p,r.stdout.decode(),r.stderr.decode()[:100],flush=True)
 if r.returncode==0 and r.stdout.startswith(b'2') and (not p.endswith('.pdf') or pathlib.Path(p+'.temp').read_bytes()[:4]==b'%PDF'):pathlib.Path(p+'.temp').rename(p)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(4) as ex:list(ex.map(task,urls))
