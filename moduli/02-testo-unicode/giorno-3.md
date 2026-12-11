# Settimana 3 · Giorno 3 · Spazi, lettere e diacritici

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- riconoscere i caratteri «sosia»: spazi che non sono spazi, caratteri
  invisibili, apostrofi e trattini che si somigliano;
- interrogare un carattere con `isalpha`, `isspace`, `isdigit`, `isalnum`, e
  conoscere le loro sorprese;
- che cosa fanno davvero `strip` e `split` con gli spazi speciali;
- usare le **categorie** Unicode (`unicodedata.category`) per distinguere
  lettere, segni combinanti, spazi, punteggiatura;
- togliere i diacritici da un testo (e sapere quando non farlo);
- leggere le funzioni `has_ws` e `intra_word` della guardia anti-corruzione
  del Castello.

---

## 1. I caratteri sosia

Ieri hai visto due apostrofi che si confondono. Non sono soli. Un testo che
passa per Word, per un PDF o per una pagina web si porta dietro una piccola
folla di caratteri che a schermo sembrano qualcos'altro, o non si vedono
affatto. I più comuni:

| Carattere | Code point | Nome Unicode | Da dove arriva |
|---|---|---|---|
| spazio | U+0020 | `SPACE` | la barra spaziatrice |
| spazio non separabile | U+00A0 | `NO-BREAK SPACE` | Word (prima di `:` o dentro `« »`), pagine web (`&nbsp;`) |
| spazio fine | U+2009 | `THIN SPACE` | tipografia, PDF |
| spazio fine non separabile | U+202F | `NARROW NO-BREAK SPACE` | tipografia francese, PDF |
| spazio a larghezza zero | U+200B | `ZERO WIDTH SPACE` | pagine web, copia e incolla |
| trattino morbido | U+00AD | `SOFT HYPHEN` | sillabazione di Word e dei PDF |
| BOM | U+FEFF | `ZERO WIDTH NO-BREAK SPACE` | file di Excel uniti fra loro |
| apostrofo tipografico | U+2019 | `RIGHT SINGLE QUOTATION MARK` | correzione automatica di Word |
| trattino medio | U+2013 | `EN DASH` | Word, quando scrivi `-` fra spazi |

Ognuno di questi può far fallire una ricerca, un confronto, un conteggio. Lo
spazio non separabile è il più insidioso: si vede come uno spazio, si comporta
come uno spazio in molti programmi, ma non è uno spazio.

```python
>>> "V.S.\u00a0Ill.ma" == "V.S. Ill.ma"
False
```

