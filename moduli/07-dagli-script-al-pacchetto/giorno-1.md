# Settimana 8 · Giorno 1 · Moduli e import

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa succede davvero quando Python esegue `import`, passo per passo;
- le quattro forme dell'import (`import x`, `import x as y`, `from x import y`,
  `from x import y as z`) e quale nome crea ciascuna;
- dove Python cerca i moduli (`sys.path`) e perché un file chiamato `csv.py`
  può rompere tutto;
- che cos'è un *pacchetto* e che cosa vuol dire il punto in `from . import inchiostri as INK`;
- leggere riga per riga gli import di `analisi.py` di manink.

---

## 1. Il problema della settimana

Apri due file dei tuoi repository, uno accanto all'altro. Il primo è
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py)
(righe 32–34):

```python
TEI = "http://www.tei-c.org/ns/1.0"
def T(t): return "{%s}%s" % (TEI, t)
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
```

Il secondo è
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
del Bertolucci (righe 25–28):

```python
TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
def q(tag): return f"{{{TEI}}}{tag}"            # nome qualificato TEI
def ln(el): return etree.QName(el).localname     # local-name
```

Fanno la stessa cosa con nomi diversi (`T` da una parte, `q` dall'altra) e
scritture diverse. Righe come queste stanno, con piccole varianti, in più di
venti file dei tuoi repository. Ogni volta che hai chiesto all'AI una guardia
nuova, l'AI le ha riscritte da capo, perché non esisteva un posto unico da cui
prenderle.

Il rimedio è semplice da dire: scriverle **una volta sola**, in un file a parte,
e farle *importare* da tutti gli altri. Questa settimana lo fai davvero, e
strada facendo capisci come è costruito `manink`, che invece è già organizzato
così. Oggi si comincia dal meccanismo che rende possibile tutto: `import`.

## 2. Un modulo è un file

Un **modulo** è semplicemente un file `.py`. Il suo nome, per Python, è il nome
del file senza `.py`. Non c'è altro: qualsiasi file Python che hai scritto è già
un modulo, e si può importare da un altro file.

Facciamo una prova. Crea una cartella `prova-import` (dove vuoi, per esempio
dentro la cartella del corso) e al suo interno un file `saluti.py` con questo
contenuto:

```python
"""Un modulo minimo, per vedere che cosa fa import."""
print("sto eseguendo saluti.py")

FORMULA = "Ciao"


def saluta(nome):
    return FORMULA + ", " + nome + "!"
```

Ora apri il terminale, entra nella cartella con `cd prova-import` e avvia
l'interprete con `python3`. Poi, una riga alla volta:

```python
>>> import saluti
sto eseguendo saluti.py
>>> saluti.saluta("Teresa")
'Ciao, Teresa!'
>>> saluti.FORMULA
'Ciao'
```

Che cosa hai visto:

- `import saluti` ha **eseguito** il file `saluti.py` dall'alto in basso: per
  questo è comparsa la scritta della `print`. La riga `def saluta(...)` non ha
  stampato niente, perché definire una funzione non la esegue: la prepara;
- dopo l'import esiste un nome nuovo, `saluti`, che indica il modulo. Tutto ciò
  che il file ha definito (variabili, funzioni) si raggiunge con il punto:
  `saluti.saluta`, `saluti.FORMULA`. Si dice che sono **attributi** del modulo,
  come `.name` e `.stem` erano attributi di un `Path`.

## 3. Che cosa fa `import`, passo per passo

Quando Python incontra `import saluti` fa quattro cose, in quest'ordine:

1. **Controlla se l'ha già importato.** Python tiene un registro dei moduli già
   caricati, `sys.modules` (un dizionario: nome → modulo). Se `saluti` c'è
   già, salta al punto 4.
2. **Cerca il file** `saluti.py` in un elenco di cartelle (lo vediamo al
   paragrafo 5).
3. **Esegue il file**, una volta sola, e raccoglie tutto ciò che il file ha
   definito in un oggetto *modulo*, che registra in `sys.modules`.
4. **Dà un nome** a quel modulo nel file che ha chiesto l'import.

Il punto 1 si vede subito. Ripeti l'import nella stessa sessione:

```python
>>> import saluti
>>> import sys
>>> "saluti" in sys.modules
True
```

Questa volta niente scritta: il file non è stato eseguito di nuovo.

> **Trappola frequente.** Se, con l'interprete ancora aperto, modifichi
> `saluti.py` e rifai `import saluti`, **non** vedi la modifica: Python usa la
> copia già caricata. Esci dall'interprete (`exit()`) e rientra. Ti capiterà
> durante gli esercizi della settimana: se una correzione «non ha effetto»,
> la prima cosa da sospettare è questa.

Il modulo sa anche da dove viene:

```python
>>> saluti.__name__
'saluti'
>>> saluti.__file__
'/Users/.../prova-import/saluti.py'
```

`__name__` è il nome del modulo; `__file__` il percorso completo del file (sul
tuo computer sarà diverso, e su Windows con le barre rovesciate). Sono gli
stessi `__name__` e `__file__` che hai incontrato nella settimana 1: lì li
leggevi dall'interno del file, qui dall'esterno.

## 4. Le quattro forme dell'import

Nel tuo codice trovi l'import scritto in quattro modi. Cambia solo **quale nome**
viene creato nel file che importa.

| Forma | Nome creato | Si usa come |
|---|---|---|
| `import saluti` | `saluti` | `saluti.saluta("Anna")` |
| `import saluti as S` | `S` | `S.saluta("Anna")` |
| `from saluti import saluta` | `saluta` | `saluta("Anna")` |
| `from saluti import saluta as sal` | `sal` | `sal("Anna")` |

Provale:

```python
>>> from saluti import saluta
>>> saluta("Anna")
'Ciao, Anna!'
>>> import saluti as S
>>> S.saluta("Luciano")
'Ciao, Luciano!'
```

In tutti e quattro i casi il file viene eseguito una volta sola e il modulo è lo
stesso: cambia soltanto l'etichetta che ti resta in mano.

- **`as`** dà un nome diverso, di solito più corto. Hai già visto
  `import datetime as dt` in `xlsx_to_csv.py`; in manink c'è `import numpy as np`,
  la convenzione universale per numpy.
- **`from ... import ...`** prende dal modulo solo alcuni nomi e li mette
  direttamente a disposizione. Se ne possono prendere più d'uno, separati da
  virgole: `from dataclasses import asdict, dataclass, field`.

Quale scegliere? Una regola pratica:

- `import modulo` quando usi molte cose del modulo, o quando il nome del modulo
  aiuta a capire da dove viene una funzione (`sys.exit` dice più di `exit`);
- `from modulo import nome` per pochi nomi usati spesso (`Path`, `etree`);
- `as` quando il nome è lungo o quando due moduli si chiamerebbero uguale.

Esiste anche una quinta forma, `from saluti import *` («prendi tutto»). Evitala:
riempie il file di nomi senza dire da dove vengono, e se due moduli definiscono
lo stesso nome il secondo copre il primo senza avvisarti. ruff la segnala.

Se il modulo non esiste, Python lo dice chiaramente:

```python
>>> import salutti
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
ModuleNotFoundError: No module named 'salutti'
```

`ModuleNotFoundError` ha quasi sempre una di tre cause: un errore di battitura;
una libreria non installata (o installata in un altro ambiente: hai attivato la
`.venv`?); oppure un file che esiste ma sta in una cartella dove Python non
guarda. La terza ci porta al paragrafo successivo.

## 5. Dove cerca Python: `sys.path`

Python non cerca i moduli in tutto il computer: guarda in un elenco preciso di
cartelle, nell'ordine, e si ferma alla prima che contiene il file giusto.
L'elenco è `sys.path`:

```python
>>> import sys
>>> for cartella in sys.path:
...     print(repr(cartella))
...
''
'/usr/local/lib/python312.zip'
'/usr/local/lib/python3.12'
'/usr/local/lib/python3.12/lib-dynload'
'/Users/.../corso-python-filologia/.venv/lib/python3.12/site-packages'
```

(I percorsi esatti dipendono dal tuo computer.) Si legge così:

1. il primo elemento è la cartella **dello script che hai lanciato**; quando
   usi l'interprete interattivo è `''`, cioè la cartella corrente. Per questo
   `import saluti` ha funzionato: eri nella cartella di `saluti.py`;
2. poi le cartelle della **libreria standard** (`sys`, `csv`, `pathlib`...);
3. infine `site-packages`, dove `pip` installa le librerie (`lxml`,
   `openpyxl`, `pytest`). Nota che è *dentro* `.venv`: ecco perché, con
   l'ambiente non attivo, `import lxml` fallisce.

Due conseguenze pratiche, molto concrete per te.

**Prima conseguenza: gli script vedono i file della loro cartella.** Nel
workflow del Castello,
[main.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/main.yml)
(riga 166), una guardia si lancia così:

```bash
python3 .github/workflows/scripts/cooccurrence_guard.py "$f"
```

Mentre gira, il primo elemento di `sys.path` è `.github/workflows/scripts/`.
Quindi un file `tei_utils.py` messo **in quella cartella** sarebbe importabile
da tutte le guardie che ci stanno accanto, senza installare niente. Ma non
dagli script di `tools/`, che stanno in un'altra cartella. Tienilo a mente: è
il motivo per cui venerdì faremo di `tei_utils` un pacchetto installabile.

**Seconda conseguenza: un tuo file può nascondere un modulo vero.** Poiché la
cartella dello script viene **prima** della libreria standard, se chiami un tuo
file `csv.py` (o `xml.py`, `json.py`, `re.py`...) sarà lui a essere importato al
posto del modulo vero. Prova: in `prova-import` crea `csv.py` con dentro solo
`print("sono il TUO csv.py")`, e un file `leggi.py` con:

```python
import csv
print(csv.reader)
```

```bash
python3 leggi.py
```

```
sono il TUO csv.py
Traceback (most recent call last):
  File ".../prova-import/leggi.py", line 2, in <module>
    print(csv.reader)
          ^^^^^^^^^^
AttributeError: module 'csv' has no attribute 'reader'
```

Con Python 3.13 il messaggio aggiunge anche un consiglio prezioso:
`(consider renaming '.../csv.py' since it has the same name as the standard
library module named 'csv' ...)`. Con le versioni precedenti no, e l'errore
sembra incomprensibile. Regola: **mai** chiamare un tuo file come un modulo
della libreria standard o come una libreria che usi. Poi cancella `csv.py`.

## 6. `__name__`, di nuovo

Nella settimana 1 hai imparato a chiudere gli script con:

```python
if __name__ == "__main__":
    main()
```

Ora puoi capire fino in fondo perché funziona. Quando un file viene
**importato**, `__name__` vale il nome del modulo (`'saluti'`, come hai visto).
Quando viene **lanciato** con `python3 file.py`, Python gli dà invece il nome
speciale `'__main__'`. Quindi quel blocco è eseguito solo nel secondo caso.

È esattamente ciò che ti servirà questa settimana: un file che contiene funzioni
utili **e** può essere lanciato come script. Se manca il blocco `if`, importare
il file per usarne una funzione farebbe partire lo script intero, con i suoi
`sys.exit`. Molti dei tuoi script, per esempio le guardie che cominciano con
`TEXT = sys.argv[1] ...` e `R = etree.parse(TEXT)` subito dopo gli import, non
si possono importare per questo: fanno tutto il lavoro appena vengono letti.

## 7. Pacchetti: cartelle di moduli

Quando i moduli diventano tanti, si raccolgono in una cartella. Una cartella di
moduli con dentro un file `__init__.py` si chiama **pacchetto**. `manink` è un
pacchetto:

```
src/manink/
    __init__.py
    __main__.py
    analisi.py
    cli.py
    inchiostri.py
    parametri.py
    ...
```

Ogni file della cartella si importa con il nome del pacchetto, un punto, e il
nome del file: `import manink.parametri`, oppure `from manink import parametri`,
oppure `from manink.parametri import Parametri`. Il punto nei nomi dei moduli
corrisponde alla barra nei percorsi: `manink.parametri` è `manink/parametri.py`.
Il primo esercizio di oggi è proprio questa traduzione.

E `__init__.py`? È il file che Python esegue **per primo** quando importi il
pacchetto o un suo modulo. Può essere vuoto, oppure contenere quello che deve
essere disponibile come `manink.qualcosa`. Quello di manink,
[\_\_init\_\_.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/__init__.py),
contiene una docstring e una riga sola (riga 6):

```python
__version__ = "1.3.0"
```

Così `manink.__version__` dice quale versione è installata. È una convenzione
diffusa: anche `lxml.__version__` esiste.

Accanto c'è
[\_\_main\_\_.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/__main__.py),
tre righe:

```python
from .cli import main

main()
```

È il file che Python esegue quando scrivi `python3 -m manink`: l'opzione `-m`
vuol dire «lancia questo modulo (o pacchetto) come script, cercandolo in
`sys.path`». È lo stesso `-m` di `python3 -m venv` e `python3 -m pytest`: anche
`venv` e `pytest` sono moduli lanciati così.

**Prova tu.** In `prova-import` crea una cartella `pacco` con tre file:

`pacco/__init__.py`:

```python
"""Pacchetto di prova."""
print("eseguo pacco/__init__.py")
VERSIONE = "0.1"
```

`pacco/aiuti.py`:

```python
def doppio(x):
    return 2 * x
```

`pacco/principale.py`:

```python
from . import aiuti as A
from .aiuti import doppio


def usa():
    return A.doppio(2), doppio(3)
```

Poi, dalla cartella `prova-import`:

```python
>>> import pacco.principale
eseguo pacco/__init__.py
>>> pacco.principale.usa()
(4, 6)
>>> pacco.VERSIONE
'0.1'
```

`__init__.py` è stato eseguito per primo, anche se hai chiesto `principale`.

## 8. Gli import relativi: il punto

In `principale.py` hai scritto `from . import aiuti as A`. Il punto da solo vuol
dire «**il pacchetto in cui mi trovo**». Quindi:

- `from . import aiuti` = «dal mio pacchetto, importa il modulo `aiuti`»;
- `from .aiuti import doppio` = «dal modulo `aiuti` del mio pacchetto, prendi `doppio`»;
- due punti, `from .. import x`, salirebbero al pacchetto che contiene il mio
  (in manink non serve).

Si chiamano **import relativi**, contrapposti agli import *assoluti* come
`import manink.aiuti`, che partono dal nome completo. Il vantaggio dei relativi:
il pacchetto non ha bisogno di conoscere il proprio nome, e se un giorno
`manink` si chiamasse diversamente i suoi file non andrebbero toccati.

C'è un limite importante: gli import relativi funzionano **solo dentro un
pacchetto importato come tale**. Se lanci direttamente il file:

```bash
python3 pacco/principale.py
```

```
Traceback (most recent call last):
  File ".../prova-import/pacco/principale.py", line 1, in <module>
    from . import aiuti as A
ImportError: attempted relative import with no known parent package
```

«Import relativo tentato senza un pacchetto genitore noto»: lanciato così, il
file è un semplice script e non sa di appartenere a `pacco`. La strada giusta è
`python3 -m pacco.principale`, oppure (come fa manink) un comando installato che
entra dal pacchetto. Questo errore è tra i più frequenti quando si comincia a
dividere il codice in più file: adesso sai da dove viene.

## 9. L'ordine degli import

La convenzione, che ruff controlla con il codice `I001`, divide gli import in
tre gruppi separati da una riga vuota, ciascuno in ordine alfabetico:

1. **libreria standard** (`import sys`, `from pathlib import Path`);
2. **librerie esterne**, installate con pip (`import numpy as np`, `from lxml import etree`);
3. **moduli del progetto stesso**, spesso con import relativi (`from . import inchiostri as INK`).

Così, a colpo d'occhio, chi legge sa che cosa va installato e che cosa no.
Python stesso conosce l'elenco dei moduli della libreria standard, in
`sys.stdlib_module_names` (un insieme di circa 300 nomi):

```python
>>> "os" in sys.stdlib_module_names
True
>>> "tomllib" in sys.stdlib_module_names
True
>>> "lxml" in sys.stdlib_module_names
False
```

Ti servirà per il terzo esercizio.

## 10. Nel tuo codice

Ecco le righe 1–21 di
[analisi.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/analisi.py),
il cuore di manink:

```python
"""Pipeline: lotto di immagini -> inchiostri comuni al lotto -> segmenti -> mani."""
from __future__ import annotations

import datetime as dt
import os
import platform
from dataclasses import asdict, dataclass, field

import cv2
import numpy as np

from . import __version__
from . import binarizza as B
from . import confronto as CONF
from . import foglio as FO
from . import immagine as IM
from . import inchiostri as INK
from . import mani as MANI
from . import righe as R
from . import vlad as V
from .parametri import Parametri
```

Riga per riga:

- **riga 1**: la docstring del modulo, in una riga: dice che cosa fa il file;
- **riga 2**: `from __future__ import annotations` è un import speciale, che
  cambia il modo in cui Python tratta le annotazioni di tipo. Lo spieghiamo
  giovedì;
- **righe 4–7**: primo gruppo, libreria standard. `datetime` con l'alias `dt`;
  da `dataclasses` tre nomi, che vedremo mercoledì;
- **righe 9–10**: secondo gruppo, librerie esterne: `cv2` (è il nome con cui si
  importa OpenCV, anche se su pip si installa come `opencv-python-headless`:
  nome del pacchetto pip e nome dell'import non coincidono sempre) e numpy;
- **righe 12–20**: terzo gruppo, il pacchetto stesso. `from . import __version__`
  prende la variabile definita in `__init__.py`; le altre righe importano i
  moduli fratelli con un alias corto in maiuscolo. Nel resto del file troverai
  `INK.campiona(...)` (riga 266) o `INK.raggruppa(...)` (riga 272): l'alias dice
  subito che la funzione viene da `inchiostri.py`. Nota anche `R` per `righe`:
  senza alias, il nome `righe` sarebbe in conflitto con le tante variabili
  `righe` che un programma del genere usa;
- **riga 21**: da `parametri.py` si prende solo la classe `Parametri`.

Leggi ora le righe 19–24 di
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py):

```python
def _analizza(a):
    from . import analisi, rapporto
    from . import immagine as IM
    from . import parametri as P

    par = P.carica(a.parametri)
```

Qui gli import stanno **dentro** una funzione. È lecito: vengono eseguiti solo
quando la funzione viene chiamata. Lo scopo è la velocità: `analisi` carica
numpy, OpenCV e scikit-learn, che richiedono qualche secondo. Se scrivi
`manink --version` o `manink parametri`, non serve caricarli, e il comando
risponde subito. È un'eccezione ragionata alla regola «import in cima al file».

## 11. Gli esercizi di oggi

Sezione `G1` di `moduli/07-dagli-script-al-pacchetto/esercizi.py`. Oggi
lavori sul codice come **testo**: è un modo per esercitarti a leggere gli import
con occhio da Python.

```bash
pytest moduli/07-dagli-script-al-pacchetto -k g1
```

### Esercizio 1 · `nome_da_percorso`

Dato il percorso di un file `.py` e la cartella da cui partono gli import,
restituisce il nome con cui il file si importa: `"src/manink/analisi.py"` con
radice `"src"` diventa `"manink.analisi"`; un `__init__.py` prende il nome della
sua cartella (`"src/manink/__init__.py"` diventa `"manink"`).

Ti servono tre strumenti di `Path`:

```python
>>> from pathlib import Path
>>> p = Path("src/manink/analisi.py")
>>> p.relative_to("src")
PosixPath('manink/analisi.py')
>>> p.relative_to("src").with_suffix("")
PosixPath('manink/analisi')
>>> p.relative_to("src").with_suffix("").parts
('manink', 'analisi')
```

- `relative_to(radice)` toglie la radice dall'inizio del percorso (su Windows
  vedrai `WindowsPath` invece di `PosixPath`: è lo stesso). Se il percorso non
  comincia con la radice, Python protesta con `ValueError: ... is not in the
  subpath of ...`;
