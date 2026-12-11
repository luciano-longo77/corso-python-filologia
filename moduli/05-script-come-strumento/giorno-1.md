# Settimana 6 · Giorno 1 · `argparse`: dare un'interfaccia a uno script

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- perché leggere `sys.argv` a mano funziona solo finché lo script è piccolo;
- costruire un `ArgumentParser` con argomenti *posizionali* e *opzioni*;
- usare `default`, `action="store_true"`, `type` e `nargs`;
- leggere il `--help` che `argparse` scrive da solo, e i suoi messaggi d'errore;
- scrivere `main(argv=None)`, la forma che rende uno script provabile dai test.

---

## 1. Il punto di partenza: `sys.argv` a mano

Nella settimana 1 hai visto che gli argomenti scritti dopo il nome dello script
arrivano in `sys.argv`, una lista di stringhe. Quasi tutte le tue guardie li
leggono così. Ecco l'inizio di `note_type_guard.py`, che accetta fino a tre
file:

```python
TEXT   = sys.argv[1] if len(sys.argv) > 1 else "tei/text/castello-anima-teiText.xml"
HEADER = sys.argv[2] if len(sys.argv) > 2 else "tei/header/castello-anima-teiHeader.xml"
GUIDA  = sys.argv[3] if len(sys.argv) > 3 else "docs/teiText-guida-codifica.md"
```

Ogni riga dice: «se c'è l'argomento numero N, usa quello, altrimenti usa questo
valore predefinito». La forma `A if condizione else B` è un `if` scritto su una
riga sola: vale `A` se la condizione è vera, `B` altrimenti.

Funziona. Ma prova a immaginare di usarlo senza ricordarti l'ordine. Crea un
file `a_mano.py` con questo contenuto:

```python
import sys
TEXT = sys.argv[1] if len(sys.argv) > 1 else "tei/text/castello-anima-teiText.xml"
print("controllo", TEXT)
```

e lancialo chiedendo aiuto, come si fa con quasi tutti i programmi:

```bash
python3 a_mano.py --help
```

```
controllo --help
```

Lo script ha preso `--help` per il nome di un file. Con una guardia vera
avresti ottenuto un errore incomprensibile di lxml su un file chiamato
`--help`. Gli stessi guai capitano se scambi due argomenti, se ne scrivi uno
in più (viene ignorato in silenzio) o se ti serve un'opzione come
`--verifica`: dovresti scrivere a mano il codice che la cerca nella lista.

Ecco che cosa manca a uno script che legge `sys.argv` a mano:

| Che cosa vorresti | Con `sys.argv` a mano |
|---|---|
| un aiuto con `--help` | lo scrivi tu, e lo tieni aggiornato tu |
| un errore chiaro se manca un argomento | lo scrivi tu |
| un errore se ce n'è uno di troppo | di solito nessuno se ne accorge |
| opzioni con nome (`--elemento note`) in qualsiasi ordine | molto codice |
| numeri invece di stringhe | conversione a mano con `int()` |

Tutte queste cose le fa, gratis, un modulo della libreria standard:
**`argparse`** (*argument parser*, «analizzatore degli argomenti»).

## 2. Il primo parser

Un *parser* è un oggetto che sa leggere la lista degli argomenti e trasformarla
in valori con un nome. Si usa sempre in tre passi:

1. si crea il parser: `argparse.ArgumentParser(...)`;
2. gli si descrivono gli argomenti attesi, uno per uno, con `add_argument`;
3. gli si fa leggere la lista con `parse_args`.

Prova nell'interprete:

```python
>>> import argparse
>>> parser = argparse.ArgumentParser(prog="conta_tei")
>>> parser.add_argument("file")
_StoreAction(option_strings=[], dest='file', nargs=None, const=None, default=None, ...)
```

L'interprete mostra una riga lunga che comincia con `_StoreAction(`: è la
descrizione dell'argomento appena aggiunto. Non ti serve: **da qui in poi la
ometto**, e tu puoi ignorarla.

