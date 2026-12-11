"""Settimana 9 · I bersagli: le funzioni che i tuoi test devono controllare.

Negli esercizi «verifica_...» non scrivi la funzione: scrivi il suo TEST.
Il test riceve la funzione da controllare come argomento `f`, e i test del
corso lo lanciano più volte:

- contro la versione GIUSTA, che il tuo test deve lasciar passare;
- contro alcune versioni SBAGLIATE, ognuna con un errore tipico (molti sono
  errori che l'AI commette davvero), che il tuo test deve bocciare.

Una versione sbagliata è «bocciata» se il tuo test diventa rosso: un `assert`
che fallisce, un `pytest.raises` che non vede arrivare l'errore, oppure
un'eccezione imprevista.

Consiglio: scrivi il test partendo dalla docstring (la trovi uguale in
esercizi.py) e senza leggere le versioni sbagliate. Se una versione sbagliata
sopravvive, pytest ti dice quale e con che errore: solo allora vieni qui a
guardarla. È lo stesso principio di run_regression.py del Castello: i dati
buoni devono passare, quelli cattivi devono essere respinti.

Le versioni sbagliate stanno nei dizionari ..._SBAGLIATE:
    {nome breve: (funzione, descrizione dell'errore)}
"""
import unicodedata
from pathlib import Path

from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"


# ================================================================ G1 · puntatori


def puntatori(valore):
    """Gli identificatori a cui punta un attributo come @wit o @ana.

    Si tengono solo i riferimenti locali (quelli che cominciano con "#"),
    senza il "#", nell'ordine in cui compaiono. None o "" -> [].

    puntatori("#T1 #T2")            -> ["T1", "T2"]
    puntatori("#T2 http://x.org/a") -> ["T2"]
    puntatori(None)                 -> []
    """
    return [t[1:] for t in (valore or "").split() if t.startswith("#")]


def _puntatori_prende_tutto(valore):
    return [t[1:] for t in (valore or "").split()]


def _puntatori_tiene_cancelletto(valore):
    return [t for t in (valore or "").split() if t.startswith("#")]


def _puntatori_ordina(valore):
    return sorted({t[1:] for t in (valore or "").split() if t.startswith("#")})


def _puntatori_vuoto_none(valore):
    if not valore:
        return None
    return [t[1:] for t in valore.split() if t.startswith("#")]


PUNTATORI_SBAGLIATE = {
    "prende-tutto": (_puntatori_prende_tutto,
                     "prende anche i valori senza '#', come un URL esterno, e ne taglia "
                     "la prima lettera"),
    "tiene-cancelletto": (_puntatori_tiene_cancelletto,
                          "restituisce le sigle con il '#' davanti: '#T1' invece di 'T1'"),
    "ordina": (_puntatori_ordina,
               "riordina le sigle e toglie i doppioni: '#T2 #T1' diventa ['T1', 'T2']"),
    "vuoto-none": (_puntatori_vuoto_none,
                   "con None o con la stringa vuota restituisce None invece di []"),
}


# ================================================================ G1 · banda_n


def banda_n(x):
    """Decimale -> banda N: >= 0.85 critica, >= 0.65 alta, >= 0.45 media, sotto bassa."""
    if x >= 0.85:
        return "critica"
    if x >= 0.65:
        return "alta"
    if x >= 0.45:
        return "media"
    return "bassa"


def _banda_maggiore_085(x):
    if x > 0.85:
        return "critica"
    if x >= 0.65:
        return "alta"
    if x >= 0.45:
        return "media"
    return "bassa"


def _banda_maggiore_065(x):
    if x >= 0.85:
        return "critica"
    if x > 0.65:
        return "alta"
    if x >= 0.45:
        return "media"
    return "bassa"


def _banda_maggiore_045(x):
    if x >= 0.85:
        return "critica"
    if x >= 0.65:
        return "alta"
    if x > 0.45:
        return "media"
    return "bassa"


