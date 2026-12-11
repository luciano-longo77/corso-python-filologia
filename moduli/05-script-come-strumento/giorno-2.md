# Settimana 6 · Giorno 2 · Sottocomandi: uno strumento, più azioni

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è un sottocomando, e perché `git` e `manink` sono costruiti così;
- creare sottocomandi con `add_subparsers` e `add_parser`;
- che una funzione è un valore come gli altri, che si può mettere in una
  variabile o passare;
- collegare ogni sottocomando alla sua funzione con `set_defaults`;
- perché nei tuoi programmi alcuni `import` stanno dentro le funzioni.

---

## 1. Che cos'è un sottocomando

Usi già da settimane un programma con sottocomandi: `git`.

```bash
git status
git add README.md
git commit -m "Aggiunta la nota al testo"
```

Il programma è sempre `git`, ma la prima parola dopo il nome sceglie
**che cosa fare**: `status`, `add`, `commit`. Ognuna di queste azioni ha i
suoi argomenti: `add` vuole dei file, `commit` vuole `-m` e un messaggio,
`status` non vuole niente. Quella prima parola si chiama **sottocomando**.

Perché non fare tre programmi separati, `git-status`, `git-add`, `git-commit`?
Perché le azioni condividono molto: la stessa installazione, lo stesso
`--help` di partenza, lo stesso modo di trovare il repository. Per chi lo usa
c'è un solo nome da ricordare, e `git --help` elenca tutto quello che si può
fare.

Il tuo `manink` è costruito allo stesso modo:

```bash
manink analizza IMMAGINI... -o risultati/
manink valuta risultati/segmenti.csv verita.csv
manink parametri > manink.toml
```

Oggi impari a costruire strumenti così. Ma prima serve un'idea nuova su che
cosa sia una funzione.

## 2. Una funzione è un valore

Finora hai usato le funzioni in un solo modo: chiamandole, con le parentesi.
Ma il **nome** di una funzione, senza parentesi, è un valore come una
stringa o un numero. Si può assegnare a una variabile:

```python
>>> def saluta(nome):
...     return "Ciao, " + nome
...
>>> saluta("Teresa")
'Ciao, Teresa'
>>> f = saluta
>>> f("Anna")
'Ciao, Anna'
```

`f = saluta` **non** chiama la funzione: dà alla stessa funzione un secondo
nome. Le parentesi, scritte dopo, la chiamano. Se scrivi solo `f` e premi
Invio, l'interprete ti mostra qualcosa come `<function saluta at 0x10a3b2c0>`:
«è la funzione `saluta`, che sta in quel punto della memoria». Il numero
cambia ogni volta, non ha importanza.

Una funzione si può anche mettere in un dizionario:

```python
>>> azioni = {"saluta": saluta, "maiuscolo": str.upper}
>>> azioni["saluta"]("Luciano")
'Ciao, Luciano'
>>> azioni["maiuscolo"]("castello")
'CASTELLO'
```

`str.upper` è il metodo `upper` delle stringhe, preso anche lui senza
parentesi: `str.upper("castello")` equivale a `"castello".upper()`.
Leggi `azioni["saluta"]("Luciano")` in due tempi: `azioni["saluta"]` è la
funzione, e `("Luciano")` la chiama. Questo è il cuore dei sottocomandi:
**una parola scelta dall'utente decide quale funzione chiamare**.

Hai già incontrato questa idea senza accorgertene: ieri, con `type=int` e
`type=Path`, hai passato ad `argparse` delle funzioni (senza parentesi) che
lui chiama per te su ogni valore.

> **Errore tipico.** Scrivere `azioni = {"saluta": saluta()}`, con le
> parentesi. Python prova a chiamare `saluta` subito, senza argomenti, e ti
> risponde `TypeError: saluta() missing 1 required positional argument: 'nome'`.
> Quando vuoi «la funzione» e non «il suo risultato», niente parentesi.

## 3. `add_subparsers`: il parser dei sottocomandi

Ecco lo strumento `tei` che costruirai oggi, con due sottocomandi: `conta`
(conta gli elementi, come ieri) e `ids` (elenca gli `xml:id` di un file).