```python
>>> args = parser.parse_args(["buono.xml"])
>>> args
Namespace(file='buono.xml')
>>> args.file
'buono.xml'
```

Che cosa è successo:

- `prog="conta_tei"` è il nome dello strumento, quello che compare nei messaggi.
  Se non lo dai, `argparse` usa il nome del file lanciato;
- `add_argument("file")` dice: «mi aspetto un argomento, e lo chiamerò `file`».
  Un argomento così, senza trattini davanti, si chiama **posizionale**: si
  riconosce dalla posizione, non da un nome;
- `parse_args([...])` legge una lista di stringhe, proprio come `sys.argv[1:]`,
  e restituisce un oggetto `Namespace` («spazio dei nomi»);
- nel `Namespace` ogni argomento è un **attributo**: si legge con il punto,
  `args.file`, come leggi `percorso.name` da un `Path`.

Il vantaggio non si vede ancora. Si vede appena lo script si usa male.

## 3. Che cosa ottieni gratis: `--help` e gli errori

Scrivi questo file, `conta.py`, in una cartella di prova:

```python
import argparse

parser = argparse.ArgumentParser(prog="conta_tei",
                                 description="Conta gli elementi TEI di uno o più file.")
parser.add_argument("file", help="il file TEI da leggere")
args = parser.parse_args()
print("leggerò", args.file)
```

Due novità: `description` è una frase che spiega lo strumento, `help` una frase
che spiega un singolo argomento. E `parse_args()` è chiamato **senza** lista:
in questo caso legge da solo `sys.argv[1:]`.

Lancialo in quattro modi, e dopo ognuno guarda il codice d'uscita con
`echo $?` (Mac) o `echo $LASTEXITCODE` (Windows):

```bash
python3 conta.py buono.xml
```

```
leggerò buono.xml
```

Codice 0. Ora senza argomenti:

```bash
python3 conta.py
```

```
usage: conta_tei [-h] file
conta_tei: error: the following arguments are required: file
```

Codice **2**: è proprio il codice «uso sbagliato» della convenzione che
conosci dalla settimana 1. E il messaggio è scritto su stderr. Ora con
un argomento di troppo:

```bash
python3 conta.py a.xml b.xml
```

```
usage: conta_tei [-h] file
conta_tei: error: unrecognized arguments: b.xml
```

Ancora codice 2. E infine:

```bash
python3 conta.py --help
```

```
usage: conta_tei [-h] file

Conta gli elementi TEI di uno o più file.

positional arguments:
  file        il file TEI da leggere

options:
  -h, --help  show this help message and exit
```

Codice 0, e l'aiuto va su stdout. Non hai scritto una riga per ottenerlo:
`argparse` l'ha composto con il `prog`, la `description` e gli `help` dei
singoli argomenti. Funziona anche la forma corta `-h`.

> **I messaggi sono in inglese.** `argparse` scrive in inglese le parti fisse
> (`usage`, `error`, `the following arguments are required`). Le parti che
> scrivi tu (`description`, `help`) restano in italiano. È normale e non si
> cambia facilmente: impara a riconoscere i quattro o cinque messaggi tipici,
> che incontrerai in questa settimana.

> **Attenzione nell'interprete.** Quando `parse_args` trova un errore, oppure
> riceve `--help`, non si limita a stampare: **chiude il programma** con
> `sys.exit`. Nell'interprete questo significa che l'interprete stesso si chiude
> e torni al terminale. Per provare gli errori, usa un file come `conta.py`.

**Prova tu.** Aggiungi `help=` con una frase tua all'argomento di `conta.py`,
cambia la `description`, e rilancia con `--help`.

## 4. Le opzioni

Un'**opzione** è un argomento con un nome che comincia con il trattino. Si può
scrivere in qualsiasi punto della riga di comando, perché si riconosce dal
nome. Di solito ha due forme:

- **corta**: un trattino e una lettera, `-e`;
- **lunga**: due trattini e una parola, `--elemento`.

