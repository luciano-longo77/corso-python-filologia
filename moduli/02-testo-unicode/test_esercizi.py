import unicodedata

E_NFC = "è"          # è composta
E_NFD = "è"         # e + accento grave combinante

# ---------------------------------------------------------------- G1


def test_g1_punti_di_codice(es):
    assert es.punti_di_codice(E_NFC) == ["U+00E8"]
    assert es.punti_di_codice(E_NFD) == ["U+0065", "U+0300"]
    assert es.punti_di_codice("’") == ["U+2019"]


def test_g1_e_nfc(es):
    assert es.e_nfc("perch" + E_NFC)
    assert not es.e_nfc("perch" + E_NFD)
    assert es.e_nfc("")


def test_g1_testi_non_nfc(es):
    testi = {"b.xml": "cos" + "ì", "a.xml": "piano", "c.odd": "gi" + E_NFD}
    assert es.testi_non_nfc(testi) == ["b.xml", "c.odd"]


# ---------------------------------------------------------------- G2


def test_g2_ha_bom(es):
    assert es.ha_bom(b"\xef\xbb\xbfid,fase")
    assert not es.ha_bom("id,fase".encode("utf-8"))


def test_g2_decodifica(es):
    assert es.decodifica(b"\xef\xbb\xbfcitt\xc3\xa0") == "città"
    assert es.decodifica("città".encode("utf-8")) == "città"


def test_g2_misure(es):
    assert es.misure("abc") == (3, 3)
    assert es.misure(E_NFC) == (1, 2)
    assert es.misure(E_NFD) == (2, 3)


# ---------------------------------------------------------------- G3


def test_g3_ha_spazio_spurio(es):
    assert es.ha_spazio_spurio("   ")
    assert es.ha_spazio_spurio("\n      ")
    assert es.ha_spazio_spurio(" ")
    assert es.ha_spazio_spurio("e\n")
    assert not es.ha_spazio_spurio("e")
    assert not es.ha_spazio_spurio("")
    assert not es.ha_spazio_spurio(None)


def test_g3_saldato_a_parola(es):
    assert es.saldato_a_parola("D", "venne")      # D<subst>…</subst>venne
    assert es.saldato_a_parola("perch", "")
    assert es.saldato_a_parola("", "è")
    assert not es.saldato_a_parola("I.", ".")
    assert not es.saldato_a_parola(None, None)


def test_g3_senza_diacritici(es):
    assert es.senza_diacritici("perché più") == "perche piu"
    assert es.senza_diacritici("perch" + E_NFD) == "perche"
    risultato = es.senza_diacritici("Città")
    assert risultato == "Citta" and unicodedata.is_normalized("NFC", risultato)


# ---------------------------------------------------------------- G4


def test_g4_sigle(es):
    testo = "Lezione di T1, corretta in Tb2; Tc accoglie. T12a no, ma T12 sì."
    assert es.sigle(testo) == ["T1", "Tb2", "Tc", "T12"]
    assert es.sigle("nessuna") == []


def test_g4_conta_cioe(es):
    testo = "Cioè, cioé e cioe; ma non cioèe. Poi cio" + E_NFD + "."
    assert es.conta_cioe(testo) == 4


def test_g4_conta_s_intende(es):
    testo = "S'intende così; non s’intende cosà; NON S'INTENDE; s'intendeva."
    assert es.conta_s_intende(testo) == (3, 2)


# ---------------------------------------------------------------- G5


def test_g5_normalizza_confronto(es):
    assert es.normalizza_confronto("  Perché, — disse: «sì»! ") == "perché disse sì"
    assert es.normalizza_confronto("a\n\nb") == "a b"
    assert es.normalizza_confronto(None) == ""


def test_g5_leggi_clausola(es):
    testo = "<!-- s12: N=alta; A=media; F=2 precisatio -> I=0.700 high -->"
    assert es.leggi_clausola(testo) == {
        "n": "alta", "a": "media", "f": 2, "operazione": "precisatio",
        "i": 0.7, "classe": "high"}
    assert es.leggi_clausola("N=alta; F=2") is None


def test_g5_espandi(es):
    tabella = {"Sig.": "Signore", "V.S.": "Vostra Signoria", "ill.mo": "illustrissimo"}
    assert es.espandi("Al Sig. ill.mo e a V.S.", tabella) == \
        "Al Signore illustrissimo e a Vostra Signoria"
    assert es.espandi("Sigillo", tabella) == "Sigillo"
    assert es.espandi("testo", {}) == "testo"
