import os
import subprocess
import sys
from pathlib import Path

from lxml import etree

QUI = Path(__file__).parent
DATI = QUI / "dati"
BUONO = DATI / "capitolo.xml"
ROTTO = DATI / "capitolo-rotto.xml"

TEI = "http://www.tei-c.org/ns/1.0"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"


def radice(percorso):
    return etree.parse(str(percorso)).getroot()


def frammento(xml):
    """Un frammento nel namespace TEI: frammento('<seg>...</seg>')."""
    nome = xml[1:].split(">")[0].split()[0].rstrip("/")
    return etree.fromstring(xml.replace("<" + nome, f'<{nome} xmlns="{TEI}"', 1))


def per_id(r, identificatore):
    return r.xpath("//*[@xml:id=$i]", i=identificatore)[0]


# ---------------------------------------------------------------- G1

def test_g1_q(es):
    assert es.q("seg") == "{http://www.tei-c.org/ns/1.0}seg"
    assert es.q("listWit") == "{http://www.tei-c.org/ns/1.0}listWit"


def test_g1_ln(es):
    r = radice(BUONO)
    assert es.ln(r) == "TEI"
    assert es.ln(r[0]) == "teiHeader"
    assert es.ln(etree.fromstring("<seg/>")) == "seg"  # anche senza namespace


def test_g1_xml_id(es):
    r = radice(BUONO)
    assert es.xml_id(per_id(r, "seg-p2")) == "seg-p2"
    assert es.xml_id(r) is None
    # il nome con il prefisso non funziona: l'attributo vero è {...}id
    assert per_id(r, "seg-p2").get("xml:id") is None


def test_g1_ana_dei_seg(es):
    atteso = {
        "seg-p1": "#operation-delimitazione #impact-low",
        "seg-p2": "#legittimazione-biblica #operation-precisatio #impact-medium",
        "seg-p3": "#operation-delimitazione #impact-low",
    }
    d = es.ana_dei_seg(radice(BUONO))
    assert d == atteso
    assert list(d) == ["seg-p1", "seg-p2", "seg-p3"]  # ordine del documento


def test_g1_ana_dei_seg_casi_limite(es):
    r = frammento('<p><seg xml:id="a">x</seg><seg ana="#y">senza id</seg></p>')
    assert es.ana_dei_seg(r) == {"a": ""}
    # un <seg> senza namespace TEI non è un seg TEI
    assert es.ana_dei_seg(etree.fromstring('<seg xml:id="z" ana="#k"/>')) == {}


# ---------------------------------------------------------------- G2

def test_g2_local_iter(es):
    r = radice(BUONO)
    assert [es.xml_id(s) for s in es.local_iter(r, "seg")] == ["seg-p1", "seg-p2", "seg-p3"]
    assert len(es.local_iter(r, "pb")) == 2
    assert es.local_iter(r, "lacuna") == []


def test_g2_local_iter_salta_commenti(es):
    # dentro il <p> ci sono commenti: non devono far cadere la funzione
    r = radice(BUONO)
    p = per_id(r, "cap-1").find(f"{{{TEI}}}p")  # il <p> del capitolo
    assert [es.ln(e) for e in es.local_iter(p, "seg")] == ["seg", "seg", "seg"]
    # funziona con qualsiasi namespace, anche nessuno
    senza = etree.fromstring("<p><!-- c --><seg/><?pi x?><seg/></p>")
    assert len(es.local_iter(senza, "seg")) == 2


def test_g2_ana_tokens(es):
    r = radice(BUONO)
    assert es.ana_tokens(per_id(r, "seg-p1")) == ["operation-delimitazione", "impact-low"]
    assert es.ana_tokens(frammento("<seg/>")) == []
    assert es.ana_tokens(frammento('<seg ana="  #a   #b "/>')) == ["a", "b"]


def test_g2_letture_del_testimone(es):
    r = radice(BUONO)
    b0 = es.letture_del_testimone(r, "txt-b0")
    assert [es.ln(e) for e in b0] == ["rdg", "rdg"]
    c = es.letture_del_testimone(r, "txt-c")
    assert ["".join(e.itertext()) for e in c] == ["quante", "proprie"]
    assert es.letture_del_testimone(r, "txt-zz") == []


def test_g2_letture_del_testimone_puntatori_interi(es):
    r = frammento('<app><rdg wit="#txt-b01">a</rdg><rdg wit="#txt-1 #txt-b0">b</rdg></app>')
    trovati = es.letture_del_testimone(r, "txt-b0")
    assert [e.text for e in trovati] == ["b"]


def test_g2_seg_of(es):
    r = radice(BUONO)
    add = r.find(f".//{{{TEI}}}add")
    assert es.seg_of(add) == "seg-p1"
    assert es.seg_of(per_id(r, "seg-p3")) == "seg-p3"
    assert es.seg_of(per_id(r, "n1")) is None
    interno = frammento('<seg xml:id="fuori"><seg><pb/></seg></seg>')
    assert es.seg_of(interno[0][0]) == "fuori"  # il seg senza id si salta


