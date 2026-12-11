"""Settimana 6 · Lo script come strumento."""
import argparse
import sys
from pathlib import Path

from lxml import etree

TEI = "{http://www.tei-c.org/ns/1.0}"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"

# ---------------------------------------------------------------- G1


def parser_cooccorrenza() -> argparse.ArgumentParser:
    """L'interfaccia di cooccurrence_guard.py, rifatta con argparse.

    La guardia originale legge due argomenti a mano da sys.argv, entrambi
    facoltativi e con un valore predefinito. Qui diventano due posizionali con
    nargs="?":

    - prog: "cooccurrence_guard"
    - description: "Guardia di co-occorrenza @ana sui <seg>."
    - posizionale "testo", facoltativo, type=Path,
      default Path("tei/text/castello-anima-teiText.xml")
    - posizionale "tassonomia", facoltativo, type=Path,
      default Path("tei/taxonomy/tassonomia-gh.xml")

    parse_args([])            -> testo e tassonomia ai valori predefiniti
    parse_args(["a.xml"])     -> testo = Path("a.xml"), tassonomia predefinita
    """
    parser = argparse.ArgumentParser(
        prog="cooccurrence_guard",
        description="Guardia di co-occorrenza @ana sui <seg>.",
    )
    parser.add_argument("testo", nargs="?", type=Path,
                        default=Path("tei/text/castello-anima-teiText.xml"),
                        help="il file TEI da controllare")
    parser.add_argument("tassonomia", nargs="?", type=Path,
                        default=Path("tei/taxonomy/tassonomia-gh.xml"),
                        help="la tassonomia degli assi interpretativi")
    return parser


def costruisci_parser() -> argparse.ArgumentParser:
    """Il parser dello strumento «conta_tei», che conta gli elementi di uno o più file TEI.

    - prog: "conta_tei"
    - description: "Conta gli elementi TEI di uno o più file."
    - posizionale "file": uno o più (nargs="+"), type=Path
    - opzione "-e" / "--elemento": il nome dell'elemento da contare, default "seg"
    - opzione "-t" / "--totale": interruttore (store_true): stampa solo il totale

    parse_args(["a.xml"]) -> file=[Path("a.xml")], elemento="seg", totale=False
    """
    parser = argparse.ArgumentParser(
        prog="conta_tei",
        description="Conta gli elementi TEI di uno o più file.",
    )
    parser.add_argument("file", nargs="+", type=Path, help="uno o più file TEI")
    parser.add_argument("-e", "--elemento", default="seg",
                        help="l'elemento da contare (predefinito: seg)")
    parser.add_argument("-t", "--totale", action="store_true",
                        help="stampa solo il totale")
    return parser


def main_conta(argv=None) -> int:
    """Lo strumento conta_tei: legge gli argomenti con costruisci_parser().

    Per ogni file conta gli elementi TEI con quel nome (in tutto il documento) e
    stampa una riga "N elemento  nome_del_file", per esempio "3 seg  buono.xml".
    Con --totale stampa invece una sola riga "N elemento in tutto",
    per esempio "5 seg in tutto". Restituisce 0.
    """
    args = costruisci_parser().parse_args(argv)
    totale = 0
    for percorso in args.file:
        radice = etree.parse(percorso).getroot()
        n = len(list(radice.iter(TEI + args.elemento)))
        totale = totale + n
        if not args.totale:
            print(f"{n} {args.elemento}  {percorso.name}")
    if args.totale:
        print(f"{totale} {args.elemento} in tutto")
    return 0


# ---------------------------------------------------------------- G2


def comando_conta(args) -> int:
    """Il sottocomando «tei conta»: per ogni file in args.file stampa
    "N elemento  nome_del_file" (come main_conta senza --totale).
    L'elemento è in args.elemento. Restituisce 0.
    """
    for percorso in args.file:
        radice = etree.parse(percorso).getroot()
        n = len(list(radice.iter(TEI + args.elemento)))
        print(f"{n} {args.elemento}  {percorso.name}")
    return 0


def comando_ids(args) -> int:
    """Il sottocomando «tei ids»: stampa, uno per riga e nell'ordine del
    documento, gli xml:id di tutti gli elementi che ne hanno uno nel file
    args.file (un solo file). Restituisce 0.
    """
    radice = etree.parse(args.file).getroot()
    for el in radice.iter():
        valore = el.get(XMLID)
        if valore is not None:
            print(valore)
    return 0


