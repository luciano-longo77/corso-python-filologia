"""Settimana 7 · Automazione con GitHub Actions.

I workflow si leggono qui come semplice testo, riga per riga, senza librerie
YAML: serve a capirne la struttura (il rientro), non a sostituire GitHub.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------- G1


def rientro(riga: str) -> int:
    """Numero di spazi all'inizio della riga.

    YAML non ammette tabulazioni nel rientro: se fra i caratteri bianchi
    iniziali c'è un "\\t", solleva ValueError.

    rientro("      - name: Prepara Python") -> 6
    rientro("jobs:") -> 0
    rientro("") -> 0
    """
    inizio = len(riga) - len(riga.lstrip())
    if "\t" in riga[:inizio]:
        raise ValueError("tabulazione nel rientro: YAML accetta solo spazi")
    return inizio


def chiavi_principali(testo: str) -> list:
    """Le chiavi di primo livello di un workflow, nell'ordine in cui compaiono.

    Una chiave di primo livello sta su una riga senza rientro e finisce dove
    cominciano i due punti. Righe vuote e commenti (che cominciano con "#")
    si ignorano.

    Per csv-dal-log.yml -> ["name", "on", "permissions", "jobs"]
    """
    chiavi = []
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        if rientro(riga) == 0 and ":" in riga:
            chiavi.append(riga.split(":")[0])
    return chiavi


def nomi_dei_passi(testo: str) -> list:
    """I nomi dei passi (le righe "- name: ..."), nell'ordine.

    Il valore si prende dopo "- name:", senza spazi ai lati e senza le
    virgolette, semplici o doppie, che lo racchiudono. I passi senza nome
    (quelli che cominciano con "- uses:" o "- run:") non compaiono.
    """
    nomi = []
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita.startswith("- name:"):
            valore = pulita[len("- name:"):].strip()
            nomi.append(valore.strip("'\""))
    return nomi


# ---------------------------------------------------------------- G2


def lista_in_linea(valore: str) -> list:
    """Legge una lista YAML scritta su una riga sola, fra parentesi quadre.

    Gli elementi sono separati da virgole; si tolgono spazi e virgolette.
    Se il valore (senza spazi ai lati) non comincia con "[" e non finisce
    con "]", solleva ValueError.

    lista_in_linea('["3.10", "3.11"]') -> ["3.10", "3.11"]
    lista_in_linea("[ main ]")         -> ["main"]
    lista_in_linea("[]")               -> []
    """
    valore = valore.strip()
    if not (valore.startswith("[") and valore.endswith("]")):
        raise ValueError(f"non è una lista in linea: {valore}")
    interno = valore[1:-1]
    return [p.strip().strip("'\"") for p in interno.split(",") if p.strip() != ""]


def eventi(testo: str) -> list:
    """Gli eventi che fanno partire il workflow, cioè le chiavi sotto "on:".

    Tre forme possibili:
    - "on:" seguito da un blocco: gli eventi sono le chiavi rientrate di
      2 spazi, fino alla prossima chiave di primo livello;
    - "on: [push, pull_request]": lista in linea;
    - "on: workflow_dispatch": un evento solo.
    Se manca "on:", restituisce una lista vuota.
    """
    trovati = []
    dentro = False
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        r = rientro(riga)
        if r == 0:
            dentro = False
            if pulita.startswith("on:"):
                resto = pulita[len("on:"):].strip()
                if resto.startswith("["):
                    return lista_in_linea(resto)
                if resto != "":
                    return [resto]
                dentro = True
            continue
        if dentro and r == 2:
            trovati.append(pulita.split(":")[0])
    return trovati


def percorsi(testo: str, evento: str) -> list:
    """La lista `paths` dell'evento indicato ("push", "pull_request", ...).

    L'evento è una chiave rientrata di 2 spazi; il suo blocco finisce alla
    prima riga con rientro di 2 o meno. Dentro il blocco si cerca la riga
    che comincia con "paths:":
    - se dopo i due punti c'è qualcosa, è una lista in linea (lista_in_linea);
    - altrimenti gli elementi sono le righe seguenti che cominciano con "- ".
    Si tolgono spazi e virgolette. Se l'evento o i paths mancano: [].
    """
    risultato = []
    dentro_evento = False
    dentro_paths = False
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        r = rientro(riga)
        if r <= 2:
            dentro_evento = r == 2 and pulita.split(":")[0] == evento
            dentro_paths = False
            continue
        if not dentro_evento:
            continue
        if pulita.startswith("paths:"):
            resto = pulita[len("paths:"):].strip()
            if resto != "":
                return lista_in_linea(resto)
            dentro_paths = True
            continue
        if dentro_paths:
            if pulita.startswith("- "):
                risultato.append(pulita[2:].strip().strip("'\""))
            else:
                dentro_paths = False
    return risultato


def corrisponde(percorso: str, schemi: list) -> bool:
    """Vero se il percorso di un file cambiato corrisponde ad almeno uno schemi.

    Regole (semplificate) dei `paths` di GitHub:
    - "**" vale qualunque sequenza di caratteri, "/" compresi;
    - "*" vale qualunque sequenza di caratteri tranne "/";
    - tutti gli altri caratteri valgono se stessi (il "." è un punto vero);
    - lo schema deve coprire il percorso per intero.

    corrisponde("tei/text/cap1.xml", ["tei/text/**"]) -> True
    corrisponde("data/vecchi/log.xlsx", ["data/*.xlsx"]) -> False
    """
    for schema in schemi:
        pezzi = schema.split("**")
        pezzi_regex = [re.escape(p).replace(r"\*", "[^/]*") for p in pezzi]
        regex = ".*".join(pezzi_regex)
        if re.fullmatch(regex, percorso):
            return True
    return False


# ---------------------------------------------------------------- G3


def versioni_python(testo: str) -> list:
    """I valori di tutte le righe "python-version:", nell'ordine.

    Si tolgono spazi e virgolette. Un'espressione come "${{ matrix.python }}"
    si lascia com'è.

    Per main.yml -> ["3.11", "3.11"]
    """
    versioni = []
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita.startswith("python-version:"):
            valore = pulita[len("python-version:"):].strip()
            versioni.append(valore.strip("'\""))
    return versioni


def censimento(cartella) -> dict:
    """{nome del file: versioni_python(testo)} per ogni *.yml della cartella.

    I file si leggono in UTF-8 e in ordine alfabetico. Anche i file senza
    python-version compaiono, con una lista vuota.
    """
    risultato = {}
    for f in sorted(Path(cartella).glob("*.yml")):
        risultato[f.name] = versioni_python(f.read_text(encoding="utf-8"))
    return risultato


def da_uniformare(censito: dict, scelta: str) -> list:
    """I nomi dei file (in ordine alfabetico) che usano almeno una versione
    diversa da `scelta`.

    Le espressioni che cominciano con "${{" non contano: la versione la
    decide la matrice, non quella riga.
    """
    nomi = []
    for nome, versioni in censito.items():
        if any(v != scelta and not v.startswith("${{") for v in versioni):
            nomi.append(nome)
    return sorted(nomi)


def uniforma(testo: str, nuova: str) -> str:
    """Riscrive ogni "python-version: 3.xx" con la versione `nuova`, fra
    virgolette doppie, lasciando intatto tutto il resto (rientro compreso).

    Si cambiano solo i valori che sono numeri di versione (con o senza
    virgolette, semplici o doppie); "${{ matrix.python }}" resta com'è.

    "          python-version: '3.11'" -> '          python-version: "3.12"'
    """
    return re.sub(r"(python-version:\s*)[\"']?\d+\.\d+[\"']?", r'\1"' + nuova + '"', testo)


# ---------------------------------------------------------------- G4


def espressioni(testo: str) -> list:
    """Il contenuto di ogni espressione ${{ ... }}, senza spazi ai lati,
    nell'ordine in cui compare. Più espressioni sulla stessa riga contano
    separatamente.

    espressioni("python-version: ${{ matrix.python }}") -> ["matrix.python"]
    """
    return [e.strip() for e in re.findall(r"\$\{\{(.*?)\}\}", testo)]


def variabili_env(testo: str) -> dict:
    """Le variabili del blocco "env:" di primo livello: {NOME: valore}.

    Il blocco comincia con la riga "env:" senza rientro e finisce alla
    prossima riga senza rientro. Dentro, i commenti si ignorano; ogni riga
    "NOME: valore" si divide al primo ":" soltanto (il valore potrebbe
    contenerne altri). Spazi e virgolette intorno al valore si tolgono.
    I blocchi env: rientrati (di un job o di un passo) non contano.
    """
    variabili = {}
    dentro = False
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        if rientro(riga) == 0:
            dentro = pulita == "env:"
            continue
        if dentro:
            nome, valore = pulita.split(":", 1)
            variabili[nome.strip()] = valore.strip().strip("'\"")
    return variabili


def annotazione(livello: str, messaggio: str, file=None, riga=None) -> str:
    """Una riga di annotazione per GitHub Actions.

    livello deve essere "error", "warning" o "notice", altrimenti ValueError.
    annotazione("error", "manca il file")                 -> "::error::manca il file"
    annotazione("warning", "vuoto", file="a.xml")         -> "::warning file=a.xml::vuoto"
    annotazione("error", "spazio", file="a.xml", riga=3)  -> "::error file=a.xml,line=3::spazio"
    I parametri file e line, quando ci sono, vanno in quest'ordine, separati
    da una virgola.
    """
    if livello not in ("error", "warning", "notice"):
        raise ValueError(f"livello sconosciuto: {livello}")
    parametri = []
    if file is not None:
        parametri.append(f"file={file}")
    if riga is not None:
        parametri.append(f"line={riga}")
    if parametri:
        return f"::{livello} {','.join(parametri)}::{messaggio}"
    return f"::{livello}::{messaggio}"


def lancia(argomenti: list, cartella=None) -> dict:
    """Lancia un programma e ne raccoglie l'esito, senza mai interrompersi.

    Usa subprocess.run con capture_output=True e text=True; `cartella`, se
    data, è la cartella di lavoro del programma (cwd). Restituisce
    {"codice": codice d'uscita, "stdout": testo, "stderr": testo}.
    Se il programma non esiste (FileNotFoundError), restituisce codice 127,
    stdout "" e stderr "comando non trovato: " seguito dal nome del programma.
    """
    try:
        esito = subprocess.run(argomenti, capture_output=True, text=True, cwd=cartella)
    except FileNotFoundError:
        return {"codice": 127, "stdout": "", "stderr": f"comando non trovato: {argomenti[0]}"}
    return {"codice": esito.returncode, "stdout": esito.stdout, "stderr": esito.stderr}


# ---------------------------------------------------------------- G5


def esegui_guardie(script: list, argomenti: list) -> list:
    """Lancia ogni guardia, nell'ordine dato, con lo stesso Python del corso:
    [sys.executable, percorso della guardia, *argomenti].

    Non si ferma al primo fallimento. Per ogni guardia restituisce il
    dizionario di `lancia` con in più la chiave "nome" (il nome del file,
    per esempio "guardia_nfc.py").
    """
    risultati = []
    for percorso in script:
        risultato = lancia([sys.executable, str(percorso), *argomenti])
        risultato["nome"] = Path(percorso).name
        risultati.append(risultato)
    return risultati


def codice_finale(risultati: list) -> int:
    """0 se tutte le guardie hanno codice 0 (anche se non ce n'è nessuna), altrimenti 1."""
    if all(r["codice"] == 0 for r in risultati):
        return 0
    return 1


def rapporto(risultati: list) -> str:
    """Il rapporto in Markdown. Esempio con due guardie, una fallita:

        # Rapporto delle guardie
        (riga vuota)
        | Guardia | Esito | Codice |
        |---|---|---|
        | guardia_nfc.py | superata | 0 |
        | guardia_spazi.py | FALLITA | 1 |
        (riga vuota)
        Guardie superate: 1 su 2.

    Poi, per ogni guardia fallita: una riga vuota, "## nome", una riga
    vuota, poi fra due righe "```" il testo stdout + stderr senza spazi ai
    lati (o "(nessun messaggio)" se è vuoto).
    Le righe si uniscono con "\\n" e il testo finisce con un "\\n".
    """
    righe = ["# Rapporto delle guardie", "", "| Guardia | Esito | Codice |", "|---|---|---|"]
    superate = 0
    for r in risultati:
        if r["codice"] == 0:
            esito = "superata"
            superate += 1
        else:
            esito = "FALLITA"
        righe.append(f"| {r['nome']} | {esito} | {r['codice']} |")
    righe.append("")
    righe.append(f"Guardie superate: {superate} su {len(risultati)}.")
    for r in risultati:
        if r["codice"] == 0:
            continue
        messaggi = (r["stdout"] + r["stderr"]).strip()
        if messaggi == "":
            messaggi = "(nessun messaggio)"
        righe += ["", f"## {r['nome']}", "", "```", messaggi, "```"]
    return "\n".join(righe) + "\n"


def main(argv: list) -> int:
    """Lo script del mini-progetto:

        python3 esercizi.py CARTELLA_GUARDIE CARTELLA_TESTI [-o RAPPORTO]

    Lancia ogni *.py di CARTELLA_GUARDIE (in ordine alfabetico) passando
    CARTELLA_TESTI come argomento, stampa una riga per guardia
    ("superata  nome" oppure "FALLITA   nome"), scrive il rapporto in
    RAPPORTO (predefinito: rapporto.md, in UTF-8) e restituisce
    codice_finale.
    Se la cartella non contiene guardie, scrive "nessuna guardia in ..." su
    stderr e restituisce 2, senza scrivere il rapporto.
    """
    parser = argparse.ArgumentParser(description="Lancia tutte le guardie e scrive un rapporto.")
    parser.add_argument("guardie", help="cartella che contiene le guardie (*.py)")
    parser.add_argument("testi", help="cartella da passare a ogni guardia")
    parser.add_argument("-o", "--rapporto", default="rapporto.md", help="file del rapporto")
    args = parser.parse_args(argv)

    script = sorted(Path(args.guardie).glob("*.py"))
    if not script:
        print(f"nessuna guardia in {args.guardie}", file=sys.stderr)
        return 2
    risultati = esegui_guardie(script, [args.testi])
    for r in risultati:
        if r["codice"] == 0:
            print(f"superata  {r['nome']}")
        else:
            print(f"FALLITA   {r['nome']}")
    Path(args.rapporto).write_text(rapporto(risultati), encoding="utf-8")
    return codice_finale(risultati)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
