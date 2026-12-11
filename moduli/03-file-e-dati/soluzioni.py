"""Settimana 4 · File e dati tabellari."""
import csv
import io
import json
import sys
from pathlib import Path

import openpyxl

# ---------------------------------------------------------------- G1


def parametri_esempio(file_modulo) -> Path:
    """Riscrive con pathlib la riga 16 di manink/cli.py:

        os.path.join(os.path.dirname(__file__), "modelli", "manink.toml")

    Riceve il percorso di un file (stringa o Path) e restituisce, come Path,
    il file "modelli/manink.toml" nella stessa cartella di quel file.

    parametri_esempio("src/manink/cli.py") -> Path("src/manink/modelli/manink.toml")
    """
    return Path(file_modulo).parent / "modelli" / "manink.toml"


def con_estensione(percorso, estensione: str) -> Path:
    """Lo stesso percorso con un'altra estensione, come Path (in manink/cli.py,
    riga 95, si fa con os.path.splitext). Cambia solo l'ultima estensione.

    con_estensione("uscita/valutazione.txt", ".md")  -> Path("uscita/valutazione.md")
    con_estensione("uscita/valutazione", ".json")    -> Path("uscita/valutazione.json")
    con_estensione("archivio.tar.gz", ".zip")        -> Path("archivio.tar.zip")
    """
    return Path(percorso).with_suffix(estensione)


def file_tei(cartella) -> list:
    """Come la riga 6 di guardia_nfc.py, ma con pathlib: i file che finiscono in
    .xml o in .odd e stanno direttamente dentro `cartella` (non nelle
    sottocartelle). Restituisce una lista di Path in ordine alfabetico.
    """
    c = Path(cartella)
    return sorted(list(c.glob("*.xml")) + list(c.glob("*.odd")))


def xml_nell_albero(cartella) -> list:
    """Tutti i file .xml dentro `cartella` e dentro tutte le sue sottocartelle.

    Restituisce stringhe con il percorso RELATIVO a `cartella`, scritto con "/"
    anche su Windows, in ordine alfabetico:
    ["MC-1/data/testo.xml", "MC-2/data/testo.xml", "indice.xml"]
    """
    c = Path(cartella)
    return sorted(p.relative_to(c).as_posix() for p in c.rglob("*.xml"))


# ---------------------------------------------------------------- G2


def conta(percorso) -> tuple:
    """(numero di righe, numero di parole) di un file di testo UTF-8.

    Apri il file con `with open(...)` e scorrilo riga per riga con un `for`.
    Le parole sono i pezzi che restituisce `riga.split()` (senza argomenti).
    Un file vuoto dà (0, 0).
    """
    righe = 0
    parole = 0
    with open(percorso, encoding="utf-8") as f:
        for riga in f:
            righe += 1
            parole += len(riga.split())
    return righe, parole


def tabella_markdown(intestazioni: list, righe: list) -> str:
    """Una tabella Markdown come quelle di estrattore_interventi.py.

    tabella_markdown(["elemento", "n"], [["add", 3], ["del", 1]]) ->
        "| elemento | n |\\n|---|---|\\n| add | 3 |\\n| del | 1 |\\n"

    - ogni cella passa per str(), quindi vanno bene anche i numeri;
    - il carattere "|" dentro una cella si scrive "\\|" (altrimenti spezza la
      tabella), come alla riga 142 di estrattore_interventi.py;
    - ogni riga finisce con "\\n", anche l'ultima.
    """
    linee = ["| " + " | ".join(intestazioni) + " |"]
    linee.append("|" + "---|" * len(intestazioni))
    for riga in righe:
        celle = [str(c).replace("|", "\\|") for c in riga]
        linee.append("| " + " | ".join(celle) + " |")
    return "\n".join(linee) + "\n"


def compila_modello(modello: str, valori: dict) -> str:
    """Riempie un modello di testo: ogni "{{chiave}}" diventa valori["chiave"].

    compila_modello("# {{titolo}}\\n", {"titolo": "Interventi"}) -> "# Interventi\\n"

    I segnaposto che non hanno un valore restano come sono.
    """
    testo = modello
    for chiave, valore in valori.items():
        testo = testo.replace("{{" + chiave + "}}", str(valore))
    return testo


def scrivi_testo(percorso, testo: str) -> None:
    """Scrive `testo` nel file, in UTF-8 e con fine riga "\\n" su ogni sistema.

    Se le cartelle che devono contenere il file non esistono, le crea.
    Se il file esiste già, lo sostituisce. Non restituisce niente.
    """
    p = Path(percorso)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)


# ---------------------------------------------------------------- G3

BANDE_N = {"critica", "alta", "media", "bassa"}
BANDE_A = {"alta", "media", "bassa"}


