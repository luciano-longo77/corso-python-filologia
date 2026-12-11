import pytest

# ---------------------------------------------------------------- G1


def test_g1_ana_tokens(es):
    assert es.ana_tokens("#operation-precisatio #impact-high") == [
        "operation-precisatio", "impact-high"]
    assert es.ana_tokens("  #a   b ") == ["a", "b"]


def test_g1_ana_tokens_vuoto(es):
    assert es.ana_tokens("") == []
    assert es.ana_tokens("   ") == []
    assert es.ana_tokens(None) == []


def test_g1_togli_prefisso(es):
    assert es.togli_prefisso("operation-precisatio", "operation-") == "precisatio"
    assert es.togli_prefisso("impact-high", "impact-") == "high"
    assert es.togli_prefisso("impact-high", "operation-") is None
    # il prefisso deve stare all'inizio, non in mezzo
    assert es.togli_prefisso("x-operation-y", "operation-") is None


def test_g1_nome_locale(es):
    assert es.nome_locale("{http://www.tei-c.org/ns/1.0}seg") == "seg"
    assert es.nome_locale("{http://www.w3.org/XML/1998/namespace}id") == "id"
    assert es.nome_locale("seg") == "seg"


def test_g1_riga_riepilogo(es):
    assert es.riga_riepilogo("I1", "bruno", 0.734) == "  I1: bruno         73.4%"
    assert es.riga_riepilogo("I2", "nero ferrogallico", 0.05) == "  I2: nero ferrogallico   5.0%"
    assert es.riga_riepilogo("I3", "rosso", 1) == "  I3: rosso        100.0%"


# ---------------------------------------------------------------- G2


def test_g2_normalizza_wit(es):
    assert es.normalizza_wit("T1 #T2 ##Tc") == "#T1 #T2 #Tc"
    assert es.normalizza_wit("#T1   T2") == "#T1 #T2"
    assert es.normalizza_wit("#Tb1") == "#Tb1"
    assert es.normalizza_wit("") == ""


def test_g2_prima_riga_con(es):
    righe = ["<TEI>", "  <teiHeader>", "  <text>", "  <text>"]
    assert es.prima_riga_con(righe, "<text>") == 3
    assert es.prima_riga_con(righe, "<TEI") == 1
    assert es.prima_riga_con(righe, "<back>") is None
    assert es.prima_riga_con([], "<text>") is None


def test_g2_larghezza_utile(es):
    assert es.larghezza_utile(["a", None, "b", None, None]) == 3
    assert es.larghezza_utile(["a", "b"]) == 2
    assert es.larghezza_utile([None, "a"]) == 2
    assert es.larghezza_utile([None, None]) == 0
    assert es.larghezza_utile([]) == 0


def test_g2_valore_con_prefisso(es):
    ana = "#impact-high #operation-precisatio"
    assert es.valore_con_prefisso(ana, "operation-") == "precisatio"
    assert es.valore_con_prefisso(ana, "impact-") == "high"
    assert es.valore_con_prefisso(ana, "fonte-") is None
    assert es.valore_con_prefisso(None, "impact-") is None
    # vale il primo token che corrisponde
    assert es.valore_con_prefisso("#impact-low #impact-high", "impact-") == "low"


# ---------------------------------------------------------------- G3


def test_g3_mappa_medium(es):
    assert es.mappa_medium("inchiostro-nero") == "inchiostro-nero"
    assert es.mappa_medium("black_ink") == "inchiostro-nero"
    assert es.mappa_medium("typescript") == "dattiloscritto"
    assert es.mappa_medium("  Pencil ") == "matita-grigia"
    assert es.mappa_medium("seppia") is None


def test_g3_fuori_vocabolario(es):
    valori = ["matita-grigia", "seppia", "nero", "seppia", "inchiostro-blu"]
    assert es.fuori_vocabolario(valori, es.MEDIUM_VALIDI) == ["nero", "seppia"]
    assert es.fuori_vocabolario(["matita-grigia"], es.MEDIUM_VALIDI) == []
    assert es.fuori_vocabolario([], es.MEDIUM_VALIDI) == []