```python
>>> from pathlib import Path
>>> parser = argparse.ArgumentParser(prog="conta_tei")
>>> parser.add_argument("file")
>>> parser.add_argument("-e", "--elemento", default="seg")
>>> parser.parse_args(["a.xml"])
Namespace(file='a.xml', elemento='seg')
>>> parser.parse_args(["a.xml", "--elemento", "note"])
Namespace(file='a.xml', elemento='note')
>>> parser.parse_args(["-e", "note", "a.xml"])
Namespace(file='a.xml', elemento='note')
>>> parser.parse_args(["--elemento=note", "a.xml"])
Namespace(file='a.xml', elemento='note')
```

Osserva:

- il nome dell'attributo viene dalla forma lunga, senza trattini: `elemento`;
- se l'opzione non c'è, vale il `default`. Senza `default` varrebbe `None`;
- l'opzione e il suo valore si possono scrivere separati da uno spazio o uniti
  da `=`; e prima o dopo il posizionale, è indifferente.

Un trattino **dentro** il nome lungo diventa un trattino basso nell'attributo,
perché un nome Python non può contenere `-`:

```python
>>> p = argparse.ArgumentParser(prog="analizza")
>>> p.add_argument("--lato-max", type=int)
>>> p.parse_args(["--lato-max", "2000"])
Namespace(lato_max=2000)
>>> p.parse_args([])
Namespace(lato_max=None)
```

(È una delle opzioni di `manink analizza`; la ritroverai domani.)

### Gli interruttori: `action="store_true"`

Alcune opzioni non hanno un valore: ci sono o non ci sono. È il caso di
`--verifica` in `xlsx_to_csv.py`. Si dichiarano con `action="store_true"`,
«se compare, memorizza `True`»:

```python
>>> parser.add_argument("-t", "--totale", action="store_true")
>>> parser.parse_args(["a.xml"])
Namespace(file='a.xml', elemento='seg', totale=False)
>>> parser.parse_args(["a.xml", "-t"])
Namespace(file='a.xml', elemento='seg', totale=True)
```

Senza l'opzione vale `False`, con l'opzione `True`. Nel codice si usa così:

```python
if args.totale:
    ...
```

## 5. Tipi e numero di valori

### `type`: avere subito il tipo giusto

Quello che si scrive nel terminale è sempre testo. Con `type=` chiedi ad
`argparse` di convertirlo:

