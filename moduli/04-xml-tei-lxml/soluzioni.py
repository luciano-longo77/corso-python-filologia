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
    return "{" + TEI + "}" + nome


def ln(el) -> str:
    """Il nome locale di un elemento, cioè il tag senza namespace.

    Per l'elemento <seg> del TEI: ln(el) -> "seg".
    """
    return etree.QName(el).localname


def xml_id(el):
    """Il valore di @xml:id dell'elemento, oppure None se non ce l'ha."""
    return el.get(XMLID)


def ana_dei_seg(radice) -> dict:
    """Un dizionario {xml:id del seg: valore di @ana} per tutti i <seg> TEI sotto
    `radice` (radice compresa), nell'ordine del documento.

    Se un <seg> non ha @ana, il valore è la stringa vuota "".
    I <seg> senza xml:id si saltano.
    """
    risultato = {}
    for seg in radice.iter(q("seg")):
        identificatore = xml_id(seg)
        if identificatore is None:
            continue
        risultato[identificatore] = seg.get("ana", "")
    return risultato


# ---------------------------------------------------------------- G2


def local_iter(radice, nome: str) -> list:
    """Tutti gli elementi sotto `radice` (radice compresa) il cui nome locale è
    `nome`, qualunque sia il loro namespace, nell'ordine del documento.

    Commenti e istruzioni di elaborazione non sono elementi veri: vanno saltati
    (il loro .tag non è una stringa).
    """
    return [e for e in radice.iter() if isinstance(e.tag, str) and ln(e) == nome]


def ana_tokens(el) -> list:
    """I valori di @ana dell'elemento, separati agli spazi e senza il "#" iniziale.

    <seg ana="#operation-delimitazione #impact-low"> -> ["operation-delimitazione", "impact-low"]
    Senza @ana -> [].
    """
    return [t.lstrip("#") for t in el.get("ana", "").split()]


def letture_del_testimone(radice, sigla: str) -> list:
    """Gli elementi <lem> e <rdg> il cui @wit contiene il puntatore "#" + sigla,
    nell'ordine del documento. Usa xpath con il dizionario NS.

    Attenzione: "#txt-b0" non deve trovare un @wit="#txt-b01" (confronta i
    singoli puntatori, non le sottostringhe).
    """
    trovati = []
    for el in radice.xpath("//tei:lem | //tei:rdg", namespaces=NS):
        if "#" + sigla in el.get("wit", "").split():
            trovati.append(el)
    return trovati


def seg_of(el):
    """L'xml:id del <seg> TEI più vicino che contiene `el` (o di `el` stesso, se è
    un <seg> con xml:id), risalendo con getparent(). Se non ce n'è nessuno, None.

    I <seg> senza xml:id si saltano: si continua a risalire.
    """
    p = el
    while p is not None:
        if p.tag == q("seg") and xml_id(p):
            return xml_id(p)
        p = p.getparent()
    return None


# ---------------------------------------------------------------- G3

SCARTA = {"del", "rdg"}


def testo_completo(el) -> str:
    """Tutto il testo contenuto in `el`, in ordine, senza i tag (itertext).
    Il .tail di `el` stesso non fa parte del risultato."""
    return "".join(el.itertext())


def testo_lettura(el) -> str:
    """Il testo di lettura di `el`: come testo_completo, ma il contenuto degli
    elementi il cui nome locale è in SCARTA (<del>, <rdg>) non si legge.
    Il loro .tail invece sì, perché appartiene al testo che segue.
    Commenti e istruzioni di elaborazione: il loro contenuto non si legge,
    il loro .tail sì.

    "D<subst><del>e</del><add>i</add></subst>venne" -> "Divenne"
    """
    parti = [el.text or ""]
    for figlio in el:
        if isinstance(figlio.tag, str) and ln(figlio) not in SCARTA:
            parti.append(testo_lettura(figlio))
        parti.append(figlio.tail or "")
    return "".join(parti)


def saldato_a_parola(el) -> bool:
    """Come `intra_word` di whitespace_guard: vero se il carattere subito prima di
    `el` oppure quello subito dopo è una lettera.

    Il carattere prima è l'ultimo del .tail del fratello precedente, oppure,
    se `el` è il primo figlio, l'ultimo del .text del genitore. Il carattere
    dopo è il primo del .tail di `el`. Testi mancanti (None) contano come "".
    """
    precedente = el.getprevious()
    if precedente is not None:
        prima = precedente.tail or ""
    else:
        prima = el.getparent().text or ""
    dopo = el.tail or ""
    return prima[-1:].isalpha() or dopo[:1].isalpha()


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
    problemi = []
    for el in radice.iter(q("subst"), q("choice")):
        if not saldato_a_parola(el):
            continue
        seg = seg_of(el) or "(fuori-seg)"
        da_controllare = [("text", el.text)] + [(ln(figlio), figlio.tail) for figlio in el]
        for dove, s in da_controllare:
            if s and (s.strip() == "" or "\n" in s):
                problemi.append((seg, ln(el), dove))
    return problemi


# ---------------------------------------------------------------- G4


def togli_attributo(radice, nome: str) -> int:
    """Toglie l'attributo `nome` da tutti gli elementi sotto `radice` (radice
    compresa) che ce l'hanno. Restituisce quanti elementi sono stati modificati."""
    n = 0
    for el in radice.iter():
        if el.get(nome) is not None:
            del el.attrib[nome]
            n += 1
    return n