def leggi_bande(percorso) -> dict:
    """Legge una tabella id;banda_N;banda_A come fa impact_index.py --bands
    (righe 133-137) e restituisce {id: (banda_N, banda_A)}.

    - separatore: punto e virgola;
    - il file può avere il BOM o no: aprilo con encoding="utf-8-sig" e newline="";
    - si saltano le righe con meno di tre celle (anche quelle vuote) e quelle
      il cui primo campo comincia con "#";
    - id e bande perdono gli spazi ai lati; le bande vanno in minuscolo.
    """
    bande = {}
    with open(percorso, encoding="utf-8-sig", newline="") as f:
        for riga in csv.reader(f, delimiter=";"):
            if len(riga) < 3 or riga[0].startswith("#"):
                continue
            bande[riga[0].strip()] = (riga[1].strip().lower(), riga[2].strip().lower())
    return bande


def bande_non_valide(bande: dict) -> list:
    """Controlla le bande lette da leggi_bande contro i vocabolari BANDE_N e BANDE_A.

    Restituisce un messaggio per ogni banda fuori vocabolario, nell'ordine
    alfabetico degli id e, per lo stesso id, prima N e poi A:
        "seg-1-04: banda_N 'altissima' fuori vocabolario"
        "seg-1-06: banda_A 'massima' fuori vocabolario"
    Nessun problema -> lista vuota.
    """
    problemi = []
    for sid in sorted(bande):
        banda_n, banda_a = bande[sid]
        if banda_n not in BANDE_N:
            problemi.append(f"{sid}: banda_N '{banda_n}' fuori vocabolario")
        if banda_a not in BANDE_A:
            problemi.append(f"{sid}: banda_A '{banda_a}' fuori vocabolario")
    return problemi


def conta_per_campo(percorso, campo: str) -> dict:
    """Legge un CSV con intestazione (separatore virgola, con o senza BOM) e conta
    quante volte compare ciascun valore della colonna `campo`.

    Usa csv.DictReader. Le celle vuote non si contano.
    conta_per_campo("dati/log_errori.csv", "LIVELLO") -> {"A": 8, "B": 2, "C": 1}
    """
    conteggi = {}
    with open(percorso, encoding="utf-8-sig", newline="") as f:
        for riga in csv.DictReader(f):
            v = riga[campo]
            if v == "":
                continue
            conteggi[v] = conteggi.get(v, 0) + 1
    return conteggi


