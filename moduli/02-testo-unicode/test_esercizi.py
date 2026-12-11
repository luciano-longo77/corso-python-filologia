import unicodedata

E_NFC = "\u00e8"      # è composta: un solo code point
E_NFD = "e\u0300"     # e + accento grave combinante: due code point
NBSP = "\u00a0"       # spazio non separabile
ZWSP = "\u200b"       # spazio a larghezza zero
BOM_TESTO = "\ufeff"  # il BOM letto come carattere

# ---------------------------------------------------------------- G1


def test_g1_punti_di_codice(es):
    assert es.punti_di_codice(E_NFC) == ["U+00E8"]
    assert es.punti_di_codice(E_NFD) == ["U+0065", "U+0300"]
    assert es.punti_di_codice("’") == ["U+2019"]
    assert es.punti_di_codice("") == []


def test_g1_punti_di_codice_oltre_ffff(es):
    # un carattere fuori dal piano di base: le cifre diventano 5, non si tronca
    assert es.punti_di_codice("\U0001D11E") == ["U+1D11E"]


def test_g1_scheda(es):
    assert es.scheda(E_NFD) == ["U+0065 LATIN SMALL LETTER E", "U+0300 COMBINING GRAVE ACCENT"]
    assert es.scheda("'’") == ["U+0027 APOSTROPHE", "U+2019 RIGHT SINGLE QUOTATION MARK"]
    assert es.scheda("\n") == ["U+000A ?"]


def test_g1_e_nfc(es):
    assert es.e_nfc("perch" + E_NFC) is True
    assert es.e_nfc("perch" + E_NFD) is False
    assert es.e_nfc("") is True
    assert es.e_nfc("anima") is True


def test_g1_testi_non_nfc(es):
    testi = {"b.xml": "cos" + E_NFD, "a.xml": "piano", "c.odd": "gi" + E_NFD, "d.xml": E_NFC}
    assert es.testi_non_nfc(testi) == ["b.xml", "c.odd"]
    assert es.testi_non_nfc({}) == []


# ---------------------------------------------------------------- G2


def test_g2_ha_bom(es):
    assert es.ha_bom(b"\xef\xbb\xbfid,fase") is True
    assert es.ha_bom("id,fase".encode("utf-8")) is False
    assert es.ha_bom(b"") is False


def test_g2_decodifica(es):
    assert es.decodifica(b"\xef\xbb\xbfcitt\xc3\xa0") == "città"
    assert es.decodifica("città".encode("utf-8")) == "città"
    assert es.decodifica(b"") == ""


def test_g2_misure(es):
    assert es.misure("abc") == (3, 3)
    assert es.misure(E_NFC) == (1, 2)
    assert es.misure(E_NFD) == (2, 3)
    assert es.misure("’") == (1, 3)


def test_g2_intestazioni_con_bom(es, tmp_path):
    f = tmp_path / "LOG_ERRORI.csv"
    f.write_bytes(b"\xef\xbb\xbfID_ERRORE,LIVELLO,DESCRIZIONE\r\nE1,2,citt\xc3\xa0\r\n")
    assert es.intestazioni(f) == ["ID_ERRORE", "LIVELLO", "DESCRIZIONE"]


def test_g2_intestazioni_senza_bom(es, tmp_path):
    f = tmp_path / "prova.csv"
    f.write_bytes("UNITÀ,MODELLO\nu1,m1\n".encode("utf-8"))
    assert es.intestazioni(f) == ["UNITÀ", "MODELLO"]
    vuoto = tmp_path / "vuoto.csv"
    vuoto.write_bytes(b"")
    assert es.intestazioni(vuoto) == []


# ---------------------------------------------------------------- G3


def test_g3_ha_spazio_spurio(es):
    assert es.ha_spazio_spurio("   ")
    assert es.ha_spazio_spurio("\n      ")
    assert es.ha_spazio_spurio(NBSP)
    assert es.ha_spazio_spurio("e\n")
    assert not es.ha_spazio_spurio("e")
    assert not es.ha_spazio_spurio(" e ")
    assert not es.ha_spazio_spurio("")
    assert not es.ha_spazio_spurio(None)


def test_g3_saldato_a_parola(es):
    assert es.saldato_a_parola("D", "venne")      # D<subst>…</subst>venne
    assert es.saldato_a_parola("perch", "")
    assert es.saldato_a_parola("", E_NFC)
    assert es.saldato_a_parola("Iddio ", "p")
    assert not es.saldato_a_parola("I.", ".")     # acrostico I.M.I.
    assert not es.saldato_a_parola("l’", " ")
    assert not es.saldato_a_parola(None, None)


def test_g3_senza_diacritici(es):
    assert es.senza_diacritici("perché più") == "perche piu"
    assert es.senza_diacritici("perch" + E_NFD) == "perche"
    assert es.senza_diacritici("Città") == "Citta"
    assert es.senza_diacritici("anima") == "anima"


def test_g3_senza_diacritici_risultato_nfc(es):
    risultato = es.senza_diacritici("Gesù Cristo")
    assert risultato == "Gesu Cristo"
    assert unicodedata.is_normalized("NFC", risultato)


