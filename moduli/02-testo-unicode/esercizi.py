# ESERCIZI · scrivi il codice al posto di `raise NotImplementedError`.
"""Settimana 3 · Testo e Unicode."""
import re
import unicodedata
from pathlib import Path

# ---------------------------------------------------------------- G1


def punti_di_codice(s: str) -> list:
    """I code point della stringa in notazione U+XXXX: almeno 4 cifre esadecimali, maiuscole.

    "è" composta (NFC)  -> ["U+00E8"]
    "è" scomposta (NFD) -> ["U+0065", "U+0300"]
    ""                  -> []
    """
    raise NotImplementedError("tocca a te")


def scheda(s: str) -> list:
    """Una riga di descrizione per ogni carattere: il code point, uno spazio, il nome Unicode.

    "è" scomposta -> ["U+0065 LATIN SMALL LETTER E", "U+0300 COMBINING GRAVE ACCENT"]
    Se il carattere non ha un nome (come il ritorno a capo) al posto del nome si scrive "?":
    il ritorno a capo dà ["U+000A ?"].
    """
    raise NotImplementedError("tocca a te")


def e_nfc(s: str) -> bool:
    """Vero se la stringa è già in forma NFC, cioè se normalizzarla non la cambia."""
    raise NotImplementedError("tocca a te")


def testi_non_nfc(testi: dict) -> list:
    """`testi` è un dizionario {nome_file: contenuto}.

    Restituisce i nomi dei file il cui contenuto non è in NFC, in ordine alfabetico.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G2

BOM = b"\xef\xbb\xbf"


def ha_bom(dati: bytes) -> bool:
    """Vero se i byte cominciano con il BOM UTF-8 (i tre byte EF BB BF, la costante BOM)."""
    raise NotImplementedError("tocca a te")


def decodifica(dati: bytes) -> str:
    """Trasforma byte UTF-8 in testo, togliendo il BOM se c'è.

    i byte EF BB BF 63 69 74 74 C3 A0 -> "città"
    i byte          63 69 74 74 C3 A0 -> "città"
    """
    raise NotImplementedError("tocca a te")


def misure(s: str) -> tuple:
    """(numero di code point, numero di byte una volta codificata in UTF-8).

    "abc" -> (3, 3);  "è" composta -> (1, 2);  "è" scomposta -> (2, 3)
    """
    raise NotImplementedError("tocca a te")


def intestazioni(percorso) -> list:
    """I nomi delle colonne di un file CSV salvato da Excel: la prima riga, spezzata alle virgole.

    Il file è in UTF-8 e può cominciare con il BOM, che non deve finire nel primo nome.
    Un file vuoto dà [].
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G3

ORDINARI = " \t\n\r"


def ha_spazio_spurio(s) -> bool:
    """Come `has_ws` di whitespace_guard.py.

    Vero se il nodo di testo è fatto di soli spazi (di qualsiasi tipo) oppure contiene
    un ritorno a capo. None e "" -> False.
    """
    raise NotImplementedError("tocca a te")


def saldato_a_parola(prima, dopo) -> bool:
    """Come `intra_word` di whitespace_guard.py.

    Vero se l'ultimo carattere di `prima` o il primo carattere di `dopo` è una lettera
    (accentate comprese). Tutte e due possono essere "" o None.
    """
    raise NotImplementedError("tocca a te")


def senza_diacritici(s: str) -> str:
    """Toglie accenti e altri segni diacritici: "perché più" -> "perche piu".

    Metodo: si scompone in NFD, si scartano i segni combinanti (categoria "Mn"),
    si ricompone in NFC.
    """
    raise NotImplementedError("tocca a te")


