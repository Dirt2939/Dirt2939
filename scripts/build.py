"""Builds the static art of the profile README into assets/.

    python scripts/build.py

Edit the content below and run it again. The contribution wall is separate (mural.py).
"""
import base64
from pathlib import Path

from pins import (ACCENT, THEMES, Doc, arrow, cap_height, hex_path, measure, n, pin, pin_positions,
                  wall, wrap)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"

TAGLINE = "Experiências digitais além da tela."
STATUS = "Aberto a estágio e oportunidades"
ROLES = ("FULL STACK", "CREATIVE DEV", "FRONT-END + 3D")

PROJECTS = [
    ("seppia", "SEPPIA", "OPEN SOURCE · NPM",
     "Biblioteca React de componentes, blocos e templates para dashboards e ferramentas internas.",
     "React · TypeScript · Motion · CSS"),
    ("afetum", "AFETUM", "EM EQUIPE",
     "Cartas digitais com fotos e música. Cuido de páginas públicas, dashboard e retrospectiva.",
     "Next.js · React · TypeScript · Firebase"),
    ("marra", "MARRA", "CONCEITO",
     "Marca de basquete do zero: símbolo, tipografia, tênis modelados por código e loja demo.",
     "TypeScript · Vite · Blender · Python"),
    ("arrebol", "ARREBOL", "CONCEITO 3D",
     "Joalheria onde o seu cursor é o sol. Role a página e veja a tarde cair sobre as peças.",
     "Three.js · Shaders · Blender · TypeScript"),
    ("origem", "ORIGEM BRASIL", "DADOS 3D",
     "O que o Brasil exporta, de onde sai e quem compra, em um globo em tempo real.",
     "Next.js · React Three Fiber · D3 · GSAP"),
    ("caracol", "CARACOL", "CONCEITO 3D",
     "Uma cafeteria em 3D: o scroll vai do ramo de café até a rua no fim da tarde.",
     "Three.js · GSAP · Vite · Blender"),
]

# Share of my time (width) and how far it stands out (height): same figures as rafaelhune.com.br
STACK = [
    ("FRONT-END", .355, .92, ("React · TypeScript", "JavaScript · Next.js", "HTML · CSS · Vite")),
    ("CREATIVE", .275, .70, ("Three.js · WebGL", "Shaders · GSAP", "Blender · Animação")),
    ("DESIGN", .235, .52, ("Interfaces · Marca", "Tipografia", "Design systems")),
    ("BACK-END", .135, .20, ("Node · Prisma", "SQL · Java", "Go (estudando)")),
]

SECTIONS = {"trabalhos": "TRABALHOS", "tempo": "ONDE VAI MEU TEMPO", "mural": "O ANO EM PINOS"}


def save(name, doc):
    (OUT / f"{name}.svg").write_text(doc.render(), encoding="utf-8", newline="\n")


# ------------------------------------------------------------------ hero

