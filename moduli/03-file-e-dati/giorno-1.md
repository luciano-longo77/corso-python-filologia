# Settimana 4 · Giorno 1 · `pathlib` al posto di `os.path`

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- la differenza fra un percorso assoluto e uno relativo, e perché uno script
  lanciato «dalla cartella sbagliata» non trova i suoi file;
- costruire, smontare e modificare percorsi con `Path` (`/`, `.parent`,
  `.with_suffix`, `.relative_to`, `.as_posix`);
- elencare il contenuto di una cartella con `iterdir`, `glob` e `rglob`;
- creare cartelle con `mkdir` senza errori se esistono già;
- leggere il vecchio stile `os.path` dei tuoi script e tradurlo in `pathlib`.

---

## 1. Perché un giorno intero sui percorsi

Quasi ogni tuo script comincia allo stesso modo: deve trovare un file (il TEI,
la tassonomia, il log in Excel) e alla fine scriverne un altro (un rapporto
Markdown, un CSV). Se sbaglia il percorso, tutto il resto non conta.

Nei tuoi repository convivono due modi di maneggiare i percorsi:

- il modo vecchio, il modulo `os.path`, che tratta i percorsi come **stringhe**
  e offre funzioni per incollarle e smontarle. Lo usano 12 file: le guardie
  `guardia_nfc.py` e `guardia_apparato.py`, quasi tutto `manink`, il test di
  regressione di MC-1;
- il modo moderno, il modulo `pathlib`, che tratta un percorso come un
  **oggetto** con le sue operazioni. Lo usano 3 file del repository Bertolucci
  (`migrate.py`, `catalogo.py`, `redact.py`) e `xlsx_to_csv.py`.

Sono entrambi nella libreria standard e fanno le stesse cose. Oggi impari il
secondo a fondo, e quanto basta del primo per leggerlo. Le settimane 1 e 3 ti
hanno già fatto vedere `Path`, `read_text`, `.exists()`, `.name`, `.stem`,
`.suffix`, `.parent` e il `/`: oggi li mettiamo in ordine e aggiungiamo il resto.

## 2. Percorsi assoluti e relativi

Un **percorso** è l'indirizzo di un file o di una cartella. Ne esistono di due
tipi.

- **Assoluto**: parte dalla radice del disco e funziona da qualunque posto.
  Su Mac comincia con `/`, per esempio `/Users/luciano/corso-python-filologia/README.md`;
  su Windows con la lettera del disco, per esempio `C:\Users\luciano\corso-python-filologia\README.md`.
- **Relativo**: parte dalla **cartella corrente**, quella in cui ti trovi
  quando lanci il comando (la stessa che ti dice `pwd`). `README.md` vuol dire
  «il file `README.md` nella cartella corrente»; `moduli/00-ambiente` vuol dire
  «la sottocartella `moduli`, e dentro `00-ambiente`».

Due nomi speciali valgono ovunque: `.` è la cartella corrente, `..` è la
cartella che la contiene.

Apri il terminale nella cartella del corso, attiva l'ambiente e lancia
l'interprete con `python3`. Poi:

```python
>>> from pathlib import Path
>>> Path.cwd().name
'corso-python-filologia'
>>> Path("README.md").exists()
True
>>> Path("README.md").resolve().is_absolute()
True
```

`Path.cwd()` (*current working directory*) restituisce la cartella corrente
come percorso assoluto; `.name` ne prende l'ultimo pezzo. `.resolve()`
trasforma un percorso relativo nel corrispondente assoluto: prova a scrivere
`Path("README.md").resolve()` da solo e guarda il risultato, che sul tuo
computer comincia con `/Users/...` o con `C:\...`.

Ecco il punto che conta: un percorso relativo cambia significato se cambi
cartella. Se esci dalla cartella del corso (`cd ..`) e rilanci lo stesso
comando, `Path("README.md").exists()` risponde `False`, perché adesso Python
cerca il README nella cartella sopra. Molti tuoi script hanno percorsi relativi
scritti dentro, come `gen_data_dictionary.py`:

