from pathlib import Path
from PIL import Image
import re
root=Path("assets/media")
thumbdir=root/"thumbs"
thumbdir.mkdir(exist_ok=True)
page=Path("certificates.html")
html=page.read_text(encoding="utf-8")
total_original=total_preview=0
for original in sorted(root.glob("*.png")):
    with Image.open(original) as src:
        src.load()
        im=src.convert("RGB")
        im.thumbnail((620,880), Image.Resampling.LANCZOS)
        thumbnail=thumbdir/(original.stem+".webp")
        im.save(thumbnail,"WEBP",quality=86,method=6)
        total_original+=original.stat().st_size
        total_preview+=thumbnail.stat().st_size
        html=html.replace(f'<img src="{original.as_posix()}"',f'<img src="{thumbnail.as_posix()}" width="{im.width}" height="{im.height}"')
        print(original.name, "->", thumbnail.stat().st_size, "bytes")
html=html.replace('<meta property="og:image" content="assets/media/gmp-expert.png" />','<meta property="og:image" content="https://processquill.github.io/assets/media/thumbs/gmp-expert.webp" />')
if html.count('src="assets/media/thumbs/')!=9:
    raise RuntimeError("Expected nine thumbnails")
page.write_text(html,encoding="utf-8")
print(f"Gallery image payload: {total_original} -> {total_preview} bytes; full-size original links unchanged.")
