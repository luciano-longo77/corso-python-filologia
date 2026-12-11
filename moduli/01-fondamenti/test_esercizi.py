import pytest

# ---------------------------------------------------------------- G1


def test_g1_ana_tokens(es):
    assert es.ana_tokens("#operation-precisatio #impact-high") == [
        "operation-precisatio", "impact-high"]
    assert es.ana_tokens("  #a   b ") == ["a", "b"]
    assert es.ana_tokens("") == []
    assert es.ana_tokens(None) == []


def test_g1_valore_con_prefisso(es):
    ana = "#impact-high #operation-precisatio"
    assert es.valore_con_prefisso(ana, "operation-") == "precisatio"
    assert es.valore_con_prefisso(ana, "impact-") == "high"
    assert es.valore_con_prefisso(ana, "fonte-") is None
    assert es.valore_con_prefisso(None, "impact-") is None


def test_g1_riga_riepilogo(es):
    assert es.riga_riepilogo("I1", "bruno", 0.734) == "I1  bruno         73.4%"
    assert es.riga_riepilogo("I2", "nero ferrogallico", 0.05) == "I2  nero ferrogallico   5.0%"


# ---------------------------------------------------------------- G2


def test_g2_normalizza_wit(es):
    assert es.normalizza_wit("T1 #T2 ##Tc") == "#T1 #T2 #Tc"
    assert es.normalizza_wit("#T1   T2") == "#T1 #T2"
    assert es.normalizza_wit("") == ""


def test_g2_larghezza_utile(es):
    assert es.larghezza_utile(["a", None, "b", None, None]) == 3
    assert es.larghezza_utile(["a", "b"]) == 2
    assert es.larghezza_utile([None, None]) == 0
    assert es.larghezza_utile([]) == 0


def test_g2_prima_riga_con(es):
    righe = ["<TEI>", "  <teiHeader>", "  <text>", "  <text>"]
    assert es.prima_riga_con(righe, "<text>") == 3
    assert es.prima_riga_con(righe, "<TEI") == 1
    assert es.prima_riga_con(righe, "<back>") is None


# ---------------------------------------------------------------- G3


def test_g3_mappa_medium(es):
    assert es.mappa_medium("inchiostro-nero") == "inchiostro-nero"
    assert es.mappa_medium("black_ink") == "inchiostro-nero"
    assert es.mappa_medium("  Pencil ") == "matita-grigia"
    assert es.mappa_medium("seppia") is None


def test_g3_fuori_vocabolario(es):
    valori = ["matita-grigia", "seppia", "nero", "seppia", "inchiostro-blu"]
    assert es.fuori_vocabolario(valori, es.MEDIUM_VALIDI) == ["nero", "seppia"]
    assert es.fuori_vocabolario([], es.MEDIUM_VALIDI) == []


def test_g3_conta_valori(es):
    assert es.conta_valori(["del", "add", "del", "del"]) == {"del": 3, "add": 1}
    assert es.conta_valori([]) == {}


# ---------------------------------------------------------------- G4


@pytest.mark.parametrize("x, attesa", [
    (0.95, "critica"), (0.85, "critica"), (0.70, "alta"),
    (0.45, "media"), (0.44, "bassa"), (0.0, "bassa"),
])
def test_g4_banda_n(es, x, attesa):
    assert es.banda_n(x) == attesa


def test_g4_banda_impatto(es):
    assert es.banda_impatto(0.30) == "impact-low"
    assert es.banda_impatto(0.50) == "impact-medium"
    assert es.banda_impatto(0.70) == "impact-high"
    assert es.banda_impatto(0.82) == "impact-critical"


def test_g4_calcola_impatto(es):
    assert es.calcola_impatto(3, "critica", "alta") == (0.950, "impact-critical")
    assert es.calcola_impatto(1, "bassa", "bassa") == (0.333, "impact-low")
    assert es.calcola_impatto(2, "media", "media") == (0.635, "impact-medium")


# ---------------------------------------------------------------- G5


def test_g5_righe_non_vuote(es):
    righe = [["id", "fase"], [None, None], ["  ", None], ["s1", None], []]
    assert es.righe_non_vuote(righe) == [["id", "fase"], ["s1", None]]


def test_g5_id_duplicati(es):
    assert es.id_duplicati(["s1", "s2", "s1", "s3", "s2", "s1"]) == ["s1", "s2"]
    assert es.id_duplicati(["s1", "s2"]) == []


def test_g5_indice_per_id(es):
    segmenti = [{"id": "s1", "testo": "a"}, {"id": "s2", "testo": "b"}]
    indice = es.indice_per_id(segmenti)
    assert indice["s2"]["testo"] == "b"
    assert list(indice) == ["s1", "s2"]
