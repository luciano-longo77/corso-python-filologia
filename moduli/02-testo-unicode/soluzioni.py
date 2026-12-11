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
    return [f"U+{ord(c):04X}" for c in s]


def scheda(s: str) -> list:
    """Una riga di descrizione per ogni carattere: il code point, uno spazio, il nome Unicode.

    "è" scomposta -> ["U+0065 LATIN SMALL LETTER E", "U+0300 COMBINING GRAVE ACCENT"]
    Se il carattere non ha un nome (come il ritorno a capo) al posto del nome si scrive "?":
    il ritorno a capo dà ["U+000A ?"].
    """
    return [f"U+{ord(c):04X} {unicodedata.name(c, '?')}" for c in s]


def e_nfc(s: str) -> bool:
    """Vero se la stringa è già in forma NFC, cioè se normalizzarla non la cambia."""
    return s == unicodedata.normalize("NFC", s)


def testi_non_nfc(testi: dict) -> list:
    """`testi` è un dizionario {nome_file: contenuto}.

    Restituisce i nomi dei file il cui contenuto non è in NFC, in ordine alfabetico.
    """
    return sorted(nome for nome, contenuto in testi.items() if not e_nfc(contenuto))


# ---------------------------------------------------------------- G2

BOM = b"\xef\xbb\xbf"


def ha_bom(dati: bytes) -> bool:
    """Vero se i byte cominciano con il BOM UTF-8 (i tre byte EF BB BF, la costante BOM)."""
    return dati.startswith(BOM)


def decodifica(dati: bytes) -> str:
    """Trasforma byte UTF-8 in testo, togliendo il BOM se c'è.

    i byte EF BB BF 63 69 74 74 C3 A0 -> "città"
    i byte          63 69 74 74 C3 A0 -> "città"
    """
    return dati.decode("utf-8-sig")


def misure(s: str) -> tuple:
    """(numero di code point, numero di byte una volta codificata in UTF-8).

    "abc" -> (3, 3);  "è" composta -> (1, 2);  "è" scomposta -> (2, 3)
    """
    return len(s), len(s.encode("utf-8"))


def intestazioni(percorso) -> list:
    """I nomi delle colonne di un file CSV salvato da Excel: la prima riga, spezzata alle virgole.

    Il file è in UTF-8 e può cominciare con il BOM, che non deve finire nel primo nome.
    Un file vuoto dà [].
    """
    righe = Path(percorso).read_text(encoding="utf-8-sig").splitlines()
    if len(righe) == 0:
        return []
    return righe[0].split(",")


# ---------------------------------------------------------------- G3

ORDINARI = " \t\n\r"


def ha_spazio_spurio(s) -> bool:
    """Come `has_ws` di whitespace_guard.py.

    Vero se il nodo di testo è fatto di soli spazi (di qualsiasi tipo) oppure contiene
    un ritorno a capo. None e "" -> False.
    """
    if not s:
        return False
    return s.strip() == "" or "\n" in s


def saldato_a_parola(prima, dopo) -> bool:
    """Come `intra_word` di whitespace_guard.py.

    Vero se l'ultimo carattere di `prima` o il primo carattere di `dopo` è una lettera
    (accentate comprese). Tutte e due possono essere "" o None.
    """
    sinistra = (prima or "")[-1:]
    destra = (dopo or "")[:1]
    return sinistra.isalpha() or destra.isalpha()


def senza_diacritici(s: str) -> str:
    """Toglie accenti e altri segni diacritici: "perché più" -> "perche piu".

    Metodo: si scompone in NFD, si scartano i segni combinanti (categoria "Mn"),
    si ricompone in NFC.
    """
    scomposto = unicodedata.normalize("NFD", s)
    base = "".join(c for c in scomposto if unicodedata.category(c) != "Mn")
    return unicodedata.normalize("NFC", base)


def caratteri_sospetti(s: str) -> list:
    """I caratteri che a occhio non si distinguono da uno spazio o non si vedono affatto.

    Si segnalano:
    - gli spazi diversi dai quattro ORDINARI (spazio, tab, ritorno a capo e il
      ritorno carrello di Windows), per esempio lo spazio non separabile U+00A0;
    - i caratteri di formato, la cui categoria Unicode è "Cf" (spazio a larghezza
      zero, BOM finito in mezzo al testo, trattino morbido).
    Restituisce una lista di coppie (posizione, nome Unicode), nell'ordine del testo.
    """
    sospetti = []
    for i, c in enumerate(s):
        if (c.isspace() and c not in ORDINARI) or unicodedata.category(c) == "Cf":
            sospetti.append((i, unicodedata.name(c, "?")))
    return sospetti


# ---------------------------------------------------------------- G4


