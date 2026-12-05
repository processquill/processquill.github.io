from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, urljoin, urldefrag, quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from concurrent.futures import ThreadPoolExecutor
import hashlib, re, sys, json
ROOT=Path.cwd()
BASE="https://processquill.github.io/"
class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.refs=[]
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self, tag, attrs):
        self.refs.extend(v for k,v in attrs if k in ("href","src") and v)
    handle_startendtag=handle_starttag
pages=sorted(p for p in ROOT.glob("*.html") if not p.name.startswith("google"))
pdfs=sorted((ROOT/"samples").glob("*.pdf"))
files=set(pages+pdfs+[ROOT/"styles.css",ROOT/"script.js",ROOT/"sitemap.xml",ROOT/"robots.txt"])
external=set()
for p in pages:
    for ref in Page(p).refs:
        u=urlsplit(urldefrag(ref)[0])
        if u.scheme in ("http","https") or u.netloc:
            if u.netloc!="processquill.github.io":
                external.add(urldefrag(urljoin(BASE,ref))[0])
                continue
        elif u.scheme:
            continue
        if not u.path: continue
        f=ROOT/u.path.lstrip("/")
        if f.is_dir(): f=f/"index.html"
        if f.is_file(): files.add(f)
files={p for p in files if p.is_file()}
files.remove(ROOT/"404.html") if ROOT/"404.html" in files else None
def check_local(p):
    rel=p.relative_to(ROOT).as_posix()
    url=urljoin(BASE,quote(rel))
    try:
        req=Request(url,headers={"User-Agent":"Mozilla/5.0 (ProcessQuill deployment verification)","Cache-Control":"no-cache"})
        with urlopen(req,timeout=12) as res:
            data=res.read(16*1024*1024)
            status=res.status
            ct=res.headers.get("Content-Type","")
        same=hashlib.sha256(data).digest()==hashlib.sha256(p.read_bytes()).digest()
        if p.suffix==".pdf" and (not same or not data.startswith(b"%PDF-")):
            return rel,status,False,"PDF mismatch"
        if not same:
            return rel,status,False,"Published bytes differ"
        return rel,status,status==200,"OK"
    except Exception as e:
        return rel,0,False,str(e)
def check_external(url):
    try:
        req=Request(url,headers={"User-Agent":"Mozilla/5.0","Accept":"text/html,application/pdf,*/*"})
        with urlopen(req,timeout=12) as res:
            res.read(512)
            return url,res.status,res.geturl()
    except HTTPError as e:
        return url,e.code,str(e)
    except Exception as e:
        return url,0,str(e)
with ThreadPoolExecutor(max_workers=8) as pool:
    results=list(pool.map(check_local,sorted(files)))
    ext=list(pool.map(check_external,sorted(external)))
for r in results:
    if not r[2]: print("LOCAL ISSUE",json.dumps(r))
for r in ext: print("EXTERNAL",json.dumps(r))
print("LIVE SUMMARY",json.dumps({"total":len(results),"passed":sum(r[2] for r in results),"pdfs":sum(r[2] and r[0].endswith(".pdf") for r in results),"external_total":len(ext),"external_success":sum(200<=r[1]<400 for r in ext)}))
sys.exit(any(not r[2] for r in results))
