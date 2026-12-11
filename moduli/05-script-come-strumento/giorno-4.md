# Settimana 6 · Giorno 4 · Eccezioni: quando qualcosa va storto

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è un'eccezione e come si legge un traceback, dal basso;
- intercettare un'eccezione con `try`/`except`, scegliendo **quale**;
- perché `except Exception` può nascondere i tuoi errori invece dei problemi
  dei file;
- sollevare un'eccezione tua con `raise ValueError("...")`, e collegarla alla
  causa con `from e`;
- dove intercettare: in basso si solleva, in alto si trasforma in un messaggio
  e in un codice d'uscita.

---

## 1. Che cos'è un'eccezione

Ieri, lanciando la guardia su un file che non esiste, hai visto un traceback e
un codice d'uscita 1. Quello che è successo ha un nome: Python ha sollevato
un'**eccezione**.

Un'eccezione è il modo in cui Python dice «non posso fare quello che mi hai
chiesto». Quando succede, l'esecuzione normale si interrompe: la funzione in
corso si ferma, poi quella che l'aveva chiamata, e così via verso l'alto, finché
qualcuno non la **intercetta**. Se nessuno la intercetta, il programma finisce
con il traceback.

Ogni eccezione ha un **tipo**, che dice che genere di problema è, e un
**messaggio**. Ne conosci già alcuni, anche se forse non li hai mai guardati
con attenzione. Prova nell'interprete:

```python
>>> int("12")
12
>>> int("dodici")
Traceback (most recent call last):
  ...
ValueError: invalid literal for int() with base 10: 'dodici'
>>> assi = {"func": 2, "risk": 1}
>>> assi["impact"]
Traceback (most recent call last):
  ...
KeyError: 'impact'
>>> from pathlib import Path
>>> Path("manca.txt").read_text(encoding="utf-8")
Traceback (most recent call last):
  ...
FileNotFoundError: [Errno 2] No such file or directory: 'manca.txt'
```

(Al posto dei `...` l'interprete stampa alcune righe che cambiano secondo la
versione di Python.)

I tipi che incontrerai più spesso:

| Tipo | Quando |
|---|---|
| `ValueError` | il valore ha il tipo giusto ma è inaccettabile: `int("dodici")` |
| `KeyError` | una chiave che il dizionario non ha |
| `FileNotFoundError` | un file che non esiste |
| `OSError` | un problema del sistema con un file: mancante, non leggibile, è una cartella… |
| `etree.XMLSyntaxError` | un XML non ben formato (lo solleva lxml) |
| `TypeError` | un valore del tipo sbagliato: `"a" + 1` |
| `NameError`, `AttributeError` | un nome scritto male: una variabile o un metodo che non esiste |

Le prime cinque sono **problemi del mondo**: i dati o i file non sono come
dovrebbero. Le ultime due sono quasi sempre **errori nel codice**. La
differenza sarà importante fra poco.

## 2. Leggere un traceback

Il traceback si legge **dal basso**. Ecco quello di `crolla.py`, lo script di
ieri che apriva un file mancante (accorciato: le righe di lxml sono otto):

```
Traceback (most recent call last):
  File ".../crolla.py", line 2, in <module>
    radice = etree.parse("manca.xml").getroot()
  File "src/lxml/etree.pyx", line 3717, in lxml.etree.parse
  File "src/lxml/parser.pxi", line 2045, in lxml.etree._parseDocument
  ...
OSError: Error reading file 'manca.xml': failed to load "manca.xml": No such file or directory
```

1. **L'ultima riga** è la più importante: tipo e messaggio. Qui: un `OSError`,
   «non riesco a leggere `manca.xml`». Spesso basta questa.
2. **Risalendo**, ogni coppia di righe è un punto del cammino: il file, il
   numero di riga, la funzione e la riga di codice. L'ordine è dal più esterno
   (in alto) al più interno (in basso): `most recent call last`, «la chiamata
   più recente per ultima».