def hero(theme_name, mobile):
    t = THEMES[theme_name]
    width = 420 if mobile else 850
    pad = 20 if mobile else 36
    pitch, radius, depth = (4.5, 2.5, (1.5, 2.1)) if mobile else (6.6, 3.65, (2.3, 3.2))

    size = (width - pad * 2) / measure("HUNEMEIER", "display", 1)
    cap = cap_height("display", size)
    first = (58 if mobile else 82) + cap
    second = first + cap + (9 if mobile else 16)
    height = second + (112 if mobile else 58)

    doc = Doc(width, round(height), f"Rafael Hunemeier (Dirt2939). Full stack e creative developer. {TAGLINE}")
    wall(doc, t, pitch, radius * .62, width, round(height))

    points = (pin_positions("RAFAEL", pad, first, "display", size, pitch)
              + pin_positions("HUNEMEIER", pad, second, "display", size, pitch))
    pin(doc, "p", radius, *depth, t["face"])

    # the flat name underneath, as on the site while the pins are still on their way
    doc.add(f'<path fill="{t["ghost"]}" d="{"".join(hex_path(x, y, radius) for x, y in points)}"/>')

    columns = {}
    for x, y in points:
        columns.setdefault(int((x - pad) / (pitch * 2)), []).append((x, y))
    doc.css.append(
        ".u{animation:u 1.1s cubic-bezier(.19,1,.22,1) both}"
        "@keyframes u{from{opacity:0;transform:translate(0,14px)}to{opacity:1;transform:none}}"
        ".v{animation:v 9s ease-in-out infinite}"
        "@keyframes v{0%,14%,100%{transform:none}7%{transform:translate(-2px,-6px)}}")
    for index, key in enumerate(sorted(columns)):
        uses = "".join(f'<use href="#p" x="{n(x)}" y="{n(y)}"/>'
                       for x, y in sorted(columns[key], key=lambda p: (p[1], p[0])))
        doc.add(f'<g class="u" style="animation-delay:{.15 + index * .022:.2f}s">'
                f'<g class="v" style="animation-delay:{3 + index * .03:.2f}s">{uses}</g></g>')

    line = f'<path d="M{pad} {{y}}H{width - pad}" stroke="{t["ink"]}" stroke-opacity=".28"/>'
    if mobile:
        doc.add(doc.text("Dirt2939", pad, 28, "bold", 14, t["ink"]))
        doc.add(doc.text("FULL STACK · CREATIVE DEV", width - pad, 28, "bold", 12, t["soft"], "end"))
        doc.add(line.format(y=40))
        doc.add(doc.text(TAGLINE, pad, second + 34, "bold", 19, t["ink"]))
        doc.add(doc.text("React, TypeScript, Three.js e um pouco de Go.", pad, second + 56, "text", 13.5, t["soft"]))
        doc.add(f'<path d="{hex_path(pad + 6, second + 81, 6)}" fill="{ACCENT}"/>')
        doc.add(doc.text(STATUS, pad + 19, second + 86, "bold", 13.5, t["ink"]))
    else:
        doc.add(doc.text("Dirt2939", pad, 36, "bold", 15, t["ink"]))
        doc.add(doc.text(TAGLINE, width / 2, 36, "bold", 15, t["ink"], "middle"))
        doc.add(doc.text("rafaelhune.com.br", width - pad, 36, "bold", 15, t["ink"], "end"))
        doc.add(line.format(y=52))
        left = pad + measure("RAFAEL", "display", size) + 34
        step = cap / 3
        role_size = min(step * 1.12, (width - pad - left) / max(measure(r, "display", 1) for r in ROLES))
        for i, role in enumerate(ROLES):
            y = first - (2 - i) * (cap - cap_height("display", role_size)) / 2
            doc.add(doc.text(role, left, y, "display", role_size, t["accent_text"] if i == 1 else t["ink"]))
        count = f"{len(points):,}".replace(",", ".")
        doc.add(doc.text(f"{count} pinos no lugar", pad, height - 22, "bold", 13.5, t["soft"]))
        status_w = measure(STATUS, "bold", 13.5)
        doc.add(f'<path d="{hex_path(width - pad - status_w - 13, height - 26.5, 6)}" fill="{ACCENT}"/>')
        doc.add(doc.text(STATUS, width - pad, height - 22, "bold", 13.5, t["ink"], "end"))
    return doc


# ------------------------------------------------------------------ section headers

def header(theme_name, mobile, title):
    t = THEMES[theme_name]
    width, height = (420, 54) if mobile else (850, 70)
    size = 32 if mobile else 44
    doc = Doc(width, height, title.capitalize())
    doc.add(doc.text(title, 0, height - 14, "display", size, t["ink"]))
    pitch, radius = 9, 4.2
    start = measure(title, "display", size) + 18
    pin(doc, "r", radius, 0, 0, t["ghost"])
    pin(doc, "a", radius, 1.6, 2.2, ACCENT, "#a92408")
    y = height - 14 - cap_height("display", size) / 2
    count = int((width - start - 8) / pitch)
    doc.add("".join(f'<use href="#r" x="{n(start + i * pitch)}" y="{n(y)}"/>' for i in range(count)))
    doc.css.append(".k{animation:k 7s linear infinite}"
                   f"@keyframes k{{from{{transform:translateX(0)}}to{{transform:translateX({(count - 5) * pitch}px)}}}}")
    doc.add('<g class="k">' + "".join(
        f'<use href="#a" x="{n(start + i * pitch)}" y="{n(y - (3 if i == 2 else 1.5 if i in (1, 3) else 0))}"/>'
        for i in range(5)) + "</g>")
    return doc


# ------------------------------------------------------------------ project cards

def card(theme_name, slug, name, tag, description, stack):
    t = THEMES[theme_name]
    width, height = 410, 378
    doc = Doc(width, height, f"{name.title()}: {description}")
    image = base64.b64encode((OUT / "shots" / f"{slug}.webp").read_bytes()).decode()
    doc.define("c", f'<clipPath id="c"><rect width="{width}" height="{height}" rx="10"/></clipPath>')
    doc.add(f'<g clip-path="url(#c)"><rect width="{width}" height="{height}" fill="{t["bg"]}"/>'
            f'<image width="{width}" height="256" href="data:image/webp;base64,{image}"/>'
            f'<rect y="256" width="{width}" height="4" fill="{ACCENT}"/></g>')
    doc.add(doc.text(name, 16, 299, "display", 34, t["ink"]))
    doc.add(doc.text(tag, width - 36, 294, "bold", 10.5, t["soft"], "end", tracking=.6))
    doc.add(arrow(width - 27, 294, 10, ACCENT, 2.2))
    lines = wrap(description, "text", 13.5, width - 32)
    if len(lines) > 2:
        raise ValueError(f"{name}: description does not fit in two lines: {lines}")
    for i, line in enumerate(lines):
        doc.add(doc.text(line, 16, 321 + i * 18, "text", 13.5, t["soft"]))
    doc.add(f'<path d="{hex_path(20, 361.5, 4.5)}" fill="{ACCENT}"/>')
    doc.add(doc.text(stack, 30, 365.5, "bold", 11.5, t["ink"]))
    return doc


