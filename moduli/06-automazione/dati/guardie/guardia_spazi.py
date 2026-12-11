"""Guardia di prova: nessuna riga dei file XML deve finire con uno spazio.

Uso: python3 guardia_spazi.py CARTELLA
"""
import sys
from pathlib import Path


def main(argv: list) -> int:
    if len(argv) != 1:
        print("uso: guardia_spazi.py CARTELLA", file=sys.stderr)
        return 2
    file_xml = sorted(Path(argv[0]).glob("*.xml"))
    errori = 0
    for f in file_xml:
        righe = f.read_text(encoding="utf-8").splitlines()
        for numero, riga in enumerate(righe, start=1):
            if riga != riga.rstrip():
                print(f"::error file={f.name},line={numero}::spazio a fine riga")
                errori += 1
    if errori:
        print(f"Guardia spazi: righe con spazi finali: {errori}.", file=sys.stderr)
        return 1
    print(f"Guardia spazi superata ({len(file_xml)} file).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
