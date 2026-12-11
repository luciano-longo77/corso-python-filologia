"""Settimana 9 · Verificare il codice.

Questa settimana gli esercizi sono quasi tutti TEST. Una funzione «verifica_...»
riceve come argomento `f` la funzione da controllare e fa una serie di
`assert` su di essa. I test del corso (test_esercizi.py) la lanciano contro la
versione giusta, che deve passare, e contro alcune versioni sbagliate, che il
tuo test deve bocciare. Le versioni giusta e sbagliate sono in bersagli.py.
"""
import unicodedata
from pathlib import Path

import pytest
from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"
DATI = Path(__file__).parent / "dati"

# il dizionario da cui è stato generato dati/elenco_atteso.txt (G4)
SIGLE_PROVA = {
    "Tc": "copia di collazione",
    "T2": "copia del 1720",
    "T1": "Palermo, BCP, 2 Qq E 29",
}

# ---------------------------------------------------------------- G1


def verifica_puntatori(f):
    """Test per una funzione f(valore) che fa questo:

        Gli identificatori a cui punta un attributo come @wit o @ana.
        Si tengono solo i riferimenti locali (quelli che cominciano con "#"),
        senza il "#", nell'ordine in cui compaiono. None o "" -> [].

        f("#T1 #T2")            -> ["T1", "T2"]
        f("#T2 http://x.org/a") -> ["T2"]
        f(None)                 -> []

    Scrivi degli assert che passano con la versione giusta e falliscono con
    ognuna delle versioni sbagliate (4).
    """
    assert f("#T1 #T2") == ["T1", "T2"]
    assert f("#T2 #T1") == ["T2", "T1"]  # l'ordine del documento conta
    assert f("#T2 http://example.org/a") == ["T2"]
    assert f(None) == []
    assert f("") == []


def casi_banda() -> list:
    """Restituisce i casi di prova per banda_n, come lista di coppie (x, attesa).

    banda_n: decimale -> banda N: >= 0.85 "critica", >= 0.65 "alta",
    >= 0.45 "media", sotto "bassa".

    Tutti i casi devono essere giusti per la versione corretta, e ogni versione
    sbagliata (4) deve sbagliare almeno un caso.
    """
    return [
        (1.0, "critica"),
        (0.85, "critica"),
        (0.84, "alta"),
        (0.65, "alta"),
        (0.64, "media"),
        (0.45, "media"),
        (0.44, "bassa"),
        (0.0, "bassa"),
    ]


# ---------------------------------------------------------------- G2


def scrivi_file(cartella, contenuti: dict) -> list:
    """Scrive dei file di prova dentro `cartella`.

    `contenuti` è un dizionario {nome: testo}; il nome può contenere
    sottocartelle ("sotto/a.xml"), che vanno create se mancano. Ogni file è
    scritto in UTF-8. Restituisce la lista dei percorsi scritti (oggetti Path),
    in ordine alfabetico.

    scrivi_file(tmp_path, {"b.txt": "due", "a.txt": "uno"})
        -> [tmp_path / "a.txt", tmp_path / "b.txt"]
    """
    percorsi = []
    for nome, testo in contenuti.items():
        p = Path(cartella) / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(testo, encoding="utf-8")
        percorsi.append(p)
    return sorted(percorsi)


def verifica_leggi_sigle(f, cartella):
    """Test per una funzione f(percorso) che fa questo:

        Legge un file di sigle dei testimoni (UTF-8), una per riga:
            # testimoni del Castello
            T1 = Palermo, BCP, 2 Qq E 29
        - le righe vuote e quelle che cominciano con "#" si ignorano;
        - sigla e descrizione perdono gli spazi ai bordi;
        - solo il primo "=" separa: la descrizione può contenere altri "=";
        - una riga senza "=" -> ValueError; una sigla ripetuta -> ValueError.
        Restituisce {sigla: descrizione}.

    `cartella` è una cartella vuota, tutta tua (come tmp_path): scrivici i file
    di prova (puoi usare scrivi_file). Usa pytest.raises per i due errori.
    Le versioni sbagliate da bocciare sono 5.
    """
    cartella = Path(cartella)
    scrivi_file(cartella, {
        "buono.txt": "# testimoni del Castello\n\nT1 = Palermo, BCP, 2 Qq E 29\n"
                     "  T2=copia = apografo  \n",
        "vuoto.txt": "",
        "senza_uguale.txt": "T1 = Palermo\nT2 Roma\n",
        "doppia.txt": "T1 = Palermo\nT1 = Roma\n",
    })
    assert f(cartella / "buono.txt") == {
        "T1": "Palermo, BCP, 2 Qq E 29",
        "T2": "copia = apografo",
    }
    assert f(cartella / "vuoto.txt") == {}
    with pytest.raises(ValueError):
        f(cartella / "senza_uguale.txt")
    with pytest.raises(ValueError):
        f(cartella / "doppia.txt")


