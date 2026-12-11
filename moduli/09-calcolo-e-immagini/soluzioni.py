"""Settimana 10 · Calcolo e immagini (facoltativo).

I giorni 1-3 usano solo la libreria standard. I giorni 4 e 5 usano numpy, che va
installato a parte (pip install numpy): se manca, quei test vengono saltati.
"""
import re
from collections import Counter, defaultdict

try:
    import numpy as np
except ImportError:  # numpy serve solo ai giorni 4 e 5
    np = None

# ---------------------------------------------------------------- G1


def conta_token_ana(valori_ana: list) -> Counter:
    """Conta i token di una lista di valori @ana.

    Ogni valore è una stringa di token separati da spazi, con o senza "#" iniziale:
    il "#" si toglie prima di contare. Le stringhe vuote non contano nulla.

    conta_token_ana(["#impact-high #op-precisatio", "#impact-high"])
        -> Counter({"impact-high": 2, "op-precisatio": 1})
    """
    conteggi = Counter()
    for valore in valori_ana:
        for token in valore.split():
            conteggi[token.lstrip("#")] += 1
    return conteggi


def catene_per_libro(catene: list) -> Counter:
    """Quante catene appartengono a ciascun libro del Castello.

    `catene` è una lista di catene; ogni catena è una lista di id di seg come
    "seg-b1-c1p1-miseria-creato" (il libro è la cifra dopo "seg-b").
    - se tutti i membri sono dello stesso libro, la chiave è quella cifra: "1";
    - se i libri sono più d'uno, la chiave è "misto:" seguito dalle cifre in ordine: "misto:12";
    - se nessun membro ha la forma attesa, la chiave è "?".
    Un "#" iniziale negli id si ignora.
    """
    conteggi = Counter()
    for membri in catene:
        libri = set()
        for seg in membri:
            m = re.match(r"#?seg-b(\d)", seg)
            if m:
                libri.add(m.group(1))
        if len(libri) == 1:
            conteggi[sorted(libri)[0]] += 1
        elif libri:
            conteggi["misto:" + "".join(sorted(libri))] += 1
        else:
            conteggi["?"] += 1
    return conteggi


def seg_per_banda(segmenti: list) -> dict:
    """Raggruppa gli id dei seg per banda d'impatto.

    `segmenti` è una lista di dizionari con le chiavi "id" e "banda".
    Restituisce {banda: [id, ...]}, con gli id nell'ordine in cui compaiono.
    Le bande senza seg non compaiono. Usa defaultdict(list).
    """
    gruppi = defaultdict(list)
    for s in segmenti:
        gruppi[s["banda"]].append(s["id"])
    return dict(gruppi)


def pixel_per_mano(segmenti: list) -> dict:
    """Somma i pixel di ciascun inchiostro, mano per mano (come rapporto.py di manink).

    `segmenti` è una lista di dizionari con le chiavi "mano", "inchiostro", "pixel".
    I segmenti con "mano" uguale a None si saltano.
    Restituisce {mano: Counter({inchiostro: pixel})}. Usa defaultdict(Counter).
    """
    per_mano = defaultdict(Counter)
    for s in segmenti:
        if s["mano"] is None:
            continue
        per_mano[s["mano"]][s["inchiostro"]] += s["pixel"]
    return dict(per_mano)


# ---------------------------------------------------------------- G2

N_ANCORA = {"critica": 0.90, "alta": 0.75, "media": 0.55, "bassa": 0.30}
A_ANCORA = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
PESI = (4, 2, 1)                 # F : N : A
SOGLIE = (0.50, 0.66, 0.82)      # low < 0.50 <= medium < 0.66 <= high < 0.82 <= critical


def impatto(f: int, nb: str, ab: str, pesi: tuple = PESI,
            n_ancora: dict = N_ANCORA, a_ancora: dict = A_ANCORA) -> float:
    """Indice d'impatto I, NON arrotondato.

    F (da 1 a 3) si divide per 3; N e A sono i valori-ancora delle bande `nb` e `ab`.
    Con pesi (pf, pn, pa): I = (pf·F/3 + pn·N + pa·A) / (pf + pn + pa).
    Con i pesi di base (4, 2, 1): impatto(3, "alta", "alta") -> 0.9071428...
    """
    pf, pn, pa = pesi
    return (pf * f / 3 + pn * n_ancora[nb] + pa * a_ancora[ab]) / (pf + pn + pa)