```python
parser = argparse.ArgumentParser(prog="tei", description="Piccoli strumenti per file TEI.")
sotto = parser.add_subparsers(dest="comando", required=True)

conta = sotto.add_parser("conta", help="conta gli elementi")
conta.add_argument("file", nargs="+", type=Path)
conta.add_argument("-e", "--elemento", default="seg")

ids = sotto.add_parser("ids", help="elenca gli xml:id")
ids.add_argument("file", type=Path)
```

Riga per riga:

- `parser.add_subparsers(...)` dice al parser principale: «dopo il nome dello
  strumento arriva un sottocomando». Restituisce un oggetto, qui `sotto`, che
  serve solo a creare i sottocomandi;
- `dest="comando"`: il nome del sottocomando scelto finirà in `args.comando`;
- `required=True`: il sottocomando è obbligatorio. Senza, `tei` da solo
  verrebbe accettato e non farebbe niente;
- `sotto.add_parser("conta", help=...)` crea il sottocomando `conta` e
  restituisce **un parser tutto suo**, qui `conta`. L'`help` è la riga che
  comparirà nell'elenco dei sottocomandi;
- a quel parser si aggiungono gli argomenti come ieri. Gli argomenti di
  `conta` valgono solo per `conta`, quelli di `ids` solo per `ids`.

Provalo con `parse_args`:

```python
>>> parser.parse_args(["conta", "a.xml", "b.xml"])
Namespace(comando='conta', file=[PosixPath('a.xml'), PosixPath('b.xml')], elemento='seg')
>>> parser.parse_args(["ids", "a.xml"])
Namespace(comando='ids', file=PosixPath('a.xml'))
>>> parser.parse_args(["conta", "-e", "note", "a.xml"])
Namespace(comando='conta', file=[PosixPath('a.xml')], elemento='note')
```

Nota che il `Namespace` contiene solo gli argomenti del sottocomando scelto:
con `ids` non c'è nessun `elemento`. Nota anche che il posizionale si chiama
`file` in tutti e due i sottocomandi, ma con `conta` è una lista e con `ids`
un percorso solo: sono due argomenti diversi, in due parser diversi.

> **L'ordine conta.** Le opzioni di un sottocomando vanno **dopo** il suo
> nome: `tei conta -e note a.xml`, non `tei -e note conta a.xml`. Il parser
> principale non conosce `-e`, e risponderebbe con un errore.

## 4. Che cosa ottieni gratis, di nuovo

Gli aiuti diventano due livelli. Il primo elenca i sottocomandi:

```bash
tei --help
```

```
usage: tei [-h] {conta,ids} ...

Piccoli strumenti per file TEI.

positional arguments:
  {conta,ids}
    conta      conta gli elementi
    ids        elenca gli xml:id

options:
  -h, --help   show this help message and exit
```

Il secondo spiega un sottocomando solo:

```bash
tei conta --help
```

```
usage: tei conta [-h] [-e ELEMENTO] file [file ...]

positional arguments:
  file

options:
  -h, --help            show this help message and exit
  -e, --elemento ELEMENTO
```

E gli errori d'uso, sempre con codice 2:

```
$ tei
usage: tei [-h] {conta,ids} ...
tei: error: the following arguments are required: comando
```

```
$ tei cancella a.xml
usage: tei [-h] {conta,ids} ...
tei: error: argument comando: invalid choice: 'cancella' (choose from 'conta', 'ids')
```

(Il `$` all'inizio indica il comando scritto nel terminale: non va copiato.
L'ultimo messaggio può cambiare un poco fra una versione di Python e l'altra,
per esempio nelle virgolette.)

Il messaggio `invalid choice` è il più utile: dice che cosa hai scritto e
quali sono le scelte possibili.

## 5. Dal sottocomando alla funzione: `set_defaults`

Il parser ora sa **quale** sottocomando è stato scelto. Resta da eseguire la
funzione giusta. La strada più ovvia è un `if`:

