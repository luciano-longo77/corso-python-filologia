# ESERCIZI · scrivi il codice al posto di `raise NotImplementedError`.
"""Settimana 5 · XML/TEI con lxml.

Le funzioni di comodo di questo modulo (q, ln, xml_id, local_iter, ana_tokens,
seg_of...) nella settimana 8 diventeranno il modulo condiviso `tei_utils`.
"""
import sys
from pathlib import Path

from lxml import etree
from lxml.isoschematron import Schematron

TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
XMLID = "{" + XML + "}id"
NS = {"tei": TEI}

# ---------------------------------------------------------------- G1


def q(nome: str) -> str:
    """Il nome completo (notazione di Clark) di un elemento TEI.

    q("seg") -> "{http://www.tei-c.org/ns/1.0}seg"
    """
    raise NotImplementedError("tocca a te")


def ln(el) -> str:
    """Il nome locale di un elemento, cioè il tag senza namespace.

    Per l'elemento <seg> del TEI: ln(el) -> "seg".
    """
    raise NotImplementedError("tocca a te")


def xml_id(el):
    """Il valore di @xml:id dell'elemento, oppure None se non ce l'ha."""
    raise NotImplementedError("tocca a te")


def ana_dei_seg(radice) -> dict:
    """Un dizionario {xml:id del seg: valore di @ana} per tutti i <seg> TEI sotto
    `radice` (radice compresa), nell'ordine del documento.

    Se un <seg> non ha @ana, il valore è la stringa vuota "".
    I <seg> senza xml:id si saltano.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G2


def local_iter(radice, nome: str) -> list:
    """Tutti gli elementi sotto `radice` (radice compresa) il cui nome locale è
    `nome`, qualunque sia il loro namespace, nell'ordine del documento.

    Commenti e istruzioni di elaborazione non sono elementi veri: vanno saltati
    (il loro .tag non è una stringa).
    """
    raise NotImplementedError("tocca a te")


def ana_tokens(el) -> list:
    """I valori di @ana dell'elemento, separati agli spazi e senza il "#" iniziale.

    <seg ana="#operation-delimitazione #impact-low"> -> ["operation-delimitazione", "impact-low"]
    Senza @ana -> [].
    """
    raise NotImplementedError("tocca a te")


def letture_del_testimone(radice, sigla: str) -> list:
    """Gli elementi <lem> e <rdg> il cui @wit contiene il puntatore "#" + sigla,
    nell'ordine del documento. Usa xpath con il dizionario NS.

    Attenzione: "#txt-b0" non deve trovare un @wit="#txt-b01" (confronta i
    singoli puntatori, non le sottostringhe).
    """
    raise NotImplementedError("tocca a te")


def seg_of(el):
    """L'xml:id del <seg> TEI più vicino che contiene `el` (o di `el` stesso, se è
    un <seg> con xml:id), risalendo con getparent(). Se non ce n'è nessuno, None.

    I <seg> senza xml:id si saltano: si continua a risalire.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G3

SCARTA = {"del", "rdg"}


def testo_completo(el) -> str:
    """Tutto il testo contenuto in `el`, in ordine, senza i tag (itertext).
    Il .tail di `el` stesso non fa parte del risultato."""
    raise NotImplementedError("tocca a te")


def testo_lettura(el) -> str:
    """Il testo di lettura di `el`: come testo_completo, ma il contenuto degli
    elementi il cui nome locale è in SCARTA (<del>, <rdg>) non si legge.
    Il loro .tail invece sì, perché appartiene al testo che segue.
    Commenti e istruzioni di elaborazione: il loro contenuto non si legge,
    il loro .tail sì.

    "D<subst><del>e</del><add>i</add></subst>venne" -> "Divenne"
    """
    raise NotImplementedError("tocca a te")


def saldato_a_parola(el) -> bool:
    """Come `intra_word` di whitespace_guard: vero se il carattere subito prima di
    `el` oppure quello subito dopo è una lettera.

    Il carattere prima è l'ultimo del .tail del fratello precedente, oppure,
    se `el` è il primo figlio, l'ultimo del .text del genitore. Il carattere
    dopo è il primo del .tail di `el`. Testi mancanti (None) contano come "".
    """
    raise NotImplementedError("tocca a te")


def spazi_spuri(radice) -> list:
    """La logica di whitespace_guard. Per ogni <subst> e <choice> TEI saldato a una
    parola (saldato_a_parola), cerca nodi di testo spuri: non vuoti e fatti di
    soli spazi, oppure contenenti un "\\n".

    Restituisce una lista di tuple (seg, contenitore, dove), nell'ordine del documento:
    - seg: seg_of(contenitore), oppure "(fuori-seg)" se è None;
    - contenitore: "subst" o "choice";
    - dove: "text" se il problema è nel .text del contenitore, altrimenti il nome
      locale del figlio dopo il quale c'è lo spazio (è nel .tail di quel figlio).
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G4


def togli_attributo(radice, nome: str) -> int:
    """Toglie l'attributo `nome` da tutti gli elementi sotto `radice` (radice
    compresa) che ce l'hanno. Restituisce quanti elementi sono stati modificati."""
    raise NotImplementedError("tocca a te")