```python
TAX = sys.argv[1] if len(sys.argv)>1 else "tei/taxonomy/tassonomia-gh.xml"
```

Funziona **solo** se lo lanci dalla radice del repository. Da un'altra
cartella risponde con un errore che sembra misterioso e non lo è: il file non
c'è *in quella cartella*. Nel paragrafo 7 vedi come `xlsx_to_csv.py` risolve il
problema una volta per tutte.

> **Mac e Windows.** Su Mac le cartelle si separano con `/`, su Windows con
> `\`. Con `Path` non te ne devi preoccupare: scrivi sempre `/` nel codice e
> Python lo traduce. Una sola cosa cambia a schermo: quando l'interprete ti
> mostra un percorso, su Mac scrive `PosixPath('...')`, su Windows
> `WindowsPath('...')`. Negli esempi di oggi vedrai `PosixPath`.

## 3. Un `Path` non è una stringa

Un `Path` si costruisce da una stringa, ma non è una stringa: è un oggetto che
sa di essere un percorso.

```python
>>> p = Path("tools/impact_index.py")
>>> p
PosixPath('tools/impact_index.py')
>>> str(p)
'tools/impact_index.py'
>>> p + ".bak"
Traceback (most recent call last):
  ...
TypeError: unsupported operand type(s) for +: 'PosixPath' and 'str'
```

Il `+` che attacca le stringhe con un `Path` non funziona. Quando ti serve la
stringa (per stamparla dentro un messaggio, per esempio) usa `str(p)` oppure
mettilo in una f-string, che lo converte da sola:

```python
>>> f"Scritto {p}"
'Scritto tools/impact_index.py'
```

In compenso un `Path` ha un operatore tutto suo, la barra `/`, che **unisce**
pezzi di percorso. A destra della barra può stare una stringa:

```python
>>> radice = Path("castello-anima-tei-ia")
>>> radice / "tei" / "taxonomy" / "tassonomia-gh.xml"
PosixPath('castello-anima-tei-ia/tei/taxonomy/tassonomia-gh.xml')
```

Le funzioni di Python che aprono file (`open`, `openpyxl.load_workbook`,
`csv`, `lxml`) accettano indifferentemente stringhe e `Path`. Per questo puoi
passare a `open` un `Path` senza convertirlo.

## 4. Smontare e rimontare un percorso

Le parti le conosci già; eccole tutte insieme su un percorso del Castello:

```python
>>> p = Path("Micro-commits/MC-1/data/castello-anima-text.xml")
>>> p.name
'castello-anima-text.xml'
>>> p.stem
'castello-anima-text'
>>> p.suffix
'.xml'
>>> p.parent
PosixPath('Micro-commits/MC-1/data')
>>> p.parent.parent.name
'MC-1'
>>> p.parts
('Micro-commits', 'MC-1', 'data', 'castello-anima-text.xml')
```

`.parts` è nuovo: la tupla di tutti i pezzi, dalla prima cartella al file.

Poi ci sono due metodi che **costruiscono un percorso nuovo** cambiando un
pezzo solo. Il percorso di partenza non cambia, come succede con le stringhe:

```python
>>> p.with_suffix(".rng")
PosixPath('Micro-commits/MC-1/data/castello-anima-text.rng')
>>> p.with_name("TEI-Header.xml")
PosixPath('Micro-commits/MC-1/data/TEI-Header.xml')
>>> Path("archivio.tar.gz").with_suffix(".zip")
PosixPath('archivio.tar.zip')
```

L'ultimo esempio mostra un limite da conoscere: `.suffix` e `.with_suffix`
vedono solo l'**ultima** estensione. Per Python `archivio.tar.gz` ha estensione
`.gz`, e il suo `.stem` è `archivio.tar`.

Infine `relative_to` toglie un pezzo iniziale e `as_posix` scrive il percorso
con le barre `/` anche su Windows:

```python
>>> p.relative_to("Micro-commits")
PosixPath('MC-1/data/castello-anima-text.xml')
>>> p.relative_to("Micro-commits").as_posix()
'MC-1/data/castello-anima-text.xml'
```

`as_posix()` ti servirà ogni volta che un percorso finisce dentro un file che
scrivi tu (un rapporto, un CSV): se lo scrivessi con `str()`, su Windows
comparirebbero le barre rovesciate e il rapporto generato sul tuo computer
sarebbe diverso da quello generato su GitHub. Ne riparliamo venerdì.

**Prova tu.** Partendo da `Path("docs/interventi-editoriali.md")`, ottieni con
un'espressione sola `PosixPath('docs/interventi-editoriali.json')`, poi la
stringa `'interventi-editoriali'`.

## 5. Il vecchio stile: `os.path`

Per leggere i tuoi script ti serve riconoscere le funzioni di `os.path`. Fanno
le stesse cose, ma prendono e restituiscono stringhe:

```python
>>> import os
>>> os.path.join("src", "manink", "cli.py")
'src/manink/cli.py'
>>> os.path.dirname("src/manink/cli.py")
'src/manink'
>>> os.path.basename("src/manink/cli.py")
'cli.py'
>>> os.path.splitext("uscita/valutazione.txt")
('uscita/valutazione', '.txt')
```

`splitext` restituisce una tupla di due stringhe: il percorso senza estensione
e l'estensione. Ecco la tabella di traduzione, da tenere aperta quando leggi
`manink`:

| `os.path` (stringhe) | `pathlib` (oggetti `Path`) |
|---|---|
| `os.path.join(a, b, c)` | `Path(a) / b / c` |
| `os.path.dirname(p)` | `Path(p).parent` |
| `os.path.basename(p)` | `Path(p).name` |
| `os.path.splitext(p)[0]` | `Path(p).with_suffix("")` (oppure `.stem` per il solo nome) |
| `os.path.splitext(p)[1]` | `Path(p).suffix` |
| `os.path.exists(p)` | `Path(p).exists()` |
| `os.path.isdir(p)` / `isfile(p)` | `Path(p).is_dir()` / `.is_file()` |
| `os.path.abspath(p)` | `Path(p).resolve()` |
| `os.listdir(d)` | `Path(d).iterdir()` |
| `os.makedirs(d, exist_ok=True)` | `Path(d).mkdir(parents=True, exist_ok=True)` |
| `glob.glob(os.path.join(d, "*.xml"))` | `Path(d).glob("*.xml")` |

Perché preferire la colonna di destra? Tre ragioni concrete.

1. **Si legge da sinistra a destra.** Confronta `os.path.dirname(os.path.abspath(TEXT))`
   con `Path(TEXT).resolve().parent`: la seconda si legge nell'ordine in cui
   succedono le cose.
2. **Tutto in un posto.** Con `os.path` servono tre moduli (`os`, `os.path`,
   `glob`) più `open`; con `Path` basta un import.
3. **Meno errori di tipo.** Un `Path` sa di essere un percorso, e l'editor ti
   suggerisce i suoi metodi quando scrivi il punto.

Non serve riscrivere tutto il vecchio codice: funziona. Ma il codice nuovo lo
scrivi con `pathlib`, e quando tocchi una funzione vecchia puoi tradurla.

## 6. Guardare dentro una cartella

Prepariamo una piccola cartella di prova, che userai per tutta la settimana.
Si chiama `prove` e sta nella cartella del corso.

```python
>>> prove = Path("prove")
>>> prove.mkdir(exist_ok=True)
>>> (prove / "MC-1" / "data").mkdir(parents=True, exist_ok=True)
>>> (prove / "MC-2" / "data").mkdir(parents=True, exist_ok=True)
>>> for nome in ["testo.xml", "castello.odd", "note.txt", "MC-1/data/testo.xml", "MC-2/data/testo.xml"]:
...     (prove / nome).write_text("<TEI/>\n", encoding="utf-8")
...
7
7
7
7
7
```

Riga per riga:

- `mkdir()` crea la cartella. Con `exist_ok=True` non protesta se esiste già;
  senza, la seconda volta ottieni un errore:

  ```
  FileExistsError: [Errno 17] File exists: 'prove'
  ```

- `parents=True` crea anche le cartelle intermedie che mancano (`MC-1` prima di
  `data`). Senza, Python si rifiuta:

  ```
  FileNotFoundError: [Errno 2] No such file or directory: 'prove/MC-1/data'
  ```

- `write_text` scrive un file di testo (domani lo vediamo a fondo). Il `7` che
  l'interprete stampa è il numero di caratteri scritti: dentro uno script non
  compare, nell'interprete sì.

> **La cartella `prove` non va su GitHub.** Alla fine della settimana
> cancellala: `rm -r prove` (Mac) oppure `Remove-Item -Recurse prove`
> (Windows). Fino ad allora, quando fai un commit, aggiungi i file per nome
> invece di usare `git add .`.

### `iterdir`: il contenuto diretto

```python
>>> sorted(p.name for p in prove.iterdir())
['MC-1', 'MC-2', 'castello.odd', 'note.txt', 'testo.xml']
```

`iterdir()` dà tutto ciò che sta **direttamente** dentro la cartella, file e
sottocartelle, come oggetti `Path`. Due dettagli importanti:

- non restituisce una lista ma un *generatore*: una sorgente da cui i valori
  escono uno alla volta, quando li chiedi (è lo stesso meccanismo delle
  espressioni generatrici che hai visto dentro `any` e `join`). Lo puoi scorrere con un `for` o
  passare a `sorted`, a `list`, a un'espressione generatrice come qui;
- **l'ordine non è garantito**: dipende dal sistema operativo e dal disco. Per
  questo si mette sempre `sorted`. Un risultato che cambia ordine da un
  computer all'altro è un risultato che produce differenze fantasma su GitHub.

Per distinguere file e cartelle ci sono `is_file()` e `is_dir()`:

```python
>>> sorted(p.name for p in prove.iterdir() if p.is_dir())
['MC-1', 'MC-2']
```

### `glob`: cercare per modello

Un **modello glob** è un nome con dei jolly: `*` vuol dire «qualsiasi sequenza
di caratteri», `?` «un carattere qualsiasi».

```python
>>> sorted(prove.glob("*.xml"))
[PosixPath('prove/testo.xml')]
>>> sorted(prove.glob("*/data/*.xml"))
[PosixPath('prove/MC-1/data/testo.xml'), PosixPath('prove/MC-2/data/testo.xml')]
```

`glob` guarda solo dove il modello dice di guardare: `*.xml` solo nella
cartella stessa, `*/data/*.xml` solo un livello più giù, dentro `data`.

### `rglob`: in tutto l'albero

`rglob` (la *r* sta per *ricorsivo*) cerca nella cartella e in **tutte** le
sottocartelle, a qualsiasi profondità:

```python
>>> sorted(p.as_posix() for p in prove.rglob("*.xml"))
['prove/MC-1/data/testo.xml', 'prove/MC-2/data/testo.xml', 'prove/testo.xml']
```

Nota l'ordine: `'prove/MC-1/...'` viene prima di `'prove/testo.xml'` perché
l'ordine alfabetico di Python mette le maiuscole prima delle minuscole (la `M`
ha un code point più piccolo della `t`: ricordi `ord` dalla settimana 3?).

Come `iterdir`, anche `glob` e `rglob` non restituiscono una lista. Se scrivi
solo `prove.glob("*.xml")` l'interprete ti mostra qualcosa come
`<generator object Path.glob at 0x10a3f2c40>` (con Python 3.13 invece
`<map object at 0x...>`): è l'oggetto da cui escono i risultati, non i
risultati. Il numero `0x...` è un indirizzo in memoria e cambia ogni volta.
Per vedere i file, `list(...)` o `sorted(...)`.

**Prova tu.** Trova tutti i file `.md` del corso, in tutte le sottocartelle,
e contali: `len(list(Path("moduli").rglob("*.md")))`. Poi stampali con un `for`.

## 7. Dove si trova lo script stesso: `__file__`

Torniamo al problema del paragrafo 2: come fa uno script a trovare i suoi
file qualunque sia la cartella da cui lo lanci? Risposta: invece di partire
dalla cartella corrente, parte **da dove si trova lui**.

Dentro ogni file Python, la variabile `__file__` contiene il percorso del file
stesso. `xlsx_to_csv.py` la usa così, alle righe 26–28:

```python
RADICE = Path(__file__).resolve().parent.parent
SORGENTE = RADICE / "data" / "LOG_editoriale_AI.xlsx"
DESTINAZIONE = RADICE / "data" / "csv"
```

`.resolve()` rende assoluto il percorso (così `.parent` funziona anche se lo
script è stato lanciato con un percorso relativo); il primo `.parent` è la
cartella `scripts`, il secondo la radice del repository. Da lì in poi ogni
percorso è costruito con `/`. Risultato: puoi lanciare lo script da qualunque
cartella.

Lo stesso schema, in `os.path`, è all'inizio di
[run_regression.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/Micro-commits/MC-1/tests/run_regression.py)
(righe 20–23):

```python
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(ROOT, "Micro-commits", "MC-1", "data")
TEXT = os.path.join(DATA, "castello-anima-text.xml")
```

Tradotto:

```python
HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent.parent
DATA = ROOT / "Micro-commits" / "MC-1" / "data"
TEXT = DATA / "castello-anima-text.xml"
```

Stessa logica, metà dei caratteri, e si legge senza contare le parentesi.
(Nell'interprete `__file__` non esiste, perché non c'è un file: questo schema
si usa solo dentro gli script.)

## 8. Nel tuo codice: `manink/cli.py` e `guardia_nfc.py`

Apri [cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py).
Tre punti usano `os.path`.

**Riga 16**, il file di parametri d'esempio che sta dentro il pacchetto:

```python
PARAMETRI_ESEMPIO = os.path.join(os.path.dirname(__file__), "modelli", "manink.toml")
```

- `os.path.dirname(__file__)`: la cartella in cui si trova `cli.py`, cioè `src/manink`;
- `os.path.join(..., "modelli", "manink.toml")`: aggiunge due pezzi.

È il primo esercizio di oggi.

**Righe 43–44**, le cartelle dei campioni di riferimento, una per mano:

```python
        rif = {d: IM.elenca([os.path.join(a.riferimenti, d)])
               for d in sorted(os.listdir(a.riferimenti)) if os.path.isdir(os.path.join(a.riferimenti, d))}
```

È una dict comprehension (settimana 2): per ogni nome `d` nella cartella
`a.riferimenti` (in ordine alfabetico), *se* è una sottocartella, associa al
nome l'elenco delle immagini che contiene. Nota che `os.path.join(a.riferimenti, d)`
compare due volte: `os.listdir` restituisce solo i nomi, e per sapere se un nome
è una cartella bisogna ricostruire il percorso intero. Con `pathlib`
`iterdir()` restituisce già percorsi completi:

```python
        cartella = Path(a.riferimenti)
        rif = {d.name: IM.elenca([d]) for d in sorted(cartella.iterdir()) if d.is_dir()}
```

**Riga 95**, il nome dei file di uscita della valutazione:

```python
        base = os.path.splitext(a.uscita)[0]
        with open(base + ".md", "w", encoding="utf-8") as f:
```

Si toglie l'estensione e si attacca `".md"` (e poi `".json"`). Con `pathlib`:
`Path(a.uscita).with_suffix(".md")`. È il secondo esercizio.

Ora [guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py),
**riga 6**:

```python
files = sorted(glob.glob(os.path.join(d, "*.xml")) + glob.glob(os.path.join(d, "*.odd")))
```

- `glob.glob(...)` è la versione a stringhe di `Path.glob`, e restituisce una lista;
- le due liste (gli `.xml` e gli `.odd`) si uniscono con `+` e si ordinano.

Il terzo esercizio la traduce. Attenzione: `Path.glob` restituisce generatori,
non liste, e i generatori non si sommano con `+`. Prima li trasformi in liste
con `list(...)`.

## 9. Gli esercizi di oggi

Apri `moduli/03-file-e-dati/esercizi.py`, sezione `G1`. I test si lanciano con:

```bash
pytest moduli/03-file-e-dati -k g1
```

I test degli esercizi 3 e 4 costruiscono da soli una cartella di prova
temporanea, come quella del paragrafo 6, e la cancellano alla fine: non devi
preparare niente.

### Esercizio 1 · `parametri_esempio`

Riceve il percorso di un file e restituisce il `Path` di
`modelli/manink.toml` nella stessa cartella. È la riga 16 di `cli.py` tradotta.
Ricorda di trasformare l'argomento in `Path` prima di usarne i metodi: può
arrivare come stringa.

<details>
<summary>Suggerimento</summary>

`Path(file_modulo)`, poi la cartella che lo contiene con `.parent`, poi due
volte la barra `/`.
</details>

### Esercizio 2 · `con_estensione`

Restituisce lo stesso percorso con un'altra estensione. Una riga sola.

<details>
<summary>Suggerimento</summary>

```python
    return Path(percorso).with_suffix(estensione)
```

Se non c'è un'estensione da sostituire, `with_suffix` la aggiunge. Prova nell'interprete
`Path("valutazione").with_suffix(".json")`.
</details>

### Esercizio 3 · `file_tei`

I file `.xml` e `.odd` direttamente dentro una cartella, come lista di `Path`
ordinata. Lo scheletro:

```python
    c = Path(cartella)
    return sorted(___ + ___)
```

<details>
<summary>Suggerimento</summary>

I due buchi sono `list(c.glob("*.xml"))` e `list(c.glob("*.odd"))`. Se scrivi
`c.glob("*.xml") + c.glob("*.odd")` senza `list`, Python risponde con un
`TypeError: unsupported operand type(s) for +: ...`: il `+` sa unire due liste,
non due oggetti come quelli di `glob`.

Due `Path` si possono confrontare, quindi `sorted` funziona anche su una lista
di `Path`.
</details>

### Esercizio 4 · `xml_nell_albero`

Tutti gli `.xml` dell'albero, come stringhe relative alla cartella di partenza,
scritte con `/`. Ti servono tre strumenti del paragrafo 4 e del paragrafo 6:
`rglob`, `relative_to`, `as_posix`.

<details>
<summary>Suggerimento 1</summary>

Prova prima nell'interprete sulla cartella `prove`:

```python
>>> c = Path("prove")
>>> [p.relative_to(c).as_posix() for p in c.rglob("*.xml")]
```

Il risultato contiene quello che serve, ma forse non nell'ordine giusto.
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    c = Path(cartella)
    return sorted(p.relative_to(c).as_posix() for p in c.rglob("*.xml"))
```
</details>

## 10. Verifica e diario

1. Lanci `python3 tools/gen_data_dictionary.py` dalla cartella `tools` invece
   che dalla radice del repository. Perché non trova la tassonomia?
2. Che cosa restituisce `Path("c/MC-1/data/testo.xml").parent.parent.name`?
3. Perché dopo `iterdir`, `glob` e `rglob` si mette quasi sempre `sorted`?
4. Traduci in `pathlib`: `os.path.join(os.path.dirname(os.path.abspath(TEXT)), "guardia.config.json")`
   (è la riga 46 di `guardia_apparato.py`).

<details>
<summary>Risposte</summary>

1. Perché il percorso predefinito `"tei/taxonomy/tassonomia-gh.xml"` è relativo: Python lo cerca a partire dalla cartella corrente, cioè dentro `tools`, dove non c'è. Il rimedio è costruire i percorsi a partire da `Path(__file__).resolve()`.
2. `'MC-1'`.
3. Perché l'ordine in cui il sistema restituisce i file non è garantito: senza `sorted` lo stesso script potrebbe produrre risultati in ordine diverso su computer diversi.
4. `Path(TEXT).resolve().parent / "guardia.config.json"`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 4 · G1».
