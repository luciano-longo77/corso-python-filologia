"""Settimana 2 · Fondamenti."""

# ---------------------------------------------------------------- G1


def ana_tokens(valore_ana) -> list:
    """Spezza il valore di @ana in token, senza i "#".

    Il valore è una stringa di puntatori separati da spazi (anche più di uno),
    oppure None quando l'attributo manca.

    ana_tokens("#operation-precisatio #impact-high") -> ["operation-precisatio", "impact-high"]
    ana_tokens("  #a   b ") -> ["a", "b"]
    ana_tokens("") -> []
    ana_tokens(None) -> []
    """
    if valore_ana is None:
        return []
    return valore_ana.replace("#", "").split()


def togli_prefisso(token: str, prefisso: str):
    """Se `token` comincia con `prefisso`, restituisce il resto; altrimenti None.

    togli_prefisso("operation-precisatio", "operation-") -> "precisatio"
    togli_prefisso("impact-high", "operation-") -> None
    """
    if token.startswith(prefisso):
        return token[len(prefisso):]
    return None


def nome_locale(tag: str) -> str:
    """Il nome dell'elemento senza il namespace fra graffe.

    nome_locale("{http://www.tei-c.org/ns/1.0}seg") -> "seg"
    nome_locale("seg") -> "seg"     (senza namespace resta com'è)
    """
    return tag.split("}")[-1]


def riga_riepilogo(sigla: str, nome: str, quota: float) -> str:
    """Una riga di riepilogo con colonne allineate, come nel riepilogo di manink.

    Due spazi, la sigla, due punti e uno spazio, il nome allineato a sinistra
    su 12 caratteri, uno spazio, la quota in percentuale con una cifra decimale
    allineata a destra su 6 caratteri.

    riga_riepilogo("I1", "bruno", 0.734) -> "  I1: bruno         73.4%"
    """
    return f"  {sigla}: {nome:<12} {quota:6.1%}"


# ---------------------------------------------------------------- G2


def normalizza_wit(valore: str) -> str:
    """Ogni sigla di @wit deve cominciare con un solo "#".

    Le sigle sono separate da spazi; nel risultato sono separate da uno spazio solo.
    normalizza_wit("T1 #T2 ##Tc") -> "#T1 #T2 #Tc"
    normalizza_wit("") -> ""
    """
    nuove = []
    for sigla in valore.split():
        nuove.append("#" + sigla.lstrip("#"))
    return " ".join(nuove)


def prima_riga_con(righe: list, parola: str):
    """Numero (contando da 1) della prima riga che contiene `parola`, oppure None."""
    for numero, riga in enumerate(righe, start=1):
        if parola in riga:
            return numero
    return None


def larghezza_utile(riga: list) -> int:
    """Quante celle restano togliendo i None in coda alla riga. Usa un ciclo while.

    larghezza_utile(["a", None, "b", None, None]) -> 3
    larghezza_utile([None, None]) -> 0
    larghezza_utile([]) -> 0
    """
    larghezza = len(riga)
    while larghezza > 0 and riga[larghezza - 1] is None:
        larghezza = larghezza - 1
    return larghezza


def valore_con_prefisso(valore_ana, prefisso: str):
    """Il primo token di @ana che comincia con `prefisso`, senza il prefisso.

    Usa ana_tokens e togli_prefisso. Se nessun token comincia così, None.
    valore_con_prefisso("#impact-high #operation-precisatio", "operation-") -> "precisatio"
    valore_con_prefisso(None, "impact-") -> None
    """
    for token in ana_tokens(valore_ana):
        resto = togli_prefisso(token, prefisso)
        if resto is not None:
            return resto
    return None


# ---------------------------------------------------------------- G3

MEDIUM_VALIDI = {"inchiostro-nero", "inchiostro-blu", "matita-grigia", "dattiloscritto"}
MEDIUM_MAP = {
    "black_ink_1": "inchiostro-nero", "black_ink": "inchiostro-nero",
    "inchiostro_nero": "inchiostro-nero", "nero": "inchiostro-nero",
    "grey_pencil_1": "matita-grigia", "grey_pencil": "matita-grigia",
    "pencil": "matita-grigia", "matita": "matita-grigia",
    "blue_ink": "inchiostro-blu", "typescript": "dattiloscritto",
}


def mappa_medium(valore: str):
    """Porta un valore di @medium nel vocabolario del progetto.

    - se è già in MEDIUM_VALIDI -> lo stesso valore;
    - altrimenti lo si cerca in MEDIUM_MAP dopo aver tolto gli spazi ai lati e
      portato in minuscolo: se c'è -> il valore mappato;
    - se non c'è nemmeno lì -> None (va segnalato a mano).

    mappa_medium("black_ink") -> "inchiostro-nero"
    mappa_medium("  Pencil ") -> "matita-grigia"
    mappa_medium("seppia") -> None
    """
    if valore in MEDIUM_VALIDI:
        return valore
    return MEDIUM_MAP.get(valore.strip().lower())


def fuori_vocabolario(valori: list, vocabolario: set) -> list:
    """I valori non ammessi dal vocabolario, senza ripetizioni e in ordine alfabetico.

    fuori_vocabolario(["nero", "seppia", "nero", "matita-grigia"], MEDIUM_VALIDI)
        -> ["nero", "seppia"]
    """
    return sorted(set(valori) - vocabolario)