def _banda_soglia_070(x):
    if x >= 0.85:
        return "critica"
    if x >= 0.70:
        return "alta"
    if x >= 0.45:
        return "media"
    return "bassa"


BANDA_SBAGLIATE = {
    "maggiore-085": (_banda_maggiore_085, "usa > invece di >= sulla soglia 0.85"),
    "maggiore-065": (_banda_maggiore_065, "usa > invece di >= sulla soglia 0.65"),
    "maggiore-045": (_banda_maggiore_045, "usa > invece di >= sulla soglia 0.45"),
    "soglia-070": (_banda_soglia_070, "la soglia di 'alta' è 0.70 invece di 0.65"),
}


# ================================================================ G2 · leggi_sigle


def leggi_sigle(percorso):
    """Legge un file di sigle dei testimoni (UTF-8), una per riga:

        # testimoni del Castello
        T1 = Palermo, BCP, 2 Qq E 29

    - le righe vuote e quelle che cominciano con "#" si ignorano;
    - sigla e descrizione perdono gli spazi ai bordi;
    - solo il primo "=" separa: la descrizione può contenere altri "=";
    - una riga senza "=" -> ValueError; una sigla ripetuta -> ValueError.

    Restituisce {sigla: descrizione}.
    """
    sigle = {}
    righe = Path(percorso).read_text(encoding="utf-8").splitlines()
    for numero, riga in enumerate(righe, start=1):
        riga = riga.strip()
        if riga == "" or riga.startswith("#"):
            continue
        if "=" not in riga:
            raise ValueError(f"riga {numero}: manca '='")
        sigla, descrizione = riga.split("=", 1)
        sigla = sigla.strip()
        if sigla in sigle:
            raise ValueError(f"riga {numero}: sigla ripetuta {sigla}")
        sigle[sigla] = descrizione.strip()
    return sigle


def _sigle_con_commenti(percorso):
    sigle = {}
    for riga in Path(percorso).read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga == "":
            continue
        if "=" not in riga:
            raise ValueError("manca '='")
        sigla, descrizione = riga.split("=", 1)
        if sigla.strip() in sigle:
            raise ValueError("sigla ripetuta")
        sigle[sigla.strip()] = descrizione.strip()
    return sigle


def _sigle_senza_strip(percorso):
    sigle = {}
    for riga in Path(percorso).read_text(encoding="utf-8").splitlines():
        if riga.strip() == "" or riga.startswith("#"):
            continue
        if "=" not in riga:
            raise ValueError("manca '='")
        sigla, descrizione = riga.split("=", 1)
        if sigla in sigle:
            raise ValueError("sigla ripetuta")
        sigle[sigla] = descrizione
    return sigle


def _sigle_tace(percorso):
    sigle = {}
    for riga in Path(percorso).read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga == "" or riga.startswith("#") or "=" not in riga:
            continue
        sigla, descrizione = riga.split("=", 1)
        if sigla.strip() in sigle:
            raise ValueError("sigla ripetuta")
        sigle[sigla.strip()] = descrizione.strip()
    return sigle


def _sigle_sovrascrive(percorso):
    sigle = {}
    for riga in Path(percorso).read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga == "" or riga.startswith("#"):
            continue
        if "=" not in riga:
            raise ValueError("manca '='")
        sigla, descrizione = riga.split("=", 1)
        sigle[sigla.strip()] = descrizione.strip()
    return sigle


def _sigle_ogni_uguale(percorso):
    sigle = {}
    for riga in Path(percorso).read_text(encoding="utf-8").splitlines():
        riga = riga.strip()
        if riga == "" or riga.startswith("#"):
            continue
        if "=" not in riga:
            raise ValueError("manca '='")
        pezzi = riga.split("=")
        sigla, descrizione = pezzi[0].strip(), pezzi[1].strip()
        if sigla in sigle:
            raise ValueError("sigla ripetuta")
        sigle[sigla] = descrizione
    return sigle