3. Cerca **l'ultima riga che riguarda un tuo file**: è il punto del tuo codice
   da cui è partito il problema: qui `crolla.py`, riga 2 (`in <module>` vuol
   dire «fuori da ogni funzione»; dentro una funzione vedresti il suo nome).
   Le righe di `lxml` (`etree.pyx`, `parser.pxi`) sono dentro la libreria: non
   c'è niente da correggere lì.

> **Trucco.** Quando chiedi aiuto a qualcuno, o all'AI, incolla sempre il
> traceback **intero**, non solo l'ultima riga: il cammino dice dove guardare.

## 3. `try` / `except`: intercettare

Per intercettare un'eccezione si racchiude il codice rischioso in un blocco
`try` («prova»), seguito da un blocco `except` («tranne che») con il tipo da
intercettare:

```python
>>> try:
...     n = int("dodici")
... except ValueError:
...     n = 0
...
>>> n
0
```

Che cosa succede, passo per passo:

1. Python esegue il blocco `try`;
2. se **non** succede niente, il blocco `except` viene saltato;
3. se succede un `ValueError`, il resto del blocco `try` viene abbandonato e si
   esegue il blocco `except`; poi il programma **continua normalmente** dopo;
4. se succede un'eccezione di **un altro tipo**, l'`except` non la riguarda: si
   comporta come se il `try` non ci fosse, e l'eccezione prosegue verso l'alto.

Per leggere il messaggio, si dà un nome all'eccezione con `as`:

```python
>>> try:
...     int("dodici")
... except ValueError as e:
...     print("Non va:", e)
...
Non va: invalid literal for int() with base 10: 'dodici'
```

`e` è l'eccezione stessa; stampata (o messa in una f-string) dà il suo
messaggio.

### Più tipi di eccezione

Le due eccezioni tipiche della lettura di un file XML con lxml sono
`OSError` (il file non si apre) e `etree.XMLSyntaxError` (il file si apre, ma
non è XML ben formato). Si possono intercettare con due `except`, ciascuno con
la sua reazione:

```python
>>> from lxml import etree
>>> try:
...     etree.parse("dati/manca.xml")
... except OSError as e:
...     print("illeggibile:", e)
...
illeggibile: Error reading file 'dati/manca.xml': failed to load "dati/manca.xml": No such file or directory
>>> try:
...     etree.parse("dati/malformato.xml")
... except etree.XMLSyntaxError as e:
...     print("malformato:", e)
...
malformato: Opening and ending tag mismatch: seg line 5 and p, line 5, column 48 (malformato.xml, line 5)
```

Un solo `try` può avere più `except`, uno dopo l'altro: Python usa il primo il
cui tipo corrisponde. Se la reazione è la stessa, si possono riunire in una
**tupla**: `except (OSError, etree.XMLSyntaxError) as e:`.

### Le famiglie di eccezioni

Nota che lxml, per un file mancante, solleva `OSError` e non
`FileNotFoundError`. Le eccezioni sono organizzate in famiglie: un
`FileNotFoundError` **è anche** un `OSError`, come un `datetime` è anche un
`date` (ricordi la settimana 1?). `issubclass` lo conferma:

```python
>>> issubclass(FileNotFoundError, OSError)
True
>>> issubclass(etree.XMLSyntaxError, OSError)
False
>>> try:
...     Path("manca.txt").read_text(encoding="utf-8")
... except OSError as e:
...     print(type(e).__name__, "-", e)
...
FileNotFoundError - [Errno 2] No such file or directory: 'manca.txt'
```