def parser_tei() -> argparse.ArgumentParser:
    """Il parser dello strumento «tei», con due sottocomandi obbligatori.

    - prog: "tei"; description: "Piccoli strumenti per file TEI."
    - add_subparsers con dest="comando" e required=True
    - sottocomando "conta" (help "conta gli elementi"):
        posizionale "file" (nargs="+", type=Path),
        opzione "-e"/"--elemento" con default "seg",
        set_defaults(funzione=comando_conta)
    - sottocomando "ids" (help "elenca gli xml:id"):
        posizionale "file" (uno solo, type=Path),
        set_defaults(funzione=comando_ids)
    """
    parser = argparse.ArgumentParser(prog="tei", description="Piccoli strumenti per file TEI.")
    sotto = parser.add_subparsers(dest="comando", required=True)

    conta = sotto.add_parser("conta", help="conta gli elementi")
    conta.add_argument("file", nargs="+", type=Path)
    conta.add_argument("-e", "--elemento", default="seg")
    conta.set_defaults(funzione=comando_conta)

    ids = sotto.add_parser("ids", help="elenca gli xml:id")
    ids.add_argument("file", type=Path)
    ids.set_defaults(funzione=comando_ids)
    return parser


def main_tei(argv=None) -> int:
    """Lo strumento «tei»: legge gli argomenti con parser_tei() e chiama la
    funzione del sottocomando scelto, restituendo il suo risultato."""
    args = parser_tei().parse_args(argv)
    return args.funzione(args)


# ---------------------------------------------------------------- G3


def problemi_seg(radice) -> list:
    """I problemi dei <seg> TEI sotto `radice`, come lista di coppie (riga, messaggio).

    Per ogni <seg>, nell'ordine del documento (la riga è seg.sourceline):
    - se non ha xml:id:                        (riga, "seg senza xml:id")
    - per ogni token di @ana che non comincia con "#":
        (riga, "ID: token @ana senza '#': TOKEN"), dove ID è l'xml:id del seg
        (o "seg" se non ce l'ha). Esempio: (15, "s3: token @ana senza '#': impact-alto")

    Nessun problema -> lista vuota.
    """
    problemi = []
    for seg in radice.iter(TEI + "seg"):
        riga = seg.sourceline
        ident = seg.get(XMLID)
        if ident is None:
            problemi.append((riga, "seg senza xml:id"))
            ident = "seg"
        for token in seg.get("ana", "").split():
            if not token.startswith("#"):
                problemi.append((riga, f"{ident}: token @ana senza '#': {token}"))
    return problemi


def annotazione(messaggio: str, file: str, riga=None) -> str:
    """La riga che GitHub Actions trasforma in un errore attaccato a un file.

    annotazione("seg senza xml:id", "rotto.xml", 14)
        -> "::error file=rotto.xml,line=14::seg senza xml:id"
    annotazione("XML non ben formato", "a.xml")
        -> "::error file=a.xml::XML non ben formato"
    """
    if riga is None:
        return f"::error file={file}::{messaggio}"
    return f"::error file={file},line={riga}::{messaggio}"


def guardia(argv=None) -> int:
    """La guardia dei <seg> secondo il modello «raccogli, stampa, esci».

    Argomenti: uno o più file (posizionale "file", nargs="+", type=Path;
    prog "guardia_seg").

    1. Per ogni file: lo legge con etree.parse, conta i <seg> e raccoglie i
       problemi con problemi_seg. Non si ferma al primo file con problemi.
    2. Alla fine, se ci sono problemi:
       - stampa su stdout una riga annotazione(messaggio, str(percorso), riga)
         per ciascun problema: il file si indica con il percorso così come
         è stato scritto sulla riga di comando, perché GitHub lo possa ritrovare;
       - stampa "Guardia seg: N problemi in F file." (F = file con almeno un problema);
       - restituisce 1.
    3. Se non ci sono problemi stampa "Guardia seg superata: N seg in F file."
       (F = numero di file controllati) e restituisce 0.
    """
    parser = argparse.ArgumentParser(prog="guardia_seg")
    parser.add_argument("file", nargs="+", type=Path)
    args = parser.parse_args(argv)

    righe_errore = []
    file_con_problemi = 0
    n_seg = 0
    for percorso in args.file:
        radice = etree.parse(percorso).getroot()
        n_seg = n_seg + len(list(radice.iter(TEI + "seg")))
        problemi = problemi_seg(radice)
        if problemi:
            file_con_problemi = file_con_problemi + 1
        for riga, messaggio in problemi:
            righe_errore.append(annotazione(messaggio, str(percorso), riga))

    if righe_errore:
        for r in righe_errore:
            print(r)
        print(f"Guardia seg: {len(righe_errore)} problemi in {file_con_problemi} file.")
        return 1
    print(f"Guardia seg superata: {n_seg} seg in {len(args.file)} file.")
    return 0