def conta_valori(valori: list) -> dict:
    """Quante volte compare ciascun valore: {valore: numero}.

    conta_valori(["del", "add", "del"]) -> {"del": 2, "add": 1}
    """
    conteggi = {}
    for v in valori:
        conteggi[v] = conteggi.get(v, 0) + 1
    return conteggi


def id_duplicati(ids: list) -> list:
    """Gli xml:id che compaiono più di una volta, ciascuno una volta sola,
    in ordine alfabetico.

    id_duplicati(["s1", "s2", "s1", "s3", "s1"]) -> ["s1"]
    """
    visti = set()
    doppi = set()
    for i in ids:
        if i in visti:
            doppi.add(i)
        visti.add(i)
    return sorted(doppi)


# ---------------------------------------------------------------- G4

F_PER_OPERAZIONE = {"delimitazione": 1, "attenuatio": 2, "precisatio": 2,
                    "riequilibrio": 2, "declaratio": 3}
N_ANCORA = {"critica": 0.90, "alta": 0.75, "media": 0.55, "bassa": 0.30}
A_ANCORA = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
PESI = (4, 2, 1)


def banda_n(x: float) -> str:
    """Decimale -> banda N: da 0.85 in su "critica", da 0.65 "alta",
    da 0.45 "media", sotto "bassa". Scritta con if/elif/else."""
    if x >= 0.85:
        return "critica"
    elif x >= 0.65:
        return "alta"
    elif x >= 0.45:
        return "media"
    else:
        return "bassa"


def banda_impatto(i: float) -> str:
    """I -> classe: sotto 0.50 "impact-low", sotto 0.66 "impact-medium",
    sotto 0.82 "impact-high", altrimenti "impact-critical"."""
    if i < 0.50:
        return "impact-low"
    elif i < 0.66:
        return "impact-medium"
    elif i < 0.82:
        return "impact-high"
    else:
        return "impact-critical"


def media_pesata(valori: tuple, pesi: tuple = PESI) -> float:
    """Somma dei prodotti valore per peso, divisa per la somma dei pesi. Non arrotonda.

    I pesi si abbinano ai valori per posizione: il primo peso al primo valore, ecc.
    media_pesata((1.0, 0.5, 0.0)) -> 0.7142857142857143   (cioè (4 + 1 + 0) / 7)
    media_pesata((1.0, 0.0), pesi=(1, 1)) -> 0.5
    """
    totale = 0
    for posizione in range(len(valori)):
        totale = totale + pesi[posizione] * valori[posizione]
    return totale / sum(pesi)


def calcola_impatto(f: int, n_banda: str, a_banda: str) -> tuple:
    """Restituisce (I arrotondato a 3 decimali, classe).

    F (da 1 a 3) si normalizza dividendo per 3; N e A sono i valori-ancora delle
    bande (N_ANCORA, A_ANCORA). I è la media pesata di (F/3, N, A) con i PESI.
    Come in impact_index.py, la classe si calcola sul valore NON arrotondato.

    calcola_impatto(3, "critica", "alta") -> (0.95, "impact-critical")
    """
    i = media_pesata((f / 3, N_ANCORA[n_banda], A_ANCORA[a_banda]))
    return round(i, 3), banda_impatto(i)


# ---------------------------------------------------------------- G5


def righe_non_vuote(righe: list) -> list:
    """Solo le righe in cui almeno una cella non è None e non è fatta di soli spazi.

    Una riga è una lista di celle (stringhe o None). Una riga vuota [] si scarta.
    Usa una list comprehension con any.
    """
    return [r for r in righe if any(c is not None and c.strip() != "" for c in r)]


def indice_per_id(segmenti: list) -> dict:
    """Da una lista di dizionari con chiave "id" a un dizionario {id: segmento},
    nello stesso ordine. Usa una dict comprehension."""
    return {s["id"]: s for s in segmenti}


def mani_presenti(segmenti: list) -> list:
    """Le mani (chiave "mano") che compaiono nei segmenti, ciascuna una volta,
    in ordine alfabetico. I segmenti con mano None o "" si ignorano.
    Usa una set comprehension, come cli.py di manink."""
    return sorted({s["mano"] for s in segmenti if s["mano"]})


def esito_segmento(valore_ana, n_banda: str, a_banda: str) -> str:
    """Il controllo di impact_index.py su un solo segmento.

    1. l'operazione è il valore di "operation-" in @ana; F si ricava da
       F_PER_OPERAZIONE. Se l'operazione manca o non è nella tabella:
       "F non derivabile";
    2. si calcola la classe con calcola_impatto;
    3. la classe dichiarata è "impact-" seguito dal valore di "impact-" in @ana;
       se è uguale a quella calcolata: "OK", altrimenti (anche se manca): "DIVERGE".

    esito_segmento("#operation-declaratio #impact-critical", "critica", "alta") -> "OK"
    """
    operazione = valore_con_prefisso(valore_ana, "operation-")
    f = F_PER_OPERAZIONE.get(operazione)
    if f is None:
        return "F non derivabile"
    classe = calcola_impatto(f, n_banda, a_banda)[1]
    dichiarata = valore_con_prefisso(valore_ana, "impact-")
    if dichiarata is not None and "impact-" + dichiarata == classe:
        return "OK"
    return "DIVERGE"
