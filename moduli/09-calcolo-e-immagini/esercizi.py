# ESERCIZI · scrivi il codice al posto di `raise NotImplementedError`.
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
    raise NotImplementedError("tocca a te")


def catene_per_libro(catene: list) -> Counter:
    """Quante catene appartengono a ciascun libro del Castello.

    `catene` è una lista di catene; ogni catena è una lista di id di seg come
    "seg-b1-c1p1-miseria-creato" (il libro è la cifra dopo "seg-b").
    - se tutti i membri sono dello stesso libro, la chiave è quella cifra: "1";
    - se i libri sono più d'uno, la chiave è "misto:" seguito dalle cifre in ordine: "misto:12";
    - se nessun membro ha la forma attesa, la chiave è "?".
    Un "#" iniziale negli id si ignora.
    """
    raise NotImplementedError("tocca a te")


def seg_per_banda(segmenti: list) -> dict:
    """Raggruppa gli id dei seg per banda d'impatto.

    `segmenti` è una lista di dizionari con le chiavi "id" e "banda".
    Restituisce {banda: [id, ...]}, con gli id nell'ordine in cui compaiono.
    Le bande senza seg non compaiono. Usa defaultdict(list).
    """
    raise NotImplementedError("tocca a te")


def pixel_per_mano(segmenti: list) -> dict:
    """Somma i pixel di ciascun inchiostro, mano per mano (come rapporto.py di manink).

    `segmenti` è una lista di dizionari con le chiavi "mano", "inchiostro", "pixel".
    I segmenti con "mano" uguale a None si saltano.
    Restituisce {mano: Counter({inchiostro: pixel})}. Usa defaultdict(Counter).
    """
    raise NotImplementedError("tocca a te")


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
    raise NotImplementedError("tocca a te")


def banda(i: float, soglie: tuple = SOGLIE) -> str:
    """Banda di I secondo tre soglie (s0, s1, s2):
    I < s0 -> "low", I < s1 -> "medium", I < s2 -> "high", altrimenti "critical"."""
    raise NotImplementedError("tocca a te")


def conta_cambi(segmenti: list, pesi: tuple = PESI, n_ancora: dict = N_ANCORA,
                a_ancora: dict = A_ANCORA, soglie: tuple = SOGLIE) -> int:
    """Quanti seg cambiano banda nello scenario indicato rispetto al modello di base.

    `segmenti` è una lista di dizionari con le chiavi "F", "nb", "ab".
    La banda di base si calcola con PESI, N_ANCORA, A_ANCORA e SOGLIE; quella dello
    scenario con i parametri ricevuti. Se non si cambia nessun parametro, il risultato è 0.
    """
    raise NotImplementedError("tocca a te")


def di_frontiera(segmenti: list, margine: float = 0.02) -> list:
    """I seg «di frontiera»: quelli il cui I di base dista al più `margine` da una soglia.

    `segmenti` è una lista di dizionari con le chiavi "id", "F", "nb", "ab".
    Restituisce una lista di tuple (distanza, id), con la distanza arrotondata a
    3 decimali, in ordine crescente (a parità di distanza, per id).
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G3


def adiacenze(catene: list) -> dict:
    """La rete delle catene: {seg: insieme dei seg con cui condivide almeno una catena}.

    `catene` è una lista di liste di id. Ogni seg che compare in una catena è una
    chiave, anche se non ha vicini (insieme vuoto). Un seg non è mai vicino di sé
    stesso. Usa defaultdict(set).
    """
    raise NotImplementedError("tocca a te")


def effetto_rimozione(catene: list, seg: str) -> dict:
    """Che cosa succede alla rete se si toglie `seg` (versione ridotta di analyze()
    in delta_cohesion.py).

    Restituisce un dizionario con:
    - "toccate":    numero di catene di cui `seg` è membro;
    - "spezzate":   catene toccate che, senza `seg`, restano con meno di 2 membri;
    - "accorciate": catene toccate che restano con almeno 2 membri;
    - "grado":      numero di seg DISTINTI che condividono una catena con `seg`.
    """
    raise NotImplementedError("tocca a te")


def componenti(adj: dict) -> list:
    """Le componenti connesse della rete: gruppi di seg raggiungibili l'uno dall'altro
    passando di vicino in vicino.

    Restituisce una lista di liste: ogni componente è ordinata alfabeticamente, e le
    componenti sono in ordine (si confrontano come liste, cioè per primo elemento).
    """
    raise NotImplementedError("tocca a te")


def pezzi_senza(adj: dict, seg: str) -> int:
    """In quante componenti si divide la rete se si toglie `seg` (e i suoi archi).

    Non modifica `adj`: costruisce una rete nuova senza `seg` e conta le sue componenti.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G4


def impatto_vettoriale(f, n, a):
    """Indice d'impatto per molti seg insieme, con i pesi di base 4:2:1.

    `f`, `n`, `a` sono array numpy della stessa lunghezza (F da 1 a 3; N e A già
    come valori-ancora). Restituisce l'array di I = (4·F/3 + 2·N + A) / 7,
    arrotondato a 3 decimali (np.round). Niente cicli for.
    """
    raise NotImplementedError("tocca a te")


def conta_bande(i, soglie: tuple = SOGLIE) -> list:
    """Quanti valori dell'array `i` cadono in ciascuna banda, con maschere booleane.

    Restituisce [low, medium, high, critical] come lista di int Python
    (low: I < s0; medium: s0 <= I < s1; high: s1 <= I < s2; critical: I >= s2).
    """
    raise NotImplementedError("tocca a te")


def bordi_vuoti(m, larghezza: int) -> bool:
    """Vero se nella maschera booleana 2D `m` non c'è nessun True nelle prime e nelle
    ultime `larghezza` righe e colonne (come `assert not m[:, :20].any()` nei test
    di manink, ma sui quattro lati)."""
    raise NotImplementedError("tocca a te")


def campione(n: int, k: int, seme: int = 0):
    """`k` indici distinti scelti a caso fra 0 e n-1, in ordine crescente.

    Usa np.random.default_rng(seme) e il suo metodo choice(..., replace=False):
    con lo stesso seme il risultato è sempre lo stesso. Se k >= n, restituisce
    tutti gli indici da 0 a n-1.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G5


def in_grigio(rgb):
    """Da un'immagine RGB (array H x W x 3 di uint8, valori 0-255) a un'immagine in
    grigio H x W di float fra 0 e 1, con i pesi 0.299 R + 0.587 G + 0.114 B."""
    raise NotImplementedError("tocca a te")


def binarizza(grigio, soglia: float = 0.5):
    """Maschera booleana dell'inchiostro: True dove il grigio è sotto `soglia`."""
    raise NotImplementedError("tocca a te")


def assegna(punti, centri):
    """Per ogni punto (riga di `punti`, forma N x D) l'indice del centro più vicino
    (riga di `centri`, forma K x D), in distanza euclidea. Restituisce un array di N
    interi. È la funzione `assegna` di inchiostri.py, senza la divisione a blocchi."""
    raise NotImplementedError("tocca a te")


def quote(etichette, k: int) -> list:
    """La quota (frazione da 0 a 1) di ciascun gruppo 0..k-1 nell'array di etichette,
    come lista di float arrotondati a 3 decimali. Un gruppo vuoto ha quota 0.0.
    Se `etichette` è vuoto, tutte le quote sono 0.0."""
    raise NotImplementedError("tocca a te")