(`type(e).__name__` è il nome del tipo dell'eccezione: qui serve a mostrare che
l'`except OSError` ha intercettato un `FileNotFoundError`.)

Quindi `except OSError` intercetta il file mancante, che lo sollevi `pathlib`
(come `FileNotFoundError`) o lxml (come `OSError`), e anche gli altri problemi
di lettura: permessi negati, un percorso che è una cartella. Per «non riesco
ad aprire il file», `OSError` è la scelta giusta.

## 4. Intercettare poco, e con precisione

Due regole rendono il `try` utile invece che pericoloso.

**Il blocco `try` deve essere piccolo.** Mettici solo la riga che può
sollevare l'eccezione che ti aspetti, non mezza funzione. Se nel `try` ci sono
venti righe, un `KeyError` della riga 15 (un tuo errore) finisce nello stesso
`except` del file mancante.

**Il tipo deve essere preciso.** Esiste un tipo che comprende quasi tutto:
`Exception`. È comodo, ed è il motivo per cui va usato con cautela. Guarda che
cosa succede se in una guardia scrivi `prase` al posto di `parse`:

```python
>>> try:
...     doc = etree.prase("dati/buono.xml")
... except Exception as e:
...     print(f"::error::Parsing fallito: {e}")
...
::error::Parsing fallito: module 'lxml.etree' has no attribute 'prase'
```

Il file è perfetto. L'errore è nel **codice**, un `AttributeError`. Ma il
messaggio dice «Parsing fallito», e chi legge la X rossa su GitHub andrà a
cercare il problema nel TEI. Con `except (OSError, etree.XMLSyntaxError)`,
invece, l'`AttributeError` non verrebbe intercettato: Python mostrerebbe il
traceback con la riga sbagliata, e lo correggeresti in un minuto.

> **In sintesi.** `except` con il tipo preciso: intercetti i problemi del
> mondo che sai gestire, e lasci emergere i tuoi errori. `except Exception`
> solo al livello più alto di un programma, quando vuoi davvero un messaggio
> per qualsiasi cosa, e comunque mai senza stampare l'eccezione.
>
> Peggio ancora è `except:` da solo, senza tipo: intercetta perfino il
> `Ctrl+C` con cui provi a fermare il programma. ruff lo segnala (`E722 Do not
> use bare except`).

## 5. `raise`: sollevare un'eccezione tua

Finora le eccezioni le sollevava Python. Ma anche le tue funzioni possono
dire «non posso». Si usa `raise` («solleva») con il tipo e il messaggio:

```python
>>> def soglia(testo):
...     numero = int(testo)
...     if numero < 1:
...         raise ValueError(f"la soglia deve essere almeno 1, non {numero}")
...     return numero
...
>>> soglia("5")
5
>>> soglia("0")
Traceback (most recent call last):
  ...
ValueError: la soglia deve essere almeno 1, non 0
```

`raise` interrompe la funzione esattamente come un'eccezione di Python: il
`return` non viene raggiunto. Chi chiama `soglia` può intercettare il
`ValueError` con un `try`, come quello di `int`.

Perché sollevare un'eccezione invece di restituire, per esempio, `None` o `-1`?
Perché un valore speciale si può dimenticare di controllare, e il programma
va avanti con un dato sbagliato. Un'eccezione non si può ignorare: o qualcuno
la gestisce, o il programma si ferma e lo dice.

### Quale tipo, e quale messaggio

Per «il dato che mi hai dato non va bene» il tipo giusto è quasi sempre
**`ValueError`**. Il messaggio è la parte più importante, perché è quello che
leggerà una persona. Un buon messaggio:

- dice **dove**: il nome del file, l'`xml:id`, il parametro;
- dice **che cosa** non va, in italiano chiaro;
- mostra **il valore** ricevuto.

Per mostrare un valore di testo in modo che si veda dove comincia e finisce
(e che si notino gli spazi o una stringa vuota), nelle f-string si aggiunge
`!r` dopo il nome: mette il valore fra virgolette.

```python
>>> testo = "dodici"
>>> f"valore: {testo}"
'valore: dodici'
>>> f"valore: {testo!r}"
"valore: 'dodici'"
```

### Tradurre un'eccezione: `raise ... from e`

Spesso vuoi intercettare un'eccezione tecnica e sostituirla con una più chiara.
Per esempio: `int("dodici")` dice `invalid literal for int() with base 10`, e tu
vuoi dire `non è un numero intero: 'dodici'`. Si fa sollevando la tua eccezione
**dentro** l'`except`, e collegandola alla prima con `from`:

```python
def intero(testo):
    try:
        return int(testo)
    except ValueError as e:
        raise ValueError(f"non è un numero intero: {testo!r}") from e
```

`from e` dice: «questa eccezione è causata da quell'altra». Se nessuno la
intercetta, il traceback le mostra entrambe:

```
Traceback (most recent call last):
  File "catena.py", line 3, in intero
    return int(testo)
ValueError: invalid literal for int() with base 10: 'dodici'

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  ...
  File "catena.py", line 5, in intero
    raise ValueError(f"non è un numero intero: {testo!r}") from e
ValueError: non è un numero intero: 'dodici'
```

La frase in mezzo, «l'eccezione sopra è stata la causa diretta di quella
sotto», tiene insieme la spiegazione per l'utente (in fondo) e il dettaglio
tecnico (in alto). La causa resta disponibile nell'attributo `__cause__`
dell'eccezione nuova; i test di oggi controllano proprio quello.

Se scrivi il `raise` dentro un `except` **senza** `from`, ruff te lo segnala:
`B904 Within an except clause, raise exceptions with raise ... from err`.

## 6. Dove intercettare

Ecco l'architettura che userai da oggi in tutti i tuoi strumenti:

- **in basso**, nelle funzioni piccole che fanno un lavoro preciso (leggere un
  file, convertire un valore), **si solleva**: `raise ValueError(...)` con un
  messaggio chiaro, traducendo se serve le eccezioni tecniche;
- **in alto**, nel `main`, **si intercetta** quell'unico tipo, `ValueError`, e
  lo si trasforma in quello che uno strumento deve dare: un messaggio su stderr
  e un codice d'uscita. Niente traceback per i problemi previsti.

Le funzioni in basso non stampano e non escono: così restano provabili e
riutilizzabili. Il `main` non deve conoscere i dettagli di lxml: gli basta
sapere che un `ValueError` vuol dire «questo file non si può controllare, ed
ecco perché».

Nella guardia, il `main` diventa:

```python
for percorso in args.file:
    try:
        radice = leggi_tei(percorso)
    except ValueError as e:
        print(f"errore: {e}", file=sys.stderr)
        non_letti = non_letti + 1
        continue
    ...  # i controlli di ieri
```

Il `continue`, che conosci dalla settimana 1, passa al file successivo: anche
i file illeggibili seguono il modello «raccogli, poi esci». E alla fine il
codice sarà 1 se ci sono problemi **o** file non letti: un file che non si è
potuto controllare non è un file corretto.

## 7. Nel tuo codice

### `migra`: l'errore diventa un dato

In
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py),
righe 44–51:

