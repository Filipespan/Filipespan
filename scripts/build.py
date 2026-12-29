"""Gera os cards dos sites de clientes e o bloco deles no README.

O banner sai de scripts/banner.py e o desenho dos apps, de scripts/products.py.

    pip install fonttools brotli pillow
    python scripts/build.py

Trocar um card: mudar data/projects.json, colocar o print em
assets/src/shots/<id>.webp (852x462) e rodar de novo.
"""

import base64
import io
import json
import re
from html import escape
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets" / "src"
FONT = SRC / "fonts" / "PlusJakartaSans.ttf"
FAMILY = "'PJS', 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif"

THEME = {
    "bg": "#000000",
    "fg": "#ededed",
    "muted": "#a1a1aa",
    "faint": "#86868f",
    "line": "#27272a",
}


# ---------------------------------------------------------------- fontes

_metrics = {}


def text_width(text, size, weight, tracking=0.0):
    """Largura do texto em pixels; quem usa e o scripts/skyline.py."""
    if weight not in _metrics:
        font = instancer.instantiateVariableFont(TTFont(FONT), {"wght": weight})
        _metrics[weight] = (font.getBestCmap(), font["hmtx"].metrics, font["head"].unitsPerEm)
    cmap, hmtx, upm = _metrics[weight]
    units = sum(hmtx[cmap.get(ord(ch), ".notdef")][0] for ch in text)
    return units * size / upm + tracking * len(text)


def font_face(text, path=FONT, family="PJS", at=None):
    """@font-face com a fonte cortada so para os caracteres usados.

    Com at={"wght": 800}, a fonte sai parada naquele peso. Ha versao do WebKit
    que ignora o peso da fonte variavel e desenha tudo fino.
    """
    options = subset.Options()
    options.flavor = "woff2"
    options.layout_features = ["kern", "liga", "calt"]
    options.name_IDs = []
    font = instancer.instantiateVariableFont(TTFont(path), at) if at else TTFont(path)
    weight = "normal" if at else "200 800"
    subsetter = subset.Subsetter(options)
    subsetter.populate(text="".join(sorted(set(text + " "))))
    subsetter.subset(font)
    buf = io.BytesIO()
    font.flavor = "woff2"
    font.save(buf)
    data = base64.b64encode(buf.getvalue()).decode()
    return (
        f"@font-face{{font-family:'{family}';font-weight:{weight};"
        f"src:url(data:font/woff2;base64,{data}) format('woff2')}}"
    )


def data_uri(path, width=None):
    """O webp embutido; com width, reduzido antes."""
    data = path.read_bytes()
    if width:
        from PIL import Image  # so aqui: o workflow do skyline nao instala o pillow

        image = Image.open(path)
        buf = io.BytesIO()
        image.resize((width, round(image.height * width / image.width)), Image.LANCZOS).save(buf, "webp", quality=72, method=6)
        data = buf.getvalue()
    return "data:image/webp;base64," + base64.b64encode(data).decode()


# ---------------------------------------------------------------- cards

# Medidas em pixels da tela. Cada card ocupa metade da linha, e o vao do meio
# faz parte do proprio SVG: assim as bordas de fora alinham com o banner.
WIDE = {"col": 423, "gap": 12, "shot": 190, "caption": 46, "radius": 11, "pad": 16, "image": None}
NARROW = {"col": 179, "gap": 8, "shot": 80, "caption": 52, "radius": 8, "pad": 11, "image": 520}
ROW_GAP = 6  # soma com o respiro que a linha de texto ja deixa

# Celular e tablet em pe. A partir de 768 px o GitHub poe a coluna do perfil ao
# lado e o README volta a ficar estreito.
NARROW_CARDS = "(max-width: 640px), (min-width: 768px) and (max-width: 1011px)"


