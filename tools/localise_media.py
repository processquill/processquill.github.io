"""One-time migration of the existing public, redacted website media.
Download only the exact existing image URLs. Never retrieve original/unredacted credentials.
"""
from pathlib import Path
from urllib.request import Request, urlopen
from concurrent.futures import ThreadPoolExecutor
import re
import hashlib
import struct
import subprocess

root = Path.cwd()
sources = {
    "d98a9eef-5d73-4062-8ac5-908bcfec6606.jpeg": "portrait",
    "ca0b64f3-4438-4fe7-9f67-7c35b6fcbdd7.png": "gmp-expert",
    "4854e464-d28b-4d01-bfd5-36ebea64cfff.png": "quality-manager-auditor",
    "a3da663a-a770-44f6-8e11-278723953b5a.png": "pharmaceutical-qa-specialist",
    "8db03b70-4399-4217-8827-b58849fa176b.png": "internal-auditor",
    "daadd2a0-4a67-42de-b6bf-6e067a5dd190.png": "konstanz-gmp",
    "7d8e826f-c82a-454a-8448-83f0853f292a.png": "apv-project-management",
    "8a25078b-9093-421c-b832-a15038557dd3.png": "pharmaceutical-companies-foundation",
    "0a90b2be-3aa8-450c-9401-fa87f497a5bd.png": "pharmaceutical-qa-training",
    "a3669ade-6559-4c7f-81b1-d45e8d25b80b.png": "pharmaceutical-foundation-training",
}
base="https://gcdn.picsart.com/editing-temp/"
limit=10*1024*1024
def inspect(data):
    if data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16]==b"IHDR":
        w,h=struct.unpack(">II",data[16:24])
        if not data.endswith(b"IEND\xaeB\x60\x82"): raise ValueError("Incomplete PNG")
        return "png",w,h
    if data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9"):
        i=2
        while i<len(data)-9:
            if data[i]!=255: raise ValueError("JPEG segment malformed")
            while i<len(data) and data[i]==255: i+=1
            marker=data[i];i+=1
            if marker in (0xD8,0xD9):continue
            if marker in (0xC0,0xC1,0xC2,0xC3,0xC5,0xC6,0xC7,0xC9,0xCA,0xCB,0xCD,0xCE,0xCF):
                h,w=struct.unpack(">HH",data[i+3:i+7])
                return "jpg",w,h
            if marker==0xDA: break
            length=int.from_bytes(data[i:i+2],"big")
            if length<2: raise ValueError("JPEG segment length")
            i+=length
    raise ValueError("Unsupported or incomplete image")
def get(item):
    filename,name=item
    url=base+filename
    try:
        req=Request(url,headers={"User-Agent":"Mozilla/5.0 (ProcessQuill portfolio media migration)","Accept":"image/png,image/jpeg,image/*"})
        with urlopen(req,timeout=15) as response:
            if not response.geturl().startswith("https://gcdn.picsart.com/"):
                raise ValueError("Unexpected redirect")
            data=response.read(limit+1)
        if not 1024<len(data)<=limit: raise ValueError("Unexpected size")
        ext,w,h=inspect(data)
        if min(w,h)<200 or max(w,h)>12000: raise ValueError("Unexpected dimensions")
        path="assets/media/"+name+"."+ext
        return url,path,data,w,h
    except Exception as exc:
        print(name+": unavailable ("+str(exc)+")")
        return None
with ThreadPoolExecutor(max_workers=4) as pool:
    results=list(pool.map(get,sources.items()))
valid=[r for r in results if r]
if not valid:
    print("No media migrated; existing links and graceful fallbacks retained.")
    raise SystemExit(0)
files=["index.html","certificates.html","privacy.html"]
content={name:(root/name).read_text(encoding="utf-8") for name in files}
for url,path,data,w,h in valid:
    dest=root/path
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    for name in files:
        if name!="privacy.html": content[name]=content[name].replace(url,path)
    print(f"Copied {path}: {w}x{h}, {len(data)} bytes, SHA256 {hashlib.sha256(data).hexdigest()[:16]}")
if len(valid)==len(sources):
    content["privacy.html"]=re.sub(r"<h2>External image delivery</h2><p>.*?</p>", "<h2>Website media</h2><p>Profile and redacted certificate images are hosted with the portfolio on GitHub Pages. No third-party image service is needed to view them.</p>",content["privacy.html"],flags=re.S)
else:
    content["privacy.html"]=content["privacy.html"].replace("some images are presently delivered", "remaining images may be delivered")
for name in files:
    (root/name).write_text(content[name],encoding="utf-8")
print(f"Localised {len(valid)} of {len(sources)} existing media files.")
