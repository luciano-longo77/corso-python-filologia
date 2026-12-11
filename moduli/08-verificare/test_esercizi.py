"""Test della settimana 9.

Quasi tutti gli esercizi di questa settimana sono a loro volta dei test: le
funzioni «verifica_...» di esercizi.py. Qui le lanciamo due volte:

- contro la versione GIUSTA della funzione (in bersagli.py): il tuo test deve
  passare;
- contro ogni versione SBAGLIATA (sempre in bersagli.py): il tuo test deve
  diventare rosso. Se una versione sbagliata «sopravvive», il messaggio ti
  dice quale errore il tuo test non vede.
"""
import importlib.util
from pathlib import Path

import pytest
from lxml import etree

QUI = Path(__file__).parent
TEI = "http://www.tei-c.org/ns/1.0"


def _carica_bersagli():
    spec = importlib.util.spec_from_file_location("verificare_bersagli", QUI / "bersagli.py")
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


B = _carica_bersagli()


def _passa(verifica, giusta, *altro):
    """Il test dell'utente deve lasciar passare la versione giusta."""
    try:
        verifica(giusta, *altro)
    except AssertionError as e:
        raise AssertionError("Il tuo test boccia la versione GIUSTA: c'è un assert che "
                             "chiede la cosa sbagliata (rileggi la docstring).") from e


def _boccia(verifica, nome, sbagliate, *altro):
    """Il test dell'utente deve diventare rosso con la versione sbagliata `nome`."""
    funzione, descrizione = sbagliate[nome]
    try:
        verifica(funzione, *altro)
    except NotImplementedError:
        raise
    except (Exception, pytest.fail.Exception):
        return  # rosso: la versione sbagliata è stata bocciata
    pytest.fail(f"Il tuo test lascia passare la versione sbagliata «{nome}», che {descrizione}. "
                "Aggiungi un assert che se ne accorga.", pytrace=False)


def _cartella(tmp_path, nome):
    """Una cartella vuota e nuova per ogni giro del test dell'utente."""
    d = tmp_path / nome
    d.mkdir()
    return d


# ---------------------------------------------------------------- G1


def test_g1_puntatori_giusta(es):
    _passa(es.verifica_puntatori, B.puntatori)


@pytest.mark.parametrize("nome", list(B.PUNTATORI_SBAGLIATE))
def test_g1_puntatori_boccia(es, nome):
    _boccia(es.verifica_puntatori, nome, B.PUNTATORI_SBAGLIATE)


def test_g1_casi_banda_giusti(es):
    casi = es.casi_banda()
    assert len(casi) > 0, "casi_banda deve restituire almeno un caso"
    for x, attesa in casi:
        assert B.banda_n(x) == attesa, f"il caso ({x}, {attesa!r}) è sbagliato"


@pytest.mark.parametrize("nome", list(B.BANDA_SBAGLIATE))
def test_g1_casi_banda_boccia(es, nome):
    sbagliata, descrizione = B.BANDA_SBAGLIATE[nome]
    casi = es.casi_banda()
    assert any(sbagliata(x) != attesa for x, attesa in casi), (
        f"nessuno dei tuoi casi si accorge della versione «{nome}», che {descrizione}")


# ---------------------------------------------------------------- G2


def test_g2_scrivi_file(es, tmp_path):
    percorsi = es.scrivi_file(tmp_path, {"b.txt": "due", "sotto/a.xml": "<p>carità</p>",
                                         "a.txt": "uno"})
    assert percorsi == [tmp_path / "a.txt", tmp_path / "b.txt", tmp_path / "sotto" / "a.xml"]
    assert (tmp_path / "sotto" / "a.xml").read_bytes() == "<p>carità</p>".encode("utf-8")
    assert (tmp_path / "b.txt").read_text(encoding="utf-8") == "due"


def test_g2_scrivi_file_vuoto(es, tmp_path):
    assert es.scrivi_file(tmp_path, {}) == []


def test_g2_leggi_sigle_giusta(es, tmp_path):
    _passa(es.verifica_leggi_sigle, B.leggi_sigle, _cartella(tmp_path, "giusta"))


@pytest.mark.parametrize("nome", list(B.SIGLE_SBAGLIATE))
def test_g2_leggi_sigle_boccia(es, nome, tmp_path):
    _boccia(es.verifica_leggi_sigle, nome, B.SIGLE_SBAGLIATE, _cartella(tmp_path, nome))


# ---------------------------------------------------------------- G3


def test_g3_tei_minimo(es):
    atteso = '<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body><p>ciao</p></body></text></TEI>'
    assert es.tei_minimo("<p>ciao</p>") == atteso


def test_g3_tei_minimo_si_legge(es):
    radice = etree.fromstring(es.tei_minimo('<p><seg xml:id="s1">x</seg></p>'))
    assert radice.tag == f"{{{TEI}}}TEI"
    assert len(radice.findall(f".//{{{TEI}}}seg")) == 1


