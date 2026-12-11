"""Guardia di prova: nessun file XML della cartella deve cominciare con il BOM.

Uso: python3 guardia_bom.py CARTELLA
"""
import sys
from pathlib import Path


def main(argv: list) -> int:
    if len(argv) != 1:
        print("uso: guardia_bom.py CARTELLA", file=sys.stderr)
        return 2
    file_xml = sorted(Path(argv[0]).glob("*.xml"))
    errori = 0
    for f in file_xml:
        if f.read_bytes().startswith(b"\xef\xbb\xbf"):
            print(f"::error file={f.name}::il file comincia con il BOM")
            errori += 1
    if errori:
        return 1
    print(f"Guardia BOM superata ({len(file_xml)} file).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