SIGLE_SBAGLIATE = {
    "commenti": (_sigle_con_commenti,
                 "non salta le righe di commento che cominciano con '#'"),
    "senza-strip": (_sigle_senza_strip,
                    "non toglie gli spazi intorno a sigla e descrizione: 'T1 ' e ' Palermo'"),
    "tace": (_sigle_tace,
             "salta in silenzio una riga senza '=' invece di dare ValueError"),
    "sovrascrive": (_sigle_sovrascrive,
                    "una sigla ripetuta sovrascrive la prima in silenzio invece di dare "
                    "ValueError"),
    "ogni-uguale": (_sigle_ogni_uguale,
                    "spezza a ogni '=': di una descrizione come 'copia = apografo' resta "
                    "solo 'copia'"),
}


# ================================================================ G3 · whitespace


def _ha_spazio(s, solo_a_capo=False):
    """Vero se il nodo di testo s è spazio spurio (soli spazi, oppure con un a capo)."""
    if not s:
        return False
    if solo_a_capo:
        return "\n" in s
    return s.strip() == "" or "\n" in s


def _dentro_parola(el):
    """Vero se il contenitore è attaccato a una lettera, prima o dopo."""
    prima = el.getprevious()
    testo_prima = (prima.tail if prima is not None else el.getparent().text) or ""
    testo_dopo = el.tail or ""
    return testo_prima[-1:].isalpha() or testo_dopo[:1].isalpha()


def _seg_di(el):
    while el is not None:
        if el.tag == f"{{{TEI}}}seg" and el.get(XMLID):
            return el.get(XMLID)
        el = el.getparent()
    return "(fuori-seg)"


def _violazioni(testo_xml, contenitori=("subst", "choice"), esenzione=True,
                controlla_tail=True, solo_a_capo=False):
    radice = etree.fromstring(testo_xml)
    stretti = {f"{{{TEI}}}{nome}" for nome in contenitori}
    trovate = []
    for el in radice.iter():
        if el.tag not in stretti:
            continue
        if esenzione and not _dentro_parola(el):
            continue
        if _ha_spazio(el.text, solo_a_capo):
            trovate.append(_seg_di(el))
        if controlla_tail:
            for figlio in el:
                if _ha_spazio(figlio.tail, solo_a_capo):
                    trovate.append(_seg_di(el))
    return trovate


def violazioni_ws(testo_xml):
    """La regola di whitespace_guard.py, come funzione.

    Riceve un documento TEI come stringa. Dentro <subst> e <choice> attaccati a
    una parola (una lettera subito prima o subito dopo il contenitore) non è
    ammesso testo di soli spazi né un a capo: né nel .text del contenitore, né
    nel .tail dei suoi figli. Un contenitore isolato (per esempio un <choice>
    fra spazi dentro un <fw>) è esente.

    Restituisce una voce per ogni violazione, nell'ordine del documento: l'xml:id
    del <seg> che contiene il contenitore, oppure "(fuori-seg)". Nessuna
    violazione -> [].
    """
    return _violazioni(testo_xml)


def _ws_solo_subst(testo_xml):
    return _violazioni(testo_xml, contenitori=("subst",))


def _ws_solo_text(testo_xml):
    return _violazioni(testo_xml, controlla_tail=False)


def _ws_senza_esenzione(testo_xml):
    return _violazioni(testo_xml, esenzione=False)


def _ws_solo_a_capo(testo_xml):
    return _violazioni(testo_xml, solo_a_capo=True)


WS_SBAGLIATE = {
    "solo-subst": (_ws_solo_subst, "controlla <subst> ma si dimentica di <choice>"),
    "solo-text": (_ws_solo_text,
                  "guarda il .text del contenitore ma non il .tail dei figli: "
                  "<subst><del>e</del>\\n<add>i</add></subst> passa"),
    "senza-esenzione": (_ws_senza_esenzione,
                        "segnala anche i contenitori isolati, che non sono dentro una parola"),
    "solo-a-capo": (_ws_solo_a_capo,
                    "riconosce l'a capo ma non gli spazi semplici: <del>e</del> <add>i</add> "
                    "passa"),
}


