# Tạo bản .webp cho ảnh .jpg trong assets/img. Chạy: python3 _nguon/webp.py . (cần: pip install pillow)
import sys, pathlib
from PIL import Image
d = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent) / "assets/img"
for f in sorted(d.glob("*.jpg")):
    if f.stem in ("og-image", "chia-se-bac-si"):
        continue
    im = Image.open(f).convert("RGB")
    if max(im.size) > 1400:
        im.thumbnail((1400, 1400))
    out = f.with_suffix(".webp"); im.save(out, "WEBP", quality=78, method=6)
    print(f.name, f.stat().st_size // 1024, "->", out.stat().st_size // 1024, "KB")
im = Image.open(d / "bac-si-2.jpg").convert("RGB")
w, h = im.size; s = min(w, h); im = im.crop((0, 0, s, s)).resize((88, 88), Image.LANCZOS)
im.save(d / "bac-si-2-nho.webp", "WEBP", quality=80); print("avatar", (d / "bac-si-2-nho.webp").stat().st_size, "B")
