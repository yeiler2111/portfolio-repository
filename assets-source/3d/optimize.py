"""
Convierte los renders de `out/` en las imágenes ligeras de `public/img/3d/`.

    python assets-source/3d/optimize.py [pieza ...]

Recorta el aire transparente y saca imagen fija y bucle (de `out/frames/<pieza>/`) en tamaño
de móvil y de escritorio, más las portadas de proyecto sobre fondo de marca.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
DEST = HERE.parents[1] / "public" / "img" / "3d"
DEST.mkdir(parents=True, exist_ok=True)

FPS = 20
QUALITY = {"hero": 24}  # el hero tiene mucho más detalle; el resto usa 30


def crop(im, box, pad=0.015):
    p = int(max(im.size) * pad)
    return im.crop((max(box[0] - p, 0), max(box[1] - p, 0), min(box[2] + p, im.width), min(box[3] + p, im.height)))


def fit(im, width):
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def save(im, name, **kw):
    path = DEST / name
    im.save(path, quality=kw.pop("quality", 82), method=6, **kw)
    print(f"{name:28} {im.width}x{im.height}  {path.stat().st_size // 1024} KB")


def on_brand(im):
    """Fondo 16:10 de las tarjetas de proyecto: la pieza sobre el azul noche de la marca."""
    w, h = 800, 500
    bg = Image.new("RGB", (w, h), "#0b1430")
    halo = Image.new("L", (w, h), 0)
    ImageDraw.Draw(halo).ellipse((w * 0.2, h * 0.05, w * 0.8, h * 0.95), fill=150)
    bg.paste("#2563eb", mask=halo.filter(ImageFilter.GaussianBlur(95)))
    k = min(w * 0.88 / im.width, h * 0.94 / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    bg.paste(im, ((w - im.width) // 2, (h - im.height) // 2), im)
    return bg


def save_loop(frames, name, quality=32):
    # AVIF: el mismo bucle en WebP pesa unas siete veces más.
    path = DEST / name
    frames[0].save(path, quality=quality, speed=4, save_all=True, append_images=frames[1:], duration=1000 // FPS)
    print(f"{name:28} {frames[0].width}x{frames[0].height}  {path.stat().st_size // 1024} KB")


PIECES = ("hero", "alegra", "global-ehealth", "public-sector", "tocata", "ecoplayas", "portrait")


def load(folder):
    return [Image.open(f).convert("RGBA") for f in sorted((OUT / folder).glob("*.png"))]


for name in sys.argv[1:] or PIECES:
    if name == "portrait":  # opaco y al mismo encuadre 2:3 que la foto que tapa
        save_loop([fit(f.convert("RGB"), 480) for f in load("frames/portrait")], "portrait-wall.avif", 34)
        continue
    still = Image.open(OUT / f"{name}.png").convert("RGBA")
    frames = load(f"frames/{name}")
    # Armado de la pieza; sostiene el reposo medio segundo para dar margen al cambio de archivo.
    intro = load(f"intro/{name}")
    intro += [frames[0]] * 10 if intro else []
    # Recorte común a todos los cuadros: la imagen fija y el bucle encajan al píxel.
    boxes = [[v / f.width for v in f.getbbox()] for f in [still, *frames]]
    union = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]

    def trim(im, box=tuple(union)):
        return crop(im, [round(v * im.width) for v in box])

    if name in ("tocata", "ecoplayas"):
        save(on_brand(trim(still)), f"{name}-cover.webp")
        if frames:
            save_loop([on_brand(trim(f)) for f in frames], f"{name}-cover-loop.avif")
        continue
    for width in (480, 900):
        save(fit(trim(still), width), f"{name}-{width}.webp")
    for width in (440, 600) if frames else ():
        save_loop([fit(trim(f), width) for f in frames], f"{name}-loop-{width}.avif", QUALITY.get(name, 30))
        if intro:
            save_loop([fit(trim(f), width) for f in intro], f"{name}-intro-{width}.avif", 30)