# ---------------------------------------------------------------- G3

def test_g3_testo_completo(es):
    r = frammento("<seg>D<subst><del>e</del><add>i</add></subst>venne re</seg>")
    assert es.testo_completo(r) == "Deivenne re"
    assert es.testo_completo(r[0]) == "ei"  # il tail "venne re" non è del subst


def test_g3_testo_lettura_divenne(es):
    r = frammento("<seg>D<subst><del>e</del><add>i</add></subst>venne re</seg>")
    assert es.testo_lettura(r) == "Divenne re"


def test_g3_testo_lettura_file(es):
    r = radice(BUONO)
    assert es.testo_lettura(per_id(r, "seg-p1")) == "Povir'huomo, in quante miserie giace."
    assert es.testo_lettura(per_id(r, "seg-p2")) == (
        "Come fa un Davide, che da guardar pecore divenne re.")
    assert es.testo_lettura(per_id(r, "seg-p3")) == (
        "Non v'è creatura in questa vita, che non combatta con le proprie passioni.")


def test_g3_testo_lettura_commenti_e_vuoti(es):
    r = frammento("<seg>a<!-- nota -->b<pb/>c<del/>d</seg>")
    assert es.testo_lettura(r) == "abcd"
    assert es.testo_lettura(frammento("<seg/>")) == ""


def test_g3_saldato_a_parola(es):
    r = frammento("<seg>D<subst><del>e</del><add>i</add></subst>venne</seg>")
    assert es.saldato_a_parola(r[0]) is True
    r = frammento("<seg>in <choice><abbr>S.</abbr><expan>San</expan></choice> Pietro</seg>")
    assert es.saldato_a_parola(r[0]) is False
    r = frammento("<seg><pb/>in<subst><del>a</del><add>b</add></subst> x</seg>")
    assert es.saldato_a_parola(r[1]) is True  # la lettera prima sta nel tail di <pb/>
    r = frammento("<rdg><subst><del>a</del><add>b</add></subst></rdg>")
    assert es.saldato_a_parola(r[0]) is False  # niente testo attorno


def test_g3_spazi_spuri_file_buono(es):
    assert es.spazi_spuri(radice(BUONO)) == []


def test_g3_spazi_spuri_file_rotto(es):
    assert es.spazi_spuri(radice(ROTTO)) == [
        ("seg-p2", "subst", "text"),
        ("seg-p2", "subst", "del"),
        ("seg-p2", "subst", "add"),
    ]


def test_g3_spazi_spuri_casi(es):
    # uno spazio vero fra due parole dentro un <add> non è un problema: è nel .text dell'add
    r = frammento('<p><seg xml:id="s">x<subst><del>a</del><add>b c</add></subst>y</seg></p>')
    assert es.spazi_spuri(r) == []
    # un <choice> isolato (non saldato) si esenta, anche se ha spazi
    r = frammento('<p><seg xml:id="s">in <choice> <abbr>S.</abbr> <expan>San</expan></choice>'
                  ' x</seg></p>')
    assert es.spazi_spuri(r) == []
    # fuori da un seg
    r = frammento("<p>D<subst> <del>e</del><add>i</add></subst>venne</p>")
    assert es.spazi_spuri(r) == [("(fuori-seg)", "subst", "text")]


# ---------------------------------------------------------------- G4

def test_g4_togli_attributo(es):
    r = frammento('<div facs="a"><pb facs="b" n="1"/><p facs="c">x</p><p>y</p></div>')
    assert es.togli_attributo(r, "facs") == 3
    assert "facs" not in etree.tostring(r, encoding="unicode")
    assert r[0].get("n") == "1"
    assert es.togli_attributo(r, "facs") == 0  # la seconda volta non c'è più niente


def test_g4_normalizza_wit(es):
    r = frammento('<app><lem wit="#txt-c">a</lem><rdg wit="txt-b0 ##txt-1">b</rdg>'
                  '<rdg wit="  #txt-2   txt-3 ">c</rdg></app>')
    assert es.normalizza_wit(r) == 2
    assert [e.get("wit") for e in r] == ["#txt-c", "#txt-b0 #txt-1", "#txt-2 #txt-3"]
    assert es.normalizza_wit(r) == 0


def test_g4_rimuovi_conservando_tail_fratello(es):
    r = radice(BUONO)
    seg = per_id(r, "seg-p3")
    pb = seg[0]
    es.rimuovi_conservando_tail(pb)
    assert seg.text == "Non v'è creatura in questa vita, che non combatta con le "
    assert "".join(seg.itertext()) == (
        "Non v'è creatura in questa vita, che non combatta con le proprie passioni.")
    assert seg.find(f"{{{TEI}}}pb") is None


