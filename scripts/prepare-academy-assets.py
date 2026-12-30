"""Download replaceable photography/fonts and create local sketch variants."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import io
import json
import re
import time
import urllib.request
from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "assets/images/academy"
FONTS = ROOT / "assets/fonts"
IMAGES.mkdir(parents=True, exist_ok=True)

PHOTOS = {
    "studio": ("photo-1516321318423-f06f85e504b3", "Collaborative work at a laptop"),
    "python": ("photo-1498050108023-c5249f4df085", "Laptop and programming workspace"),
    "analytics": ("photo-1454165804606-c3d57bc86b40", "Hands working with printed business charts"),
    "science": ("photo-1434030216411-0b793f4b4173", "Notebook and hands studying"),
    "machine-learning": ("photo-1485827404703-89b55fcc595e", "Robotics and technology"),
}
CARD_PHOTOS = json.loads((ROOT / "scripts/academy-images.json").read_text(encoding="utf-8"))["cards"]


def download_photo(item):
    name, (photo, description) = item
    url = f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1800&q=85"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=45) as response:
        image = Image.open(io.BytesIO(response.read())).convert("RGB")
    image = ImageEnhance.Color(image).enhance(.7)
    image.save(IMAGES / f"{name}.webp", quality=84)
    # Pencil edges on the theme's exact paper color, generated from the photo.
    make_sketch(image, name)
    return {"name": name, "url": url, "description": description,
            "source": "Unsplash photo CDN; replaceable stock photography, not AI-generated"}


def download_card(item):
    """3:2 editorial card cover for one learning path, experience or case study."""
    name, info = item
    photo, description = info["photo"], info["description"]
    target = IMAGES / f"{name}.webp"
    url = f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1200&h=800&q=82"
    if not target.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        last = None
        for attempt in range(4):
            try:
                with urllib.request.urlopen(request, timeout=45) as response:
                    image = Image.open(io.BytesIO(response.read())).convert("RGB")
                break
            except Exception as error:  # transient Unsplash throttling returns 404/429/503
                last = error
                time.sleep(1.5 * (attempt + 1))
        else:
            raise last
        image = ImageEnhance.Color(image).enhance(.78)
        image.save(target, quality=82)
    return {"name": name, "url": url, "description": description,
            "source": "Unsplash photo CDN; replaceable stock photography, not AI-generated"}


def make_sketch(image, name):
    gray = ImageOps.grayscale(image)
    edges = gray.filter(ImageFilter.FIND_EDGES).point(lambda x: min(255,x*5))
    edges = ImageOps.invert(edges)
    # Engraving-like pencil hatching follows the photo's shadows.
    hatch = Image.new("L", image.size, 255)
    draw = ImageDraw.Draw(hatch)
    for x in range(-image.height,image.width,7):
        draw.line((x,0,x+image.height,image.height),fill=85,width=2)
    shadows = gray.point(lambda x: min(255,max(0,(150-x)*3)))
    shaded = Image.composite(hatch,Image.new("L",image.size,255),shadows)
    sketch = ImageOps.colorize(ImageChops.darker(edges,shaded), "#3f3c32", "#f4f1ea")
    sketch.save(IMAGES / f"{name}-sketch.webp", quality=84)


def fonts():
    url = "https://fonts.googleapis.com/css2?family=Young+Serif&family=Inter:wght@400;500;600;700&family=Fragment+Mono&display=swap"
    css = urllib.request.urlopen(url, timeout=30).read().decode()
    mapping = {"Young Serif": "young-serif", "Inter": "inter", "Fragment Mono": "fragment-mono"}
    rules = []
    for block in css.split("@font-face"):
        family = re.search(r"font-family:\s*'([^']+)'", block)
        weight = re.search(r"font-weight:\s*(\d+)", block)
        src = re.search(r"url\(([^)]+)\)", block)
        if not (family and weight and src):
            continue
        filename = f"{mapping[family[1]]}-{weight[1]}.ttf"
        (FONTS / filename).write_bytes(urllib.request.urlopen(src[1], timeout=30).read())
        rules.append(f'@font-face{{font-family:"{family[1]}";font-weight:{weight[1]};font-style:normal;font-display:swap;src:url("../fonts/{filename}") format("truetype")}}')
    (ROOT / "assets/css/academy-fonts.css").write_text("\n".join(rules)+"\n", encoding="utf-8")


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=1) as pool:
        missing = [(name, item) for name, item in PHOTOS.items()
                   if not (IMAGES / f"{name}.webp").exists() or not (IMAGES / f"{name}-sketch.webp").exists()]
        photos = list(pool.map(download_photo, missing))
        cards = list(pool.map(download_card, CARD_PHOTOS.items()))
    if not all((FONTS / f"{name}-400.ttf").exists() for name in ("inter", "young-serif", "fragment-mono")):
        fonts()
    # Keep one source record per file; originals first, then the unique card covers.
    existing = []
    for name, (photo, description) in PHOTOS.items():
        existing.append({"name": name,
                         "url": f"https://images.unsplash.com/{photo}?auto=format&fit=crop&w=1800&q=85",
                         "description": description,
                         "source": "Unsplash photo CDN; replaceable stock photography, not AI-generated"})
    (IMAGES / "sources.json").write_text(json.dumps(existing + cards, indent=2)+"\n", encoding="utf-8")
    print(f"Prepared {len(existing)} hero/sketch photographs and {len(cards)} unique card covers.")
