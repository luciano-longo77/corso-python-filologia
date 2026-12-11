from collections import Counter

import pytest

# ---------------------------------------------------------------- G1


def test_g1_conta_token_ana(es):
    valori = ["#impact-high #op-precisatio", "#impact-high", "", "impact-low  #op-precisatio"]
    c = es.conta_token_ana(valori)
    assert isinstance(c, Counter)
    assert c == Counter({"impact-high": 2, "op-precisatio": 2, "impact-low": 1})
    assert c["impact-critical"] == 0
    assert es.conta_token_ana([]) == Counter()


def test_g1_conta_token_ana_most_common(es):
    c = es.conta_token_ana(["#a #b #b", "#c #b #a"])
    assert c.most_common(1) == [("b", 3)]


CATENE = [
    ["#seg-b1-pro-p1-obedienza-penna", "#seg-b1-pro-p2-invocatio-ortodossia"],
    ["#seg-b1-c1p6-davide-non-satio", "#seg-b1-c1p14-cieco-nato-vista"],
    ["seg-b1-c1p6-davide", "seg-b3-c1p1-croce", "seg-b2-c4p1-x"],
    ["seg-b3-c1p1-croce", "seg-b3-c1p2-notte"],
    ["figura-1", "figura-2"],
]


def test_g1_catene_per_libro(es):
    c = es.catene_per_libro(CATENE)
    assert c == Counter({"1": 2, "misto:123": 1, "3": 1, "?": 1})


def test_g1_catene_per_libro_casi_limite(es):
    assert es.catene_per_libro([]) == Counter()
    assert es.catene_per_libro([[]]) == Counter({"?": 1})
    assert es.catene_per_libro([["seg-b2-a", "seg-b1-b"]]) == Counter({"misto:12": 1})


def test_g1_seg_per_banda(es):
    segmenti = [
        {"id": "s1", "banda": "low"},
        {"id": "s2", "banda": "high"},
        {"id": "s3", "banda": "low"},
        {"id": "s4", "banda": "critical"},
    ]
    assert es.seg_per_banda(segmenti) == {
        "low": ["s1", "s3"], "high": ["s2"], "critical": ["s4"],
    }
    assert es.seg_per_banda([]) == {}


def test_g1_seg_per_banda_non_e_defaultdict(es):
    gruppi = es.seg_per_banda([{"id": "s1", "banda": "low"}])
    assert "medium" not in gruppi
    with pytest.raises(KeyError):
        gruppi["medium"]


def test_g1_pixel_per_mano(es):
    segmenti = [
        {"mano": "h1", "inchiostro": "ink1", "pixel": 300},
        {"mano": "h1", "inchiostro": "ink2", "pixel": 50},
        {"mano": "h2", "inchiostro": "ink1", "pixel": 120},
        {"mano": None, "inchiostro": "ink1", "pixel": 999},
        {"mano": "h1", "inchiostro": "ink1", "pixel": 100},
    ]
    r = es.pixel_per_mano(segmenti)
    assert r == {"h1": Counter({"ink1": 400, "ink2": 50}), "h2": Counter({"ink1": 120})}
    assert r["h1"].most_common(1) == [("ink1", 400)]
    assert None not in r


# ---------------------------------------------------------------- G2

SEGMENTI = [
    {"id": "seg-a", "F": 1, "nb": "bassa", "ab": "bassa"},    # I = 0.3333  low
    {"id": "seg-b", "F": 2, "nb": "bassa", "ab": "media"},    # I = 0.5631  medium
    {"id": "seg-c", "F": 3, "nb": "alta", "ab": "alta"},      # I = 0.9071  critical
    {"id": "seg-d", "F": 2, "nb": "media", "ab": "media"},    # I = 0.6345  medium
    {"id": "seg-e", "F": 2, "nb": "critica", "ab": "alta"},   # I = 0.7595  high
    {"id": "seg-f", "F": 1, "nb": "critica", "ab": "media"},  # I = 0.5440  medium
]


def test_g2_impatto(es):
    assert es.impatto(3, "alta", "alta") == pytest.approx(0.907142857)
    assert es.impatto(1, "bassa", "bassa") == pytest.approx(0.333333333)
    assert es.impatto(2, "critica", "alta") == pytest.approx(0.759523809)