- `type=int` per un numero intero (l'hai visto con `--lato-max`);
- `type=Path` per un percorso, che così ha già `.name`, `.suffix`, `.exists()`.

```python
>>> parser = argparse.ArgumentParser(prog="conta_tei")
>>> parser.add_argument("file", type=Path)
>>> args = parser.parse_args(["dati/buono.xml"])
>>> args.file
PosixPath('dati/buono.xml')
>>> args.file.name
'buono.xml'
```

(Su Windows vedrai `WindowsPath('dati/buono.xml')`: è lo stesso `Path`.)

Se la conversione fallisce, è un errore d'uso, con codice 2. Con
`type=int` e il valore `mille`, il messaggio è:

```
analizza: error: argument --lato-max: invalid int value: 'mille'
```

Nota che si scrive `type=int`, **senza parentesi**: non stai chiamando `int`,
stai dicendo ad `argparse` quale funzione chiamare lui su ogni valore. Ci
torneremo il giorno 5, quando passerai come `type` una funzione scritta da te.

### `nargs`: quanti valori

Normalmente un argomento prende un valore solo. Con `nargs` («numero di
argomenti») cambi la regola:

| `nargs` | Significato | Che cosa ottieni |
|---|---|---|
| (niente) | esattamente uno | il valore |
| `"?"` | zero o uno | il valore, o il `default` |
| `"+"` | uno o più | una lista (errore se è vuota) |
| `"*"` | zero o più | una lista, anche vuota |

```python
>>> p = argparse.ArgumentParser(prog="conta_tei")
>>> p.add_argument("file", nargs="+", type=Path)
>>> p.parse_args(["a.xml", "b.xml", "c.xml"])
Namespace(file=[PosixPath('a.xml'), PosixPath('b.xml'), PosixPath('c.xml')])
>>> p.parse_args(["a.xml"])
Namespace(file=[PosixPath('a.xml')])
```

Con `nargs="+"` ottieni **sempre una lista**, anche con un file solo: il codice
che segue fa un `for` sulla lista e non deve distinguere i casi. E `type=Path`
si applica a ogni elemento.

Con `nargs="?"` e un `default` si riproduce esattamente il comportamento delle
tue guardie, «se c'è usa quello, altrimenti il predefinito»:

```python
>>> p = argparse.ArgumentParser(prog="guardia")
>>> p.add_argument("testo", nargs="?", default="tei/text/castello-anima-teiText.xml")
>>> p.parse_args([])
Namespace(testo='tei/text/castello-anima-teiText.xml')
>>> p.parse_args(["prova.xml"])
Namespace(testo='prova.xml')
```

Una riga invece di una, ma con in più l'aiuto, i messaggi d'errore e il
rifiuto degli argomenti in eccesso. È il primo esercizio di oggi.

**Prova tu.** Con `nargs="*"`, che cosa restituisce `parse_args([])`? Prevedi
la risposta, poi controlla. (Risposta: `Namespace(file=[])`, una lista vuota.)

## 6. `main(argv=None)`: lo script che si lascia provare

Nella settimana 1 la tua funzione `main` riceveva la lista degli argomenti:
`main(sys.argv[1:])`. Con `argparse` si usa la stessa idea, con un tocco in più:

```python
def main(argv=None):
    args = costruisci_parser().parse_args(argv)
    ...
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Il trucco sta in `argv=None` e nel comportamento di `parse_args`:

- `parse_args(None)` legge da solo `sys.argv[1:]`;
- `parse_args(["a.xml", "-t"])` legge la lista che gli dai.

Quindi:

- quando **lanci** lo script, `main()` riceve `None` e legge la riga di comando
  vera;
- quando un **test** vuole provarlo, chiama `main(["a.xml", "-t"])` e non ha
  bisogno di nessun terminale.

È esattamente il motivo per cui conviene anche separare la costruzione del
parser in una funzione sua, `costruisci_parser()`: un test può chiamarla e
controllare `parse_args([...])` senza eseguire niente.

### Provare una funzione `main` dal terminale

In `esercizi.py` di questa settimana ci sono più funzioni «principali», una per
giorno, ma il blocco `if __name__ == "__main__":` in fondo lancia solo quella
del giorno 5. Per lanciare dal terminale quella di oggi, `main_conta`, entra
nella cartella del modulo e usa `python3 -c`, che esegue il codice scritto
fra virgolette:

```bash
cd moduli/05-script-come-strumento
python3 -c "import esercizi, sys; sys.exit(esercizi.main_conta(sys.argv[1:]))" dati/buono.xml
```

Si legge così: importa `esercizi`, chiama `main_conta` con gli argomenti
scritti dopo le virgolette, ed esci con il numero che restituisce. Funziona
uguale su Mac e su Windows. È anche quello che fanno i test di oggi (la funzione
`_lancia_funzione` in `test_esercizi.py`). In questo modo `sys.argv[0]` vale
`"-c"`: è per questo che negli esercizi il `prog` è sempre scritto per esteso.

## 7. Nel tuo codice

### `xlsx_to_csv.py`: la docstring diventa l'aiuto

In
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py),
righe 66–71:

```python
def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verifica", action="store_true",
                    help="non scrive nulla: esce con errore se i CSV sono disallineati")
    args = ap.parse_args()