# ================================================================ G3 · NFC


def file_non_nfc(cartella):
    """La regola di guardia_nfc.py, come funzione.

    Guarda i file .xml e .odd che stanno direttamente in `cartella` (non nelle
    sottocartelle), li legge in UTF-8 e restituisce, in ordine alfabetico, i
    NOMI (non i percorsi) di quelli che non sono in forma NFC.
    Tutto in NFC -> []. Se la cartella non esiste: FileNotFoundError.
    """
    nomi = []
    for p in sorted(Path(cartella).iterdir()):
        if p.is_file() and p.suffix in (".xml", ".odd"):
            s = p.read_text(encoding="utf-8")
            if s != unicodedata.normalize("NFC", s):
                nomi.append(p.name)
    return nomi


def _nfc_solo_xml(cartella):
    nomi = []
    for p in sorted(Path(cartella).iterdir()):
        if p.is_file() and p.suffix == ".xml":
            s = p.read_text(encoding="utf-8")
            if s != unicodedata.normalize("NFC", s):
                nomi.append(p.name)
    return nomi


def _nfc_rovesciata(cartella):
    nomi = []
    for p in sorted(Path(cartella).iterdir()):
        if p.is_file() and p.suffix in (".xml", ".odd"):
            s = p.read_text(encoding="utf-8")
            if s != unicodedata.normalize("NFD", s):
                nomi.append(p.name)
    return nomi


def _nfc_ricorsiva(cartella):
    nomi = []
    for p in sorted(Path(cartella).rglob("*")):
        if p.is_file() and p.suffix in (".xml", ".odd"):
            s = p.read_text(encoding="utf-8")
            if s != unicodedata.normalize("NFC", s):
                nomi.append(p.name)
    return sorted(nomi)


def _nfc_cartella_mancante(cartella):
    nomi = []
    for p in sorted(Path(cartella).glob("*")):
        if p.is_file() and p.suffix in (".xml", ".odd"):
            s = p.read_text(encoding="utf-8")
            if s != unicodedata.normalize("NFC", s):
                nomi.append(p.name)
    return nomi


NFC_SBAGLIATE = {
    "solo-xml": (_nfc_solo_xml, "controlla i .xml ma si dimentica dei .odd"),
    "rovesciata": (_nfc_rovesciata,
                   "confronta con NFD invece che con NFC: segnala proprio i file giusti"),
    "ricorsiva": (_nfc_ricorsiva, "entra anche nelle sottocartelle"),
    "cartella-mancante": (_nfc_cartella_mancante,
                          "con una cartella che non esiste restituisce [] (guardia verde!) "
                          "invece di FileNotFoundError"),
}


# ================================================================ G4 · elenco


def elenco_testimoni(sigle):
    """Il file elenco dei testimoni, generato da {sigla: descrizione}.

    Una riga per testimone, in ordine alfabetico di sigla: la sigla, un
    carattere di tabulazione ("\\t"), la descrizione, e un a capo "\\n" alla
    fine di OGNI riga, anche l'ultima. Dizionario vuoto -> "".
    """
    return "".join(f"{s}\t{sigle[s]}\n" for s in sorted(sigle))


def _elenco_senza_a_capo_finale(sigle):
    return "\n".join(f"{s}\t{sigle[s]}" for s in sorted(sigle))


def _elenco_non_ordinato(sigle):
    return "".join(f"{s}\t{d}\n" for s, d in sigle.items())


def _elenco_spazi(sigle):
    return "".join(f"{s}  {sigle[s]}\n" for s in sorted(sigle))


def _elenco_crlf(sigle):
    return "".join(f"{s}\t{sigle[s]}\r\n" for s in sorted(sigle))