def test_g2_impatto_non_arrotonda(es):
    assert es.impatto(3, "alta", "alta") != round(es.impatto(3, "alta", "alta"), 3)


def test_g2_impatto_parametri(es):
    assert es.impatto(3, "alta", "alta", pesi=(1, 1, 1)) == pytest.approx((1 + 0.75 + 0.85) / 3)
    n = {"critica": 1.0, "alta": 1.0, "media": 1.0, "bassa": 1.0}
    a = {"alta": 1.0, "media": 1.0, "bassa": 1.0}
    assert es.impatto(3, "bassa", "bassa", n_ancora=n, a_ancora=a) == pytest.approx(1.0)


@pytest.mark.parametrize("i, attesa", [
    (0.0, "low"), (0.499, "low"), (0.50, "medium"), (0.659, "medium"),
    (0.66, "high"), (0.819, "high"), (0.82, "critical"), (1.0, "critical"),
])
def test_g2_banda(es, i, attesa):
    assert es.banda(i) == attesa


def test_g2_banda_soglie_diverse(es):
    assert es.banda(0.51, soglie=(0.52, 0.68, 0.84)) == "low"
    assert es.banda(0.65, soglie=(0.48, 0.64, 0.80)) == "high"


def test_g2_conta_cambi_baseline(es):
    assert es.conta_cambi(SEGMENTI) == 0
    assert es.conta_cambi([]) == 0


def test_g2_conta_cambi_soglie(es):
    # soglie alzate di 0.03: seg-f (0.544) resta medium, seg-b (0.563) resta medium,
    # seg-d (0.6345 < 0.69) resta medium, seg-e (0.7595 < 0.85) resta high
    assert es.conta_cambi(SEGMENTI, soglie=(0.53, 0.69, 0.85)) == 0
    # soglie abbassate di 0.03: seg-d (0.6345 >= 0.63) passa a high
    assert es.conta_cambi(SEGMENTI, soglie=(0.47, 0.63, 0.79)) == 1


def test_g2_conta_cambi_pesi(es):
    # pesi 1:1:1: seg-c = (1 + 0.75 + 0.85)/3 = 0.867 resta critical;
    # seg-f: (0.333 + 0.9 + 0.675)/3 = 0.636 medium; seg-e: (0.667 + 0.9 + 0.85)/3 = 0.806 high;
    # seg-a: 0.344 low; seg-b: (0.667 + 0.3 + 0.675)/3 = 0.547 medium; seg-d: 0.631 medium
    assert es.conta_cambi(SEGMENTI, pesi=(1, 1, 1)) == 0
    # pesi 1:4:1: seg-f = (0.333 + 3.6 + 0.675)/6 = 0.768 -> high (cambia)
    #             seg-e = (0.667 + 3.6 + 0.85)/6 = 0.853 -> critical (cambia)
    #             seg-b = (0.667 + 1.2 + 0.675)/6 = 0.424 -> low (cambia)
    #             seg-c = (1 + 3.0 + 0.85)/6 = 0.808 -> high (cambia)
    assert es.conta_cambi(SEGMENTI, pesi=(1, 4, 1)) == 4


def test_g2_conta_cambi_ancore(es):
    n = {k: v + 0.10 for k, v in es.N_ANCORA.items()}
    a = {k: v + 0.10 for k, v in es.A_ANCORA.items()}
    # tutti gli I crescono di 0.3/7 = 0.043: seg-d 0.677 -> high, seg-e 0.802 resta high
    assert es.conta_cambi(SEGMENTI, n_ancora=n, a_ancora=a) == 1


def test_g2_di_frontiera(es):
    assert es.di_frontiera(SEGMENTI) == []
    assert es.di_frontiera(SEGMENTI, margine=0.07) == [
        (0.025, "seg-d"), (0.044, "seg-f"), (0.06, "seg-e"), (0.063, "seg-b"),
    ]


def test_g2_di_frontiera_parita(es):
    doppi = [{"id": "z", "F": 1, "nb": "critica", "ab": "media"},
             {"id": "a", "F": 1, "nb": "critica", "ab": "media"}]
    assert es.di_frontiera(doppi, margine=0.05) == [(0.044, "a"), (0.044, "z")]