def card(project, side, size, narrow):
    t, s = THEME, size
    width = s["col"] - s["gap"] / 2
    height = s["shot"] + s["caption"]
    x0 = 0 if side == "left" else s["gap"] / 2
    name = escape(project["name"])
    small = project["kind"] if narrow else f'{project["kind"]}, {project["stack"]}'
    faces = font_face(project["name"], family="Bold", at={"wght": 700}) + font_face(small, family="Medium", at={"wght": 500})
    shot = data_uri(SRC / "shots" / f"{project['id']}.webp", s["image"])
    scale = width / 852
    shot_y = -project.get("skip", 0) * scale  # pixels do print que ficam de fora, em cima

    if narrow:
        caption = (
            f'<text x="{s["pad"]}" y="{s["shot"] + 22}" class="b" font-size="13.5" letter-spacing="-.2" fill="{t["fg"]}">{name}</text>'
            f'<text x="{s["pad"]}" y="{s["shot"] + 39}" font-size="11.5" fill="{t["muted"]}">{escape(small)}</text>'
        )
    else:
        y = s["shot"] + 29
        caption = (
            f'<text x="{s["pad"]}" y="{y}" class="b" font-size="16" letter-spacing="-.3" fill="{t["fg"]}">{name}</text>'
            f'<text x="{width - s["pad"]}" y="{y}" font-size="13" text-anchor="end" fill="{t["muted"]}">{escape(small)}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s["col"]} {height + ROW_GAP}" width="{s["col"]}" height="{height + ROW_GAP}" role="img" aria-labelledby="t">
<title id="t">{name}: {escape(project["description"])}</title>
<style>
{faces}
text{{font-family:Medium,'Segoe UI',system-ui,sans-serif}}
.b{{font-family:Bold,'Segoe UI',system-ui,sans-serif}}
</style>
<defs><clipPath id="frame"><rect width="{width}" height="{height}" rx="{s["radius"]}"/></clipPath></defs>
<g transform="translate({x0} 0)">
<g clip-path="url(#frame)">
<rect width="{width}" height="{height}" fill="{t["bg"]}"/>
<image href="{shot}" y="{shot_y:.2f}" width="{width}" height="{462 * scale:.2f}"/>
<rect y="{s["shot"]}" width="{width}" height="{s["caption"]}" fill="{t["bg"]}"/>
</g>
<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="{s["radius"] - .5}" fill="none" stroke="#8b8b93" stroke-opacity=".32"/>
{caption}
</g>
</svg>
"""


# ---------------------------------------------------------------- README

def picture(project):
    alt = escape(f'{project["name"]}: {project["description"]}', quote=True)
    path = f'assets/cards/{project["id"]}'
    return (
        f'<a href="{project["url"]}"><picture><source media="{NARROW_CARDS}" srcset="{path}-narrow.svg">'
        f'<img src="{path}.svg" width="50%" alt="{alt}"></picture></a>'
    )


def update_readme(projects):
    path = ROOT / "README.md"
    readme = path.read_text(encoding="utf-8")
    # sem quebra de linha entre os cards: um espaco ali derruba o segundo para a linha de baixo
    block = "<p>" + "".join(picture(p) for p in projects) + "</p>"
    pattern = re.compile(r"(<!-- cards -->).*?(<!-- /cards -->)", re.S)
    if not pattern.search(readme):
        raise SystemExit("README.md sem os marcadores <!-- cards -->")
    path.write_text(pattern.sub(lambda m: f"{m.group(1)}\n{block}\n{m.group(2)}", readme), encoding="utf-8", newline="\n")


def main():
    projects = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
    cards = ROOT / "assets" / "cards"
    cards.mkdir(exist_ok=True)
    for i, project in enumerate(projects):
        side = "right" if i % 2 else "left"
        for suffix, size in (("", WIDE), ("-narrow", NARROW)):
            out = cards / f"{project['id']}{suffix}.svg"
            out.write_text(card(project, side, size, bool(suffix)), encoding="utf-8", newline="\n")
            print(f"cards/{out.name}: {out.stat().st_size // 1024} KB")
    update_readme(projects)


if __name__ == "__main__":
    main()
