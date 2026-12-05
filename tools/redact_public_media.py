"""Flatten privacy redactions into the existing public certificate pixels.
Coordinates refer to the reviewed gallery thumbnails; scaled to source pixels.
No original or unredacted input is uploaded by this script.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps
import subprocess, re, json, math, hashlib
root=Path("assets/media")
# Cover already-blurred personal fields, individual certificate references,
# verification codes/URLs/QRs, and exam scores. Keep the public name and course details.
masks={
 "gmp-expert": (620,876,[(195,215,432,240),(413,643,567,666)]),
 "quality-manager-auditor": (620,876,[(78,257,280,279),(78,682,194,705)]),
 "pharmaceutical-qa-specialist": (620,876,[(208,407,414,433),(219,611,409,634),(502,803,556,861)]),
 "internal-auditor": (620,876,[(137,263,354,284),(284,573,481,596)]),
 "konstanz-gmp": (620,876,[(185,408,437,452),(220,526,414,580),(149,582,474,623)]),
 "apv-project-management": (608,880,[(287,262,446,301)]),
 "pharmaceutical-companies-foundation": (620,876,[(194,406,433,434),(224,590,400,613),(500,803,555,861)]),
 "pharmaceutical-qa-training": (620,876,[(211,245,420,266),(350,355,488,380),(512,584,555,635),(499,803,555,861)]),
 "pharmaceutical-foundation-training": (620,876,[(211,245,420,266),(344,355,489,380),(512,584,555,635),(499,803,555,861)]),
}
for name,(tw,th,rects) in masks.items():
 p=root/(name+".png")
 with Image.open(p) as original:
  im=ImageOps.exif_transpose(original).convert("RGB")
 # A fresh RGB buffer discards all inherited EXIF, XMP, text and alpha data.
 clean=Image.new("RGB", im.size);clean.paste(im)
 d=ImageDraw.Draw(clean)
 w,h=clean.size
 coords=[]
 for x0,y0,x1,y1 in rects:
  box=(max(0,math.floor(x0*w/tw)),max(0,math.floor(y0*h/th)),min(w-1,math.ceil(x1*w/tw)),min(h-1,math.ceil(y1*h/th)))
  d.rectangle(box,fill=(38,40,36));coords.append(box)
 clean.save(p,"PNG",optimize=True)
 with Image.open(p) as check:
  check.load()
  assert not check.info, f"Unexpected metadata: {name}"
  for box in coords:
   assert check.crop((box[0],box[1],box[2]+1,box[3]+1)).getextrema()==((38,38),(40,40),(36,36)),name
 thumb=clean.copy();thumb.thumbnail((620,880),Image.Resampling.LANCZOS)
 thumb.save(root/"thumbs"/(name+".webp"),"WEBP",quality=86,method=6)
 print("REDACTED",name,"regions",len(coords),"source",str(clean.size),"thumbnail",str(thumb.size))
# Strip portrait metadata without modifying its visible content; intended public portrait.
for p in [root/"portrait.jpg"]:
 if p.exists():
  with Image.open(p) as original:
   im=ImageOps.exif_transpose(original).convert("RGB")
  clean=Image.new("RGB",im.size);clean.paste(im)
  clean.save(p,"JPEG",quality=94,optimize=True)
  with Image.open(p) as check:
   assert not check.getexif()
  print("PORTRAIT_METADATA_STRIPPED",p.name)
# The unused legacy portrait is a truncated file; remove it from the current tree.
legacy=Path("assets/ramesh-gupta.jpg")
if legacy.exists():
 legacy.unlink()
 print("REMOVED_UNUSED_TRUNCATED_LEGACY_PORTRAIT")
# Inventory unique historical raster/PDF blobs across fetched branches and tags.
# Never print actual private values, and do not rewrite the history.
current=set(subprocess.check_output(["git","ls-tree","-r","HEAD"],text=True).splitlines())
current_shas={line.split()[2] for line in current if re.search(r"\.(?:png|jpe?g|webp|gif|tiff?|bmp|pdf)$",line,re.I)}
objects=subprocess.check_output(["git","rev-list","--objects","--all"],text=True).splitlines()
media={}
for line in objects:
 sha,sep,path=line.partition(" ")
 if sep and re.search(r"\.(?:png|jpe?g|webp|gif|tiff?|bmp|pdf)$",path,re.I):
  media[sha]=path
historical={sha:p for sha,p in media.items() if sha not in current_shas}
print("HISTORY_SUMMARY",json.dumps({"reachable_media_versions":len(media),"current_media_versions":len(current_shas),"older_media_versions":len(historical),"older_raster_versions":sum(not p.lower().endswith(".pdf") for p in historical.values()),"older_pdf_versions":sum(p.lower().endswith(".pdf") for p in historical.values())}))
for sha,p in sorted(historical.items(),key=lambda x:x[1]):
 # Report path categories only, not personally identifying filenames.
 category="certificate/media" if "cert" in p.lower() or "media" in p.lower() else ("sample PDF" if p.startswith("samples/") else "other image/document")
 print("HISTORY_VERSION",category,sha)