- `with_suffix("")` sostituisce l'estensione con niente, cioè la toglie;
- `parts` è la tupla dei pezzi del percorso.

Restano due passi: se l'ultimo pezzo è `"__init__"` va tolto (una fetta
`[:-1]` toglie l'ultimo elemento), e i pezzi vanno uniti con dei punti
(`".".join(...)`).

<details>
<summary>Suggerimento 1</summary>

Converti la tupla in lista con `list(...)`, così puoi sostituirla con una
fetta: `parti = list(relativo.parts)`.
</details>

<details>
<summary>Suggerimento 2 · lo scheletro</summary>

```python
    relativo = Path(percorso).relative_to(radice).with_suffix("")
    parti = list(relativo.parts)
    if parti[-1] == ___:
        parti = parti[:-1]
    return ___.join(parti)
```
</details>

### Esercizio 2 · `moduli_importati`

Riceve il **testo** di un file Python e restituisce la lista dei moduli
importati, nell'ordine in cui compaiono e senza ripetizioni. Le regole sono
nella docstring; in sintesi:

- si guardano solo le righe che cominciano (senza spazi davanti) con
  `"import "` o con `"from "`: gli import rientrati, dentro le funzioni come in
  `cli.py`, si ignorano;
- `import argparse, re, sys` dà tre moduli; `import datetime as dt` dà
  `datetime` (l'alias non conta);
- `from X import ...` dà `X`, qualunque cosa venga dopo: `from lxml import etree`
  dà `lxml`, `from . import inchiostri as INK` dà `"."`, `from .parametri import Parametri`
  dà `".parametri"`.

Strumenti utili, tutti già visti:

```python
>>> "import argparse, re, sys".removeprefix("import ")
'argparse, re, sys'
>>> "datetime as dt".split(" as ")
['datetime', 'dt']
>>> " re".split(" as ")[0].strip()
're'
>>> "from lxml import etree".split()
['from', 'lxml', 'import', 'etree']
```

`removeprefix` toglie un prefisso se c'è (e se non c'è restituisce la stringa
com'era); `split()` senza argomenti spezza sugli spazi.

<details>
<summary>Suggerimento 1 · la struttura</summary>

Per ogni riga calcola una lista `nomi` (uno o più moduli), poi aggiungi a
`trovati` quelli che non ci sono ancora:

```python
    trovati = []
    for riga in codice.splitlines():
        if riga.startswith("import "):
            ...
        elif riga.startswith("from "):
            ...
        else:
            continue
        for nome in nomi:
            if nome not in trovati:
                trovati.append(nome)
    return trovati
```
</details>

<details>
<summary>Suggerimento 2 · i due casi</summary>

```python
        if riga.startswith("import "):
            pezzi = riga.removeprefix("import ").split(",")
            nomi = [pezzo.split(" as ")[0].strip() for pezzo in pezzi]
        elif riga.startswith("from "):
            nomi = [riga.split()[1]]
```
</details>

Quando i test passano, prova la tua funzione su un file vero (se hai clonato
manink accanto al corso):

```python
>>> from pathlib import Path
>>> import esercizi
>>> testo = Path("../../../manink-manoscritti/src/manink/analisi.py").read_text(encoding="utf-8")
>>> esercizi.moduli_importati(testo)
```

(Da lanciare con l'interprete aperto nella cartella del modulo; adatta il
percorso a dove hai clonato manink.)

### Esercizio 3 · `classifica`

Divide una lista di nomi di modulo in tre gruppi: `"standard"`, `"relativi"`,
`"altri"`. Un nome è relativo se comincia con un punto; è della libreria
standard se la sua prima parte (`"os.path"` → `"os"`) sta in
`sys.stdlib_module_names`; tutto il resto è `"altri"`. Le tre chiavi devono
esserci sempre, anche vuote: per questo conviene **partire** dal dizionario con
tre liste vuote e riempirlo.

<details>
<summary>Suggerimento</summary>

```python
    gruppi = {"standard": [], "relativi": [], "altri": []}
    for nome in moduli:
        if nome.startswith("."):
            gruppi["relativi"].append(nome)
        elif nome.split(".")[0] in sys.stdlib_module_names:
            gruppi[___].append(nome)
        else:
            gruppi[___].append(nome)
    return gruppi
```

L'ordine dei controlli conta: `"."` diviso al punto dà `["", ""]`, quindi il
caso relativo va controllato per primo.
</details>

Insieme, le funzioni 2 e 3 sono un piccolo strumento di diagnosi: dato uno
script, ti dicono che cosa va installato per farlo girare.

## 12. Verifica e diario

1. Scrivi `import saluti` due volte nella stessa sessione. Quante volte viene eseguito `saluti.py`, e perché?
2. Che nome crea `from lxml import etree`? E `import numpy as np`?
3. Hai un file `tools/tei_utils.py` e lanci `python3 .github/workflows/scripts/guardia.py`, che contiene `import tei_utils`. Che errore ti aspetti, e perché?
4. Perché `python3 src/manink/cli.py` fallirebbe con `ImportError: attempted relative import with no known parent package`?

<details>
<summary>Risposte</summary>

1. Una sola: al secondo import Python trova il modulo in `sys.modules` e lo riusa.
2. `etree`; `np`.
3. `ModuleNotFoundError: No module named 'tei_utils'`: la cartella dello script è `.github/workflows/scripts/`, e `tools/` non è in `sys.path`.
4. Perché `cli.py` usa import relativi (`from . import __version__`) e, lanciato direttamente, non sa di far parte del pacchetto `manink`. Si lancia con `python3 -m manink` o con il comando `manink`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 8 · G1». Quando hai finito
puoi cancellare la cartella `prova-import`.
