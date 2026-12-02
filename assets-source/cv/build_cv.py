# -*- coding: utf-8 -*-
"""
Genera las hojas de vida desde `cv_data.py` (español) y `cv_data_en.py` (inglés).

    python assets-source/cv/build_cv.py

Salida en public/documents/:
    HvAts.pdf, HvAts-en.pdf         formato plano, para filtros ATS
    hvHarvard.pdf, hvVisual-en.pdf  formato visual

`hvHarvard.pdf` conserva el nombre para no romper enlaces ya compartidos.

Renderiza con Chrome headless (`--print-to-pdf`), que conserva la capa de texto
y los hipervínculos. Los HTML intermedios quedan junto a este script para poder
abrirlos en el navegador y ajustar el diseño antes de regenerar.
"""

import html
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cv_data as ES  # noqa: E402
import cv_data_en as EN  # noqa: E402

HERE = Path(__file__).parent
ROOT = HERE.parent.parent
OUT = ROOT / "public" / "documents"

CHROME_CANDIDATES = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

e = html.escape


def find_chrome() -> str:
    for c in CHROME_CANDIDATES:
        if Path(c).exists():
            return c
    raise SystemExit("No se encontró Chrome ni Edge para renderizar el PDF.")


def to_pdf(html_path: Path, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    # Perfil propio y sin extensiones: con el del usuario, Edge puede delegar en
    # la ventana ya abierta y salir sin escribir el PDF.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run(
            [
                find_chrome(),
                "--headless",
                "--disable-gpu",
                "--no-sandbox",
                "--no-first-run",
                "--disable-extensions",
                f"--user-data-dir={profile}",
                "--no-pdf-header-footer",
                f"--print-to-pdf={pdf_path}",
                html_path.resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=60,
        )


def _tokens(items: str) -> str:
    """Envuelve cada término en un span nowrap (los muy largos se dejan fluir)."""
    out = []
    for tok in items.split(" · "):
        out.append(f"<span class='tok'>{e(tok)}</span>" if len(tok) <= 46 else e(tok))
    return " · ".join(out)


def _bullets(items: list) -> str:
    return "<ul>" + "".join(f"<li>{e(b)}</li>" for b in items) + "</ul>"


# --------------------------------------------------------------------------
# CV ATS: una columna, sin tablas ni color de fondo, encabezados literales.
# Todo lo que un parser automático necesita leer va en texto plano.
# --------------------------------------------------------------------------
ATS_CSS = """
@page { size: A4; margin: 14mm 15mm; }
* { box-sizing: border-box; }
body { font-family: Arial, Helvetica, sans-serif; font-size: 10pt;
       line-height: 1.35; color: #000; margin: 0; }
h1 { font-size: 16pt; margin: 0 0 2pt; letter-spacing: .3pt; }
.role { font-size: 11pt; font-weight: bold; margin: 0 0 8pt; }
.contact { margin: 0 0 3pt; }
.contact a { color: #1a5f7a; }
h2 { font-size: 11pt; margin: 11pt 0 4pt; padding-bottom: 2pt;
     border-bottom: 1px solid #000; letter-spacing: .4pt; break-after: avoid; }
h3 { font-size: 10pt; margin: 8pt 0 0; break-after: avoid; }
.meta { font-size: 9.6pt; margin: 1pt 0 3pt; break-after: avoid; }
ul { margin: 0 0 0 16pt; padding: 0; }
li { margin-bottom: 2pt; }
p { margin: 0 0 5pt; }
.skill { margin-bottom: 4pt; }
/* Cada término va en un span sin salto: si no, Chrome parte palabras como
   "Speech-to-text" por el guion y la capa de texto que lee un ATS queda rota. */
.tok { white-space: nowrap; }
"""


def build_ats_html(D) -> str:
    c, ed, L = D.CONTACT, D.EDUCATION, D.LABELS

    def h2(key: str) -> str:
        return f"<h2>{e(L[key].upper())}</h2>"

    parts = [
        f"<!doctype html><html lang='{L['lang']}'><head><meta charset='utf-8'>",
        f"<title>{e(D.NAME)} - {e(L['doc'])}</title><style>{ATS_CSS}</style></head><body>",
        f"<h1>{e(D.NAME)}</h1>",
        f"<div class='role'>{e(D.ROLE)} | {e(D.SUBROLE)}</div>",
        f"<p class='contact'>Email: {e(c['email'])} | {e(L['phone'])}: {e(c['phone'])} | "
        f"{e(L['location'])}: {e(c['location'])}</p>",
        f"<p class='contact'>{e(L['portfolio'])}: <a href='{D.PORTFOLIO_URL}'>{e(D.PORTFOLIO_TXT)}</a></p>",
        f"<p class='contact'>GitHub: <a href='{c['github_url']}'>{e(c['github_txt'])}</a></p>",
        f"<p class='contact'>LinkedIn: <a href='{c['linkedin_url']}'>{e(c['linkedin_txt'])}</a></p>",
        h2("profile"),
        f"<p>{e(D.PROFILE)}</p>",
        h2("experience"),
    ]
    for j in D.EXPERIENCE:
        parts.append(f"<h3>{e(j['role'])} | {e(j['company'])}</h3>")
        parts.append(f"<div class='meta'>{e(j['period'])}</div>{_bullets(j['bullets'])}")

    parts.append(h2("projects"))
    for name, kind, text, stack in D.PROJECTS:
        parts.append(f"<h3>{e(name)} | {e(kind)}</h3><p>{e(text)}<br>{_tokens(stack)}</p>")

    parts.append(h2("skills"))
    for cat, items in D.SKILLS:
        parts.append(f"<div class='skill'><b>{e(cat)}:</b> {_tokens(items)}</div>")

    parts += [
        h2("education"),
        f"<h3>{e(ed['degree'])}</h3>",
        f"<div class='meta'>{e(ed['school'])} - {e(ed['place'])}<br>"
        f"{e(ed['extra'])}<br>{e(ed['date'])}</div>",
        h2("languages"),
        "<p>" + " | ".join(f"{e(a)}: {e(b)}" for a, b in D.LANGUAGES) + "</p>",
        "</body></html>",
    ]
    return "\n".join(parts)


# --------------------------------------------------------------------------
# CV visual: la identidad del sitio (cubo, azul primary, índigo secondary).
# --------------------------------------------------------------------------
VIS_CSS = """
@page { size: A4; margin: 12mm 14mm; }
* { box-sizing: border-box; }
body { margin: 0; font: 9pt/1.42 "Segoe UI", Inter, Arial, sans-serif; color: #334155;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
a { color: inherit; text-decoration: none; }
p { margin: 0; }
.tok { white-space: nowrap; }
header { display: flex; align-items: center; gap: 12pt; }
header svg { width: 44pt; flex: none; }
h1 { margin: 0; font-size: 20pt; line-height: 1.1; letter-spacing: -.4pt; color: #0f172a; }
.role { margin-top: 3pt; font-size: 10.5pt; font-weight: 600; color: #2563eb; }
.contact { margin-top: 10pt; display: flex; justify-content: space-between;
           font-size: 8.3pt; color: #475569; }
.stats { display: flex; gap: 10pt; margin: 9pt 0 10pt; padding: 8pt 0;
         border: solid #e2e8f0; border-width: 1px 0; }
.stats div { flex: 1; font-size: 7.8pt; line-height: 1.3; color: #64748b; }
.stats b { display: block; font-size: 15pt; line-height: 1.2; color: #0f172a; }
h2 { margin: 12pt 0 6pt; font-size: 11pt; color: #2563eb; break-after: avoid; }
.row { display: grid; grid-template-columns: 96pt 1fr; gap: 12pt; margin-bottom: 8pt;
       break-inside: avoid; }
.row .k { font-size: 8pt; color: #64748b; }
.row .k b { display: block; font-size: 9.4pt; color: #0f172a; }
h3 { margin: 0 0 2pt; font-size: 9.6pt; color: #0f172a; }
ul { margin: 0; padding-left: 10pt; }
li { margin-bottom: 1.5pt; }
li::marker { color: #60a5fa; }
.stack { margin-top: 2pt; font-size: 8pt; color: #4f46e5; }
.skills .row { margin-bottom: 4pt; }
.foot { display: grid; grid-template-columns: 2fr 1.4fr 1.2fr; gap: 16pt; break-inside: avoid; }
"""

# Misma geometría que public/favicon.svg y Logo.vue.
MARK = (
    '<svg viewBox="0 0 64 64"><path fill="#60A5FA" d="M32 3 54.5 16 32 29 9.5 16Z"/>'
    '<path fill="#2563EB" d="M6.5 21 29 34V60L6.5 47Z"/>'
    '<path fill="#4F46E5" d="M57.5 21 35 34V60L57.5 47Z"/></svg>'
)


def _row(key: str, sub: str, body: str) -> str:
    return (
        f"<div class='row'><div class='k'><b>{e(key)}</b>{e(sub)}</div>"
        f"<div>{body}</div></div>"
    )


def build_visual_html(D) -> str:
    c, ed, L = D.CONTACT, D.EDUCATION, D.LABELS
    stats = "".join(f"<div><b>{e(n)}</b>{e(t)}</div>" for n, t in D.HIGHLIGHTS)
    jobs = "".join(
        _row(j["company"], j["period"], f"<h3>{e(j['role'])}</h3>{_bullets(j['bullets'])}")
        for j in D.EXPERIENCE
    )
    projects = "".join(
        _row(name, kind, f"<p>{e(text)}</p><p class='stack'>{_tokens(stack)}</p>")
        for name, kind, text, stack in D.PROJECTS
    )
    skills = "".join(_row(cat, "", f"<p>{_tokens(items)}</p>") for cat, items in D.SKILLS)
    langs = "<br>".join(f"{e(a)}: {e(b)}" for a, b in D.LANGUAGES)

    return f"""<!doctype html><html lang="{L['lang']}"><head><meta charset="utf-8">
<title>{e(D.NAME)} - {e(L['doc'])}</title><style>{VIS_CSS}</style></head><body>
<header>{MARK}<div><h1>{e(D.NAME.title())}</h1>
<div class="role">{e(D.ROLE.title())} · {e(D.SUBROLE)}</div></div></header>
<div class="contact"><span>{e(c['location'])}</span><span>{e(c['phone'])}</span>
<span>{e(c['email'])}</span><a href="{D.PORTFOLIO_URL}">{e(D.PORTFOLIO_TXT)}</a>
<a href="{c['github_url']}">{e(c['github_txt'])}</a><a href="{c['linkedin_url']}">LinkedIn</a></div>
<div class="stats">{stats}</div>
<p>{e(D.PROFILE_SHORT)}</p>
<h2>{e(L['experience'])}</h2>{jobs}
<h2>{e(L['projects'])}</h2>{projects}
<h2>{e(L['skills'])}</h2><div class="skills">{skills}</div>
<div class="foot">
<div><h2>{e(L['education'])}</h2><b>{e(ed['degree'].capitalize())}</b><br>{e(ed['school'])}<br>
{e(ed['extra'])}<br>{e(ed['date'])}</div>
<div><h2>{e(L['languages'])}</h2>{langs}</div>
<div><h2>{e(L['references'])}</h2>{e(D.REFERENCES)}</div>
</div></body></html>"""


def main() -> None:
    jobs = [
        ("ats.html", build_ats_html(ES), OUT / "HvAts.pdf"),
        ("visual.html", build_visual_html(ES), OUT / "hvHarvard.pdf"),
        ("ats-en.html", build_ats_html(EN), OUT / "HvAts-en.pdf"),
        ("visual-en.html", build_visual_html(EN), OUT / "hvVisual-en.pdf"),
    ]
    for fname, markup, pdf in jobs:
        hp = HERE / fname
        hp.write_text(markup, encoding="utf-8")
        to_pdf(hp, pdf)
        print(f"{pdf.relative_to(ROOT)}  ({pdf.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
