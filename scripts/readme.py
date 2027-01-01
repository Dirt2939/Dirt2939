"""Writes README.md from the content in build.py.   python scripts/readme.py"""
from pathlib import Path

from build import BUTTONS, PROJECTS, SECTIONS

ROOT = Path(__file__).resolve().parent.parent
MURAL = "https://raw.githubusercontent.com/Dirt2939/Dirt2939/output"

PROJECT_URLS = {
    "seppia": "https://seppia-ui.vercel.app",
    "afetum": "https://afetum.com",
    "marra": "https://usemarra.vercel.app",
    "arrebol": "https://arrebol-joias.vercel.app",
    "origem": "https://origem-brasil.vercel.app",
    "caracol": "https://caracolhouse.vercel.app",
}
BUTTON_URLS = {
    "portfolio": "https://rafaelhune.com.br",
    "linkedin": "https://www.linkedin.com/in/rafael-hune/",
    "email": "mailto:rafaelhunemeier@gmail.com",
    "seppia": "https://www.npmjs.com/package/seppia",
}


def themed(name, alt, attrs="", base="./assets", mobile=True):
    """A <picture> that follows the reader's theme and, optionally, screen size."""
    sources = []
    if mobile:
        sources.append(f'<source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{base}/{name}-dark-mobile.svg">')
        sources.append(f'<source media="(max-width: 600px)" srcset="{base}/{name}-light-mobile.svg">')
    sources.append(f'<source media="(prefers-color-scheme: dark)" srcset="{base}/{name}-dark.svg">')
    return f'<picture>{"".join(sources)}<img src="{base}/{name}-light.svg" alt="{alt}"{attrs}></picture>'


def main():
    full = ' width="100%"'
    out = ["<!-- Gerado por scripts/readme.py: edite o conteúdo lá ou em scripts/build.py -->", ""]

    hero_alt = ("Rafael Hunemeier (Dirt2939), full stack e creative developer. "
                "Experiências digitais além da tela. Aberto a estágio e oportunidades.")
    out += ['<p align="center">',
            f'<a href="{BUTTON_URLS["portfolio"]}">{themed("hero", hero_alt, full)}</a>',
            "</p>", ""]

    out.append('<p align="center">')
    for key, label, _ in BUTTONS:
        out.append(f'<a href="{BUTTON_URLS[key]}">{themed("btn-" + key, label, chr(32) + "height=" + chr(34) + "40" + chr(34), mobile=False)}</a>')
    out += ["</p>", "", "<br>", ""]

    out += [themed("h-trabalhos", SECTIONS["trabalhos"].capitalize(), full), "", '<p align="center">']
    for slug, name, tag, description, stack in PROJECTS:
        alt = f"{name.title()} ({tag.lower()}): {description} {stack.replace(' · ', ', ')}."
        out.append(f'<a href="{PROJECT_URLS[slug]}">{themed("card-" + slug, alt, chr(32) + "width=" + chr(34) + "410" + chr(34), mobile=False)}</a>')
    out += ["</p>", ""]

    out += ['<p align="center">',
            '<b>Na gaveta:</b> <a href="https://espana-two.vercel.app">España</a> (ensaio 3D) · '
            '<a href="https://github.com/Dirt2939/insound">InSound</a> (player de música) · '
            '<a href="https://github.com/Dirt2939/xiru-events">Xiru Events</a> (eventos e despesas) · '
            '<a href="https://github.com/Dirt2939/Labirinto-Solver">Labirinto Solver</a> (DFS no terminal) · '
            '<a href="https://github.com/Dirt2939/open-zodiac">open-zodiac</a> (API aberta)',
            "</p>", "", "<br>", ""]

    stack_alt = ("Onde vai meu tempo, do maior para o menor: front-end (React, TypeScript, JavaScript, Next.js), "
                 "creative (Three.js, WebGL, shaders, Blender), design (interfaces, marca, tipografia, design systems) "
                 "e back-end (Node, Prisma, SQL, Java, estudando Go).")
    out += [themed("h-tempo", SECTIONS["tempo"].capitalize(), full), "", themed("stack", stack_alt, full), "", "<br>", ""]

    out += [themed("h-mural", SECTIONS["mural"].capitalize(), full), "",
            themed("mural", "Mural de pinos com as contribuições do último ano", full, base=MURAL), ""]

    out += ['<p align="center">',
            "<sub>Toda interface tem um verso. O meu está virando Go.</sub>",
            "</p>", ""]
    (ROOT / "README.md").write_text("\n".join(out), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