ELENCO_SBAGLIATE = {
    "senza-a-capo-finale": (_elenco_senza_a_capo_finale,
                            "manca l'a capo dopo l'ultima riga"),
    "non-ordinato": (_elenco_non_ordinato,
                     "scrive i testimoni nell'ordine del dizionario, non in ordine di sigla"),
    "spazi": (_elenco_spazi, "separa con due spazi invece che con una tabulazione"),
    "crlf": (_elenco_crlf, "chiude le righe con \\r\\n (a capo di Windows) invece di \\n"),
}


# ================================================================ G5 · sigle_testimoni


def sigle_testimoni(testo_xml):
    """Le sigle dei testimoni dichiarati in un documento TEI.

    Riceve il documento come stringa e restituisce gli xml:id di tutti gli
    elementi <witness> (nel namespace TEI), nell'ordine del documento. Un
    <witness> senza xml:id si salta. Nessun <witness> -> [].
    """
    radice = etree.fromstring(testo_xml)
    return [w.get(XMLID) for w in radice.iter(f"{{{TEI}}}witness")
            if w.get(XMLID) is not None]


def _sigle_senza_namespace(testo_xml):
    radice = etree.fromstring(testo_xml)
    return [w.get(XMLID) for w in radice.iter("witness") if w.get(XMLID) is not None]


def _sigle_id_semplice(testo_xml):
    radice = etree.fromstring(testo_xml)
    return [w.get("id") for w in radice.iter(f"{{{TEI}}}witness") if w.get("id") is not None]


def _sigle_insieme(testo_xml):
    radice = etree.fromstring(testo_xml)
    return sorted({w.get(XMLID) for w in radice.iter(f"{{{TEI}}}witness")
                   if w.get(XMLID) is not None})


def _sigle_nessuno_none(testo_xml):
    radice = etree.fromstring(testo_xml)
    trovate = [w.get(XMLID) for w in radice.iter(f"{{{TEI}}}witness")
               if w.get(XMLID) is not None]
    return trovate or None


TESTIMONI_SBAGLIATE = {
    "senza-namespace": (_sigle_senza_namespace,
                        "cerca 'witness' senza namespace: su un vero TEI non trova niente"),
    "id-semplice": (_sigle_id_semplice,
                    "legge l'attributo 'id' invece di xml:id"),
    "insieme": (_sigle_insieme, "passa per un insieme: perde l'ordine del documento"),
    "nessuno-none": (_sigle_nessuno_none,
                     "se non c'è nessun <witness> restituisce None invece di []"),
}


# ================================================================ G5 · normalizza_lemma


def normalizza_lemma(s):
    """Prepara un lemma per il confronto.

    None -> "". Altrimenti: toglie gli spazi ai bordi, riduce ogni sequenza di
    spazi interni (anche tabulazioni e a capo) a un solo spazio, mette in
    minuscolo e porta il risultato in forma NFC.

    normalizza_lemma("  Carità\\t del  Prossimo ") -> "carità del prossimo"
    """
    if s is None:
        return ""
    return unicodedata.normalize("NFC", " ".join(s.split()).lower())


def _lemma_proposta_ai(s):
    # la versione proposta dall'AI nella lezione del giorno 5 (senza gli import inutili)
    if s is None:
        return ""
    return s.strip().lower()


def _lemma_none(s):
    return unicodedata.normalize("NFC", " ".join(s.split()).lower())


def _lemma_senza_nfc(s):
    if s is None:
        return ""
    return " ".join(s.split()).lower()


def _lemma_nfd(s):
    if s is None:
        return ""
    return unicodedata.normalize("NFD", " ".join(s.split()).lower())


LEMMA_SBAGLIATE = {
    "proposta-ai": (_lemma_proposta_ai,
                    "è la proposta dell'AI della lezione: toglie solo gli spazi ai bordi e "
                    "non porta in NFC"),
    "none": (_lemma_none, "con None si rompe (AttributeError) invece di restituire ''"),
    "senza-nfc": (_lemma_senza_nfc,
                  "riduce gli spazi ma non porta in NFC: 'carità' scritto in NFD resta NFD"),
    "nfd": (_lemma_nfd, "porta in NFD invece che in NFC"),
}
