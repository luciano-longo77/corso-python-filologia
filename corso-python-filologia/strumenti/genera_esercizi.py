#!/usr/bin/env python3
"""Genera esercizi.py a partire da soluzioni.py, in ogni modulo che le ha.

Per ogni funzione si conservano la firma e la docstring; il corpo diventa
`raise NotImplementedError`. Costanti, import e tutto il resto restano uguali.

ATTENZIONE: rigenerare sovrascrive gli esercizi già svolti. Si usa solo quando
si prepara un modulo nuovo, prima di cominciarlo.

Uso:
    python strumenti/genera_esercizi.py            # scrive gli esercizi mancanti
    python strumenti/genera_esercizi.py --forza    # riscrive anche quelli esistenti
    python strumenti/genera_esercizi.py --verifica # controlla, non scrive
"""
import argparse
import ast
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
SEGNAPOSTO = "raise NotImplementedError(\"tocca a te\")"


def svuota(sorgente: str) -> str:
    righe = sorgente.splitlines(keepends=True)
    albero = ast.parse(sorgente)
    tagli = []  # (prima riga da togliere, ultima riga, indentazione) in base 1
    for nodo in ast.walk(albero):
        if not isinstance(nodo, ast.FunctionDef):
            continue
        corpo = nodo.body
        ha_doc = (isinstance(corpo[0], ast.Expr) and isinstance(corpo[0].value, ast.Constant)
                  and isinstance(corpo[0].value.value, str))
        resto = corpo[1:] if ha_doc else corpo
        if not resto:
            continue
        rientro = " " * resto[0].col_offset
        tagli.append((resto[0].lineno, nodo.end_lineno, rientro))
    # dall'ultimo al primo, così i numeri di riga restano validi;
    # le funzioni annidate cadono dentro il taglio della funzione esterna
    tagli.sort(reverse=True)
    fatti = []
    for inizio, fine, rientro in tagli:
        if any(i <= inizio and fine <= f for i, f in fatti):
            continue
        righe[inizio - 1:fine] = [f"{rientro}{SEGNAPOSTO}\n"]
        fatti.append((inizio, fine))
    intestazione = "# ESERCIZI · scrivi il codice al posto di `raise NotImplementedError`.\n"
    return intestazione + "".join(righe)


def nomi(testo: str) -> list:
    """I nomi delle funzioni definite nel sorgente, in ordine alfabetico."""
    return sorted(n.name for n in ast.walk(ast.parse(testo)) if isinstance(n, ast.FunctionDef))


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--forza", action="store_true")
    ap.add_argument("--verifica", action="store_true")
    a = ap.parse_args()
    problemi = 0
    for sol in sorted(RADICE.glob("moduli/*/soluzioni.py")):
        es = sol.with_name("esercizi.py")
        nuovo = svuota(sol.read_text(encoding="utf-8"))
        if a.verifica:
            # basta che il file esista e che le funzioni siano le stesse
            if not es.exists():
                print(f"manca {es.relative_to(RADICE)}")
                problemi += 1
                continue
            if nomi(es.read_text(encoding="utf-8")) != nomi(nuovo):
                print(f"funzioni diverse fra {es.relative_to(RADICE)} e le soluzioni")
                problemi += 1
            continue
        if es.exists() and not a.forza:
            print(f"lascio com'è  {es.relative_to(RADICE)}")
            continue
        es.write_text(nuovo, encoding="utf-8")
        print(f"scritto       {es.relative_to(RADICE)}")
    sys.exit(1 if problemi else 0)


if __name__ == "__main__":
    main()
