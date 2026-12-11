"""Settimana 1 · Ambiente."""
import datetime as dt
import sys
from pathlib import Path

# ---------------------------------------------------------------- G1


def versione_ok(versione: tuple, minima: tuple = (3, 11)) -> bool:
    """Vero se `versione` è almeno `minima`.

    >>> versione_ok((3, 12, 1))
    True
    >>> versione_ok((3, 10, 9))
    False
    """
    return tuple(versione) >= tuple(minima)


def versione_testo(versione: tuple) -> str:
    """Rende una versione come testo con i punti: (3, 12, 1) -> "3.12.1"."""
    return ".".join(str(n) for n in versione)


# ---------------------------------------------------------------- G2


def leggi_requisiti(testo: str) -> dict:
    """Legge un requirements.txt e restituisce {libreria: vincolo}.

    Si ignorano righe vuote e commenti (anche quelli in fondo a una riga).
    Il vincolo è tutto ciò che segue il nome ("==6.1.3", ">=1.24"), oppure ""
    se non c'è. I nomi si scrivono in minuscolo.

    >>> leggi_requisiti("lxml==6.1.3  # fissata\\n# commento\\nnumpy>=1.24\\npytest")
    {'lxml': '==6.1.3', 'numpy': '>=1.24', 'pytest': ''}
    """
    risultato = {}
    for riga in testo.splitlines():
        riga = riga.split("#", 1)[0].strip()
        if not riga:
            continue
        nome = riga
        vincolo = ""
        for i, carattere in enumerate(riga):
            if carattere in "=<>!~":
                nome, vincolo = riga[:i], riga[i:]
                break
        risultato[nome.strip().lower()] = vincolo.strip()
    return risultato


def fissati(requisiti: dict) -> list:
    """Le librerie con versione fissata esattamente (vincolo che comincia con "=="),
    in ordine alfabetico."""
    return sorted(nome for nome, vincolo in requisiti.items() if vincolo.startswith("=="))


# ---------------------------------------------------------------- G3


def conta_righe(percorso) -> int:
    """Numero di righe del file di testo indicato (UTF-8)."""
    return len(Path(percorso).read_text(encoding="utf-8").splitlines())


def main(argv: list) -> int:
    """Lo script: per ogni file passato stampa "N righe  nome", e restituisce 0.

    Se non è passato nessun file, scrive "uso: esercizi.py FILE..." sullo
    standard error e restituisce 2. Se un file non esiste, stampa
    "manca: nome" sullo standard error, continua con gli altri e alla fine
    restituisce 1.
    """
    if not argv:
        print("uso: esercizi.py FILE...", file=sys.stderr)
        return 2
    esito = 0
    for nome in argv:
        if not Path(nome).exists():
            print(f"manca: {nome}", file=sys.stderr)
            esito = 1
            continue
        print(f"{conta_righe(nome)} righe  {nome}")
    return esito


# ---------------------------------------------------------------- G4


def nome_modulo(percorso: str) -> str:
    """Il nome con cui un file .py si importa: "build/migrate.py" -> "migrate"."""
    return Path(percorso).stem


def script_python(percorsi: list) -> list:
    """Fra i percorsi, solo quelli che finiscono in .py, ordinati e senza duplicati."""
    return sorted({p for p in percorsi if Path(p).suffix == ".py"})


# ---------------------------------------------------------------- G5


def valore(cella) -> str:
    """Rende il contenuto di una cella in testo, in modo stabile.

    - None -> ""
    - datetime a mezzanotte -> solo la data, "2026-03-01"
    - datetime con orario -> "2026-03-01 14:30:00"
    - date -> "2026-03-01"
    - float intero (3.0) -> "3"
    - tutto il resto -> str(cella)
    """
    if cella is None:
        return ""
    if isinstance(cella, dt.datetime):
        if cella.time() == dt.time(0, 0):
            return cella.date().isoformat()
        return cella.isoformat(sep=" ")
    if isinstance(cella, dt.date):
        return cella.isoformat()
    if isinstance(cella, float) and cella.is_integer():
        return str(int(cella))
    return str(cella)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