```python
def migra(path: Path):
    """Elabora un file; ritorna (xml_output:str|None, fixes:list, flags:list)."""
    fixes, flags = [], []
    try:
        tree = etree.parse(str(path))
    except etree.XMLSyntaxError as e:
        return None, [], [f"XML non ben formato: {e}"]
    root = tree.getroot()
```

- il `try` contiene **una riga sola**, quella che può fallire per colpa del file;
- il tipo è preciso: `etree.XMLSyntaxError`;
- la reazione è interessante: invece di sollevare, `migra` restituisce la
  segnalazione come dato, nella lista `flags`. Il `main` (righe 207–216) la
  scriverà nel rapporto Markdown accanto alle altre, e passerà al file
  successivo. È il modello «raccogli» applicato anche agli errori di lettura.

Una cosa non è prevista: un `OSError`. Qui non è un difetto grave, perché il
`main` passa a `migra` solo file trovati con `glob` (riga 199), che quindi
esistono; ma se passi un file singolo con un nome sbagliato, ottieni il
traceback.

### `_applica`: sollevare `ValueError` con un messaggio chiaro

In `manink`,
[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py),
righe 74–85, legge un file di parametri TOML e lo applica:

```python
def _applica(obj, valori: dict, percorso: str = ""):
    nomi = {f.name: f for f in fields(obj)}
    for k, v in valori.items():
        if k not in nomi:
            raise ValueError(f"Parametro sconosciuto: {percorso}{k}")
        corrente = getattr(obj, k)
        if hasattr(corrente, "__dataclass_fields__"):
            if not isinstance(v, dict):
                raise ValueError(f"La sezione [{percorso}{k}] deve essere una tabella")
            _applica(corrente, v, f"{percorso}{k}.")
        else:
            setattr(obj, k, v)
```