# ---------------------------------------------------------------- G4


def leggi_tei(percorso):
    """Legge un file TEI e ne restituisce la radice; se non si può, solleva
    ValueError con un messaggio chiaro, che comincia con il nome del file
    (percorso.name):

    - il file non si può aprire (lxml solleva OSError):
        ValueError("NOME: file non trovato o non leggibile")
    - l'XML non è ben formato (etree.XMLSyntaxError):
        ValueError("NOME: XML non ben formato: " + il messaggio di lxml)
    - la radice non è <TEI> nel namespace TEI:
        ValueError("NOME: non è un documento TEI")

    Le eccezioni originali vanno collegate con `raise ... from e`.
    """
    percorso = Path(percorso)
    try:
        albero = etree.parse(percorso)
    except OSError as e:
        raise ValueError(f"{percorso.name}: file non trovato o non leggibile") from e
    except etree.XMLSyntaxError as e:
        raise ValueError(f"{percorso.name}: XML non ben formato: {e}") from e
    radice = albero.getroot()
    if radice.tag != TEI + "TEI":
        raise ValueError(f"{percorso.name}: non è un documento TEI")
    return radice


def intero_positivo(testo: str) -> int:
    """Converte un testo in un numero intero maggiore di zero.

    intero_positivo("25") -> 25
    intero_positivo("abc") -> ValueError("non è un numero intero: 'abc'")
    intero_positivo("0")   -> ValueError("deve essere maggiore di zero: 0")
    """
    try:
        numero = int(testo)
    except ValueError as e:
        raise ValueError(f"non è un numero intero: {testo!r}") from e
    if numero < 1:
        raise ValueError(f"deve essere maggiore di zero: {numero}")
    return numero


def guardia_robusta(argv=None) -> int:
    """La guardia di G3, resa robusta: un file che non si può leggere non la
    fa più cadere con un traceback.

    Come guardia(), con prog "guardia_seg", ma ogni file si legge con
    leggi_tei dentro un try. Se leggi_tei solleva ValueError:
    - si stampa il messaggio dell'eccezione su stderr, preceduto da "errore: "
      (per esempio "errore: manca.xml: file non trovato o non leggibile");
    - si passa al file successivo.
    Alla fine, su stdout:
    - se ci sono problemi: come in G3, le righe annotazione e
      "Guardia seg: N problemi in F file.";
    - altrimenti, se qualche file non si è potuto leggere:
      "Guardia seg non superata: K file non letti.";
    - altrimenti: "Guardia seg superata: N seg in F file."
    Restituisce 1 se c'è almeno un problema O almeno un file non letto, altrimenti 0.
    """
    parser = argparse.ArgumentParser(prog="guardia_seg")
    parser.add_argument("file", nargs="+", type=Path)
    args = parser.parse_args(argv)

    righe_errore = []
    file_con_problemi = 0
    file_letti = 0
    non_letti = 0
    n_seg = 0
    for percorso in args.file:
        try:
            radice = leggi_tei(percorso)
        except ValueError as e:
            print(f"errore: {e}", file=sys.stderr)
            non_letti = non_letti + 1
            continue
        file_letti = file_letti + 1
        n_seg = n_seg + len(list(radice.iter(TEI + "seg")))
        problemi = problemi_seg(radice)
        if problemi:
            file_con_problemi = file_con_problemi + 1
        for riga, messaggio in problemi:
            righe_errore.append(annotazione(messaggio, str(percorso), riga))

    if righe_errore:
        for r in righe_errore:
            print(r)
        print(f"Guardia seg: {len(righe_errore)} problemi in {file_con_problemi} file.")
        return 1
    if non_letti:
        print(f"Guardia seg non superata: {non_letti} file non letti.")
        return 1
    print(f"Guardia seg superata: {n_seg} seg in {file_letti} file.")
    return 0


# ---------------------------------------------------------------- G5

DESCRIZIONE = """\
Guardia dei <seg> TEI: ogni <seg> deve avere un xml:id e ogni token di @ana
deve cominciare con '#'.

Codici d'uscita: 0 tutto a posto, 1 problemi trovati o file illeggibili,
2 uso sbagliato.
"""

VERSIONE = "guardia_seg 1.0"