def caratteri_sospetti(s: str) -> list:
    """I caratteri che a occhio non si distinguono da uno spazio o non si vedono affatto.

    Si segnalano:
    - gli spazi diversi dai quattro ORDINARI (spazio, tab, ritorno a capo e il
      ritorno carrello di Windows), per esempio lo spazio non separabile U+00A0;
    - i caratteri di formato, la cui categoria Unicode è "Cf" (spazio a larghezza
      zero, BOM finito in mezzo al testo, trattino morbido).
    Restituisce una lista di coppie (posizione, nome Unicode), nell'ordine del testo.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G4


def sigle(testo: str) -> list:
    """Le sigle di testimone, nell'ordine in cui compaiono, come SIGLA_RE di migrate.py.

    Sono sigle: Tc; Tb seguito da cifre; T seguito da cifre. Solo come parole intere:
    in "T12a" non c'è nessuna sigla.
    """
    raise NotImplementedError("tocca a te")


def conta_cioe(testo: str) -> int:
    """Quante volte compare "cioè" come parola intera, come in conteggi_guard.py.

    Valgono le grafie "cioè", "cioé" e "cioe", maiuscole comprese.
    Il testo va prima portato in NFC.
    """
    raise NotImplementedError("tocca a te")


def conta_s_intende(testo: str) -> tuple:
    """(occorrenze di "s'intende", quante di queste sono precedute da "non").

    L'apostrofo può essere dritto (') o tipografico (’); maiuscole indifferenti;
    fra "non" e "s'intende" possono esserci uno o più spazi di qualsiasi tipo.
    "s'intendeva" non conta.
    """
    raise NotImplementedError("tocca a te")


def concordanza(testo: str, modello: str, ampiezza: int = 10) -> list:
    """Una riga di concordanza per ogni occorrenza del `modello` (maiuscole indifferenti).

    Ogni riga è: fino a `ampiezza` caratteri prima, l'occorrenza fra parentesi quadre,
    fino a `ampiezza` caratteri dopo.
    concordanza("e cioè l'anima", r"cio[èe]", 2) -> ["e [cioè] l"]
    All'inizio e alla fine del testo si prende quel che c'è.
    """
    raise NotImplementedError("tocca a te")


# ---------------------------------------------------------------- G5


def normalizza_confronto(s) -> str:
    """Come `norm` di verifica_specimen.py, ma con la normalizzazione NFC in più.

    Nell'ordine: None diventa ""; NFC; minuscolo; ogni sequenza di caratteri diversi
    da cifre e lettere (a-z e àèéìòóùü) diventa uno spazio; spazi multipli ridotti a
    uno; niente spazi ai lati.
    "  Perché, — disse: «sì»! " -> "perché disse sì"
    """
    raise NotImplementedError("tocca a te")


def leggi_clausola(testo: str):
    """Cerca nel testo la clausola numerica dei commenti del Castello, come CLAUSE di
    commenti_guard.py, per esempio:

        N=alta/0.75; A=media/0.675; F=2 precisatio -> I=0.700 high

    Dopo le ancore di N e di A e dopo l'operazione può esserci un motivo fra parentesi,
    come "N=alta/0.75 (lessico tecnico)": va accettato e ignorato.
    Restituisce un dizionario con le chiavi di CLAUSE:
        nb, ab, op, cl  -> testo
        na, aa, I       -> numero decimale (float)
        f               -> numero intero (int)
    Se la clausola non c'è, None.
    """
    raise NotImplementedError("tocca a te")


def espandi(testo: str, abbreviazioni: dict) -> str:
    """Scioglie le abbreviazioni secondo la tabella {abbreviazione: scioglimento}.

    - Le abbreviazioni cominciano con una lettera e possono contenere punti ("V.S.").
    - Si sostituiscono solo se cominciano a inizio di parola; se finiscono con una
      lettera o una cifra, anche la fine deve essere fine di parola ("Sig" non tocca
      "Sigillo").
    - Si sciolgono prima le abbreviazioni più lunghe: con {"S.": "Santo", "S.ta": "Santa"},
      "S.ta" diventa "Santa" e non "Santota".
    """
    raise NotImplementedError("tocca a te")