> **Le liste dicono la verità.** Con `print` lo spazio non separabile è
> invisibile. Ma quando Python mostra una stringa *dentro una lista* (o
> nell'interprete senza `print`), usa la sua forma «da programmatore», che
> scrive i caratteri speciali come codici:
>
> ```python
> >>> "V.S.\u00a0Ill.ma".split(" ")
> ['V.S.\xa0Ill.ma']
> ```
>
> Quel `\xa0` è lo spazio non separabile. Quando qualcosa non torna, guarda
> la stringa così, o con la tua funzione `scheda` di lunedì.

## 2. Fare domande ai caratteri

Le stringhe hanno una famiglia di metodi che rispondono `True` o `False` alla
domanda «sei fatta di...?»:

| Metodo | Domanda |
|---|---|
| `s.isalpha()` | sono tutte lettere? |
| `s.isspace()` | sono tutti spazi (di qualsiasi tipo)? |
| `s.isdigit()` | sono tutte cifre? |
| `s.isalnum()` | sono tutte lettere o cifre? |

Valgono per stringhe di qualsiasi lunghezza, ma si usano soprattutto su un
carattere solo. Le lettere sono **tutte** le lettere di Unicode, non solo
quelle inglesi:

```python
>>> "è".isalpha()
True
>>> "anima".isalpha()
True
>>> "l’anima".isalpha()
False
>>> "T12".isalnum()
True
>>> "1692".isdigit()
True
```

E gli spazi sono tutti gli spazi, compresi quelli speciali:

```python
>>> "\u00a0".isspace()
True
>>> "\u2009".isspace()
True
>>> "\t\n".isspace()
True
```

Fin qui nessuna sorpresa. Le sorprese sono tre, e conviene conoscerle.

**Prima sorpresa: la stringa vuota.** Per una stringa vuota tutti questi
metodi rispondono `False`:

```python
>>> "".isalpha()
False
>>> "".isspace()
False
```

La ragione: «sei fatta solo di lettere?» richiede che ci sia almeno qualcosa.
Ti servirà nel secondo esercizio.

**Seconda sorpresa: l'accento combinante non è una lettera.**

```python
>>> "e\u0300".isalpha()
False
```

La `è` scomposta (lunedì) è fatta di una lettera e di un segno combinante, e
il segno combinante non è una lettera. Un altro motivo per lavorare sempre su
testo in NFC.

**Terza sorpresa: non tutti gli invisibili sono spazi.**

```python
>>> "\u200b".isspace()
False
```

Lo spazio a larghezza zero, nonostante il nome, per Unicode non è uno spazio:
è un carattere «di formato». `isspace` non lo vede. Per trovarlo servono le
categorie, al paragrafo 5.

**Prova tu.** L'apostrofo tipografico è una lettera? E il `MODIFIER LETTER
APOSTROPHE` (U+02BC), un terzo apostrofo che alcuni progetti usano proprio per
questo?

```python
>>> "’".isalpha()
False
>>> "\u02bc".isalpha()
True
```

Per Unicode `ʼ` è una lettera (come nelle lingue in cui l'apostrofo è un suono),
`’` è punteggiatura. Scegliere l'uno o l'altro cambia il comportamento di ogni
programma che cerca «parole».

## 3. `strip` e `split` con gli spazi speciali

`strip()` e `split()` **senza argomenti** usano la stessa definizione di spazio
di `isspace`: tolgono e tagliano anche gli spazi non separabili.

```python
>>> "  Iddio\u00a0".strip()
'Iddio'
>>> "\u00a0\n ".strip()
''
>>> "V.S.\u00a0Ill.ma".split()
['V.S.', 'Ill.ma']
```

Ma se dai un argomento, cercano **esattamente** quel carattere:

```python
>>> "V.S.\u00a0Ill.ma".split(" ")
['V.S.\xa0Ill.ma']
```

Lo spazio non separabile non è `" "`, quindi `split(" ")` non taglia. Regola
pratica: per spezzare un testo in parole, `split()` senza argomenti è quasi
sempre la scelta giusta.

E lo spazio a larghezza zero, che `isspace` non riconosce, non viene toccato da
nessuno dei due:

```python
>>> "a\u200bb".split()
['a\u200bb']
```

## 4. Due idiomi per i valori che possono mancare

Nelle funzioni di oggi, e in quelle della guardia, il testo da esaminare può
essere una stringa, una stringa vuota, oppure `None` (in lxml, un elemento
senza testo ha `.text` uguale a `None`). Due idiomi rendono il codice sicuro.

**`if not s`.** In una condizione, Python tratta come «falsi» i valori vuoti:
`None`, la stringa vuota `""`, il numero `0`, la lista vuota. Tutto il resto è
«vero». Puoi vederlo con `bool`:

```python
>>> bool("")
False
>>> bool(None)
False
>>> bool(" ")
True
```

Quindi `if not s:` vuol dire «se `s` è `None` oppure vuota». Nota l'ultimo
esempio: una stringa con uno spazio **non** è vuota.

**`s or ""`.** L'operatore `or` restituisce il primo valore «vero» che trova,
oppure l'ultimo:

```python
>>> None or ""
''
>>> "testo" or ""
'testo'
```

`(s or "")` è quindi «`s`, ma se è `None` (o vuota) una stringa vuota»: dopo,
puoi usare i metodi delle stringhe senza paura.

**Le fette non sbagliano mai.** Per prendere l'ultimo carattere conosci `s[-1]`.
Ma su una stringa vuota dà errore:

```python
>>> ""[-1]
IndexError: string index out of range
```

La fetta `s[-1:]`, «dall'ultimo carattere fino alla fine», fa la stessa cosa
senza rischi: su una stringa vuota restituisce una stringa vuota.

```python
>>> "anima"[-1:]
'a'
>>> ""[-1:]
''
>>> ""[:1]
''
```

Allo stesso modo `s[:1]` è il primo carattere, o `""` se non c'è.

## 5. Le categorie Unicode

Ogni carattere Unicode appartiene a una **categoria**, indicata da due lettere:
la prima dice la famiglia, la seconda il tipo. Le chiedi con
`unicodedata.category`:

```python
>>> import unicodedata
>>> unicodedata.category("a")
'Ll'
>>> unicodedata.category("A")
'Lu'
>>> unicodedata.category("\u0300")
'Mn'
>>> unicodedata.category("\u00a0")
'Zs'
>>> unicodedata.category("\u200b")
'Cf'
>>> unicodedata.category("’")
'Pf'
```

Le categorie che ti servono:

| Categoria | Significato | Esempi |
|---|---|---|
| `Ll`, `Lu` | lettera minuscola, maiuscola | `a`, `è`, `ſ`, `A`, `È` |
| `Mn` | segno combinante (*mark, nonspacing*) | gli accenti U+0300, U+0301 |
| `Nd` | cifra | `7` |
| `Zs` | spazio (*separator, space*) | spazio, U+00A0, U+2009 |
| `Cc` | carattere di controllo | `\n`, `\t` |
| `Cf` | carattere di formato, invisibile | U+200B, U+00AD, U+FEFF |
| `Po`, `Pd`, `Pf` | punteggiatura: altra, trattino, chiusura | `.` e `'`, `–`, `’` |

Le categorie sono più precise dei metodi `is...`: con `Cf` trovi gli invisibili
che `isspace` non vede, con `Mn` trovi i segni combinanti.

## 6. Togliere i diacritici

Mettiamo insieme NFD e categorie. Una lettera accentata, scomposta in NFD,
diventa lettera base più segno combinante. Se butti via i segni combinanti
(categoria `Mn`), restano le lettere base:

```python
>>> [unicodedata.name(c) for c in unicodedata.normalize("NFD", "più")]
['LATIN SMALL LETTER P', 'LATIN SMALL LETTER I', 'LATIN SMALL LETTER U', 'COMBINING GRAVE ACCENT']
>>> [c for c in unicodedata.normalize("NFD", "più") if unicodedata.category(c) != "Mn"]
['p', 'i', 'u']
```

Per rimettere insieme i pezzi in una stringa si usa `join`, che conosci: con
la stringa vuota `""` come separatore, i pezzi si attaccano senza niente in
mezzo.

```python
>>> "".join(["p", "i", "u"])
'piu'
```

La ricetta completa ha tre passi: scomporre (NFD), filtrare (via i `Mn`),
ricomporre (NFC). Perché ricomporre alla fine, se gli accenti non ci sono più?
Perché alcuni caratteri non latini, scomposti, restano diversi dall'originale
anche senza i segni `Mn`; ricomporre garantisce che il risultato sia NFC, come
ogni testo dei tuoi progetti. Lo scriverai nel terzo esercizio.

> **Quando togliere gli accenti, e quando no.** Mai sul testo dell'edizione:
> togliere i diacritici è una normalizzazione grafica pesante. Si fa sulle
> **chiavi** di ricerca e di confronto: per trovare insieme «perchè» e
> «perché», «cioè» e «cioe», oppure per ordinare un indice dei nomi in cui
> «Ègidio» deve stare fra le E. Il testo resta com'è; si confronta una sua
> copia semplificata.

## 7. Nel tuo codice: la guardia anti-corruzione

Apri
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py).
La sua docstring (righe 4-23) racconta un guaio reale: un editor XML con
rientro automatico può inserire spazi e ritorni a capo **dentro** un `<subst>`
o un `<choice>` che sta in mezzo a una parola. Per esempio
`D<subst><del>e</del><add>i</add></subst>venne`, riformattato, nel testo di
lettura diventa «d e i venne» invece di «divenne». Il file resta valido per
RelaxNG e Schematron, ma il testo è rotto. Le due funzioni che decidono sono di
puro trattamento delle stringhe, cioè la materia di oggi.

