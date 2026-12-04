#!/usr/bin/env python3
"""Génère les PDF du dépôt à partir des sources Markdown.

Chaîne : Markdown -> HTML (charte « Penser l'Espace, Déployer le Réel ») -> PDF
via Chrome headless. Les blocs ```mermaid``` sont rendus en SVG avec mermaid-cli,
les marqueurs ``<!-- listing: chemin -->`` insèrent le code source du dépôt.

Usage :
    python tools/build_docs.py            # tous les documents
    python tools/build_docs.py guide      # un seul document (clé de DOCUMENTS)

Prérequis : pip install markdown pygments ; Google Chrome ou Chromium ;
npm i -g @mermaid-js/mermaid-cli (ou variable MMDC pointant vers mmdc).
"""

from __future__ import annotations

import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import markdown
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name, get_lexer_for_filename

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
CACHE = TOOLS / ".cache"


@dataclass(frozen=True)
class Document:
    source: str
    output: str
    kind: str  # "a4" ou "slides"
    title: str


DOCUMENTS = {
    "dossier": Document(
        "docs/Dossier_Technique.md",
        "docs/Dossier_Technique_Abri_Bus.pdf",
        "a4",
        "Dossier technique · Abri Bus Intelligent & Assistant Citoyen",
    ),
    "presentation": Document(
        "atelier/presentation/Presentation_Atelier_2h.md",
        "atelier/presentation/Presentation_Atelier_2h.pdf",
        "slides",
        "Atelier 2 h · Un projet terrain en 1 mois",
    ),
    "guide": Document(
        "atelier/etudiants/Guide_Etudiant_Livrables.md",
        "atelier/etudiants/Guide_Etudiant_Livrables.pdf",
        "a4",
        "Guide étudiant · Les livrables du mois",
    ),
    "animateur": Document(
        "atelier/Guide_Animateur.md",
        "atelier/Guide_Animateur.pdf",
        "a4",
        "Guide animateur · Atelier de 2 heures",
    ),
}

MERMAID_RE = re.compile(r"^```mermaid\n(.*?)^```", re.DOTALL | re.MULTILINE)
LISTING_RE = re.compile(r"^<!-- listing: (\S+)(?: (\S+))? -->$", re.MULTILINE)
SLIDE_CLASS_RE = re.compile(r"<!-- slide: ([\w -]+) -->")


def find_chrome() -> str:
    for name in ("google-chrome", "chromium", "chromium-browser", "chrome"):
        path = shutil.which(name)
        if path:
            return path
    sys.exit("Chrome ou Chromium introuvable.")


def find_mmdc() -> str:
    candidates = [os.environ.get("MMDC"), shutil.which("mmdc")]
    for path in candidates:
        if path and Path(path).exists():
            return path
    sys.exit("mermaid-cli (mmdc) introuvable : npm i -g @mermaid-js/mermaid-cli")


def render_mermaid(code: str) -> str:
    """Rend un diagramme Mermaid en SVG (mis en cache par empreinte)."""
    CACHE.mkdir(exist_ok=True)
    config = (TOOLS / "mermaid.json").read_text(encoding="utf-8")
    key = hashlib.sha256((config + code).encode()).hexdigest()[:16]
    svg_path = CACHE / f"{key}.svg"
    if not svg_path.exists():
        src = CACHE / f"{key}.mmd"
        src.write_text(code, encoding="utf-8")
        puppeteer = CACHE / "puppeteer.json"
        puppeteer.write_text(
            json.dumps({"executablePath": find_chrome(), "args": ["--no-sandbox"]}),
            encoding="utf-8",
        )
        subprocess.run(
            [
                find_mmdc(),
                "-q",
                "-i",
                str(src),
                "-o",
                str(svg_path),
                "-c",
                str(TOOLS / "mermaid.json"),
                "-p",
                str(puppeteer),
                "-b",
                "transparent",
            ],
            check=True,
        )
    svg = svg_path.read_text(encoding="utf-8")
    svg = re.sub(r"<\?xml[^>]*>", "", svg)
    # Identifiants uniques pour éviter les collisions entre plusieurs SVG inline.
    return svg.replace('id="my-svg"', f'id="m{key}"').replace("#my-svg", f"#m{key}")