def test_g3_guardia_ws_giusta(es):
    _passa(es.verifica_guardia_ws, B.violazioni_ws)


@pytest.mark.parametrize("nome", list(B.WS_SBAGLIATE))
def test_g3_guardia_ws_boccia(es, nome):
    _boccia(es.verifica_guardia_ws, nome, B.WS_SBAGLIATE)


def test_g3_guardia_nfc_giusta(es, tmp_path):
    _passa(es.verifica_guardia_nfc, B.file_non_nfc, _cartella(tmp_path, "giusta"))


@pytest.mark.parametrize("nome", list(B.NFC_SBAGLIATE))
def test_g3_guardia_nfc_boccia(es, nome, tmp_path):
    _boccia(es.verifica_guardia_nfc, nome, B.NFC_SBAGLIATE, _cartella(tmp_path, nome))


# ---------------------------------------------------------------- G4

DOC_CORR = (f'<TEI xmlns="{TEI}"><text><body><p>'
            '<choice><sic>Ditem</sic><corr resp="#LL">Ditemi</corr></choice> e '
            '<choice><sic>quante</sic><corr resp="#AI">queste</corr></choice>'
            '</p></body></text></TEI>')


def test_g4_togli_attributo(es):
    mutato = es.togli_attributo(DOC_CORR, "corr", "resp")
    assert isinstance(mutato, str)
    corr = etree.fromstring(mutato).findall(f".//{{{TEI}}}corr")
    assert corr[0].get("resp") is None
    assert corr[1].get("resp") == "#AI"
    assert corr[0].text == "Ditemi"


def test_g4_togli_attributo_a_vuoto(es):
    with pytest.raises(ValueError):
        es.togli_attributo(DOC_CORR, "corr", "cert")
    with pytest.raises(ValueError):
        es.togli_attributo(DOC_CORR, "rdg", "wit")


def test_g4_differenze(es):
    assert es.differenze("a\nb\n", "a\nb\n") == []
    assert es.differenze("a\nb\n", "a\nc\n") == ["riga 2: atteso 'b' | ottenuto 'c'"]
    assert es.differenze("a\n", "a\nb\n") == ["riga 2: atteso None | ottenuto 'b'"]
    assert es.differenze("T1\tx\n", "T1  x\n") == ["riga 1: atteso 'T1\\tx' | ottenuto 'T1  x'"]


def test_g4_differenze_invisibili(es):
    msg = ["differenza invisibile: a capo finale o a capo di Windows"]
    assert es.differenze("a\nb\n", "a\nb") == msg
    assert es.differenze("a\nb\n", "a\r\nb\r\n") == msg
    assert es.differenze("", "") == []


def test_g4_elenco_giusta(es):
    # prima di tutto: il riferimento non è stato modificato per sbaglio
    riferimento = (QUI / "dati" / "elenco_atteso.txt").read_text(encoding="utf-8")
    assert riferimento == B.elenco_testimoni(es.SIGLE_PROVA), (
        "dati/elenco_atteso.txt è stato modificato: ripristinalo con git restore")
    _passa(es.verifica_elenco, B.elenco_testimoni)


@pytest.mark.parametrize("nome", list(B.ELENCO_SBAGLIATE))
def test_g4_elenco_boccia(es, nome):
    _boccia(es.verifica_elenco, nome, B.ELENCO_SBAGLIATE)


# ---------------------------------------------------------------- G5


def test_g5_sigle_testimoni_giusta(es):
    _passa(es.verifica_sigle_testimoni, B.sigle_testimoni)


@pytest.mark.parametrize("nome", list(B.TESTIMONI_SBAGLIATE))
def test_g5_sigle_testimoni_boccia(es, nome):
    _boccia(es.verifica_sigle_testimoni, nome, B.TESTIMONI_SBAGLIATE)


@pytest.mark.parametrize("ingresso, atteso", [
    (None, ""),
    ("", ""),
    ("Carità", "carità"),
    ("  Carità\t del  Prossimo ", "carità del prossimo"),
    ("anima\n\nsposa", "anima sposa"),
    ("Carà", "carà"),  # NFD in ingresso, NFC in uscita
])
def test_g5_normalizza_lemma(es, ingresso, atteso):
    assert es.normalizza_lemma(ingresso) == atteso


def test_g5_normalizza_lemma_giusta(es):
    _passa(es.verifica_normalizza_lemma, B.normalizza_lemma)


@pytest.mark.parametrize("nome", list(B.LEMMA_SBAGLIATE))
def test_g5_normalizza_lemma_boccia(es, nome):
    _boccia(es.verifica_normalizza_lemma, nome, B.LEMMA_SBAGLIATE)


def test_g5_il_tuo_lemma_passa_il_tuo_test(es):
    es.verifica_normalizza_lemma(es.normalizza_lemma)