def test_g4_rimuovi_conservando_tail_casi(es):
    r = frammento("<seg>a<hi>b</hi>c<pb/>d</seg>")
    es.rimuovi_conservando_tail(r[1])
    assert etree.tostring(r, encoding="unicode").endswith("<seg>a<hi>b</hi>cd</seg>".split(
        "<seg>")[1])
    assert "".join(r.itertext()) == "abcd"
    r = frammento("<seg><pb/>inizio</seg>")
    es.rimuovi_conservando_tail(r[0])
    assert r.text == "inizio" and len(r) == 0
    r = frammento("<seg>x<pb/></seg>")
    es.rimuovi_conservando_tail(r[0])
    assert r.text == "x" and len(r) == 0


def test_g4_serializza(es):
    r = radice(BUONO)
    testo = es.serializza(r)
    assert testo.startswith('<?xml version="1.0" encoding="UTF-8"?>\n<TEI ')
    assert testo.endswith("</TEI>\n")
    assert "xml-model" not in testo
    assert "Povir'huomo" in testo and "v'è" in testo  # accenti veri, non &#232;
    di_nuovo = etree.fromstring(testo.encode("utf-8"))  # si rilegge senza errori
    assert di_nuovo.tag == f"{{{TEI}}}TEI"


# ---------------------------------------------------------------- G5

def test_g5_puntatori_pendenti_buono(es):
    assert es.puntatori_pendenti(radice(BUONO)) == []


def test_g5_puntatori_pendenti_rotto(es):
    assert es.puntatori_pendenti(radice(ROTTO)) == [
        ("rdg", "wit", "#txt-b9"),
        ("note", "target", "#seg-p9"),
    ]


def test_g5_puntatori_pendenti_attributi(es):
    r = frammento('<p xml:id="a"><ref target="#a #b"/><seg ana="#zz" corresp="c"/></p>')
    assert es.puntatori_pendenti(r) == [("ref", "target", "#b")]
    assert es.puntatori_pendenti(r, attributi=("ana",)) == [("seg", "ana", "#zz")]


def test_g5_valida_relaxng(es):
    assert es.valida_relaxng(etree.parse(str(BUONO)), DATI / "capitolo.rng") == []
    errori = es.valida_relaxng(etree.parse(str(ROTTO)), DATI / "capitolo.rng")
    assert errori, "il file rotto non è valido"
    assert all(isinstance(e, str) for e in errori)
    assert any("seg" in e for e in errori)


def test_g5_valida_schematron(es):
    assert es.valida_schematron(etree.parse(str(BUONO)), DATI / "capitolo.sch") == []
    assert es.valida_schematron(etree.parse(str(ROTTO)), DATI / "capitolo.sch") == [
        "Il seg seg-p2 non ha una classe d'impatto in @ana."
    ]


def test_g5_guardia_testimoni_buono(es):
    assert es.guardia_testimoni(radice(BUONO)) == []


def test_g5_guardia_testimoni_rotto(es):
    assert es.guardia_testimoni(radice(ROTTO)) == [
        '<rdg> in seg-p1: @wit "#txt-b9" non è un <witness> dichiarato',
        '<lem> in seg-p3: @wit "#cap-1" non è un <witness> dichiarato',
        '<rdg> in seg-p3: @wit "txt-b0" senza #',
    ]


def test_g5_guardia_testimoni_casi(es):
    r = frammento('<TEI><listWit><witness xml:id="A"/></listWit>'
                  '<app><lem>x</lem><rdg wit="#A B">y</rdg></app></TEI>')
    assert es.guardia_testimoni(r) == [
        "<lem> in (fuori-seg): @wit mancante",
        '<rdg> in (fuori-seg): @wit "B" senza #',
    ]


def _lancia(*argomenti, cwd):
    nome = "soluzioni.py" if os.environ.get("CORSO_SOLUZIONI") else "esercizi.py"
    return subprocess.run([sys.executable, str(QUI / nome), *argomenti],
                          capture_output=True, text=True, cwd=cwd)


def test_g5_script_file_buono(es):
    r = _lancia("capitolo.xml", cwd=DATI)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "Guardia testimoni superata: 1 file"


def test_g5_script_file_rotto(es):
    r = _lancia("capitolo.xml", "capitolo-rotto.xml", cwd=DATI)
    assert r.returncode == 1
    righe = r.stdout.splitlines()
    assert len(righe) == 3
    assert all(riga.startswith("::error::capitolo-rotto.xml: ") for riga in righe)
    assert "superata" not in r.stdout


def test_g5_script_senza_argomenti(es):
    r = _lancia(cwd=DATI)
    assert r.returncode == 2
    assert "uso:" in r.stderr and r.stdout == ""


def test_g5_script_file_mancante(es):
    r = _lancia("manca.xml", "capitolo.xml", cwd=DATI)
    assert r.returncode == 1
    assert "manca: manca.xml" in r.stderr
    assert "superata" not in r.stdout