def normalizza_wit(radice) -> int:
    """Come la correzione F3 di migrate.py: in ogni @wit, ogni puntatore deve
    cominciare con un solo "#" ("txt-b0" e "##txt-b0" diventano "#txt-b0").
    I puntatori restano separati da uno spazio solo.
    Restituisce il numero di elementi il cui @wit è cambiato."""
    n = 0
    for el in radice.xpath("//*[@wit]"):
        vecchi = el.get("wit").split()
        nuovi = ["#" + t.lstrip("#") for t in vecchi]
        if nuovi != vecchi:
            el.set("wit", " ".join(nuovi))
            n += 1
    return n


def rimuovi_conservando_tail(el) -> None:
    """Toglie `el` dall'albero senza perdere il suo .tail, che si attacca al .tail
    del fratello precedente oppure, se `el` è il primo figlio, al .text del genitore.

    <seg>in <pb n="1v"/>questa vita</seg>  ->  <seg>in questa vita</seg>
    """
    genitore = el.getparent()
    precedente = el.getprevious()
    coda = el.tail or ""
    if precedente is not None:
        precedente.tail = (precedente.tail or "") + coda
    else:
        genitore.text = (genitore.text or "") + coda
    genitore.remove(el)


def serializza(radice) -> str:
    """Il documento come testo, a partire dalla radice: prima la riga
    '<?xml version="1.0" encoding="UTF-8"?>', poi un a capo, poi la radice
    serializzata con etree.tostring(..., encoding="unicode"), poi un a capo finale.
    Le istruzioni di elaborazione prima della radice (<?xml-model?>) restano fuori,
    come in migrate.py."""
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            + etree.tostring(radice, encoding="unicode") + "\n")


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
    ids = {xml_id(e) for e in radice.iter() if isinstance(e.tag, str) and xml_id(e)}
    pendenti = []
    for el in radice.iter():
        if not isinstance(el.tag, str):
            continue
        for attr in attributi:
            for ref in el.get(attr, "").split():
                if ref.startswith("#") and ref[1:] not in ids:
                    pendenti.append((ln(el), attr, ref))
    return pendenti


def valida_relaxng(documento, percorso_rng) -> list:
    """Valida `documento` (il risultato di etree.parse) con lo schema RelaxNG che sta
    in `percorso_rng`. Restituisce la lista dei messaggi d'errore (.message di ogni
    voce di error_log); lista vuota se il documento è valido."""
    schema = etree.RelaxNG(etree.parse(str(percorso_rng)))
    if schema.validate(documento):
        return []
    return [errore.message for errore in schema.error_log]


def valida_schematron(documento, percorso_sch) -> list:
    """Valida `documento` con lo Schematron che sta in `percorso_sch`. Restituisce i
    testi delle asserzioni fallite (gli elementi svrl:text dentro svrl:failed-assert
    del rapporto SVRL), senza spazi ai lati; lista vuota se il documento è valido.

    Il rapporto si ottiene creando lo Schematron con store_report=True e leggendo
    .validation_report dopo validate(). Il dizionario dei namespace è SVRL.
    """
    schema = Schematron(etree.parse(str(percorso_sch)), store_report=True)
    if schema.validate(documento):
        return []
    rapporto = schema.validation_report
    testi = rapporto.xpath("//svrl:failed-assert/svrl:text", namespaces=SVRL)
    return [t.text.strip() for t in testi]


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
    testimoni = {xml_id(w) for w in radice.iter(q("witness"))}
    errori = []
    for el in radice.iter(q("lem"), q("rdg")):
        dove = f"<{ln(el)}> in {seg_of(el) or '(fuori-seg)'}"
        wit = el.get("wit")
        if wit is None:
            errori.append(f"{dove}: @wit mancante")
            continue
        for t in wit.split():
            if not t.startswith("#"):
                errori.append(f'{dove}: @wit "{t}" senza #')
            elif t[1:] not in testimoni:
                errori.append(f'{dove}: @wit "{t}" non è un <witness> dichiarato')
    return errori


def main(argv: list) -> int:
    """Lo script della guardia: python3 esercizi.py FILE.xml...

    - senza argomenti: "uso: esercizi.py FILE.xml..." su stderr, restituisce 2;
    - per ogni file: se non esiste, "manca: nome" su stderr e alla fine si
      restituirà 1; altrimenti lo legge con etree.parse e gli applica guardia_testimoni;
      ogni errore si stampa su stdout come "::error::nome: messaggio";
    - alla fine, se c'è stato almeno un errore o un file mancante, restituisce 1;
      altrimenti stampa "Guardia testimoni superata: N file" e restituisce 0.
    """
    if len(argv) == 0:
        print("uso: esercizi.py FILE.xml...", file=sys.stderr)
        return 2
    esito = 0
    for nome in argv:
        if not Path(nome).exists():
            print("manca: " + nome, file=sys.stderr)
            esito = 1
            continue
        radice = etree.parse(nome).getroot()
        for errore in guardia_testimoni(radice):
            print(f"::error::{nome}: {errore}")
            esito = 1
    if esito == 0:
        print(f"Guardia testimoni superata: {len(argv)} file")
    return esito


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