```python
args = parser.parse_args(argv)
if args.comando == "conta":
    return comando_conta(args)
elif args.comando == "ids":
    return comando_ids(args)
```

Funziona, ma il nome di ogni sottocomando compare in due posti lontani, e
aggiungendone uno nuovo è facile dimenticare il secondo. `argparse` offre una
strada migliore: **attaccare la funzione al sottocomando** nel momento in cui
lo si crea.

```python
conta = sotto.add_parser("conta", help="conta gli elementi")
...
conta.set_defaults(funzione=comando_conta)

ids = sotto.add_parser("ids", help="elenca gli xml:id")
...
ids.set_defaults(funzione=comando_ids)
```

`set_defaults(funzione=comando_conta)` vuol dire: «se viene scelto questo
sottocomando, metti nel `Namespace` un attributo `funzione` che vale
`comando_conta`». Senza parentesi: è la funzione, non il suo risultato
(paragrafo 2). Dopo `parse_args`, quindi, `args.funzione` è già la funzione
giusta, e il `main` diventa:

```python
def main_tei(argv=None):
    args = parser_tei().parse_args(argv)
    return args.funzione(args)
```

Una riga sola, qualunque sia il numero dei sottocomandi. Ogni funzione di
sottocomando riceve **tutto il `Namespace`** e ne legge quello che le serve:
`comando_conta` legge `args.file` e `args.elemento`, `comando_ids` legge solo
`args.file`.

### Provare una funzione di sottocomando da sola

Una funzione come `comando_conta` vuole un `Namespace`. Per provarla
nell'interprete non serve il parser: un `Namespace` si costruisce anche a
mano, dando gli attributi per nome.

```python
>>> import argparse
>>> from pathlib import Path
>>> args = argparse.Namespace(file=[Path("dati/buono.xml")], elemento="seg")
>>> args.elemento
'seg'
>>> args
Namespace(file=[PosixPath('dati/buono.xml')], elemento='seg')
```

È quello che fa il test `test_g2_comandi_diretti`. Quando avrai scritto
`comando_conta`, dalla cartella del modulo puoi provare così:

```python
>>> import esercizi
>>> esercizi.comando_conta(args)
3 seg  buono.xml
0
```

La riga `3 seg  buono.xml` è stampata dalla funzione; lo `0` è il valore che
restituisce, che l'interprete mostra.

## 6. Gli `import` dentro le funzioni

Di solito gli `import` stanno in cima al file. Nel tuo `manink` alcuni stanno
invece dentro le funzioni dei sottocomandi. Il motivo è il **tempo**.

Importare un modulo vuol dire eseguirlo. Per i moduli piccoli è istantaneo; per
le librerie di calcolo come numpy, OpenCV o scikit-learn (che `manink` usa per
analizzare le immagini) può volere anche un secondo o due. Prova a misurare tu
quanto costa importare `openpyxl`:

```bash
python3 -c "import time; t = time.perf_counter(); import openpyxl; print(round(time.perf_counter() - t, 2), 'secondi')"
```

Il numero dipende dal computer; ripetilo e sarà più basso, perché il sistema
ha già i file in memoria. Ora immagina che `manink parametri`, che stampa solo
un file di testo, o `manink --help`, debbano aspettare il caricamento di tutte
le librerie di analisi delle immagini. Mettendo gli `import` pesanti dentro la
funzione del sottocomando che li usa, si paga il costo solo quando serve.

> **Quando farlo.** Solo per moduli davvero pesanti, e solo in strumenti con
> più sottocomandi. Negli script normali gli `import` vanno in cima: si vede
> subito di che cosa ha bisogno il file, e ruff li tiene in ordine.

## 7. Nel tuo codice

### `cli.py` di `manink`

Apri
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py),
righe 107–144. Ne riporto le parti essenziali (le righe con `...` sono altre
opzioni dello stesso tipo):

