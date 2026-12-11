# Settimana 8 · Dagli script al pacchetto

**Obiettivo:** a fine settimana so trasformare codice ripetuto in un modulo
condiviso e capisco come è costruito `manink`.

> Esercizi e test di questo modulo si preparano la settimana prima di cominciarlo.

## G1 · Moduli e import

**Lettura.** Che cosa succede con `import x` e `from x import y`; `sys.path`; il
punto negli import relativi (`from . import righe`); gli alias
(`import inchiostri as INK`) in [analisi.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/analisi.py).

## G2 · Il refactoring dei 22 helper

**Esercizio di settimana.** Raccogliere `TEI`, `XMLID`, `q()`, `ln()`, `T()`,
`ana_tokens()`, `seg_of()` in un unico modulo `tei_utils.py`, con docstring e
test; poi riscrivere due guardie perché lo usino, e verificare che il loro
output non cambi.

## G3 · Classi e dataclass

**Lettura.** `class`, `__init__`, metodi; poi `@dataclass`, `field(default_factory=...)`,
`asdict`. [parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py) e perché non si scrive
`lista: list = []` come valore predefinito.

## G4 · Configurazione da TOML

**Lettura.** `tomllib`, la funzione ricorsiva `_applica` di `parametri.py` che
rifiuta i parametri sconosciuti. Annotazioni di tipo (`str | None`,
`from __future__ import annotations`).

## G5 · `pyproject.toml` e layout `src/`

**Lettura.** Il [pyproject.toml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/pyproject.toml) di manink: `dependencies`,
`optional-dependencies`, `project.scripts` (da dove viene il comando
`manink`), `pip install -e .`.

**Mini-progetto.** Fare di `tei_utils` un piccolo pacchetto installabile, da
usare in tutti e tre i repository TEI.