Non serve capire ancora `fields`, `getattr` e le dataclass (settimana 8).
Guarda i due `raise`: se nel tuo `manink.toml` scrivi `[inchiostri]
non_esiste = 1`, la funzione non ignora il parametro in silenzio, e non va
avanti con un valore inventato. Si ferma con
`ValueError: Parametro sconosciuto: inchiostri.non_esiste`: dice dove (la
sezione e il nome) e che cosa.

E chi intercetta? Il `main` di `cli.py`, righe 140–144, che hai letto
martedì:

```python
    a = ap.parse_args(argv)
    try:
        a.fun(a)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        sys.exit(f"Errore: {e}")
```

Esattamente l'architettura del paragrafo 6: in basso `raise ValueError`, in
alto un `except` con tipi precisi, che trasforma l'eccezione in un messaggio
su stderr e in un codice 1 con `sys.exit("...")`. Chi sbaglia il file dei
parametri legge `Errore: Parametro sconosciuto: inchiostri.non_esiste`, non un
traceback. E il test alle righe 42–49 di
[test_uscite.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_uscite.py)
controlla proprio che quel `ValueError` venga sollevato.

### Le guardie: due stili

In
[cooccurrence_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/cooccurrence_guard.py),
righe 41–46:

```python
try:
    tax_doc = etree.parse(TAX)
    doc = etree.parse(TEXT)
except (OSError, etree.XMLSyntaxError) as exc:
    print(f"::error::Input non leggibile: {exc}")
    sys.exit(2)
```

Tipi precisi, `try` piccolo, messaggio con l'eccezione. (Usa il codice 2 per
«input non leggibile»: è una scelta possibile, che distingue «non ho potuto
controllare» da «ho trovato violazioni». In questo corso usiamo 1 per entrambi
e teniamo il 2 per l'uso sbagliato; l'importante è essere coerenti e scriverlo
nell'aiuto.)

In
[attr_values_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/attr_values_guard.py),
righe 62–66, la stessa operazione con `except Exception`:

```python
try:
    doc = etree.parse(TEXT)
except Exception as e:
    print(f"::error::Parsing fallito ({TEXT}): {e}")
    sys.exit(1)
```

Qui il danno è limitato, perché il `try` contiene una sola riga. Ma è il
punto da cui nascono i messaggi ingannevoli del paragrafo 4: sostituire
`Exception` con `(OSError, etree.XMLSyntaxError)` è una correzione da una riga,
che puoi fare in tutte le guardie che lo usano (con `grep -n "except
Exception"` le trovi).

## 8. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`.

### Esercizio 1 · `leggi_tei`

La funzione «in basso»: legge un file e ne restituisce la radice, oppure
solleva `ValueError` con uno dei tre messaggi della docstring. Ogni messaggio
comincia con il nome del file.

```python
    percorso = Path(percorso)
    try:
        albero = etree.parse(percorso)
    except OSError as e:
        raise ValueError(f"{percorso.name}: file non trovato o non leggibile") from e
    except ___ as e:
        raise ValueError(___) from e
    radice = albero.getroot()
    if radice.tag != TEI + "TEI":
        ___
    return radice
```

La prima riga, `percorso = Path(percorso)`, permette di ricevere sia un `Path`
sia una stringa: `Path` di un `Path` è lo stesso percorso.

<details>
<summary>Suggerimento 1</summary>

Il secondo `except` è per `etree.XMLSyntaxError`, e il messaggio unisce il
nome del file e quello di lxml:
`f"{percorso.name}: XML non ben formato: {e}"`.
</details>

