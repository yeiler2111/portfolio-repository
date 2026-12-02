"""Rasteriza la marca. Misma geometría que public/favicon.svg y Logo.vue (viewBox 64).

Cubo isométrico: el hueco entre sus tres caras dibuja una Y, y las caras son las
tres capas del perfil (frontend, backend, nube).

    python assets-source/favicon/gen_favicon.py public
"""
import os
import sys

from PIL import Image, ImageDraw

SS = 8  # supersampling
FACES = [
    ((96, 165, 250), [(32, 3), (54.5, 16), (32, 29), (9.5, 16)]),
    ((37, 99, 235), [(6.5, 21), (29, 34), (29, 60), (6.5, 47)]),
    ((79, 70, 229), [(57.5, 21), (35, 34), (35, 60), (57.5, 47)]),
]


def render(size, bg=None, scale=1.0):
    """bg=None deja el fondo transparente; iOS y Android necesitan uno opaco."""
    n = size * SS
    k = n / 64
    img = Image.new("RGBA", (n, n), (*bg, 255) if bg else (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for color, pts in FACES:
        d.polygon([((32 + (x - 32) * scale) * k, (32 + (y - 31.5) * scale) * k) for x, y in pts],
                  fill=(*color, 255))
    return img.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    out = sys.argv[1]
    ink = (2, 6, 23)
    render(180, ink, 0.72).save(os.path.join(out, "apple-touch-icon.png"), optimize=True)
    for s in (192, 512):
        render(s).save(os.path.join(out, f"icon-{s}.png"), optimize=True)
    render(512, ink, 0.6).save(os.path.join(out, "icon-maskable-512.png"), optimize=True)
    sizes = (16, 32, 48, 64)
    ico = [render(s) for s in sizes]
    ico[-1].save(os.path.join(out, "favicon.ico"), sizes=[(s, s) for s in sizes], append_images=ico[:-1])
