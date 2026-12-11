# ESERCIZI · scrivi il codice al posto di `raise NotImplementedError`.
"""Settimana 3 · Testo e Unicode."""
import re
import unicodedata

# ---------------------------------------------------------------- G1


def punti_di_codice(s: str) -> list:
    """I code point della stringa in notazione U+XXXX (almeno 4 cifre esadecimali, maiuscole).

    "è" in NFC -> ["U+00E8"];  "è" in NFD -> ["U+0065", "U+0300"]
    """
    raise NotImplementedError("tocca a te")


def e_nfc(s: str) -> bool:
    """Vero se la stringa è già in forma NFC."""
    raise NotImplementedError("tocca a te")


def testi_non_nfc(testi: dict) -> list:
    """`testi` è {nome_file: contenuto}. Restituisce i nomi dei file non in NFC,
    in ordine alfabetico."""
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G2

BOM = b"\xef\xbb\xbf"


def ha_bom(dati: bytes) -> bool:
    """Vero se i byte cominciano con il BOM UTF-8."""
    raise NotImplementedError("tocca a te")


def decodifica(dati: bytes) -> str:
    """Byte UTF-8 -> testo, togliendo il BOM se c'è."""
    raise NotImplementedError("tocca a te")


def misure(s: str) -> tuple:
    """(numero di code point, numero di byte in UTF-8)."""
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G3


def ha_spazio_spurio(s) -> bool:
    """Come `has_ws` di whitespace_guard: vero se il nodo di testo è fatto di soli
    spazi (di qualsiasi tipo) oppure contiene un ritorno a capo. None o "" -> False."""
    raise NotImplementedError("tocca a te")


def saldato_a_parola(prima: str, dopo: str) -> bool:
    """Come `intra_word`: vero se l'ultimo carattere di `prima` o il primo di `dopo`
    è una lettera (accentate comprese). Le stringhe possono essere vuote o None."""
    raise NotImplementedError("tocca a te")


def senza_diacritici(s: str) -> str:
    """Toglie accenti e altri segni diacritici: "perché più" -> "perche piu".
    Il risultato è in NFC."""
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G4

SIGLA_RE = re.compile(r"\b(Tc|Tb\d+|T\d+)\b")
APOSTROFO = "['’]"


def sigle(testo: str) -> list:
    """Le sigle di testimone nel testo, nell'ordine in cui compaiono: Tc, Tb seguito
    da cifre, T seguito da cifre. "T12a" non è una sigla (manca il confine di parola)."""
    raise NotImplementedError("tocca a te")


def conta_cioe(testo: str) -> int:
    """Quante volte compare "cioè" (anche "cioé", "cioe", maiuscole comprese) come
    parola intera. Il testo va prima portato in NFC."""
    raise NotImplementedError("tocca a te")


def conta_s_intende(testo: str) -> tuple:
    """(occorrenze di "s'intende", di cui precedute da "non").
    L'apostrofo può essere dritto (') o tipografico (’); maiuscole indifferenti."""
    raise NotImplementedError("tocca a te")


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
    raise NotImplementedError("tocca a te")


def leggi_clausola(testo: str):
    """Cerca nel testo una clausola come
    "N=alta; A=media; F=2 precisatio -> I=0.700 high"
    e restituisce un dizionario {n, a, f, operazione, i, classe}, con f intero e
    i decimale. Se non c'è, None."""
    raise NotImplementedError("tocca a te")


def espandi(testo: str, abbreviazioni: dict) -> str:
    """Sostituisce le abbreviazioni con lo scioglimento, solo come parole intere.
    Le chiavi possono contenere caratteri speciali come il punto ("Sig.").
    Suggerimento: re.escape e una funzione come sostituzione."""
    raise NotImplementedError("tocca a te")