def test_g3_conta_valori(es):
    assert es.conta_valori(["del", "add", "del", "del"]) == {"del": 3, "add": 1}
    assert es.conta_valori(["T1"]) == {"T1": 1}
    assert es.conta_valori([]) == {}


def test_g3_id_duplicati(es):
    assert es.id_duplicati(["s1", "s2", "s1", "s3", "s2", "s1"]) == ["s1", "s2"]
    assert es.id_duplicati(["s3", "s1", "s3"]) == ["s3"]
    assert es.id_duplicati(["s1", "s2"]) == []
    assert es.id_duplicati([]) == []


# ---------------------------------------------------------------- G4


@pytest.mark.parametrize("x, attesa", [
    (0.95, "critica"), (0.85, "critica"), (0.70, "alta"), (0.65, "alta"),
    (0.45, "media"), (0.44, "bassa"), (0.0, "bassa"),
])
def test_g4_banda_n(es, x, attesa):
    assert es.banda_n(x) == attesa


def test_g4_banda_impatto(es):
    assert es.banda_impatto(0.30) == "impact-low"
    assert es.banda_impatto(0.4999) == "impact-low"
    assert es.banda_impatto(0.50) == "impact-medium"
    assert es.banda_impatto(0.66) == "impact-high"
    assert es.banda_impatto(0.70) == "impact-high"
    assert es.banda_impatto(0.82) == "impact-critical"


def test_g4_media_pesata(es):
    assert es.media_pesata((1.0, 0.5, 0.0)) == pytest.approx(5 / 7)
    assert es.media_pesata((1.0, 0.0), pesi=(1, 1)) == 0.5
    assert es.media_pesata((0.2, 0.4, 0.6), (1, 1, 1)) == pytest.approx(0.4)


def test_g4_calcola_impatto(es):
    assert es.calcola_impatto(3, "critica", "alta") == (0.95, "impact-critical")
    assert es.calcola_impatto(1, "bassa", "bassa") == (0.333, "impact-low")
    assert es.calcola_impatto(2, "media", "media") == (0.635, "impact-medium")


def test_g4_calcola_impatto_al_bordo(es):
    # I vale 0.6595...: arrotondato fa 0.66, ma la classe si decide prima di arrotondare
    assert es.calcola_impatto(2, "media", "alta") == (0.66, "impact-medium")


# ---------------------------------------------------------------- G5


def test_g5_righe_non_vuote(es):
    righe = [["id", "fase"], [None, None], ["  ", None], ["s1", None], []]
    assert es.righe_non_vuote(righe) == [["id", "fase"], ["s1", None]]
    assert es.righe_non_vuote([]) == []


def test_g5_indice_per_id(es):
    segmenti = [{"id": "s1", "testo": "a"}, {"id": "s2", "testo": "b"}]
    indice = es.indice_per_id(segmenti)
    assert indice["s2"]["testo"] == "b"
    assert list(indice) == ["s1", "s2"]
    assert es.indice_per_id([]) == {}


def test_g5_mani_presenti(es):
    segmenti = [{"mano": "M2"}, {"mano": "M1"}, {"mano": None}, {"mano": "M2"}, {"mano": ""}]
    assert es.mani_presenti(segmenti) == ["M1", "M2"]
    assert es.mani_presenti([{"mano": None}]) == []


def test_g5_esito_segmento(es):
    assert es.esito_segmento("#operation-declaratio #impact-critical", "critica", "alta") == "OK"
    assert es.esito_segmento("#impact-low #operation-delimitazione", "bassa", "bassa") == "OK"
    assert es.esito_segmento("#operation-declaratio #impact-high", "critica", "alta") == "DIVERGE"


def test_g5_esito_segmento_casi_limite(es):
    # classe dichiarata assente
    assert es.esito_segmento("#operation-precisatio", "media", "media") == "DIVERGE"
    # operazione assente o sconosciuta
    assert es.esito_segmento("#impact-high", "alta", "alta") == "F non derivabile"
    assert es.esito_segmento("#operation-ignota #impact-high", "alta", "alta") == "F non derivabile"
    assert es.esito_segmento(None, "alta", "alta") == "F non derivabile"
    # il caso al bordo: 0.66 stampato, ma la classe calcolata è impact-medium
    assert es.esito_segmento("#operation-attenuatio #impact-medium", "media", "alta") == "OK"