# ---------------------------------------------------------------- G3


def tei_minimo(corpo: str) -> str:
    """Il documento TEI più piccolo che contiene `corpo` dentro <body>.

    Esattamente (su una riga sola, senza dichiarazione XML):
    <TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>CORPO</body></text></TEI>

    tei_minimo("<p>ciao</p>")
      -> '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><p>ciao</p></body></text></TEI>'
    """
    return f'<TEI xmlns="{TEI}"><text><body>{corpo}</body></text></TEI>'


def verifica_guardia_ws(f):
    """Test per una funzione f(testo_xml) che fa questo (è la regola di
    whitespace_guard.py):

        Riceve un documento TEI come stringa. Dentro <subst> e <choice>
        attaccati a una parola (una lettera subito prima o subito dopo il
        contenitore) non è ammesso testo di soli spazi né un a capo: né nel
        .text del contenitore, né nel .tail dei suoi figli. Un contenitore
        isolato (per esempio un <choice> fra spazi dentro un <fw>) è esente.
        Restituisce una voce per ogni violazione, nell'ordine del documento:
        l'xml:id del <seg> che contiene il contenitore, oppure "(fuori-seg)".
        Nessuna violazione -> [].

    Costruisci i documenti con tei_minimo: uno buono e uno rotto per ogni
    regola. Le versioni sbagliate da bocciare sono 4.
    """
    buono = tei_minimo('<p><seg xml:id="s1">d<subst><del>e</del><add>i</add></subst>'
                       'venne</seg></p>')
    assert f(buono) == []
    # spazio semplice fra i figli di <subst> (nel .tail di <del>)
    spazio = tei_minimo('<p><seg xml:id="s1">d<subst><del>e</del> <add>i</add></subst>'
                        'venne</seg></p>')
    assert f(spazio) == ["s1"]
    # a capo nel .text di <choice>
    a_capo = tei_minimo('<p><seg xml:id="s2">Ditem<choice>\n<sic>e</sic><corr>i</corr>'
                        '</choice></seg></p>')
    assert f(a_capo) == ["s2"]
    # <choice> isolato fra spazi: esente anche se contiene un a capo
    isolato = tei_minimo('<fw>I.M.I. <choice>\n<abbr>IMI</abbr><expan>Iesus Maria Ioseph</expan>'
                         '</choice> </fw>')
    assert f(isolato) == []


def verifica_guardia_nfc(f, cartella):
    """Test per una funzione f(cartella) che fa questo (è la regola di
    guardia_nfc.py):

        Guarda i file .xml e .odd che stanno direttamente in `cartella` (non
        nelle sottocartelle), li legge in UTF-8 e restituisce, in ordine
        alfabetico, i NOMI (non i percorsi) di quelli che non sono in forma NFC.
        Tutto in NFC -> []. Se la cartella non esiste: FileNotFoundError.

    `cartella` è una cartella vuota tutta tua: preparaci dentro i file con
    scrivi_file, alcuni in NFC e altri in NFD. Le versioni sbagliate da
    bocciare sono 4.
    """
    cartella = Path(cartella)
    nfc = unicodedata.normalize("NFC", "<p>carità</p>")
    nfd = unicodedata.normalize("NFD", "<p>carità</p>")
    scrivi_file(cartella, {
        "a.xml": nfc,
        "b.xml": nfd,
        "c.odd": nfd,
        "note.txt": nfd,
        "sotto/d.xml": nfd,
    })
    assert f(cartella) == ["b.xml", "c.odd"]
    with pytest.raises(FileNotFoundError):
        f(cartella / "non-esiste")


# ---------------------------------------------------------------- G4


def togli_attributo(testo_xml: str, tag: str, attributo: str) -> str:
    """Una mutazione per i test di regressione: toglie un attributo.

    Cerca il primo elemento <tag> (nel namespace TEI) che ha l'attributo
    `attributo`, glielo toglie e restituisce il documento come stringa
    (etree.tostring con encoding="unicode"). Gli altri elementi non si toccano.
    Se nessun <tag> ha quell'attributo, la mutazione non cambierebbe niente:
    ValueError.
    """
    radice = etree.fromstring(testo_xml)
    for el in radice.iter(f"{{{TEI}}}{tag}"):
        if el.get(attributo) is not None:
            del el.attrib[attributo]
            return etree.tostring(radice, encoding="unicode")
    raise ValueError(f"nessun <{tag}> con @{attributo}: la mutazione non cambierebbe nulla")