# ------------------------------------------------------------------ where the time goes

def texture(doc, t, pitch=7):
    rise = pitch * .866
    tile = "".join(hex_path(x, y, 2.6) for x, y in
                   ((pitch / 2, rise / 2), (0, rise * 1.5), (pitch, rise * 1.5)))
    doc.define("x", f'<pattern id="x" width="{pitch}" height="{n(rise * 2)}" patternUnits="userSpaceOnUse">'
                    f'<path fill="{t["dot"]}" d="{tile}"/></pattern>')


def slab(doc, t, x, y, w, h, depth):
    """A block of pins standing out of the wall."""
    return (f'<path fill="{ACCENT}" d="M{n(x)} {n(y)}l{depth} {-depth}h{n(w)}v{n(h)}l{-depth} {depth}z"/>'
            f'<path fill="#a92408" d="M{n(x + w)} {n(y)}l{depth} {-depth}v{n(h)}l{-depth} {depth}z"/>'
            f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{t["face"]}"/>'
            f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="url(#x)" opacity=".5"/>')


def stack_chart(theme_name, mobile):
    t = THEMES[theme_name]
    title = "Onde vai meu tempo. " + ". ".join(f"{w.title()}: {', '.join(i)}" for w, _, _, i in STACK)
    depth = 11
    doc = Doc(420, 446, title) if mobile else Doc(850, 390, title)
    wall(doc, t, 8, 2.5, doc.w, doc.h)
    texture(doc, t)
    doc.css.append(
        ".g{animation:g 1.2s cubic-bezier(.19,1,.22,1) both;transform-box:fill-box;transform-origin:%s}"
        "@keyframes g{from{transform:%s}to{transform:none}}" %
        (("left", "scaleX(.04)") if mobile else ("bottom", "scaleY(.04)")))
    if mobile:
        for i, (word, _, level, items) in enumerate(STACK):
            y = 30 + i * 103
            length = 90 + level * 270
            doc.add(f'<g class="g" style="animation-delay:{i * .12:.2f}s">{slab(doc, t, 18, y, length, 44, depth)}</g>')
            doc.add(doc.text(word, 30, y + 33, "display", 28, t["on_face"]))
            doc.add(doc.text("  ·  ".join(items[:2]), 18, y + 65, "bold", 12.5, t["ink"]))
            doc.add(doc.text(items[2], 18, y + 82, "text", 12.5, t["soft"]))
        return doc

    pad, gap, base = 30, 22, 272
    usable = doc.w - pad * 2 - gap * (len(STACK) - 1) - depth
    x = pad
    doc.add(doc.text("Quanto maior o bloco, mais do meu tempo ele leva. Não é nota.",
                     pad, 34, "text", 13.5, t["soft"]))
    for i, (word, share, level, items) in enumerate(STACK):
        w, h = share * usable, level * 198
        pulse = ' class="b"' if word == "BACK-END" else ""
        doc.add(f'<g{pulse}><g class="g" style="animation-delay:{i * .12:.2f}s">{slab(doc, t, x, base - h, w, h, depth)}</g>')
        size = min(46, (w - 20) / measure(word, "display", 1))
        doc.add(doc.text(word, x + 10, base - 12, "display", size, t["on_face"]) + "</g>")
        for row, item in enumerate(items):
            doc.add(doc.text(item, x, base + 32 + row * 21, "text" if row else "bold",
                             13.5, t["soft"] if row else t["ink"]))
        x += w + gap
    doc.css.append(".b{animation:b 4s ease-in-out 1.6s infinite}@keyframes b{50%{transform:translateY(-6px)}}")
    return doc


# ------------------------------------------------------------------ link buttons

def button(theme_name, label, primary):
    t = THEMES[theme_name]
    size, height = 15, 40
    width = round(measure(label, "bold", size) + 56)
    doc = Doc(width, height, label)
    fill = ACCENT if primary else t["bg"]
    ink = "#161513" if primary else t["ink"]
    doc.add(f'<rect width="{width}" height="{height}" rx="5" fill="{fill}"/>')
    doc.add(doc.text(label, 18, 25.5, "bold", size, ink))
    doc.add(arrow(width - 28, 25, 10, ink))
    return doc


BUTTONS = [("portfolio", "Portfólio", True), ("linkedin", "LinkedIn", False),
           ("email", "Email", False), ("seppia", "npm i seppia", False)]


def main():
    OUT.mkdir(exist_ok=True)
    for theme in THEMES:
        for mobile in (False, True):
            suffix = f"{theme}{'-mobile' if mobile else ''}"
            save(f"hero-{suffix}", hero(theme, mobile))
            save(f"stack-{suffix}", stack_chart(theme, mobile))
            for key, title in SECTIONS.items():
                save(f"h-{key}-{suffix}", header(theme, mobile, title))
        for project in PROJECTS:
            save(f"card-{project[0]}-{theme}", card(theme, *project))
        for key, label, primary in BUTTONS:
            save(f"btn-{key}-{theme}", button(theme, label, primary))


if __name__ == "__main__":
    main()