def banda(i: float, soglie: tuple = SOGLIE) -> str:
    """Banda di I secondo tre soglie (s0, s1, s2):
    I < s0 -> "low", I < s1 -> "medium", I < s2 -> "high", altrimenti "critical"."""
    s0, s1, s2 = soglie
    if i < s0:
        return "low"
    if i < s1:
        return "medium"
    if i < s2:
        return "high"
    return "critical"


def conta_cambi(segmenti: list, pesi: tuple = PESI, n_ancora: dict = N_ANCORA,
                a_ancora: dict = A_ANCORA, soglie: tuple = SOGLIE) -> int:
    """Quanti seg cambiano banda nello scenario indicato rispetto al modello di base.

    `segmenti` è una lista di dizionari con le chiavi "F", "nb", "ab".
    La banda di base si calcola con PESI, N_ANCORA, A_ANCORA e SOGLIE; quella dello
    scenario con i parametri ricevuti. Se non si cambia nessun parametro, il risultato è 0.
    """
    cambi = 0
    for s in segmenti:
        b0 = banda(impatto(s["F"], s["nb"], s["ab"]))
        b1 = banda(impatto(s["F"], s["nb"], s["ab"], pesi, n_ancora, a_ancora), soglie)
        if b1 != b0:
            cambi += 1
    return cambi


def di_frontiera(segmenti: list, margine: float = 0.02) -> list:
    """I seg «di frontiera»: quelli il cui I di base dista al più `margine` da una soglia.

    `segmenti` è una lista di dizionari con le chiavi "id", "F", "nb", "ab".
    Restituisce una lista di tuple (distanza, id), con la distanza arrotondata a
    3 decimali, in ordine crescente (a parità di distanza, per id).
    """
    vicini = []
    for s in segmenti:
        i = impatto(s["F"], s["nb"], s["ab"])
        distanza = round(min(abs(i - soglia) for soglia in SOGLIE), 3)
        if distanza <= margine:
            vicini.append((distanza, s["id"]))
    return sorted(vicini)


# ---------------------------------------------------------------- G3


def adiacenze(catene: list) -> dict:
    """La rete delle catene: {seg: insieme dei seg con cui condivide almeno una catena}.

    `catene` è una lista di liste di id. Ogni seg che compare in una catena è una
    chiave, anche se non ha vicini (insieme vuoto). Un seg non è mai vicino di sé
    stesso. Usa defaultdict(set).
    """
    adj = defaultdict(set)
    for membri in catene:
        for seg in membri:
            adj[seg] |= set(membri) - {seg}
    return dict(adj)


def effetto_rimozione(catene: list, seg: str) -> dict:
    """Che cosa succede alla rete se si toglie `seg` (versione ridotta di analyze()
    in delta_cohesion.py).

    Restituisce un dizionario con:
    - "toccate":    numero di catene di cui `seg` è membro;
    - "spezzate":   catene toccate che, senza `seg`, restano con meno di 2 membri;
    - "accorciate": catene toccate che restano con almeno 2 membri;
    - "grado":      numero di seg DISTINTI che condividono una catena con `seg`.
    """
    toccate = [c for c in catene if seg in c]
    spezzate = [c for c in toccate if len([m for m in c if m != seg]) < 2]
    vicini = {m for c in toccate for m in c if m != seg}
    return {
        "toccate": len(toccate),
        "spezzate": len(spezzate),
        "accorciate": len(toccate) - len(spezzate),
        "grado": len(vicini),
    }


def componenti(adj: dict) -> list:
    """Le componenti connesse della rete: gruppi di seg raggiungibili l'uno dall'altro
    passando di vicino in vicino.

    Restituisce una lista di liste: ogni componente è ordinata alfabeticamente, e le
    componenti sono in ordine (si confrontano come liste, cioè per primo elemento).
    """
    visti = set()
    risultato = []
    for partenza in adj:
        if partenza in visti:
            continue
        gruppo = set()
        da_visitare = [partenza]
        while da_visitare:
            seg = da_visitare.pop()
            if seg in gruppo:
                continue
            gruppo.add(seg)
            da_visitare.extend(adj[seg] - gruppo)
        visti |= gruppo
        risultato.append(sorted(gruppo))
    return sorted(risultato)