def raccogli_file(percorsi: list) -> list:
    """Trasforma i percorsi ricevuti dalla riga di comando nella lista dei file da controllare.

    - un percorso che è una cartella vale per tutti i suoi file *.xml
      (solo quelli direttamente dentro, in ordine alfabetico);
    - qualsiasi altro percorso (anche se non esiste) si tiene così com'è:
      sarà leggi_tei a segnalare il problema.
    L'ordine dei percorsi ricevuti si conserva.

    raccogli_file([Path("dati/corpus"), Path("a.xml")])
        -> [Path("dati/corpus/cap1.xml"), Path("dati/corpus/cap2.xml"), Path("a.xml")]
    """
    risultato = []
    for p in percorsi:
        if p.is_dir():
            risultato.extend(sorted(p.glob("*.xml")))
        else:
            risultato.append(p)
    return risultato


def costruisci_parser_guardia() -> argparse.ArgumentParser:
    """Il parser dello strumento finale.

    - prog "guardia_seg", description=DESCRIZIONE,
      formatter_class=argparse.RawDescriptionHelpFormatter
    - posizionale "percorsi": uno o più (nargs="+"), type=Path, help "file .xml o cartelle"
    - "-q" / "--quiet": store_true, help "stampa solo i problemi"
    - "--massimo": type=intero_positivo, default 100,
      help "quanti problemi mostrare al massimo (predefinito: 100)"
    - "--version": action="version", version=VERSIONE
    """
    parser = argparse.ArgumentParser(
        prog="guardia_seg",
        description=DESCRIZIONE,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("percorsi", nargs="+", type=Path, help="file .xml o cartelle")
    parser.add_argument("-q", "--quiet", action="store_true", help="stampa solo i problemi")
    parser.add_argument("--massimo", type=intero_positivo, default=100,
                        help="quanti problemi mostrare al massimo (predefinito: 100)")
    parser.add_argument("--version", action="version", version=VERSIONE)
    return parser


def main(argv=None) -> int:
    """Lo strumento completo. Si lancia come `python3 esercizi.py PERCORSI...`.

    1. Legge gli argomenti con costruisci_parser_guardia() e trasforma i
       percorsi con raccogli_file.
    2. Se la lista dei file è vuota: "errore: nessun file .xml da controllare"
       su stderr, e restituisce 2.
    3. Per ogni file, come guardia_robusta: leggi_tei dentro un try; se fallisce,
       "errore: MESSAGGIO" su stderr e si va avanti; altrimenti si contano i
       <seg> e si raccolgono i problemi con problemi_seg. Se il file non ha
       problemi e non c'è --quiet, si stampa su stdout "ok  NOME (N seg)".
    4. Alla fine:
       - se ci sono problemi: si stampano su stdout le prime `massimo` righe
         annotazione(...); se ne restano altre, la riga "... e altri K problemi.";
         poi, salvo --quiet, "Guardia seg: N problemi in F file.";
       - altrimenti, se qualche file non si è potuto leggere, salvo --quiet,
         "Guardia seg non superata: K file non letti.";
       - altrimenti, salvo --quiet, "Guardia seg superata: N seg in F file."
         (F = file letti davvero).
    5. Restituisce 1 se ci sono problemi o file non letti, altrimenti 0.
    """
    args = costruisci_parser_guardia().parse_args(argv)
    file_da_controllare = raccogli_file(args.percorsi)
    if not file_da_controllare:
        print("errore: nessun file .xml da controllare", file=sys.stderr)
        return 2

    righe_errore = []
    file_con_problemi = 0
    file_letti = 0
    non_letti = 0
    n_seg = 0
    for percorso in file_da_controllare:
        try:
            radice = leggi_tei(percorso)
        except ValueError as e:
            print(f"errore: {e}", file=sys.stderr)
            non_letti = non_letti + 1
            continue
        file_letti = file_letti + 1
        n = len(list(radice.iter(TEI + "seg")))
        n_seg = n_seg + n
        problemi = problemi_seg(radice)
        if problemi:
            file_con_problemi = file_con_problemi + 1
        elif not args.quiet:
            print(f"ok  {percorso.name} ({n} seg)")
        for riga, messaggio in problemi:
            righe_errore.append(annotazione(messaggio, str(percorso), riga))

    if righe_errore:
        for r in righe_errore[:args.massimo]:
            print(r)
        resto = len(righe_errore) - args.massimo
        if resto > 0:
            print(f"... e altri {resto} problemi.")
        if not args.quiet:
            print(f"Guardia seg: {len(righe_errore)} problemi in {file_con_problemi} file.")
    elif non_letti and not args.quiet:
        print(f"Guardia seg non superata: {non_letti} file non letti.")
    elif not args.quiet:
        print(f"Guardia seg superata: {n_seg} seg in {file_letti} file.")

    if righe_errore or non_letti:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