# ---------------------------------------------------------------- G3

RETE = [
    ["s1", "s2", "s3"],
    ["s3", "s4"],
    ["s5", "s6"],
    ["s7"],
]


def test_g3_adiacenze(es):
    adj = es.adiacenze(RETE)
    assert adj == {
        "s1": {"s2", "s3"}, "s2": {"s1", "s3"}, "s3": {"s1", "s2", "s4"},
        "s4": {"s3"}, "s5": {"s6"}, "s6": {"s5"}, "s7": set(),
    }
    assert type(adj) is dict


def test_g3_adiacenze_simmetriche(es):
    adj = es.adiacenze(RETE + [["s2", "s6"]])
    for seg, vicini in adj.items():
        assert seg not in vicini
        for v in vicini:
            assert seg in adj[v]
    assert es.adiacenze([]) == {}


def test_g3_effetto_rimozione(es):
    assert es.effetto_rimozione(RETE, "s3") == {
        "toccate": 2, "spezzate": 1, "accorciate": 1, "grado": 3,
    }
    assert es.effetto_rimozione(RETE, "s1") == {
        "toccate": 1, "spezzate": 0, "accorciate": 1, "grado": 2,
    }
    assert es.effetto_rimozione(RETE, "assente") == {
        "toccate": 0, "spezzate": 0, "accorciate": 0, "grado": 0,
    }


def test_g3_effetto_rimozione_vicini_distinti(es):
    catene = [["a", "b", "c"], ["a", "b"], ["a", "c", "d"]]
    r = es.effetto_rimozione(catene, "a")
    assert r["grado"] == 3
    assert r["toccate"] == 3 and r["spezzate"] == 1 and r["accorciate"] == 2


def test_g3_componenti(es):
    adj = es.adiacenze(RETE)
    assert es.componenti(adj) == [["s1", "s2", "s3", "s4"], ["s5", "s6"], ["s7"]]
    assert es.componenti({}) == []


def test_g3_componenti_catena_lunga(es):
    # una catena di vicini a due a due: a-b, b-c, c-d, d-e
    adj = es.adiacenze([["a", "b"], ["b", "c"], ["c", "d"], ["d", "e"]])
    assert es.componenti(adj) == [["a", "b", "c", "d", "e"]]


def test_g3_pezzi_senza(es):
    adj = es.adiacenze(RETE)
    assert es.pezzi_senza(adj, "s3") == 4      # {s1,s2} {s4} {s5,s6} {s7}
    assert es.pezzi_senza(adj, "s1") == 3
    assert es.pezzi_senza(adj, "s7") == 2
    assert "s3" in adj and "s3" in adj["s4"]   # la rete originale non cambia


# ---------------------------------------------------------------- G4


def test_g4_impatto_vettoriale(es):
    np = pytest.importorskip("numpy")
    f = np.array([1, 3, 2])
    n = np.array([0.30, 0.75, 0.90])
    a = np.array([0.40, 0.85, 0.85])
    i = es.impatto_vettoriale(f, n, a)
    assert isinstance(i, np.ndarray)
    assert i.shape == (3,)
    assert i.tolist() == [0.333, 0.907, 0.76]


def test_g4_conta_bande(es):
    np = pytest.importorskip("numpy")
    i = np.array([0.333, 0.5, 0.563, 0.66, 0.76, 0.82, 0.907, 0.499])
    r = es.conta_bande(i)
    assert r == [2, 2, 2, 2]
    assert all(type(x) is int for x in r)
    assert es.conta_bande(np.array([])) == [0, 0, 0, 0]
    assert es.conta_bande(i, soglie=(0.0, 0.0, 0.9)) == [0, 0, 7, 1]


def test_g4_bordi_vuoti(es):
    np = pytest.importorskip("numpy")
    m = np.zeros((100, 80), dtype=bool)
    m[40:60, 30:50] = True
    assert es.bordi_vuoti(m, 20) is True
    assert es.bordi_vuoti(m, 31) is False          # le colonne 0-30 toccano la colonna 30
    m2 = m.copy()
    m2[99, 40] = True                              # un pixel sull'ultima riga
    assert es.bordi_vuoti(m2, 5) is False
    m3 = m.copy()
    m3[50, 79] = True                              # un pixel sull'ultima colonna
    assert es.bordi_vuoti(m3, 1) is False