### `has_ws` (righe 47-55)

```python
def has_ws(s):
    """True se il nodo di testo s e' whitespace spurio (soli spazi o con newline)."""
    if not s:
        return False
    if s.strip() == "":      # soli spazi / newline / tab
        return True
    if "\n" in s:            # newline dentro contenuto tight (indentazione iniettata)
        return True
    return False
```

- `s` è un pezzo di testo preso dall'XML: può essere `None`, vuoto, o una stringa.
- **Riga 49**: `if not s` (paragrafo 4). Niente testo, niente problema.
- **Riga 51**: se togliendo gli spazi ai lati non resta niente, il testo era
  fatto solo di spazi. Grazie a `strip()` senza argomenti, vale anche per tab,
  ritorni a capo e spazi non separabili.
- **Riga 53**: anche un testo con lettere è sospetto se contiene un ritorno a
  capo: in un contenitore «stretto» un `\n` è quasi sempre indentazione
  inserita dall'editor.
- Le righe 51-55 si possono riassumere in una sola:
  `return s.strip() == "" or "\n" in s`. È ciò che farai nel primo esercizio.

### `intra_word` (righe 57-67)

```python
def intra_word(el):
    """True se il contenitore e' saldato a una parola (carattere-lettera prima o dopo).
    ..."""
    # carattere immediatamente precedente
    prev = el.getprevious()
    before = (prev.tail if prev is not None else el.getparent().text) or ""
    after = el.tail or ""
    left = before[-1:] if before else ""
    right = after[:1] if after else ""
    return left.isalpha() or right.isalpha()
```

