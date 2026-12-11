#!/usr/bin/env python3
"""Costruisce index.html, la pagina da cui si seguono le lezioni (anche ad ascolto).

Legge il README principale e, per ogni modulo, il README e le lezioni giorno-1.md …
giorno-5.md; li trasforma in HTML e li inserisce nel modello
strumenti/pagina_modello.html. Il risultato è un solo file, index.html, che:

- si apre con un doppio clic, anche senza internet;
- pubblicato con GitHub Pages diventa il sito del corso.

I link fra lezioni diventano link interni alla pagina; i link a file del corso
(esercizi.py, DIARIO.md, dati/…) puntano al repository su GitHub.

Dopo aver modificato una lezione si rilancia:
    python3 strumenti/costruisci_pagina.py
    python3 strumenti/costruisci_pagina.py --verifica   # non scrive: dice se index.html è da rifare

Dipendenze (solo per chi costruisce la pagina, non per chi la legge):
    pip install markdown-it-py pygments
"""
import argparse
import html
import json
import posixpath
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

RADICE = Path(__file__).resolve().parent.parent
MODELLO = RADICE / "strumenti" / "pagina_modello.html"
USCITA = RADICE / "index.html"
REPO = "https://github.com/luciano-longo77/corso-python-filologia"


def colora(codice: str, lingua: str, _attributi) -> str:
    """Colorazione del codice con pygments; le sessioni con >>> usano il lexer pycon."""
    lingua = (lingua or "").strip().lower()
    if codice.lstrip().startswith(">>>") and lingua in ("", "python", "py"):
        lingua = "pycon"
    if lingua in ("", "text", "plain"):
        return ""  # markdown-it userà il blocco semplice, già con l'escape
    try:
        lexer = get_lexer_by_name(lingua)
    except ClassNotFound:
        return ""
    corpo = highlight(codice, lexer, HtmlFormatter(nowrap=True))
    return f'<pre><code class="evidenziato lingua-{lingua}">{corpo}</code></pre>'


MD = MarkdownIt("commonmark", {"html": True, "highlight": colora}).enable("table")


def risolvi_link(href: str, file_md: Path) -> str:
    """Trasforma un link relativo del Markdown in un link valido dentro la pagina."""
    if re.match(r"^[a-z]+:", href) or href.startswith("#"):
        return href
    percorso, _, ancora = href.partition("#")
    cartella = file_md.parent.relative_to(RADICE).as_posix()
    bersaglio = posixpath.normpath(posixpath.join(cartella, percorso)) if percorso else \
        file_md.relative_to(RADICE).as_posix()
    m = re.fullmatch(r"moduli/([^/]+)/(giorno-\d)\.md", bersaglio)
    if m:
        return f"#{m.group(1)}/{m.group(2)}"
    m = re.fullmatch(r"moduli/([^/]+)(/README\.md)?", bersaglio)
    if m and (RADICE / "moduli" / m.group(1)).is_dir():
        return f"#{m.group(1)}"
    if bersaglio in (".", "README.md"):
        return "#"
    tipo = "tree" if (RADICE / bersaglio).is_dir() else "blob"
    return f"{REPO}/{tipo}/main/{bersaglio}" + (f"#{ancora}" if ancora else "")


def in_html(file_md: Path, togli_titolo: bool = False) -> str:
    testo = file_md.read_text(encoding="utf-8")
    if togli_titolo:
        testo = re.sub(r"\A# .*\n", "", testo)
    corpo = MD.render(testo)

    def sostituisci(m):
        return f'href="{html.escape(risolvi_link(html.unescape(m.group(1)), file_md))}"'
    return re.sub(r'href="([^"]*)"', sostituisci, corpo)


def titolo(file_md: Path) -> str:
    prima = file_md.read_text(encoding="utf-8").splitlines()[0]
    return prima.lstrip("# ").replace("`", "").strip()


def raccogli() -> dict:
    moduli = []
    for cartella in sorted((RADICE / "moduli").iterdir()):
        if not cartella.is_dir():
            continue
        t = titolo(cartella / "README.md")            # "Settimana 1 · Ambiente"
        m = re.match(r"Settimana (\d+) · (.+)", t)
        giorni = []
        for g in sorted(cartella.glob("giorno-*.md")):
            tg = titolo(g)                            # "Settimana 1 · Giorno 1 · Python, …"
            breve = re.sub(r"^Settimana \d+ · Giorno (\d+) · ", r"G\1 · ", tg)
            giorni.append({"id": g.stem, "titolo": tg, "breve": breve, "html": in_html(g)})
        moduli.append({
            "id": cartella.name,
            "settimana": int(m.group(1)) if m else len(moduli) + 1,
            "titolo": m.group(2) if m else t,
            "indice": in_html(cartella / "README.md"),
            "giorni": giorni,
        })
    return {"home": in_html(RADICE / "README.md", togli_titolo=True), "moduli": moduli}


def stili_codice() -> str:
    chiaro = HtmlFormatter(style="friendly").get_style_defs(".evidenziato")
    scuro = HtmlFormatter(style="monokai").get_style_defs(".evidenziato")
    # lo sfondo lo decide la pagina, non pygments
    chiaro = re.sub(r"background(-color)?:[^;]+;", "", chiaro)
    scuro = re.sub(r"background(-color)?:[^;]+;", "", scuro)
    return chiaro + "\n@media (prefers-color-scheme: dark) {\n" + scuro + "\n}"


def costruisci() -> str:
    dati = json.dumps(raccogli(), ensure_ascii=False, separators=(",", ":"))
    dati = dati.replace("</", "<\\/")  # niente chiusure di <script> dentro i dati
    modello = MODELLO.read_text(encoding="utf-8")
    return modello.replace("/*__DATI__*/", dati).replace("/*__PYGMENTS__*/", stili_codice())


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verifica", action="store_true",
                    help="non scrive: esce con 1 se index.html non corrisponde alle lezioni")
    a = ap.parse_args()
    nuovo = costruisci()
    vecchio = USCITA.read_text(encoding="utf-8") if USCITA.exists() else None
    if a.verifica:
        if nuovo != vecchio:
            print("index.html non corrisponde alle lezioni: "
                  "rilancia strumenti/costruisci_pagina.py")
            sys.exit(1)
        print("index.html è aggiornato")
        return
    USCITA.write_text(nuovo, encoding="utf-8", newline="\n")
    n = sum(len(m["giorni"]) for m in json.loads(nuovo.split('id="dati">')[1].split("</script>")[0]
                                                 .replace("<\\/", "</"))["moduli"])
    print(f"scritto index.html: {n} lezioni, {len(nuovo) / 1_000_000:.1f} MB")


if __name__ == "__main__":
    main()