def sigle(testo: str) -> list:
    """Le sigle di testimone, nell'ordine in cui compaiono, come SIGLA_RE di migrate.py.

    Sono sigle: Tc; Tb seguito da cifre; T seguito da cifre. Solo come parole intere:
    in "T12a" non c'è nessuna sigla.
    """
    return re.findall(r"\b(Tc|Tb\d+|T\d+)\b", testo)


def conta_cioe(testo: str) -> int:
    """Quante volte compare "cioè" come parola intera, come in conteggi_guard.py.

    Valgono le grafie "cioè", "cioé" e "cioe", maiuscole comprese.
    Il testo va prima portato in NFC.
    """
    testo = unicodedata.normalize("NFC", testo)
    return len(re.findall(r"\bcio[èée]\b", testo, re.I))


def conta_s_intende(testo: str) -> tuple:
    """(occorrenze di "s'intende", quante di queste sono precedute da "non").

    L'apostrofo può essere dritto (') o tipografico (’); maiuscole indifferenti;
    fra "non" e "s'intende" possono esserci uno o più spazi di qualsiasi tipo.
    "s'intendeva" non conta.
    """
    apostrofo = "['’]"
    tutte = re.findall(r"\bs" + apostrofo + r"intende\b", testo, re.I)
    negate = re.findall(r"\bnon\s+s" + apostrofo + r"intende\b", testo, re.I)
    return len(tutte), len(negate)


def concordanza(testo: str, modello: str, ampiezza: int = 10) -> list:
    """Una riga di concordanza per ogni occorrenza del `modello` (maiuscole indifferenti).

    Ogni riga è: fino a `ampiezza` caratteri prima, l'occorrenza fra parentesi quadre,
    fino a `ampiezza` caratteri dopo.
    concordanza("e cioè l'anima", r"cio[èe]", 2) -> ["e [cioè] l"]
    All'inizio e alla fine del testo si prende quel che c'è.
    """
    righe = []
    for m in re.finditer(modello, testo, re.I):
        inizio = max(0, m.start() - ampiezza)
        prima = testo[inizio:m.start()]
        dopo = testo[m.end():m.end() + ampiezza]
        righe.append(prima + "[" + m.group() + "]" + dopo)
    return righe


# ---------------------------------------------------------------- G5


def normalizza_confronto(s) -> str:
    """Come `norm` di verifica_specimen.py, ma con la normalizzazione NFC in più.

    Nell'ordine: None diventa ""; NFC; minuscolo; ogni sequenza di caratteri diversi
    da cifre e lettere (a-z e àèéìòóùü) diventa uno spazio; spazi multipli ridotti a
    uno; niente spazi ai lati.
    "  Perché, — disse: «sì»! " -> "perché disse sì"
    """
    s = unicodedata.normalize("NFC", s or "")
    s = re.sub(r"[^0-9a-zàèéìòóùü]+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()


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
    n = r"N=(?P<nb>critica|alta|media|bassa)/(?P<na>\d\.\d+)"
    a = r"A=(?P<ab>alta|media|bassa)/(?P<aa>\d\.\d+)"
    f = r"F=(?P<f>\d)\s+(?P<op>delimitazione|attenuatio|precisatio|riequilibrio|declaratio)"
    i = r"I=(?P<I>\d\.\d+)\s+(?P<cl>low|medium|high|critical)"
    motivo = r"\s*(?:\([^)]*\))?\s*"
    modello = n + motivo + r";\s*" + a + motivo + r";\s*" + f + motivo + r"->\s*" + i
    m = re.search(modello, testo)
    if m is None:
        return None
    d = m.groupdict()
    d["na"] = float(d["na"])
    d["aa"] = float(d["aa"])
    d["f"] = int(d["f"])
    d["I"] = float(d["I"])
    return d


def espandi(testo: str, abbreviazioni: dict) -> str:
    """Scioglie le abbreviazioni secondo la tabella {abbreviazione: scioglimento}.

    - Le abbreviazioni cominciano con una lettera e possono contenere punti ("V.S.").
    - Si sostituiscono solo se cominciano a inizio di parola; se finiscono con una
      lettera o una cifra, anche la fine deve essere fine di parola ("Sig" non tocca
      "Sigillo").
    - Si sciolgono prima le abbreviazioni più lunghe: con {"S.": "Santo", "S.ta": "Santa"},
      "S.ta" diventa "Santa" e non "Santota".
    """
    for abbreviazione in sorted(abbreviazioni, key=len, reverse=True):
        modello = r"\b" + re.escape(abbreviazione)
        if abbreviazione[-1].isalnum():
            modello = modello + r"\b"
        testo = re.sub(modello, abbreviazioni[abbreviazione], testo)
    return testo
