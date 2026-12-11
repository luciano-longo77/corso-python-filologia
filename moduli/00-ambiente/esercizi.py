# ESERCIZI · scrivi il codice al posto di `raise NotImplementedError`.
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
    raise NotImplementedError("tocca a te")


def versione_testo(versione: tuple) -> str:
    """Rende una versione come testo con i punti: (3, 12, 1) -> "3.12.1"."""
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G2


def leggi_requisiti(testo: str) -> dict:
    """Legge un requirements.txt e restituisce {libreria: vincolo}.

    Si ignorano righe vuote e commenti (anche quelli in fondo a una riga).
    Il vincolo è tutto ciò che segue il nome ("==6.1.3", ">=1.24"), oppure ""
    se non c'è. I nomi si scrivono in minuscolo.

    >>> leggi_requisiti("lxml==6.1.3  # fissata\\n# commento\\nnumpy>=1.24\\npytest")
    {'lxml': '==6.1.3', 'numpy': '>=1.24', 'pytest': ''}
    """
    raise NotImplementedError("tocca a te")


def fissati(requisiti: dict) -> list:
    """Le librerie con versione fissata esattamente (vincolo che comincia con "=="),
    in ordine alfabetico."""
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G3


def conta_righe(percorso) -> int:
    """Numero di righe del file di testo indicato (UTF-8)."""
    raise NotImplementedError("tocca a te")


def main(argv: list) -> int:
    """Lo script: per ogni file passato stampa "N righe  nome", e restituisce 0.

    Se non è passato nessun file, scrive "uso: esercizi.py FILE..." sullo
    standard error e restituisce 2. Se un file non esiste, stampa
    "manca: nome" sullo standard error, continua con gli altri e alla fine
    restituisce 1.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G4


def nome_modulo(percorso: str) -> str:
    """Il nome con cui un file .py si importa: "build/migrate.py" -> "migrate"."""
    raise NotImplementedError("tocca a te")


def script_python(percorsi: list) -> list:
    """Fra i percorsi, solo quelli che finiscono in .py, ordinati e senza duplicati."""
    raise NotImplementedError("tocca a te")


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
    raise NotImplementedError("tocca a te")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