def differenze(atteso: str, ottenuto: str) -> list:
    """Confronta due testi riga per riga e descrive le differenze.

    Per ogni riga diversa aggiunge
        f"riga {n}: atteso {a!r} | ottenuto {b!r}"
    con n che parte da 1; se uno dei due testi ha meno righe, la riga che
    manca vale None. Se nessuna riga è diversa ma i due testi non sono
    identici (a capo finale, a capo di Windows), restituisce
        ["differenza invisibile: a capo finale o a capo di Windows"].
    Testi identici -> [].
    """
    righe_a = atteso.splitlines()
    righe_o = ottenuto.splitlines()
    trovate = []
    for i in range(max(len(righe_a), len(righe_o))):
        a = righe_a[i] if i < len(righe_a) else None
        b = righe_o[i] if i < len(righe_o) else None
        if a != b:
            trovate.append(f"riga {i + 1}: atteso {a!r} | ottenuto {b!r}")
    if not trovate and atteso != ottenuto:
        trovate.append("differenza invisibile: a capo finale o a capo di Windows")
    return trovate


def verifica_elenco(f):
    """Test di regressione per una funzione f(sigle) che fa questo:

        Il file elenco dei testimoni, generato da {sigla: descrizione}.
        Una riga per testimone, in ordine alfabetico di sigla: la sigla, un
        carattere di tabulazione ("\\t"), la descrizione, e un a capo "\\n"
        alla fine di OGNI riga, anche l'ultima. Dizionario vuoto -> "".

    Il riferimento è il file dati/elenco_atteso.txt (in UTF-8), generato da
    SIGLE_PROVA con la versione giusta. Il test confronta f(SIGLE_PROVA) con il
    riferimento; se sono diversi, il messaggio dell'assert è la lista di
    differenze(). Controlla anche il dizionario vuoto. Le versioni sbagliate
    da bocciare sono 4.
    """
    atteso = (DATI / "elenco_atteso.txt").read_text(encoding="utf-8")
    ottenuto = f(SIGLE_PROVA)
    assert ottenuto == atteso, differenze(atteso, ottenuto)
    assert f({}) == ""


# ---------------------------------------------------------------- G5


def verifica_sigle_testimoni(f):
    """Test per una funzione f(testo_xml) che fa questo:

        Le sigle dei testimoni dichiarati in un documento TEI.
        Riceve il documento come stringa e restituisce gli xml:id di tutti gli
        elementi <witness> (nel namespace TEI), nell'ordine del documento. Un
        <witness> senza xml:id si salta. Nessun <witness> -> [].

    Usa un documento con il namespace TEI vero, come quelli reali. Le
    versioni sbagliate da bocciare sono 4.
    """
    doc = (f'<TEI xmlns="{TEI}"><teiHeader><listWit>'
           '<witness xml:id="T2">copia del 1720</witness>'
           '<witness xml:id="T1">Palermo, BCP, 2 Qq E 29</witness>'
           '<witness>senza sigla</witness>'
           '</listWit></teiHeader></TEI>')
    assert f(doc) == ["T2", "T1"]
    assert f(tei_minimo("<p>nessun testimone</p>")) == []


def normalizza_lemma(s) -> str:
    """Prepara un lemma per il confronto.

    None -> "". Altrimenti: toglie gli spazi ai bordi, riduce ogni sequenza di
    spazi interni (anche tabulazioni e a capo) a un solo spazio, mette in
    minuscolo e porta il risultato in forma NFC.

    normalizza_lemma("  Carità\\t del  Prossimo ") -> "carità del prossimo"
    """
    if s is None:
        return ""
    return unicodedata.normalize("NFC", " ".join(s.split()).lower())


def verifica_normalizza_lemma(f):
    """Test per una funzione f(s) che fa quello che dice la docstring di
    normalizza_lemma, qui sopra.

    Controlla ogni promessa della docstring: None, spazi ai bordi, spazi
    interni (anche una tabulazione), minuscolo, NFC (prova con un lemma
    scritto in NFD). Le versioni sbagliate da bocciare sono 4, e la prima è
    la proposta dell'AI della lezione.
    """
    assert f("  Carità\t del  Prossimo ") == unicodedata.normalize("NFC", "carità del prossimo")
    nfd = unicodedata.normalize("NFD", "Carità")
    assert f(nfd) == unicodedata.normalize("NFC", "carità")
    assert f(None) == ""
    assert f("") == ""