```python
def main(argv=None):
    ap = argparse.ArgumentParser(prog="manink", description="Distinzione di mani (grafie) e inchiostri su "
                                 "riproduzioni digitali di manoscritti. Produce proposte da validare.")
    ap.add_argument("--version", action="version", version=f"manink {__version__}")
    sub = ap.add_subparsers(dest="comando", required=True)

    an = sub.add_parser("analizza", help="analizza un lotto di immagini")
    an.add_argument("immagini", nargs="+", help="file o cartelle, analizzati come un unico lotto")
    an.add_argument("-o", "--uscita", default="risultati_manink")
    ...
    an.add_argument("--lato-max", type=int, help="riduzione delle immagini (px, lato maggiore)")
    an.add_argument("--senza-immagini", action="store_true", help="non scrivere le PNG")
    ...
    an.set_defaults(fun=_analizza)

    va = sub.add_parser("valuta", help="confronta le proposte con una verità di base dell'editore")
    va.add_argument("segmenti", help="segmenti.csv prodotto da 'analizza'")
    va.add_argument("verita", help="CSV con immagine, riga, [parte], mano e/o inchiostro")
    va.add_argument("-o", "--uscita", help="scrive anche <nome>.md e <nome>.json")
    va.set_defaults(fun=_valuta)

    pa = sub.add_parser("parametri", help="stampa un file di parametri commentato")
    pa.set_defaults(fun=_parametri)

    a = ap.parse_args(argv)
    try:
        a.fun(a)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        sys.exit(f"Errore: {e}")
```

Ormai lo leggi quasi tutto:

- riga 107, `def main(argv=None):` e riga 140, `ap.parse_args(argv)`: la
  forma provabile di ieri;
- riga 108: `prog="manink"`, e una `description` spezzata su due righe. Due
  stringhe scritte una dopo l'altra, dentro le parentesi, Python le unisce in
  una sola;
- riga 110: un'opzione con `action="version"`. Quando la scrivi
  (`manink --version`), `argparse` stampa il testo di `version` ed esce con
  codice 0. La userai il giorno 5;
- riga 111: `add_subparsers(dest="comando", required=True)`, come oggi;
- righe 113–129: il sottocomando `analizza`, con un posizionale `nargs="+"`,
  opzioni con forma corta e lunga (`-o`/`--uscita`), un `type=int`, interruttori
  `store_true` e, riga 129, `set_defaults(fun=_analizza)`. Il nome
  dell'attributo è `fun` invece di `funzione`: è libero;
- righe 131–138: gli altri due sottocomandi, costruiti allo stesso modo;
  `parametri` non ha argomenti;
- righe 141–142: `a.fun(a)`, la chiamata alla funzione del sottocomando.
  Le righe 143–144 le leggeremo il giorno 4: trasformano certi errori in un
  messaggio pulito.

E ora guarda l'inizio di `_analizza`, righe 19–22:

```python
def _analizza(a):
    from . import analisi, rapporto
    from . import immagine as IM
    from . import parametri as P
```

Ecco gli `import` dentro la funzione: `analisi` e `immagine` sono i moduli che
caricano numpy, OpenCV e il resto. `manink parametri` (righe 102–104) non li
tocca, e risponde subito. Il trattino basso all'inizio di `_analizza` è una
convenzione: «funzione interna, non usarla da fuori». Il punto in `from .`
vuol dire «dal pacchetto in cui mi trovo»: lo vedrai nella settimana 8.

### Perché `main(argv=None)` paga

Nei test di `manink`,
[test_uscite.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_uscite.py),
righe 52–53:

```python
def test_parametri_esempio_valido(capsys, tmp_path):
    cli.main(["parametri"])
```

Il test lancia `manink parametri` chiamando `main` con una lista, senza
terminale, e poi legge quello che è stato stampato. È possibile solo perché
`main` accetta `argv`.

## 8. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`. Costruisci lo strumento `tei`: prima le due
funzioni dei sottocomandi, poi il parser, poi il `main`.

### Esercizio 1 · `comando_conta`

Fa quello che faceva ieri `main_conta` senza `--totale`, ma invece di leggere
gli argomenti li riceve già pronti in `args`.

<details>
<summary>Suggerimento</summary>