```

Riga per riga:

- `ap` è il parser (il nome è libero; `ap` sta per *argument parser*);
- `description=__doc__`: `__doc__` è la docstring del modulo, quella lunga in
  cima al file, con la sezione «Uso:». Così il `--help` mostra la stessa
  spiegazione che leggi aprendo il file, e c'è un solo testo da tenere aggiornato;
- `formatter_class=argparse.RawDescriptionHelpFormatter`: normalmente
  `argparse` ricompone la `description` come un paragrafo unico, unendo le
  righe. Questo «formattatore» gli dice di lasciarla **com'è**, con gli a capo e
  i rientri: indispensabile quando la descrizione contiene esempi d'uso;
- `--verifica` è un interruttore: `args.verifica` vale `True` o `False`, e più
  avanti nel file decide se scrivere i CSV o solo controllarli;
- `ap.parse_args()` senza lista: legge `sys.argv[1:]`.

Lancia, se hai il clone, `python3 Archive/scripts/xlsx_to_csv.py --help`:
vedrai la docstring intera, seguita dall'opzione.

Una sola cosa manca rispetto a quello che hai visto oggi: `main()` non riceve
`argv`, quindi un test non può chiamarla con argomenti diversi. È una modifica
di due parole: `def main(argv=None):` e `ap.parse_args(argv)`.

### `cooccurrence_guard.py`: lo stesso lavoro, a mano

In
[cooccurrence_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/cooccurrence_guard.py),
righe 36–37:

```python
TEXT = sys.argv[1] if len(sys.argv) > 1 else "tei/text/castello-anima-teiText.xml"
TAX  = sys.argv[2] if len(sys.argv) > 2 else "tei/taxonomy/tassonomia-gh.xml"
```

Due posizionali facoltativi con un valore predefinito. L'uso è spiegato solo
nella docstring (riga 25: `Uso:  python3 cooccurrence_guard.py [TEXT_XML]
[TAXONOMY_XML]`), che però non viene mai mostrata a chi lancia lo script. E
c'è un dettaglio: queste righe stanno al livello del modulo, fuori da ogni
funzione, quindi vengono eseguite anche quando il file viene solo importato.
Il primo esercizio di oggi rifà questa interfaccia con `argparse`.

## 8. Gli esercizi di oggi

Sezione `G1` di `esercizi.py`. Le docstring dicono esattamente che cosa
costruire; qui trovi la strada.

### Esercizio 1 · `parser_cooccorrenza`

Rifai l'interfaccia di `cooccurrence_guard.py`: un parser con `prog`
`"cooccurrence_guard"`, una `description`, e due posizionali facoltativi
(`nargs="?"`), `testo` e `tassonomia`, di tipo `Path`, con i valori
predefiniti indicati nella docstring. La funzione **restituisce** il parser,
non lo usa.

```python
    parser = argparse.ArgumentParser(
        prog=___,
        description=___,
    )
    parser.add_argument("testo", nargs=___, type=___,
                        default=Path("tei/text/castello-anima-teiText.xml"),
                        help="il file TEI da controllare")
    parser.add_argument(___)
    return parser
```

<details>
<summary>Suggerimento</summary>

`nargs="?"` e `type=Path`. Il test confronta `args.testo == Path(...)`:
il valore predefinito deve quindi diventare un `Path`. Scriverlo già come
`Path(...)` è la strada più chiara (se lo scrivessi come stringa, `argparse`
lo convertirebbe comunque con il `type`). La seconda chiamata è uguale alla
prima con `"tassonomia"` e l'altro percorso.
</details>

### Esercizio 2 · `costruisci_parser`

Il parser dello strumento `conta_tei`: un posizionale `file` che accetta uno o
più percorsi, l'opzione `-e`/`--elemento` con valore predefinito `"seg"`, e
l'interruttore `-t`/`--totale`.

<details>
<summary>Suggerimento 1</summary>

Tre `add_argument`. Per il primo: `nargs="+"`, `type=Path`. Per il secondo:
le due forme del nome, poi `default="seg"`. Per il terzo:
`action="store_true"`.
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    parser = argparse.ArgumentParser(
        prog="conta_tei",
        description="Conta gli elementi TEI di uno o più file.",
    )
    parser.add_argument("file", nargs="+", type=Path, help="uno o più file TEI")
    parser.add_argument("-e", "--elemento", default="seg",
                        help="l'elemento da contare (predefinito: seg)")
    parser.add_argument("-t", "--totale", action="store_true",
                        help="stampa solo il totale")
    return parser
```
</details>

