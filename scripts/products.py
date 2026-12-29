"""Desenho dos tres apps no README: a sacolinha, a etiqueta e o envelope.

Sai em duas versoes, com as mesmas pecas em posicoes diferentes:
assets/products.svg (tela larga) e assets/products-narrow.svg (celular).

    pip install fonttools brotli
    python scripts/products.py
"""

from build import ROOT, SRC, data_uri, font_face

FONTS = SRC / "fonts"
PHOTOS = ("vestido", "poncho", "jaqueta")

INK = "#141414"
YELLOW, BAG_INSIDE = "#ffc83d", "#5a4410"
MINT, GREEN, GREEN_DARK = "#bfe6d3", "#1f6f5c", "#164f42"
SKY, NAVY, RED = "#b9d4f5", "#16234f", "#d8321f"

TITLE = (
    "Three apps for online stores. Sacolinha, a carrier bag holding a shopper's pieces; "
    "Span Trocas, a price tag with a store credit code; Regras de frete, an airmail envelope."
)

BAG_FRONT = (
    "M0 330V34Q0 10 24 10H60Q84 10 84 34V100Q88 172 180 172Q272 172 276 100V34Q276 10 300 10H336Q360 10 360 34V330"
    "Q360 366 324 366H36Q0 366 0 330ZM28 46V120Q28 134 42 134Q56 134 56 120V46Q56 32 42 32Q28 32 28 46Z"
    "M304 46V120Q304 134 318 134Q332 134 332 120V46Q332 32 318 32Q304 32 304 46Z"
)
BAG_BACK = (
    "M14 200V44Q14 22 34 22H68Q88 22 88 44V92Q92 128 180 128Q268 128 272 92V44Q272 22 292 22H326Q346 22 346 44V200H14Z"
    "M30 54V118Q30 132 44 132Q58 132 58 118V54Q58 40 44 40Q30 40 30 54Z"
    "M302 54V118Q302 132 316 132Q330 132 330 118V54Q330 40 316 40Q302 40 302 54Z"
)


# ---------------------------------------------------------------- pecas

def photo(name, x, y, turn):
    return (
        f'<g transform="translate({x} {y}) rotate({turn} 56 75)">'
        f'<rect width="112" height="149" rx="8" fill="#fff"/><use href="#{name}"/></g>'
    )


def bag():
    """360 x 366, com as fotos saindo ate 64 acima da boca."""
    return f"""<path fill="{BAG_INSIDE}" fill-rule="evenodd" d="{BAG_BACK}"/>
{photo("vestido", 81, -36, -9)}{photo("jaqueta", 172, -30, 8)}{photo("poncho", 126, -62, -1)}
<path fill="{INK}" fill-rule="evenodd" d="{BAG_FRONT}"/>
<text x="30" y="232" font-size="34" letter-spacing="-1" fill="{YELLOW}">Maria, suas 4 peças<tspan x="30" dy="36">estão guardadas</tspan></text>"""


def tag(height, string):
    """360 de largura; o barbante sobe do furo pelos dois caminhos de string."""
    h = height
    return f"""<path fill="{GREEN}" fill-rule="evenodd" d="M0 {h - 26}V88Q0 74 10 64L54 20Q64 10 78 10H282Q296 10 306 20L350 64Q360 74 360 88V{h - 26}Q360 {h} 334 {h}H26Q0 {h} 0 {h - 26}ZM180 34A17 17 0 1 0 180 68A17 17 0 1 0 180 34Z"/>
<circle cx="180" cy="51" r="20" fill="none" stroke="{GREEN_DARK}" stroke-width="6"/>
<path fill="none" stroke="{INK}" stroke-width="3.4" stroke-linecap="round" d="{string}"/>
<text x="32" y="136" font-size="38" letter-spacing="-1.1" fill="#fff">Beatriz, seu vale<tspan x="32" dy="40">de R$ 189,90</tspan><tspan x="32" dy="40">está pronto</tspan></text>
<rect x="32" y="244" width="296" height="88" rx="14" fill="#fff"/>
<text class="medium" x="52" y="274" font-size="21" fill="#666">Código do vale</text>
<text x="52" y="312" font-size="33" letter-spacing="-.4" fill="{INK}">VALEBIA189</text>"""


def stamp():
    """70 x 86, com o icone do app e a serrilha na cor do papel."""
    w, h, step = 70, 86, 8
    holes = [(x, y) for x in range(3, w, step) for y in (0, h)] + [(x, y) for y in range(3, h, step) for x in (0, w)]
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.5"/>' for x, y in holes)
    return f"""<rect width="{w}" height="{h}" fill="{NAVY}"/><g fill="#fff">{dots}</g>
<g transform="translate(-3 5) scale(1.19)"><path d="M19 42.5V30a9 9 0 0 1 18 0v4a4 4 0 0 0 8 0V24" fill="none" stroke="{SKY}" stroke-width="5" stroke-linecap="round"/><circle cx="19" cy="44" r="5.5" fill="{SKY}"/><circle cx="45" cy="20" r="5" fill="{NAVY}" stroke="{SKY}" stroke-width="4"/></g>"""