def pezzi_senza(adj: dict, seg: str) -> int:
    """In quante componenti si divide la rete se si toglie `seg` (e i suoi archi).

    Non modifica `adj`: costruisce una rete nuova senza `seg` e conta le sue componenti.
    """
    ridotta = {k: vicini - {seg} for k, vicini in adj.items() if k != seg}
    return len(componenti(ridotta))


# ---------------------------------------------------------------- G4


def impatto_vettoriale(f, n, a):
    """Indice d'impatto per molti seg insieme, con i pesi di base 4:2:1.

    `f`, `n`, `a` sono array numpy della stessa lunghezza (F da 1 a 3; N e A già
    come valori-ancora). Restituisce l'array di I = (4·F/3 + 2·N + A) / 7,
    arrotondato a 3 decimali (np.round). Niente cicli for.
    """
    return np.round((4 * f / 3 + 2 * n + a) / 7, 3)


def conta_bande(i, soglie: tuple = SOGLIE) -> list:
    """Quanti valori dell'array `i` cadono in ciascuna banda, con maschere booleane.

    Restituisce [low, medium, high, critical] come lista di int Python
    (low: I < s0; medium: s0 <= I < s1; high: s1 <= I < s2; critical: I >= s2).
    """
    s0, s1, s2 = soglie
    return [
        int((i < s0).sum()),
        int(((i >= s0) & (i < s1)).sum()),
        int(((i >= s1) & (i < s2)).sum()),
        int((i >= s2).sum()),
    ]


def bordi_vuoti(m, larghezza: int) -> bool:
    """Vero se nella maschera booleana 2D `m` non c'è nessun True nelle prime e nelle
    ultime `larghezza` righe e colonne (come `assert not m[:, :20].any()` nei test
    di manink, ma sui quattro lati)."""
    k = larghezza
    return not (m[:k].any() or m[-k:].any() or m[:, :k].any() or m[:, -k:].any())


def campione(n: int, k: int, seme: int = 0):
    """`k` indici distinti scelti a caso fra 0 e n-1, in ordine crescente.

    Usa np.random.default_rng(seme) e il suo metodo choice(..., replace=False):
    con lo stesso seme il risultato è sempre lo stesso. Se k >= n, restituisce
    tutti gli indici da 0 a n-1.
    """
    if k >= n:
        return np.arange(n)
    rng = np.random.default_rng(seme)
    return np.sort(rng.choice(n, k, replace=False))


# ---------------------------------------------------------------- G5


def in_grigio(rgb):
    """Da un'immagine RGB (array H x W x 3 di uint8, valori 0-255) a un'immagine in
    grigio H x W di float fra 0 e 1, con i pesi 0.299 R + 0.587 G + 0.114 B."""
    x = rgb.astype(np.float64) / 255
    return 0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2]


def binarizza(grigio, soglia: float = 0.5):
    """Maschera booleana dell'inchiostro: True dove il grigio è sotto `soglia`."""
    return grigio < soglia


def assegna(punti, centri):
    """Per ogni punto (riga di `punti`, forma N x D) l'indice del centro più vicino
    (riga di `centri`, forma K x D), in distanza euclidea. Restituisce un array di N
    interi. È la funzione `assegna` di inchiostri.py, senza la divisione a blocchi."""
    distanze = np.linalg.norm(punti[:, None, :] - centri[None, :, :], axis=2)
    return distanze.argmin(axis=1)


def quote(etichette, k: int) -> list:
    """La quota (frazione da 0 a 1) di ciascun gruppo 0..k-1 nell'array di etichette,
    come lista di float arrotondati a 3 decimali. Un gruppo vuoto ha quota 0.0.
    Se `etichette` è vuoto, tutte le quote sono 0.0."""
    if len(etichette) == 0:
        return [0.0] * k
    conti = np.bincount(etichette, minlength=k)
    return [round(float(c) / len(etichette), 3) for c in conti]