### Esercizio 3 · `main_conta`

Lo strumento vero. Legge gli argomenti con il parser dell'esercizio 2, poi per
ogni file conta gli elementi con quel nome. Per contare ti basta quello che sai
dalla settimana scorsa: `etree.parse(percorso).getroot()` dà la radice, e
`radice.iter(TEI + nome)` percorre tutti gli elementi con quel nome. `TEI` è
una costante già scritta in cima al file: `"{http://www.tei-c.org/ns/1.0}"`.

```python
    args = costruisci_parser().parse_args(argv)
    totale = 0
    for percorso in args.file:
        radice = etree.parse(percorso).getroot()
        n = len(list(radice.iter(TEI + args.elemento)))
        totale = totale + n
        if not args.totale:
            print(___)
    if args.totale:
        print(___)
    return 0
```

Il formato delle righe, dalla docstring: `3 seg  buono.xml` (numero, spazio,
elemento, **due** spazi, nome del file) oppure `5 seg in tutto`.

<details>
<summary>Suggerimento</summary>

Con le f-string: `f"{n} {args.elemento}  {percorso.name}"` e
`f"{totale} {args.elemento} in tutto"`. Nota `percorso.name`: si stampa il
nome del file, non il percorso intero.
</details>

Quando i test passano, prova a mano (dalla cartella del modulo):

```bash
python3 -c "import esercizi, sys; sys.exit(esercizi.main_conta(sys.argv[1:]))" --help
python3 -c "import esercizi, sys; sys.exit(esercizi.main_conta(sys.argv[1:]))" -e note dati/corpus/cap2.xml
python3 -c "import esercizi, sys; sys.exit(esercizi.main_conta(sys.argv[1:]))" -t dati/buono.xml dati/rotto.xml
```

L'aiuto che ottieni con il primo comando è questo (con Python 3.12 le opzioni
appaiono come `-e ELEMENTO, --elemento ELEMENTO`; dal 3.13 in forma più corta):

```
usage: conta_tei [-h] [-e ELEMENTO] [-t] file [file ...]

Conta gli elementi TEI di uno o più file.

positional arguments:
  file                  uno o più file TEI

options:
  -h, --help            show this help message and exit
  -e, --elemento ELEMENTO
                        l'elemento da contare (predefinito: seg)
  -t, --totale          stampa solo il totale
```

I test del giorno:

```bash
pytest moduli/05-script-come-strumento -k g1
```

## 9. Verifica e diario

1. Che differenza c'è fra un argomento posizionale e un'opzione?
2. Che cosa contiene `args.file` se l'argomento è dichiarato con `nargs="+"`
   e si lancia lo script con un solo file?
3. Lo script riceve un'opzione che non conosce. Che cosa succede, e con quale
   codice d'uscita?
4. Perché si scrive `def main(argv=None)` e `parse_args(argv)` invece di
   `def main()` e `parse_args()`?

<details>
<summary>Risposte</summary>

1. Il posizionale si riconosce dalla posizione e non ha trattini; l'opzione ha
   un nome che comincia con `-` o `--` e può stare in qualsiasi punto.
2. Una lista con un solo elemento, per esempio `[PosixPath('a.xml')]`.
3. `argparse` stampa l'uso e `error: unrecognized arguments: ...` su stderr ed
   esce con codice 2.
4. Perché così un test può chiamare `main([...])` con gli argomenti che vuole;
   quando lo script è lanciato, `argv` è `None` e `parse_args` legge
   `sys.argv[1:]` da solo.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 6 · G1».