def test_g4_campione(es):
    np = pytest.importorskip("numpy")
    c = es.campione(1000, 10, seme=7)
    assert isinstance(c, np.ndarray)
    assert len(c) == 10
    assert len(set(c.tolist())) == 10
    assert c.tolist() == sorted(c.tolist())
    assert c.min() >= 0 and c.max() < 1000
    assert es.campione(1000, 10, seme=7).tolist() == c.tolist()
    assert es.campione(1000, 10, seme=8).tolist() != c.tolist()
    assert es.campione(5, 10).tolist() == [0, 1, 2, 3, 4]


# ---------------------------------------------------------------- G5


def _pagina(np):
    """Pagina sintetica 40 x 60: carta chiara, un tratto bruno e uno rosso."""
    img = np.full((40, 60, 3), (228, 214, 180), dtype=np.uint8)
    img[10:14, 5:45] = (78, 52, 30)       # bruno: 4 x 40 = 160 pixel
    img[25:27, 10:50] = (170, 40, 30)     # rosso: 2 x 40 = 80 pixel
    return img


def test_g5_in_grigio(es):
    np = pytest.importorskip("numpy")
    img = _pagina(np)
    g = es.in_grigio(img)
    assert g.shape == (40, 60)
    assert g.dtype.kind == "f"
    assert 0.0 <= g.min() and g.max() <= 1.0
    assert g[0, 0] == pytest.approx((0.299 * 228 + 0.587 * 214 + 0.114 * 180) / 255)
    assert es.in_grigio(np.zeros((2, 2, 3), np.uint8)).tolist() == [[0.0, 0.0], [0.0, 0.0]]
    bianco = es.in_grigio(np.full((1, 1, 3), 255, np.uint8))
    assert bianco[0, 0] == pytest.approx(1.0)


def test_g5_binarizza(es):
    np = pytest.importorskip("numpy")
    g = es.in_grigio(_pagina(np))
    m = es.binarizza(g)
    assert m.dtype == bool and m.shape == g.shape
    assert int(m.sum()) == 240
    assert not m[:, :5].any()
    assert int(es.binarizza(g, soglia=0.0).sum()) == 0


def test_g5_assegna(es):
    np = pytest.importorskip("numpy")
    centri = np.array([[0.0, 0.0], [10.0, 0.0]])
    punti = np.array([[1.0, 1.0], [9.0, -1.0], [4.9, 0.0], [5.1, 0.0], [20.0, 5.0]])
    e = es.assegna(punti, centri)
    assert e.tolist() == [0, 1, 0, 1, 1]
    tre = np.array([[0.0, 0.0, 0.0], [1.0, 1.0, 1.0], [0.0, 0.0, 1.0]])
    assert es.assegna(np.array([[0.1, 0.0, 0.9], [0.9, 0.8, 1.0]]), tre).tolist() == [2, 1]


def test_g5_quote(es):
    np = pytest.importorskip("numpy")
    assert es.quote(np.array([0, 0, 1, 0]), 2) == [0.75, 0.25]
    assert es.quote(np.array([0, 2, 2]), 3) == [0.333, 0.0, 0.667]
    assert es.quote(np.array([], dtype=int), 2) == [0.0, 0.0]
    assert all(type(x) is float for x in es.quote(np.array([1, 1]), 2))


def test_g5_dalla_pagina_agli_inchiostri(es):
    """Il mini-progetto: grigio -> maschera -> colori dei pixel -> inchiostri -> quote."""
    np = pytest.importorskip("numpy")
    img = _pagina(np)
    m = es.binarizza(es.in_grigio(img))
    colori = img[m].astype(float)                      # N x 3, solo i pixel d'inchiostro
    centri = np.array([[80.0, 50.0, 30.0], [170.0, 40.0, 30.0]])
    etichette = es.assegna(colori, centri)
    assert es.quote(etichette, 2) == [0.667, 0.333]
