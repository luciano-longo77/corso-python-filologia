"""Settimana 3 · Testo e Unicode."""
import re
import unicodedata

# ---------------------------------------------------------------- G1


def punti_di_codice(s: str) -> list:
    """I code point della stringa in notazione U+XXXX (almeno 4 cifre esadecimali, maiuscole).

    "è" in NFC -> ["U+00E8"];  "è" in NFD -> ["U+0065", "U+0300"]
    """
    return [f"U+{ord(c):04X}" for c in s]


def e_nfc(s: str) -> bool:
    """Vero se la stringa è già in forma NFC."""
    return s == unicodedata.normalize("NFC", s)


def testi_non_nfc(testi: dict) -> list:
    """`testi` è {nome_file: contenuto}. Restituisce i nomi dei file non in NFC,
    in ordine alfabetico."""
    return sorted(nome for nome, contenuto in testi.items() if not e_nfc(contenuto))


# ---------------------------------------------------------------- G2

BOM = b"\xef\xbb\xbf"


def ha_bom(dati: bytes) -> bool:
    """Vero se i byte cominciano con il BOM UTF-8."""
    return dati.startswith(BOM)


def decodifica(dati: bytes) -> str:
    """Byte UTF-8 -> testo, togliendo il BOM se c'è."""
    return dati.decode("utf-8-sig")


def misure(s: str) -> tuple:
    """(numero di code point, numero di byte in UTF-8)."""
    return len(s), len(s.encode("utf-8"))


# ---------------------------------------------------------------- G3


def ha_spazio_spurio(s) -> bool:
    """Come `has_ws` di whitespace_guard: vero se il nodo di testo è fatto di soli
    spazi (di qualsiasi tipo) oppure contiene un ritorno a capo. None o "" -> False."""
    if not s:
        return False
    return s.strip() == "" or "\n" in s


def saldato_a_parola(prima: str, dopo: str) -> bool:
    """Come `intra_word`: vero se l'ultimo carattere di `prima` o il primo di `dopo`
    è una lettera (accentate comprese). Le stringhe possono essere vuote o None."""
    sinistra = (prima or "")[-1:]
    destra = (dopo or "")[:1]
    return sinistra.isalpha() or destra.isalpha()


def senza_diacritici(s: str) -> str:
    """Toglie accenti e altri segni diacritici: "perché più" -> "perche piu".
    Il risultato è in NFC."""
    scomposto = unicodedata.normalize("NFD", s)
    base = "".join(c for c in scomposto if unicodedata.category(c) != "Mn")
    return unicodedata.normalize("NFC", base)


# ---------------------------------------------------------------- G4

SIGLA_RE = re.compile(r"\b(Tc|Tb\d+|T\d+)\b")
APOSTROFO = "['’]"


def sigle(testo: str) -> list:
    """Le sigle di testimone nel testo, nell'ordine in cui compaiono: Tc, Tb seguito
    da cifre, T seguito da cifre. "T12a" non è una sigla (manca il confine di parola)."""
    return SIGLA_RE.findall(testo)


def conta_cioe(testo: str) -> int:
    """Quante volte compare "cioè" (anche "cioé", "cioe", maiuscole comprese) come
    parola intera. Il testo va prima portato in NFC."""
    testo = unicodedata.normalize("NFC", testo)
    return len(re.findall(r"\bcio[èée]\b", testo, re.I))


def conta_s_intende(testo: str) -> tuple:
    """(occorrenze di "s'intende", di cui precedute da "non").
    L'apostrofo può essere dritto (') o tipografico (’); maiuscole indifferenti."""
    tutte = re.findall(r"\bs" + APOSTROFO + r"intende\b", testo, re.I)
    negate = re.findall(r"\bnon\s+s" + APOSTROFO + r"intende\b", testo, re.I)
    return len(tutte), len(negate)


# ---------------------------------------------------------------- G5

CLAUSOLA = re.compile(
    r"N=(?P<n>critica|alta|media|bassa)\s*;\s*"
    r"A=(?P<a>alta|media|bassa)\s*;\s*"
    r"F=(?P<f>\d)\s+(?P<operazione>[a-z]+)\s*->\s*"
    r"I=(?P<i>\d\.\d+)\s+(?P<classe>low|medium|high|critical)"
)


def normalizza_confronto(s) -> str:
    """Come `norm` di verifica_specimen: minuscolo; ogni sequenza di caratteri che non
    siano cifre o lettere (accentate comprese) diventa uno spazio; spazi multipli
    ridotti a uno; niente spazi ai lati. None -> ""."""
    s = (s or "").lower()
    s = re.sub(r"[^0-9a-zàèéìòóùü]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def leggi_clausola(testo: str):
    """Cerca nel testo una clausola come
    "N=alta; A=media; F=2 precisatio -> I=0.700 high"
    e restituisce un dizionario {n, a, f, operazione, i, classe}, con f intero e
    i decimale. Se non c'è, None."""
    m = CLAUSOLA.search(testo)
    if m is None:
        return None
    d = m.groupdict()
    d["f"] = int(d["f"])
    d["i"] = float(d["i"])
    return d


def espandi(testo: str, abbreviazioni: dict) -> str:
    """Sostituisce le abbreviazioni con lo scioglimento, solo come parole intere.
    Le chiavi possono contenere caratteri speciali come il punto ("Sig.").
    Suggerimento: re.escape e una funzione come sostituzione."""
    if not abbreviazioni:
        return testo
    alternative = "|".join(re.escape(a) for a in sorted(abbreviazioni, key=len, reverse=True))
    modello = re.compile(r"(?<!\w)(" + alternative + r")(?!\w)")
    return modello.sub(lambda m: abbreviazioni[m.group(1)], testo)