- **Righe 62-64**: con lxml (lo studierai fra due settimane) la funzione
  recupera il testo che sta subito prima e subito dopo l'elemento. Nota l'idioma
  `... or ""` del paragrafo 4: se il testo manca, si usa la stringa vuota.
- **Righe 65-66**: l'ultimo carattere del testo prima e il primo del testo dopo.
  La forma `before[-1:] if before else ""` è prudente due volte: la fetta
  `[-1:]` da sola darebbe già `""` su una stringa vuota (paragrafo 4).
- **Riga 67**: se a sinistra o a destra c'è una **lettera**, l'elemento è
  saldato a una parola, e uno spazio al suo interno la spezzerebbe. Grazie a
  `isalpha`, vale anche per le lettere accentate: `perch<choice>...</choice>`
  è riconosciuto. Un `<choice>` isolato fra punti, come nell'acrostico
  «I.M.I.», non è saldato a niente: `"."` non è una lettera, e la guardia lo
  lascia stare.

Una domanda da filologo: che cosa succede con l'apostrofo? Se un `<choice>`
segue `l’`, il carattere a sinistra è `’`, che non è una lettera
(paragrafo 2): la guardia considera l'elemento **non** saldato. Probabilmente è
il comportamento giusto (dopo l'apostrofo comincia una parola nuova), ma è una
decisione che dipende da quale apostrofo si usa: con `ʼ` (U+02BC) la risposta
cambierebbe. Leggere il codice con questi occhi è esattamente lo scopo del corso.

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`.

```bash
pytest moduli/02-testo-unicode -k g3
```

### Esercizio 1 · `ha_spazio_spurio`

La versione compatta di `has_ws`: falso per `None` e `""`; vero se il testo è
fatto solo di spazi oppure contiene un ritorno a capo.

<details>
<summary>Suggerimento</summary>

Due righe: la prima esce subito se `not s`; la seconda restituisce
`s.strip() == "" or "\n" in s`.
</details>

### Esercizio 2 · `saldato_a_parola`

La parte di `intra_word` che lavora sulle stringhe: riceve il testo prima e il
testo dopo (che possono essere `None` o vuoti) e dice se l'ultimo carattere del
primo o il primo carattere del secondo è una lettera.

```python
    sinistra = (___ or "")[___]
    destra = (___ or "")[___]
    return ___.isalpha() or ___.isalpha()
```

<details>
<summary>Suggerimento 1</summary>

Le fette sono `[-1:]` per l'ultimo carattere e `[:1]` per il primo. Su una
stringa vuota danno `""`, e `"".isalpha()` è `False`: proprio quello che serve.
</details>

<details>
<summary>Suggerimento 2 · la soluzione</summary>

```python
    sinistra = (prima or "")[-1:]
    destra = (dopo or "")[:1]
    return sinistra.isalpha() or destra.isalpha()
```
</details>

### Esercizio 3 · `senza_diacritici`

`"perché più"` deve diventare `"perche piu"`. Segui la ricetta del paragrafo 6:
NFD, filtra, NFC.

```python
    scomposto = unicodedata.normalize(___, s)
    base = "".join(c for c in scomposto if ___)
    return unicodedata.normalize(___, base)
```

<details>
<summary>Suggerimento</summary>

`"NFD"`, la condizione `unicodedata.category(c) != "Mn"`, `"NFC"`.

Dentro `join` c'è un'espressione generatrice, come quelle della settimana
scorsa: «ogni `c` di `scomposto`, purché non sia un segno combinante».
</details>

### Esercizio 4 · `caratteri_sospetti`

Una funzione diagnostica da usare davvero sui tuoi file: trova i caratteri che
a occhio non si distinguono da uno spazio o non si vedono affatto, e restituisce
una lista di coppie `(posizione, nome Unicode)`. Sono sospetti:

- gli spazi (`isspace()`) **diversi** dai quattro ordinari della costante
  `ORDINARI` (spazio, tab, ritorno a capo e `\r`, il ritorno carrello che i file
  di Windows mettono prima di ogni `\n`);
- i caratteri di categoria `"Cf"`.

```python
    sospetti = []
    for i, c in enumerate(s):
        if (c.isspace() and c not in ___) or ___ == "Cf":
            sospetti.append((___, unicodedata.name(c, "?")))
    return sospetti
```

<details>
<summary>Suggerimento 1</summary>

`enumerate` (settimana scorsa) dà a ogni giro la posizione `i` e il carattere
`c`. `c not in ORDINARI` è vero se `c` non è nessuno dei quattro caratteri
della stringa `ORDINARI`.
</details>

<details>
<summary>Suggerimento 2 · i buchi</summary>

`ORDINARI`, `unicodedata.category(c)`, `i`. Le parentesi attorno alla prima
condizione non sono obbligatorie (`and` si calcola prima di `or`), ma rendono
la lettura più chiara.
</details>

**Prova sul vero.** Quando i test sono verdi, prova la funzione su un tuo file.
Dalla cartella del corso, nell'interprete:

```python
from pathlib import Path
import sys
sys.path.insert(0, "moduli/02-testo-unicode")
from esercizi import caratteri_sospetti
testo = Path("../castello-anima-TEI-IA/tei/text/castello-anima-teiText.xml").read_text(encoding="utf-8")
print(len(caratteri_sospetti(testo)))
```

Se il numero è 0, il teiText è pulito. Se no, guarda le prime posizioni con
`caratteri_sospetti(testo)[:5]` e vai a vedere che cosa c'è intorno con una
fetta, per esempio `testo[1200:1260]`.

## 9. Verifica e diario

1. `"\u00a0".isspace()` e `"\u200b".isspace()`: che cosa rispondono, e perché è
   un problema per chi cerca caratteri invisibili?
2. Che cosa restituisce `(None or "")[-1:]`?
3. Perché `"e\u0300".isalpha()` è `False`?
4. Vuoi che una ricerca trovi sia «perchè» sia «perché». Togli gli accenti dal
   testo dell'edizione?

<details>
<summary>Risposte</summary>

1. `True` e `False`. Lo spazio a larghezza zero non è uno spazio per Unicode
   (è un carattere di formato, categoria `Cf`): chi lo cerca con `isspace` non
   lo trova.
2. `""`: `None or ""` dà la stringa vuota, e la fetta di una stringa vuota è vuota.
3. Perché è la «è» scomposta: una `e` più un accento combinante, e l'accento
   combinante (categoria `Mn`) non è una lettera.
4. No. Togli gli accenti da una **copia** del testo e dalla parola cercata, e
   confronti le copie. Il testo dell'edizione non si tocca.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 3 · G3».
