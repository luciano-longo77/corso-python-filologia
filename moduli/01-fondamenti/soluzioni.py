"""Settimana 2 · Fondamenti."""

# ---------------------------------------------------------------- G1


def ana_tokens(valore_ana) -> list:
    """Spezza il valore di @ana in token senza il "#" iniziale.

    "#operation-precisatio #impact-high" -> ["operation-precisatio", "impact-high"]
    Un valore None o vuoto dà [].
    """
    return [t.lstrip("#") for t in (valore_ana or "").split()]


def valore_con_prefisso(valore_ana, prefisso: str):
    """Il primo token di @ana che comincia con `prefisso`, senza il prefisso.

    ("#operation-precisatio #impact-high", "operation-") -> "precisatio"
    Se nessun token comincia così, None.
    """
    for token in ana_tokens(valore_ana):
        if token.startswith(prefisso):
            return token[len(prefisso):]
    return None


def riga_riepilogo(sigla: str, nome: str, quota: float) -> str:
    """Una riga di riepilogo con colonne allineate, come nel riepilogo di manink.

    La sigla, due spazi, il nome allineato a sinistra su 12 caratteri, uno spazio,
    la quota in percentuale con una cifra decimale allineata a destra su 6 caratteri.

    ("I1", "bruno", 0.734) -> "I1  bruno         73.4%"
    """
    return f"{sigla}  {nome:<12} {quota:6.1%}"


# ---------------------------------------------------------------- G2


def normalizza_wit(valore: str) -> str:
    """Ogni sigla di @wit deve cominciare con un solo "#".

    "T1 #T2 ##Tc" -> "#T1 #T2 #Tc"   (spazi multipli ridotti a uno)
    """
    nuove = []
    for sigla in valore.split():
        nuove.append("#" + sigla.lstrip("#"))
    return " ".join(nuove)


def larghezza_utile(riga: list) -> int:
    """Quante colonne restano togliendo i None in coda alla riga.

    ["a", None, "b", None, None] -> 3
    [None, None] -> 0
    """
    larghezza = len(riga)
    while larghezza > 0 and riga[larghezza - 1] is None:
        larghezza -= 1
    return larghezza


def prima_riga_con(righe: list, parola: str):
    """Numero (da 1) della prima riga che contiene `parola`, oppure None."""
    for numero, riga in enumerate(righe, start=1):
        if parola in riga:
            return numero
    return None


# ---------------------------------------------------------------- G3

MEDIUM_VALIDI = {"inchiostro-nero", "inchiostro-blu", "matita-grigia", "dattiloscritto"}
MEDIUM_MAP = {
    "black_ink": "inchiostro-nero", "nero": "inchiostro-nero",
    "grey_pencil": "matita-grigia", "pencil": "matita-grigia", "matita": "matita-grigia",
    "blue_ink": "inchiostro-blu", "typescript": "dattiloscritto",
}


def mappa_medium(valore: str):
    """Porta un valore di @medium nel vocabolario del progetto.

    - già valido -> lo stesso valore;
    - presente in MEDIUM_MAP (senza badare a maiuscole e spazi ai lati) -> il valore mappato;
    - altrimenti None (va segnalato a mano).
    """
    if valore in MEDIUM_VALIDI:
        return valore
    return MEDIUM_MAP.get(valore.strip().lower())


def fuori_vocabolario(valori: list, vocabolario: set) -> list:
    """I valori non ammessi, senza ripetizioni e in ordine alfabetico."""
    return sorted(set(valori) - set(vocabolario))


def conta_valori(valori: list) -> dict:
    """Quante volte compare ciascun valore (senza usare collections.Counter)."""
    conteggi = {}
    for v in valori:
        conteggi[v] = conteggi.get(v, 0) + 1
    return conteggi


# ---------------------------------------------------------------- G4

N_ANCORA = {"critica": 0.90, "alta": 0.75, "media": 0.55, "bassa": 0.30}
A_ANCORA = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
PESO_F, PESO_N, PESO_A = 4, 2, 1


def banda_n(x: float) -> str:
    """Decimale -> banda N: >= 0.85 critica, >= 0.65 alta, >= 0.45 media, sotto bassa."""
    if x >= 0.85:
        return "critica"
    elif x >= 0.65:
        return "alta"
    elif x >= 0.45:
        return "media"
    else:
        return "bassa"


def banda_impatto(i: float) -> str:
    """I -> classe: < 0.50 impact-low, < 0.66 impact-medium, < 0.82 impact-high,
    altrimenti impact-critical."""
    if i < 0.50:
        return "impact-low"
    if i < 0.66:
        return "impact-medium"
    if i < 0.82:
        return "impact-high"
    return "impact-critical"


def calcola_impatto(f: int, banda_n: str, banda_a: str) -> tuple:
    """Restituisce (I, classe).

    F (da 1 a 3) si normalizza dividendo per 3; N e A sono i valori-ancora delle bande.
    I = (4·F/3 + 2·N + 1·A) / 7, arrotondato a 3 decimali.
    La classe si calcola sul valore arrotondato.
    """
    n = N_ANCORA[banda_n]
    a = A_ANCORA[banda_a]
    i = round((PESO_F * f / 3 + PESO_N * n + PESO_A * a) / (PESO_F + PESO_N + PESO_A), 3)
    return i, banda_impatto(i)


# ---------------------------------------------------------------- G5


def righe_non_vuote(righe: list) -> list:
    """Solo le righe in cui almeno una cella non è None né fatta di soli spazi.
    Una riga è una lista di celle (stringhe o None). Usa una comprehension."""
    return [r for r in righe if any(c is not None and str(c).strip() for c in r)]


def id_duplicati(ids: list) -> list:
    """Gli xml:id che compaiono più di una volta, in ordine alfabetico."""
    visti, doppi = set(), set()
    for i in ids:
        if i in visti:
            doppi.add(i)
        visti.add(i)
    return sorted(doppi)


def indice_per_id(segmenti: list) -> dict:
    """Da una lista di dizionari con chiave "id" a un dizionario {id: segmento}.
    Usa una dict comprehension."""
    return {s["id"]: s for s in segmenti}