<details>
<summary>Suggerimento 2</summary>

Il controllo della radice non è dentro un `except`, quindi niente `from`:
`raise ValueError(f"{percorso.name}: non è un documento TEI")`.
</details>

### Esercizio 2 · `intero_positivo`

Converte un testo in un intero maggiore di zero, con due messaggi chiari. Lo
userai domani per l'opzione `--massimo`. È la funzione `intero` del paragrafo
5, più un controllo.

<details>
<summary>Suggerimento</summary>

```python
    try:
        numero = int(testo)
    except ValueError as e:
        raise ValueError(f"non è un numero intero: {testo!r}") from e
    if numero < 1:
        raise ValueError(f"deve essere maggiore di zero: {numero}")
    return numero
```

Nota che il secondo messaggio usa `numero`, non `testo!r`: il test si aspetta
`deve essere maggiore di zero: 0`, senza virgolette.
</details>

### Esercizio 3 · `guardia_robusta`

Copia il corpo della tua `guardia` di ieri e modificalo:

1. al posto di `etree.parse(percorso).getroot()`, il `try` con `leggi_tei` del
   paragrafo 6;
2. due contatori in più: `file_letti` (per il riepilogo, al posto di
   `len(args.file)`) e `non_letti`;
3. il finale con tre casi, come dice la docstring.

<details>
<summary>Suggerimento 1 · il ciclo</summary>

```python
    for percorso in args.file:
        try:
            radice = leggi_tei(percorso)
        except ValueError as e:
            print(f"errore: {e}", file=sys.stderr)
            non_letti = non_letti + 1
            continue
        file_letti = file_letti + 1
        ...   # da qui uguale a ieri
```
</details>

<details>
<summary>Suggerimento 2 · il finale</summary>

```python
    if righe_errore:
        for r in righe_errore:
            print(r)
        print(f"Guardia seg: {len(righe_errore)} problemi in {file_con_problemi} file.")
        return 1
    if non_letti:
        print(f"Guardia seg non superata: {non_letti} file non letti.")
        return 1
    print(f"Guardia seg superata: {n_seg} seg in {file_letti} file.")
    return 0
```
</details>

Poi prova la differenza con la guardia di ieri (dalla cartella del modulo):

```bash
python3 -c "import esercizi, sys; sys.exit(esercizi.guardia_robusta(sys.argv[1:]))" dati/manca.xml dati/malformato.xml dati/non_tei.xml dati/buono.xml
```

```
errore: manca.xml: file non trovato o non leggibile
errore: malformato.xml: XML non ben formato: Opening and ending tag mismatch: seg line 5 and p, line 5, column 48 (malformato.xml, line 5)
errore: non_tei.xml: non è un documento TEI
Guardia seg non superata: 3 file non letti.
```

Codice 1, e nessun traceback. Rilancialo aggiungendo `2> /dev/null` (Mac) o
`2> $null` (Windows): stderr sparisce, e resta solo la riga di stdout.

```bash
pytest moduli/05-script-come-strumento -k g4
```

## 9. Verifica e diario

1. In un traceback, quale riga guardi per prima, e perché?
2. Che cosa succede se nel blocco `try` si verifica un'eccezione di un tipo
   diverso da quello dell'`except`?
3. Perché `except Exception` in una guardia può far perdere tempo?
4. A che cosa serve `from e` in `raise ValueError(...) from e`?

<details>
<summary>Risposte</summary>

1. L'ultima: dice il tipo e il messaggio dell'eccezione. Poi si risale fino
   all'ultima riga che riguarda un proprio file.
2. L'`except` non la intercetta: l'eccezione prosegue verso l'alto come se il
   `try` non ci fosse.
3. Perché intercetta anche gli errori del codice (un nome scritto male) e li
   presenta come problemi del file: si cerca l'errore nel posto sbagliato.
4. Collega la nuova eccezione a quella che l'ha causata: il traceback le
   mostra entrambe, e la causa resta in `__cause__`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 6 · G4».