def test_g3_caratteri_sospetti(es):
    testo = "V.S." + NBSP + "Ill.ma\tdisse" + ZWSP + "\n"
    assert es.caratteri_sospetti(testo) == [(4, "NO-BREAK SPACE"), (17, "ZERO WIDTH SPACE")]
    assert es.caratteri_sospetti(BOM_TESTO + "testo") == [(0, "ZERO WIDTH NO-BREAK SPACE")]
    assert es.caratteri_sospetti("riga uno\r\nriga due") == []
    assert es.caratteri_sospetti("") == []


# ---------------------------------------------------------------- G4


def test_g4_sigle(es):
    testo = "Lezione di T1, corretta in Tb2; Tc accoglie. T12a no, ma T12 sì."
    assert es.sigle(testo) == ["T1", "Tb2", "Tc", "T12"]
    assert es.sigle("nessuna sigla, nemmeno Tb o Testo") == []


def test_g4_conta_cioe(es):
    testo = "Cioè, cioé e cioe; ma non cioèe né cioccolata. Poi cio" + E_NFD + "."
    assert es.conta_cioe(testo) == 4
    assert es.conta_cioe("") == 0


def test_g4_conta_cioe_nfd(es):
    # in NFD il confine di parola cade fra la "e" e l'accento: senza NFC "cioèe" conterebbe
    assert es.conta_cioe("cio" + E_NFD + "e") == 0


def test_g4_conta_s_intende(es):
    testo = "S'intende così; non s’intende cosà; NON  S'INTENDE; s'intendeva."
    assert es.conta_s_intende(testo) == (3, 2)
    assert es.conta_s_intende("non" + NBSP + "s'intende") == (1, 1)
    assert es.conta_s_intende("niente") == (0, 0)


def test_g4_concordanza(es):
    assert es.concordanza("e cioè l'anima", r"cio[èe]", 2) == ["e [cioè] l"]
    testo = "Cioè l'anima, cioe il castello"
    assert es.concordanza(testo, r"cio[èe]", 5) == ["[Cioè] l'an", "ima, [cioe] il c"]
    assert es.concordanza(testo, r"assente") == []


# ---------------------------------------------------------------- G5


def test_g5_normalizza_confronto(es):
    assert es.normalizza_confronto("  Perché, — disse: «sì»! ") == "perché disse sì"
    assert es.normalizza_confronto("a\n\nb") == "a b"
    assert es.normalizza_confronto("▒▒ vita ▒") == "vita"
    assert es.normalizza_confronto(None) == ""


def test_g5_normalizza_confronto_nfd(es):
    assert es.normalizza_confronto("Perch" + E_NFD) == "perchè"


CLAUSOLA = "<!-- S12 Precisatio. N=alta/0.75; A=media/0.675; F=2 precisatio -> I=0.700 high. -->"


def test_g5_leggi_clausola(es):
    assert es.leggi_clausola(CLAUSOLA) == {
        "nb": "alta", "na": 0.75, "ab": "media", "aa": 0.675,
        "f": 2, "op": "precisatio", "I": 0.7, "cl": "high"}


def test_g5_leggi_clausola_con_motivi(es):
    testo = ("N=critica/0.90 (dottrina); A=bassa/0.40 (registro piano);"
             "F=3 declaratio (formula) -> I=0.810 high")
    d = es.leggi_clausola(testo)
    assert d is not None
    assert (d["nb"], d["na"], d["ab"], d["aa"]) == ("critica", 0.9, "bassa", 0.4)
    assert (d["f"], d["op"], d["I"], d["cl"]) == (3, "declaratio", 0.81, "high")


def test_g5_leggi_clausola_assente(es):
    assert es.leggi_clausola("N=alta; F=2") is None
    assert es.leggi_clausola("N=alta/None; A=media/0.675; F=2 precisatio -> I=0.700 high") is None
    assert es.leggi_clausola("N=altissima/0.75; A=media/0.675; F=2 precisatio -> I=0.700 high") \
        is None


def test_g5_espandi(es):
    tabella = {"Sig.": "Signore", "V.S.": "Vostra Signoria", "ill.mo": "illustrissimo"}
    assert es.espandi("Al Sig. ill.mo e a V.S.", tabella) == \
        "Al Signore illustrissimo e a Vostra Signoria"
    assert es.espandi("Sigillo", tabella) == "Sigillo"
    assert es.espandi("testo", {}) == "testo"


def test_g5_espandi_parole_intere(es):
    tabella = {"N.S.": "Nostro Signore", "sud": "suddetto"}
    assert es.espandi("il sud padre e N.S.", tabella) == "il suddetto padre e Nostro Signore"
    assert es.espandi("i sudditi", tabella) == "i sudditi"


def test_g5_espandi_prima_le_lunghe(es):
    tabella = {"S.": "Santo", "S.ta": "Santa"}
    assert es.espandi("S.ta Teresa e S. Giovanni", tabella) == "Santa Teresa e Santo Giovanni"