def rendi_csv(righe: list, delimitatore: str = ",") -> str:
    """Riscrive rendi_csv di xlsx_to_csv.py (righe 60-63): trasforma una lista di
    righe (liste di celle) nel testo di un CSV, senza scrivere su disco.

    - usa csv.writer su un io.StringIO;
    - virgolette solo dove servono (csv.QUOTE_MINIMAL);
    - ogni riga finisce con "\\n" (lineterminator="\\n");
    - `delimitatore` è il separatore delle celle.

    rendi_csv([["a", "b"], ["x, y", "z"]]) -> 'a,b\\n"x, y",z\\n'
    """
    buffer = io.StringIO(newline="")
    scrittore = csv.writer(buffer, delimiter=delimitatore,
                           quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    scrittore.writerows(righe)
    return buffer.getvalue()


# ---------------------------------------------------------------- G4


def salva_parametri(percorso, parametri: dict) -> None:
    """Salva un dizionario di parametri in JSON, in forma stabile e leggibile:

    - UTF-8, accenti scritti come tali (ensure_ascii=False);
    - rientro di 2 spazi (indent=2);
    - chiavi in ordine alfabetico (sort_keys=True);
    - un "\\n" finale, come in ogni file di testo ben fatto.
    """
    with open(percorso, "w", encoding="utf-8", newline="\n") as f:
        json.dump(parametri, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")


def carica_parametri(percorso, predefiniti: dict) -> dict:
    """Come la configurazione di guardia_apparato.py (righe 44-50): parte da una
    COPIA di `predefiniti` e, se il file JSON esiste, sovrascrive le chiavi che
    il file contiene. Se il file non esiste restituisce la copia dei predefiniti.

    Il dizionario `predefiniti` non deve cambiare.
    """
    parametri = dict(predefiniti)
    p = Path(percorso)
    if p.exists():
        with open(p, encoding="utf-8") as f:
            parametri.update(json.load(f))
    return parametri


def celle_fuori_vocabolario(percorso, foglio: str, intestazione: str, vocabolario: set) -> list:
    """Le coordinate (come "B4") delle celle della colonna `intestazione` del
    foglio `foglio` il cui valore non è nel vocabolario.

    - apri il file con openpyxl.load_workbook(percorso, data_only=True);
    - la prima riga del foglio contiene le intestazioni;
    - le celle vuote (valore None) non si segnalano;
    - il valore si confronta così com'è: "A " con uno spazio è fuori vocabolario.
    Le coordinate seguono l'ordine delle righe.
    """
    libro = openpyxl.load_workbook(percorso, data_only=True)
    ws = libro[foglio]
    intestazioni = [cella.value for cella in ws[1]]
    colonna = intestazioni.index(intestazione)
    fuori = []
    for riga in ws.iter_rows(min_row=2):
        cella = riga[colonna]
        if cella.value is None:
            continue
        if cella.value not in vocabolario:
            fuori.append(cella.coordinate)
    return fuori


# ---------------------------------------------------------------- G5

CAMPI_CONTATI = ["LIVELLO", "TIPO_ERRORE", "ESITO"]


def csv_conteggi(conteggi: dict, campo: str) -> str:
    """Il testo CSV di un dizionario di conteggi, in forma riproducibile:
    intestazione `campo,n`, poi una riga per valore in ordine alfabetico.
    Usa rendi_csv.

    csv_conteggi({"B": 2, "A": 8}, "LIVELLO") -> "LIVELLO,n\\nA,8\\nB,2\\n"
    """
    righe = [[campo, "n"]]
    for valore in sorted(conteggi):
        righe.append([valore, conteggi[valore]])
    return rendi_csv(righe)


def scrivi_se_cambiato(percorso, testo: str, verifica: bool = False,
                       encoding: str = "utf-8") -> str:
    """Il cuore di xlsx_to_csv.py: scrive un file derivato solo se serve.

    - se il file esiste e il suo testo è uguale a `testo` -> "allineato"
      (e non tocca il file);
    - altrimenti, in modalità verifica -> "da riallineare" (e non scrive niente);
    - altrimenti crea le cartelle se mancano, scrive `testo` con fine riga "\\n"
      e la codifica indicata -> "scritto".
    Il confronto si fa sul testo letto con read_text, come nello script.
    """
    p = Path(percorso)
    vecchio = None
    if p.exists():
        vecchio = p.read_text(encoding=encoding)
    if vecchio == testo:
        return "allineato"
    if verifica:
        return "da riallineare"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(testo, encoding=encoding, newline="\n")
    return "scritto"


def riallinea(cartella, derivati: dict, verifica: bool = False) -> dict:
    """Riallinea una cartella di CSV derivati, come il `main` di xlsx_to_csv.py.

    `derivati` è {nome_file: testo atteso}. Restituisce {nome_file: esito}:
    - per ogni nome di `derivati`, in ordine alfabetico, l'esito di scrivi_se_cambiato;
    - poi, per ogni *.csv già nella cartella che NON è in `derivati` (un orfano),
      in ordine alfabetico: in verifica "da rimuovere"; altrimenti lo cancella
      e l'esito è "rimosso".
    Se la cartella non esiste e si è in verifica, non la crea.
    """
    c = Path(cartella)
    esiti = {}
    for nome in sorted(derivati):
        esiti[nome] = scrivi_se_cambiato(c / nome, derivati[nome], verifica)
    if c.exists():
        for orfano in sorted(c.glob("*.csv")):
            if orfano.name in derivati:
                continue
            if verifica:
                esiti[orfano.name] = "da rimuovere"
            else:
                orfano.unlink()
                esiti[orfano.name] = "rimosso"
    return esiti


def main(argv: list) -> int:
    """Lo script della settimana: dal log degli errori ai CSV dei conteggi.

    Uso: esercizi.py LOG_CSV CARTELLA [--verifica]

    - se gli argomenti (tolto "--verifica") non sono esattamente due, scrive
      "uso: esercizi.py LOG_CSV CARTELLA [--verifica]" su stderr e restituisce 2;
    - se LOG_CSV non esiste, scrive "manca il file sorgente: LOG_CSV" su stderr
      e restituisce 1;
    - per ogni campo di CAMPI_CONTATI prepara il file "<campo in minuscolo>.csv"
      con csv_conteggi(conta_per_campo(...)), poi chiama riallinea;
    - stampa una riga per file: l'esito allineato a sinistra su 16 caratteri,
      poi il nome ("scritto         livello.csv");
    - in verifica restituisce 1 se almeno un esito non è "allineato", altrimenti 0.
      Senza verifica restituisce 0.
    """
    verifica = "--verifica" in argv
    posizionali = [a for a in argv if a != "--verifica"]
    if len(posizionali) != 2:
        print("uso: esercizi.py LOG_CSV CARTELLA [--verifica]", file=sys.stderr)
        return 2
    sorgente, cartella = posizionali
    if not Path(sorgente).exists():
        print(f"manca il file sorgente: {sorgente}", file=sys.stderr)
        return 1
    derivati = {}
    for campo in CAMPI_CONTATI:
        derivati[campo.lower() + ".csv"] = csv_conteggi(conta_per_campo(sorgente, campo), campo)
    esiti = riallinea(cartella, derivati, verifica)
    da_sistemare = 0
    for nome, esito in esiti.items():
        print(f"{esito:<16}{nome}")
        if esito != "allineato":
            da_sistemare += 1
    if verifica and da_sistemare > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
