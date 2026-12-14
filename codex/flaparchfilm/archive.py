from fetch import *
historic='http://www.marine.csiro.au/%7Egriffin/MH370/fieldwork/'
url={'index2021':'https://web.archive.org/web/20211129020943id_/'+historic,'allcdx':'https://web.archive.org/cdx/search/cdx?url=www.marine.csiro.au/~griffin/MH370/fieldwork&matchType=prefix&output=json','arcau':'https://webarchive.nla.gov.au/awa/20190410111212/'+historic,'index2021alt':'https://web.archive.org/web/20211129020943/'+historic,'urlroot':'https://web.archive.org/cdx/search/cdx?url=www.marine.csiro.au/~griffin/MH370/*&output=json&filter=mimetype:video/.*&collapse=urlkey'}
if __name__=='__main__':run(url)
