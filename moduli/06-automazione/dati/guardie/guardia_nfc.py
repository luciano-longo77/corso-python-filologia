"""Guardia di prova: ogni file XML della cartella deve essere in forma Unicode NFC.

Uso: python3 guardia_nfc.py CARTELLA
"""
import sys
import unicodedata
from pathlib import Path


def main(argv: list) -> int:
    if len(argv) != 1:
        print("uso: guardia_nfc.py CARTELLA", file=sys.stderr)
        return 2
    file_xml = sorted(Path(argv[0]).glob("*.xml"))
    errori = 0
    for f in file_xml:
        testo = f.read_text(encoding="utf-8")
        if testo != unicodedata.normalize("NFC", testo):
            print(f"::error file={f.name}::il file non è in forma NFC")
            errori += 1
    if errori:
        return 1
    print(f"Guardia NFC superata ({len(file_xml)} file).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