def envelope():
    """400 x 276."""
    return f"""<rect width="400" height="276" rx="7" fill="url(#airmail)"/><rect x="14" y="14" width="372" height="248" rx="2" fill="#fff"/>
<g transform="translate(294 34)">{stamp()}</g>
<text class="near" x="36" y="178" font-size="62" fill="{NAVY}">Grátis perto.</text>
<text class="far" x="35" y="226" font-size="34" fill="{NAVY}">Justo longe.</text>"""


# ---------------------------------------------------------------- quadros

def svg(width, height, radius, body):
    gabarito, anybody = FONTS / "Gabarito.woff2", FONTS / "Anybody.woff2"
    names = "Sacolinha Span Trocas Regras de frete"
    bold = names + "Maria, suas 4 peças estão guardadas Beatriz, seu vale de R$ 189,90 está pronto VALEBIA189"
    faces = "\n".join((
        font_face(bold, gabarito, "Bold", {"wght": 800}),
        font_face("Código do vale", gabarito, "Medium", {"wght": 500}),
        font_face("Grátis perto.", anybody, "Near", {"wdth": 50, "wght": 900}),
        font_face("Justo longe.", anybody, "Far", {"wdth": 135, "wght": 900}),
    ))
    images = "".join(
        f'<image id="{n}" x="5" y="5" width="102" height="139" preserveAspectRatio="xMidYMid slice" '
        f'clip-path="url(#photo)" href="{data_uri(SRC / "products" / f"{n}.webp")}"/>'
        for n in PHOTOS
    )
    stripes = "".join(f'<rect x="{x}" width="14" height="56" fill="{c}"/>' for x, c in ((0, RED), (28, NAVY)))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-labelledby="t">
<title id="t">{TITLE}</title>
<style>
{faces}
text{{font-family:Bold,'Segoe UI',system-ui,sans-serif}}
.medium{{font-family:Medium,'Segoe UI',system-ui,sans-serif}}
.near{{font-family:Near,Impact,sans-serif}}
.far{{font-family:Far,'Arial Black',sans-serif}}
</style>
<defs>
<clipPath id="frame"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>
<clipPath id="photo"><rect x="5" y="5" width="102" height="139" rx="4"/></clipPath>
<pattern id="airmail" width="56" height="56" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="56" height="56" fill="#fff"/>{stripes}</pattern>
{images}
</defs>
<g clip-path="url(#frame)">
{body}
</g>
</svg>
"""


def name(text, x, y, size):
    return f'<text x="{x}" y="{y}" font-size="{size}" letter-spacing="{-size * .035:.2f}" fill="{INK}">{text}</text>'


def wide():
    # o barbante passa da borda de cima: a etiqueta fica pendurada no quadro
    string = "M178 66C166 22 196 -8 250 -34S352 -104 356 -240M183 66C178 28 210 4 262 -20S372 -100 378 -240"
    # cada fundo segue por baixo do proximo; encostados, a emenda deixa ver a pagina
    return svg(1200, 480, 16, f"""<rect width="1200" height="480" fill="{YELLOW}"/>
<rect x="396" width="804" height="480" fill="{MINT}"/>
<rect x="780" width="420" height="480" fill="{SKY}"/>
{name("Sacolinha", 38, 78, 46)}{name("Span Trocas", 432, 78, 46)}{name("Regras de frete", 816, 78, 46)}
<g transform="translate(38 192) scale(.89)">{bag()}</g>
<g transform="translate(434 164) rotate(-4) scale(.8)">{tag(362, string)}</g>
<g transform="translate(818 170) rotate(3) scale(.89)">{envelope()}</g>""")


def narrow():
    string = "M178 66C166 34 176 4 214 -14S292 -40 300 -160M183 66C178 38 194 14 232 2S316 -34 326 -160"
    left, size = 36, 58
    return svg(716, 912, 16, f"""<rect width="716" height="912" fill="{YELLOW}"/>
<rect y="304" width="716" height="608" fill="{MINT}"/>
<rect y="608" width="716" height="304" fill="{SKY}"/>
{name("Sacolinha", left, 268, size)}{name("Span", left, 514, size)}{name("Trocas", left, 572, size)}
{name("Regras", left, 818, size)}{name("de frete", left, 876, size)}
<svg width="716" height="304"><g transform="translate(390 64) scale(.8)">{bag()}</g></svg>
<svg y="304" width="716" height="304"><g transform="translate(386 38) rotate(-4) scale(.79)">{tag(362, string)}</g></svg>
<svg y="608" width="716" height="304"><g transform="translate(334 20) rotate(3) scale(.88)">{envelope()}</g></svg>""")


def main():
    for file, drawing in (("products.svg", wide()), ("products-narrow.svg", narrow())):
        out = ROOT / "assets" / file
        out.write_text(drawing, encoding="utf-8", newline="\n")
        print(f"{file}: {out.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
