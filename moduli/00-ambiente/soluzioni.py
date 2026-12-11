"""Settimana 1 · Ambiente."""
import datetime as dt
import sys
from pathlib import Path

# ---------------------------------------------------------------- G1


def saluto(nome: str) -> str:
    """Restituisce "Ciao, " seguito dal nome e da un punto esclamativo.

    saluto("Teresa") -> "Ciao, Teresa!"
    """
    return "Ciao, " + nome + "!"


def versione_ok(versione: tuple, minima: tuple = (3, 11)) -> bool:
    """Vero se `versione` è almeno `minima`.

    versione_ok((3, 12, 1)) -> True
    versione_ok((3, 10, 9)) -> False
    """
    return versione >= minima


def versione_testo(versione: tuple) -> str:
    """Rende una versione di tre numeri come testo con i punti.

    versione_testo((3, 12, 1)) -> "3.12.1"
    """
    return str(versione[0]) + "." + str(versione[1]) + "." + str(versione[2])


# ---------------------------------------------------------------- G2


def pulisci_riga(riga: str) -> str:
    """Toglie da una riga di requirements.txt il commento (da "#" in poi)
    e gli spazi all'inizio e alla fine.

    pulisci_riga("lxml==6.1.3   # fissata") -> "lxml==6.1.3"
    pulisci_riga("# solo commento") -> ""
    """
    return riga.split("#")[0].strip()


def separa(riga: str) -> tuple:
    """Separa il nome della libreria dal vincolo di versione.

    Si considerano solo i vincoli "==" e ">=". Il nome va in minuscolo.
    separa("lxml==6.1.3") -> ("lxml", "==6.1.3")
    separa("numpy>=1.24") -> ("numpy", ">=1.24")
    separa("Pytest")      -> ("pytest", "")
    """
    if "==" in riga:
        nome, versione = riga.split("==")
        return nome.lower(), "==" + versione
    elif ">=" in riga:
        nome, versione = riga.split(">=")
        return nome.lower(), ">=" + versione
    else:
        return riga.lower(), ""


def leggi_requisiti(testo: str) -> dict:
    """Legge il testo di un requirements.txt e restituisce {libreria: vincolo}.

    Righe vuote e commenti si ignorano. Usa pulisci_riga e separa.
    """
    requisiti = {}
    for riga in testo.splitlines():
        riga = pulisci_riga(riga)
        if riga == "":
            continue
        nome, vincolo = separa(riga)
        requisiti[nome] = vincolo
    return requisiti


# ---------------------------------------------------------------- G3


def conta_righe(percorso) -> int:
    """Numero di righe del file di testo indicato (UTF-8)."""
    testo = Path(percorso).read_text(encoding="utf-8")
    return len(testo.splitlines())


def main(argv: list) -> int:
    """Lo script: per ogni file passato stampa "N righe  nome", e restituisce 0.

    Se non è passato nessun file, scrive "uso: esercizi.py FILE..." sullo
    standard error e restituisce 2. Se un file non esiste, stampa
    "manca: nome" sullo standard error, continua con gli altri e alla fine
    restituisce 1.
    """
    if len(argv) == 0:
        print("uso: esercizi.py FILE...", file=sys.stderr)
        return 2
    esito = 0
    for nome in argv:
        if not Path(nome).exists():
            print("manca: " + nome, file=sys.stderr)
            esito = 1
        else:
            print(str(conta_righe(nome)) + " righe  " + nome)
    return esito


# ---------------------------------------------------------------- G4


def nome_modulo(percorso: str) -> str:
    """Il nome con cui un file .py si importa: "build/migrate.py" -> "migrate"."""
    return Path(percorso).stem


def e_script_python(percorso: str) -> bool:
    """Vero se il percorso indica un file Python (finisce in ".py")."""
    return percorso.endswith(".py")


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