```python
    for percorso in args.file:
        radice = etree.parse(percorso).getroot()
        n = len(list(radice.iter(TEI + args.elemento)))
        print(f"{n} {args.elemento}  {percorso.name}")
    return 0
```
</details>

### Esercizio 2 · `comando_ids`

Stampa gli `xml:id` di un file, uno per riga. `args.file` qui è **un solo**
percorso, non una lista. Per l'attributo `xml:id` c'è la costante `XMLID` in
cima al file (la notazione `{namespace}id` della settimana scorsa).
`radice.iter()` senza argomenti percorre tutti gli elementi del documento;
`el.get(XMLID)` restituisce `None` se l'elemento non ha l'attributo.

<details>
<summary>Suggerimento</summary>

```python
    radice = etree.parse(args.file).getroot()
    for el in radice.iter():
        valore = el.get(XMLID)
        if valore is not None:
            print(valore)
    return 0
```
</details>

### Esercizio 3 · `parser_tei`

Il parser del paragrafo 3, con in più i due `set_defaults`. La docstring
elenca ogni dettaglio.

<details>
<summary>Suggerimento</summary>

È il codice del paragrafo 3, con queste due righe al posto giusto (dopo gli
`add_argument` di ciascun sottocomando) e un `return parser` alla fine:

```python
    conta.set_defaults(funzione=comando_conta)
    ...
    ids.set_defaults(funzione=comando_ids)
```

Il test controlla che `args.funzione` sia **proprio** la tua funzione
`comando_conta`. Se hai scritto `comando_conta()` con le parentesi, il parser
non si costruisce nemmeno: rileggi il paragrafo 2.
</details>

### Esercizio 4 · `main_tei`

Due righe: leggi gli argomenti con `parser_tei()`, e restituisci il risultato
di `args.funzione(args)`.

<details>
<summary>Suggerimento</summary>

```python
    args = parser_tei().parse_args(argv)
    return args.funzione(args)
```
</details>

Quando i test passano, prova lo strumento (dalla cartella del modulo). Per non
riscrivere ogni volta il lanciatore, puoi copiarlo una volta e cambiare solo gli
argomenti:

```bash
python3 -c "import esercizi, sys; sys.exit(esercizi.main_tei(sys.argv[1:]))" --help
python3 -c "import esercizi, sys; sys.exit(esercizi.main_tei(sys.argv[1:]))" conta dati/buono.xml dati/corpus/cap1.xml
python3 -c "import esercizi, sys; sys.exit(esercizi.main_tei(sys.argv[1:]))" ids dati/rotto.xml
python3 -c "import esercizi, sys; sys.exit(esercizi.main_tei(sys.argv[1:]))" cancella dati/rotto.xml
```

L'ultimo deve rispondere con `invalid choice` e codice 2. Il penultimo stampa
solo `s1` e `s3`: nel file rotto, il secondo `<seg>` non ha `xml:id`. Lo
ritroverai domani.

```bash
pytest moduli/05-script-come-strumento -k g2
```

## 9. Verifica e diario

1. Che differenza c'è fra `f = comando_conta` e `f = comando_conta(args)`?
2. A che cosa serve `dest="comando"` in `add_subparsers`?
3. Che cosa contiene `args.funzione` dopo `parse_args(["ids", "a.xml"])`, e
   chi ce l'ha messo?
4. Perché in `manink` gli `import` di `analisi` e `immagine` stanno dentro
   `_analizza` e non in cima a `cli.py`?

<details>
<summary>Risposte</summary>

1. La prima dà un altro nome alla funzione, senza eseguirla; la seconda la
   esegue e mette in `f` il valore che restituisce (per esempio `0`).
2. A ritrovare in `args.comando` il nome del sottocomando scelto. Serve anche
   ai messaggi d'errore: `required: comando`.
3. La funzione `comando_ids`; ce l'ha messa `set_defaults(funzione=comando_ids)`
   del sottoparser `ids`.
4. Perché caricano librerie lente da importare: così comandi come
   `manink parametri` o `manink --help` partono subito, e il costo si paga solo
   con `manink analizza`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 6 · G2».