def normalizza_wit(radice) -> int:
    """Come la correzione F3 di migrate.py: in ogni @wit, ogni puntatore deve
    cominciare con un solo "#" ("txt-b0" e "##txt-b0" diventano "#txt-b0").
    I puntatori restano separati da uno spazio solo.
    Restituisce il numero di elementi il cui @wit è cambiato."""
    raise NotImplementedError("tocca a te")


def rimuovi_conservando_tail(el) -> None:
    """Toglie `el` dall'albero senza perdere il suo .tail, che si attacca al .tail
    del fratello precedente oppure, se `el` è il primo figlio, al .text del genitore.

    <seg>in <pb n="1v"/>questa vita</seg>  ->  <seg>in questa vita</seg>
    """
    raise NotImplementedError("tocca a te")


def serializza(radice) -> str:
    """Il documento come testo, a partire dalla radice: prima la riga
    '<?xml version="1.0" encoding="UTF-8"?>', poi un a capo, poi la radice
    serializzata con etree.tostring(..., encoding="unicode"), poi un a capo finale.
    Le istruzioni di elaborazione prima della radice (<?xml-model?>) restano fuori,
    come in migrate.py."""
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G5

ATTRIBUTI_PUNTATORE = ("target", "corresp", "wit")
SVRL = {"svrl": "http://purl.oclc.org/dsdl/svrl"}


def puntatori_pendenti(radice, attributi=ATTRIBUTI_PUNTATORE) -> list:
    """I puntatori che non risolvono, come check_pointers di impact_index.py.

    Per ogni elemento sotto `radice` e per ogni attributo in `attributi`, ogni
    valore che comincia con "#" deve corrispondere, tolto il "#", a un xml:id
    presente nel documento. I valori senza "#" non si controllano.
    Restituisce una lista di tuple (nome locale, attributo, puntatore) nell'ordine
    del documento, per esempio ("note", "target", "#seg-p9").
    """
    raise NotImplementedError("tocca a te")


def valida_relaxng(documento, percorso_rng) -> list:
    """Valida `documento` (il risultato di etree.parse) con lo schema RelaxNG che sta
    in `percorso_rng`. Restituisce la lista dei messaggi d'errore (.message di ogni
    voce di error_log); lista vuota se il documento è valido."""
    raise NotImplementedError("tocca a te")


def valida_schematron(documento, percorso_sch) -> list:
    """Valida `documento` con lo Schematron che sta in `percorso_sch`. Restituisce i
    testi delle asserzioni fallite (gli elementi svrl:text dentro svrl:failed-assert
    del rapporto SVRL), senza spazi ai lati; lista vuota se il documento è valido.

    Il rapporto si ottiene creando lo Schematron con store_report=True e leggendo
    .validation_report dopo validate(). Il dizionario dei namespace è SVRL.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G5 · mini-progetto


def guardia_testimoni(radice) -> list:
    """Una guardia nuova: ogni <lem> e <rdg> deve dichiarare correttamente i suoi testimoni.

    Testimoni dichiarati: gli xml:id dei <witness> del documento.
    Per ogni <lem> e <rdg>, nell'ordine del documento (seg = seg_of(el), oppure
    "(fuori-seg)"; nome = "lem" o "rdg"):
    - senza @wit  -> "<nome> in seg: @wit mancante"
    - per ogni puntatore t di @wit, nell'ordine:
        - se non comincia con "#"   -> '<nome> in seg: @wit "t" senza #'
        - se, tolto il "#", non è un testimone dichiarato
                                    -> '<nome> in seg: @wit "t" non è un <witness> dichiarato'
    Restituisce la lista dei messaggi; lista vuota se tutto è in ordine.
    """
    raise NotImplementedError("tocca a te")


def main(argv: list) -> int:
    """Lo script della guardia: python3 esercizi.py FILE.xml...

    - senza argomenti: "uso: esercizi.py FILE.xml..." su stderr, restituisce 2;
    - per ogni file: se non esiste, "manca: nome" su stderr e alla fine si
      restituirà 1; altrimenti lo legge con etree.parse e gli applica guardia_testimoni;
      ogni errore si stampa su stdout come "::error::nome: messaggio";
    - alla fine, se c'è stato almeno un errore o un file mancante, restituisce 1;
      altrimenti stampa "Guardia testimoni superata: N file" e restituisce 0.
    """
    raise NotImplementedError("tocca a te")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
