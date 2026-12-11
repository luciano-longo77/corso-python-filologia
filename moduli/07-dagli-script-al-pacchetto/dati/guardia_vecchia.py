#!/usr/bin/env python3
"""Guardia @ana nello stile «prima del refactoring» (settimana 8).

Controlla che ogni <seg> abbia in @ana un valore per ciascun asse
(operation, impact). Ha le sue copie delle funzioni di comodo per i namespace,
come le guardie vere: è il punto di partenza del refactoring del giorno 5.

Non va modificata: i test la usano come riferimento per verificare che la
guardia riscritta produca esattamente lo stesso output.

Uso:
    python3 guardia_vecchia.py FILE.xml
"""
# ruff: noqa: E701, E702, UP031
# (lo stile compatto delle guardie vere è conservato di proposito)
import sys
from pathlib import Path

from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"; XML = "http://www.w3.org/XML/1998/namespace"
def T(t): return "{%s}%s" % (TEI, t)
XMLID = "{%s}id" % XML

ASSI = ["operation", "impact"]

def seg_of(e):
    p = e
    while p is not None:
        if p.tag == T("seg") and p.get(XMLID): return p.get(XMLID)
        p = p.getparent()
    return "(senza id)"

def main():
    testo = sys.argv[1]
    root = etree.parse(testo).getroot()
    nome = Path(testo).name
    errori = 0
    for seg in root.iter(T("seg")):
        toks = [t.lstrip("#") for t in (seg.get("ana") or "").split()]
        for asse in ASSI:
            if not any(t.startswith(asse + "-") for t in toks):
                print("::error file=%s,line=%d::%s: manca l'asse %s"
                      % (nome, seg.sourceline, seg_of(seg), asse))
                errori += 1
    sys.exit(1 if errori else 0)

if __name__ == "__main__":
    main()