def render_listing(match: re.Match) -> str:
    path = ROOT / match.group(1)
    code = path.read_text(encoding="utf-8")
    lexer = (
        get_lexer_by_name(match.group(2)) if match.group(2) else get_lexer_for_filename(path.name)
    )
    body = highlight(code, lexer, HtmlFormatter(nowrap=True))
    return (
        f'<div class="listing"><div class="listing-title">{html.escape(match.group(1))}'
        f'</div><pre class="code">{body}</pre></div>'
    )


def md_to_html(text: str) -> str:
    diagrams: list[str] = []

    def stash(match: re.Match) -> str:
        diagrams.append(render_mermaid(match.group(1)))
        return f"\n\nMERMAID{len(diagrams) - 1}END\n\n"

    text = MERMAID_RE.sub(stash, text)
    listings: list[str] = []

    def stash_listing(match: re.Match) -> str:
        listings.append(render_listing(match))
        return f"\n\nLISTING{len(listings) - 1}END\n\n"

    text = LISTING_RE.sub(stash_listing, text)
    body = markdown.markdown(
        text,
        extensions=[
            "tables",
            "fenced_code",
            "codehilite",
            "attr_list",
            "md_in_html",
            "sane_lists",
        ],
        extension_configs={"codehilite": {"guess_lang": False, "css_class": "code"}},
    )
    for i, svg in enumerate(diagrams):
        body = body.replace(f"<p>MERMAID{i}END</p>", f'<figure class="mermaid">{svg}</figure>')
    for i, block in enumerate(listings):
        body = body.replace(f"<p>LISTING{i}END</p>", block)
    return body


def build_slides(text: str) -> str:
    sections = []
    for chunk in re.split(r"^---$", text, flags=re.MULTILINE):
        if not chunk.strip():
            continue
        match = SLIDE_CLASS_RE.search(chunk)
        classes = match.group(1) if match else ""
        sections.append(f'<section class="slide {classes}">{md_to_html(chunk)}</section>')
    return "\n".join(sections)


def build(doc: Document) -> Path:
    source = ROOT / doc.source
    text = source.read_text(encoding="utf-8")
    body = build_slides(text) if doc.kind == "slides" else md_to_html(text)
    css = (TOOLS / "style" / "base.css").read_text(encoding="utf-8")
    css += (TOOLS / "style" / f"{doc.kind}.css").read_text(encoding="utf-8")
    css += HtmlFormatter(style="friendly").get_style_defs(".code")
    css = css.replace("DOC_TITLE", doc.title.replace('"', "'"))
    page = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<base href="{source.parent.as_uri()}/">
<title>{html.escape(doc.title)}</title>
<style>{css}</style></head>
<body class="{doc.kind}">{body}</body></html>"""
    output = ROOT / doc.output
    with tempfile.TemporaryDirectory() as tmp:
        page_path = Path(tmp) / "page.html"
        page_path.write_text(page, encoding="utf-8")
        subprocess.run(
            [
                find_chrome(),
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--no-pdf-header-footer",
                "--allow-file-access-from-files",
                "--virtual-time-budget=5000",
                f"--print-to-pdf={output}",
                page_path.as_uri(),
            ],
            check=True,
            capture_output=True,
        )
    print(f"OK  {output.relative_to(ROOT)}")
    return output


def main(argv: list[str]) -> None:
    keys = argv or list(DOCUMENTS)
    for key in keys:
        if key not in DOCUMENTS:
            sys.exit(f"Document inconnu : {key} (choix : {', '.join(DOCUMENTS)})")
        build(DOCUMENTS[key])


if __name__ == "__main__":
    main(sys.argv[1:])
