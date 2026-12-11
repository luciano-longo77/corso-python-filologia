# Settimana 8 · Giorno 2 · Il refactoring delle funzioni di comodo TEI

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è un *refactoring* e qual è la sua regola d'oro: cambiare la forma
  del codice senza cambiarne il comportamento;
- fare l'inventario di un pezzo di codice ripetuto in tanti file, con `grep`;
- riconoscere che le copie «uguali» spesso non lo sono, e decidere un
  comportamento unico;
- scrivere le funzioni del futuro modulo condiviso `tei_utils`: `q`, `ln`,
  `ana_tokens`, `seg_of`;
- verificare che uno script, dopo la modifica, produca esattamente lo stesso output.

---

## 1. Che cos'è un refactoring

**Refactoring** (in italiano si dice anche *ristrutturazione*) vuol dire
modificare l'organizzazione del codice **senza cambiare quello che fa**. Non si
aggiungono funzioni, non si correggono errori: si sposta, si rinomina, si
raccoglie. L'obiettivo è che il codice diventi più facile da leggere e da
modificare domani.

La regola d'oro è nella definizione: *senza cambiare quello che fa*. Per una
guardia vuol dire stesso output, stesse segnalazioni, stesso codice d'uscita,
prima e dopo. Se cambia qualcosa, non è più un refactoring: è una modifica di
comportamento, e va fatta a parte, di proposito, in un commit suo.

È la stessa disciplina dell'ecdotica: prima di intervenire su un testo si
collaziona, e ogni intervento si dichiara. Qui il «testimone» da rispettare è
l'output dello script.

## 2. L'inventario

Prima di raccogliere le copie, bisogna sapere **dove** sono. Il comando `grep`
cerca un testo dentro i file. Dalla cartella che contiene i tuoi repository
clonati (su Mac):

```bash
grep -rnE "^def (T|q|ln)\(|^XMLID *=" --include=*.py .
```

Si legge così:

- `-r`: cerca in tutte le sottocartelle (*ricorsivo*);
- `-n`: mostra il numero di riga;
- `-E`: il testo da cercare è un'espressione regolare (le conosci dalla
  settimana 4): `^def (T|q|ln)\(` vuol dire «una riga che comincia con
  `def T(` o `def q(` o `def ln(`»; `^XMLID *=` «una riga che comincia con
  `XMLID` e un uguale»;
- `--include=*.py`: solo i file Python;
- `.`: a partire dalla cartella corrente.

Su Windows, in PowerShell, l'equivalente è:

```powershell
Get-ChildItem -Recurse -Filter *.py | Select-String -Pattern '^def (T|q|ln)\(|^XMLID *='
```

L'uscita è una riga per ogni definizione trovata, così:

```
./castello-anima-tei-ia/.github/workflows/scripts/whitespace_guard.py:33:def T(t): return "{%s}%s" % (TEI, t)
./castello-anima-tei-ia/.github/workflows/scripts/whitespace_guard.py:34:XMLID = "{http://www.w3.org/XML/1998/namespace}id"
./bertolucci-scartafacci-tei-edition/build/migrate.py:27:def q(tag): return f"{{{TEI}}}{tag}"            # nome qualificato TEI
...
```

Contando, sui tuoi quattro repository TEI la situazione è questa:

| Che cosa | In quanti file |
|---|---|
| `def T(...)`, nome qualificato TEI | 10 |
| `def q(...)`, la stessa cosa con un altro nome | 5 |
| `def ln(...)`, nome locale | 10 |
| `XMLID = "{...}id"` | 11 |
| `def seg_of(...)` | 2 |
| `def ana_tokens(...)` | 1, più la stessa riga scritta dentro altre funzioni |

Aggiungendo `-l` al comando (`grep -rlE ...`) ottieni solo i nomi dei file,
uno per riga; e `| wc -l` in fondo li conta. Prova: a seconda di che cosa includi
nel modello, il numero di file coinvolti va da una ventina in su.

**Prova tu.** Lancia il comando sui tuoi cloni e apri due o tre dei file
trovati. Non correggere niente: oggi si guarda.

## 3. Le copie non sono uguali

Qui viene la parte istruttiva. Le funzioni hanno lo stesso scopo, ma non lo
stesso comportamento. Vediamole una per una.

### Tre modi di scrivere il nome qualificato

```python
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> "{%s}%s" % (TEI, "seg")
'{http://www.tei-c.org/ns/1.0}seg'
>>> f"{{{TEI}}}{'seg'}"
'{http://www.tei-c.org/ns/1.0}seg'
>>> "{" + TEI + "}" + "seg"
'{http://www.tei-c.org/ns/1.0}seg'
```

Danno lo stesso risultato. La prima è la formattazione «vecchio stile» con `%`:
ogni `%s` viene sostituito, in ordine, dai valori della tupla dopo il `%`. È
quella delle guardie del Castello. La seconda è una f-string in cui le graffe
**doppie** `{{` e `}}` stanno per una graffa vera (perché una graffa singola,
in una f-string, apre un'espressione): tre graffe di fila sono quindi «una
graffa vera più l'apertura di `{TEI}`». È quella di `migrate.py`. La terza
attacca quattro stringhe: è la più lunga ma la più facile da leggere, e la
useremo noi.

Qui le copie sono equivalenti: cambia solo il nome (`T` o `q`). Attenzione però
a un dettaglio: in
[guardia_apparato.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_apparato.py)
(riga 38) la costante del namespace si chiama `NS` ed è una **stringa**; in
[cit_glossa_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/cit_glossa_guard.py)
(riga 19) `NS` è un **dizionario** `{"t": "http://..."}`, quello che si passa a
`xpath`. Stesso nome, due cose diverse: copiando una riga da un file all'altro
si ottiene un errore misterioso.

### Tre comportamenti di `ln`

Qui le copie **non** sono equivalenti. Ce ne sono tre versioni:

| Versione | File | Con un commento XML |
|---|---|---|
| `etree.QName(el).localname` | 6 file (`migrate.py`, `impact_index.py`, ...) | **va in errore** |
| `e.tag.split("}")[-1] if isinstance(e.tag, str) else "?"` | 3 file (`interventi_guard.py`, ...) | restituisce `"?"` |
| `etree.QName(e).localname if isinstance(e.tag, str) else None` | 1 file (`cit_glossa_guard.py`) | restituisce `None` |

Perché i commenti? Perché `root.iter()` senza argomenti restituisce **tutto**,
anche i commenti `<!-- ... -->` e le istruzioni di elaborazione `<?xml-model ...?>`,
e per questi lxml non usa una stringa come `.tag` (l'hai visto nella settimana 5).
Proviamo con il file di prova del modulo, `dati/prova.xml`, che contiene un
commento (lancia l'interprete dalla cartella `dati`):

```python
>>> from lxml import etree
>>> root = etree.parse("prova.xml").getroot()
>>> root.tag
'{http://www.tei-c.org/ns/1.0}TEI'
>>> etree.QName(root).localname
'TEI'
>>> root.tag.split("}")[-1]
'TEI'
>>> commento = [e for e in root.iter() if not isinstance(e.tag, str)][0]
>>> commento
<!-- s1 ha entrambi gli assi -->
>>> etree.QName(commento).localname
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
  File "src/lxml/etree.pyx", line 1960, in lxml.etree.QName.__init__
ValueError: Invalid input tag of type <class '_cython_3_2_9.cython_function_or_method'>
```

(Il numero di riga e il nome del tipo possono variare con la versione di lxml.)
`etree.QName(el)` è uno strumento di lxml che scompone un nome qualificato in
namespace (`.namespace`) e nome locale (`.localname`); ma un commento non ha
nome, e QName si rifiuta.

Nei sei file con questa versione, `ln` è al sicuro solo dove chi la chiama si è
ricordato di proteggerla con `isinstance(e.tag, str) and ...` (lo fa, per
esempio, `conteggi_guard.py` a ogni chiamata). Dove manca la protezione, il
rischio è concreto. In
[redact.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/redact.py)
(righe 43–46) la funzione `processa` chiama `ln(el)` su ogni figlio, e
`for figlio in el` scorre anche i commenti: un commento XML dentro il testo
dell'opera fermerebbe lo script con il `ValueError` che hai appena visto.

Questo è il guadagno nascosto di un refactoring: mettendo le copie una accanto
all'altra, le differenze saltano fuori, e si sceglie consapevolmente.

### Due versioni di `seg_of`

[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py),
righe 39–45:

```python
def seg_of(el):
    p = el
    while p is not None:
        if p.tag == T("seg") and p.get(XMLID):
            return p.get(XMLID)
        p = p.getparent()
    return "(fuori-seg)"
```

[interventi_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/interventi_guard.py),
righe 35–40:

```python
def seg_of(e):
    p = e.getparent()
    while p is not None:
        if ln(p) == "seg" and p.get(Q("id")): return p.get(Q("id"))
        p = p.getparent()
    return "-"
```

Tre differenze:

1. la prima parte dall'elemento **stesso** (`p = el`), la seconda dal
   **genitore** (`p = e.getparent()`). Chiamate su un `<seg>`, la prima
   restituisce il suo id, la seconda quello di un `<seg>` che lo contiene;
2. la prima confronta il tag completo, la seconda il nome locale (quindi
   accetterebbe anche un `<seg>` di un altro namespace);
3. quando non trovano niente, una restituisce `"(fuori-seg)"`, l'altra `"-"`.

La terza differenza è la più interessante: le due funzioni **mescolano due
compiti**. Uno è *trovare* il `<seg>`; l'altro è *decidere che cosa stampare*
quando non c'è. Il secondo compito appartiene allo script, non alla funzione.

## 4. Decidere un comportamento unico

Ecco le scelte per il nostro modulo, ciascuna con il suo motivo.

- **`q(nome)`** con la concatenazione: chiara, nessuna graffa da contare. Il
  nome è `q` (da *qualified*), già usato nel Bertolucci e nell'edizione.
- **`ln(el)`** restituisce `None` per commenti e istruzioni di elaborazione,
  invece di andare in errore o di inventare `"?"`. `None` è il valore che in
  Python vuol dire «non c'è»; e un confronto come `ln(e) == "seg"` dà
  semplicemente `False`, senza errori.
- **`ana_tokens(el)`** restituisce la lista dei valori di `@ana` senza `#`, e
  una lista vuota se `@ana` manca. È la funzione di `impact_index.py`.
- **`seg_of(el)`** parte dall'elemento stesso, confronta il tag completo e
  restituisce `None` se non trova niente. Lo script decide che cosa stampare.

Come fa lo script a «decidere» in una riga? Con `or`, che hai usato finora solo
fra condizioni. In realtà `or` fa una cosa più generale: restituisce il primo
valore che non è «vuoto», oppure l'ultimo:

```python
>>> "s1" or "-"
's1'
>>> None or "-"
'-'
>>> "" or "-"
'-'
```

`None`, la stringa vuota, lo zero e la lista vuota contano come «falsi».
Quindi la `whitespace_guard` scriverà `seg_of(el) or "(fuori-seg)"` e la
`interventi_guard` `seg_of(e) or "-"`: ognuna conserva il proprio output, e la
funzione è una sola. È la stessa idea di `(el.get("ana") or "")`, che trovi in
`ana_tokens`: se `@ana` manca, `get` restituisce `None`, e `or ""` lo
trasforma in una stringa vuota su cui `split()` funziona.

```python
>>> s3 = root.findall(".//{http://www.tei-c.org/ns/1.0}seg")[2]
>>> s3.get("ana")
>>> s3.get("ana").split()
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
AttributeError: 'NoneType' object has no attribute 'split'
>>> (s3.get("ana") or "").split()
[]
```

(La seconda riga non mostra niente: l'interprete non stampa `None`.)

> **E la differenza «elemento stesso o genitore»?** Per `interventi_guard`, che
> chiama `seg_of` solo su elementi `<supplied>` (riga 66), non cambia niente:
> un `<supplied>` non è un `<seg>`, quindi partire da lui o dal genitore dà lo
> stesso risultato. Quando sostituirai la sua `seg_of` con la nostra, l'output
> resterà identico. È proprio il genere di ragionamento da fare **prima** di
> sostituire, e da verificare **dopo** (paragrafo 6).

## 5. Dal file degli esercizi a `tei_utils.py`

Nel corso, le funzioni di oggi le scrivi in `esercizi.py`, perché è il file che
i test caricano. Ma il loro posto definitivo è un modulo a sé. Quando i test
saranno verdi, il file `tei_utils.py` sarà fatto così:

```python
"""Funzioni di comodo per i namespace TEI, condivise da guardie e strumenti.

    from tei_utils import NS, TEI, XMLID, ana_tokens, ln, q, seg_of
"""
TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
XMLID = "{" + XML + "}id"
NS = {"tei": TEI}


def q(nome: str) -> str:
    ...  # le tue funzioni, con le loro docstring
```

Una guardia che sta nella stessa cartella lo usa con un import:

```python
from lxml import etree

from tei_utils import XMLID, q, seg_of
```

Ricordi `sys.path` (giorno 1)? Le guardie del Castello stanno tutte in
`.github/workflows/scripts/` e si lanciano da lì: un `tei_utils.py` in quella
cartella è subito importabile da tutte. Gli script di `tools/` invece no: per
loro (e per gli altri repository) serve il pacchetto installabile di venerdì.

E c'è un trucco per cambiare il meno possibile. Le guardie del Castello chiamano
la funzione `T`, non `q`. Invece di riscrivere ogni `T("seg")` del file, basta un
alias nell'import:

```python
from tei_utils import XMLID, seg_of
from tei_utils import q as T
```

Il resto del file non cambia di una virgola. È la forma `from x import y as z`
di ieri, usata per fare un refactoring **minimo**: meno righe cambiate, meno
occasioni di errore, un `git diff` che si legge in dieci secondi.

## 6. Il metodo: prima, dopo, confronto

Ecco la procedura da seguire per ogni file da ristrutturare, un file alla volta.

1. **Fotografa l'output prima.** Lancia la guardia e salva ciò che scrive in un file:

   ```bash
   python3 .github/workflows/scripts/whitespace_guard.py tei/text/castello-anima-teiText.xml > prima.txt
   echo $?
   ```

   `>` manda lo standard output in un file invece che sullo schermo; `echo $?`
   (su Windows `echo $LASTEXITCODE`) mostra il codice d'uscita: annotalo.
2. **Modifica** il file: togli le definizioni ripetute, aggiungi l'import.
3. **Fotografa l'output dopo**, con lo stesso comando, in `dopo.txt`, e
   controlla il codice d'uscita.
4. **Confronta**:

   ```bash
   git diff --no-index prima.txt dopo.txt
   ```

   `git diff --no-index` confronta due file qualsiasi, anche fuori da un
   repository, e funziona uguale su Mac e Windows. Se non stampa niente, i due
   file sono identici: il refactoring è riuscito.
5. **Commit** con un messaggio che lo dichiari: «whitespace_guard: usa
   tei_utils (nessun cambiamento di output)». Poi cancella `prima.txt` e `dopo.txt`.

Se il confronto mostra differenze, **non** «sistemare l'output»: torna indietro
(`git restore nomefile.py`) e capisci quale delle differenze del paragrafo 3 hai
toccato. Venerdì farai questa stessa verifica in forma automatica, con un test.

## 7. Nel tuo codice

[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py),
righe 47–53:

```python
# ---------- parsing tollerante ai namespace ----------
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
def ln(el): return etree.QName(el).localname
def local_iter(root, name): return (e for e in root.iter() if isinstance(e.tag,str) and ln(e)==name)

def ana_tokens(el):
    return [t.lstrip("#") for t in (el.get("ana") or "").split()]
```

- **riga 47**: un commento che fa da titolo alla sezione. «Tollerante ai
  namespace» vuol dire che le funzioni confrontano i nomi locali, quindi
  funzionano anche su file con o senza namespace TEI;
- **riga 48**: la costante `XMLID`, il nome completo dell'attributo `xml:id`;
- **riga 49**: `ln` nella versione con `QName`, cioè quella che va in errore sui
  commenti. Ma guarda la riga dopo;
- **riga 50**: `local_iter` scorre tutto l'albero e tiene solo gli elementi con
  quel nome locale. La condizione `isinstance(e.tag, str) and ln(e) == name`
  protegge `ln` dai commenti: grazie ad `and`, se la prima parte è falsa la
  seconda non viene nemmeno valutata. La protezione c'è, ma sta **fuori** dalla
  funzione, e va ricordata ogni volta. La nostra `ln` la porta dentro;
- **righe 52–53**: `ana_tokens`, identica a quella che scriverai: legge `@ana`
  (o una stringa vuota se manca), la spezza sugli spazi, toglie il `#` da ogni
  valore. La stessa riga, senza il nome di funzione, è riscritta a mano in
  [cit_glossa_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/cit_glossa_guard.py)
  (riga 67): un'altra copia che l'inventario con `grep "def "` non avrebbe
  trovato.

## 8. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`. In cima alla sezione trovi già scritte le
costanti `TEI`, `XML`, `XMLID` e `NS`: leggile, le userai. Poi le quattro
funzioni. I test lavorano su `dati/prova.xml`: aprilo e guardalo prima di
cominciare, ti servirà per capire che cosa si aspettano.

```bash
pytest moduli/07-dagli-script-al-pacchetto -k g2
```

### Esercizio 1 · `q`

Una riga: attacca la graffa aperta, `TEI`, la graffa chiusa e `nome`.

<details>
<summary>Suggerimento</summary>

`return "{" + TEI + "}" + nome`
</details>

### Esercizio 2 · `ln`

Se `el.tag` non è una stringa, restituisci `None`; altrimenti prendi la parte
dopo l'ultima graffa chiusa. `split("}")[-1]` funziona anche se non c'è nessuna
graffa (elemento senza namespace): la lista ha un solo elemento, e `[-1]` è
proprio quello.

<details>
<summary>Suggerimento</summary>

```python
    if not isinstance(el.tag, str):
        return None
    return el.tag.split("}")[-1]
```
</details>

### Esercizio 3 · `ana_tokens`

Hai già tutto nel paragrafo 7. Se ti blocchi, rileggi il paragrafo 4 sul
perché di `or ""`.

<details>
<summary>Suggerimento</summary>

Una list comprehension: per ogni `t` in `(el.get("ana") or "").split()`,
prendi `t.lstrip("#")`.
</details>

### Esercizio 4 · `seg_of`

Risali dall'elemento verso la radice con `getparent()`, finché non trovi un
`<seg>` TEI con `xml:id`. Attenzione ai due casi limite che i test controllano:
un `<seg>` **senza** `xml:id` va saltato (si continua a salire); e se arrivi in
cima senza trovare niente, `None`.

<details>
<summary>Suggerimento 1 · come si sale</summary>

`getparent()` della radice restituisce `None`. Quindi il ciclo è:

```python
    p = el
    while p is not None:
        ...
        p = p.getparent()
    return None
```
</details>

<details>
<summary>Suggerimento 2 · la condizione</summary>

```python
        if p.tag == q("seg") and p.get(XMLID):
            return p.get(XMLID)
```

`p.get(XMLID)` è `None` (cioè falso) se l'attributo manca: è il caso del `<seg>`
senza id, che viene saltato.
</details>

### Dopo i test: il tuo `tei_utils.py`

Quando i test di oggi sono verdi, crea nella cartella `prova-import` di ieri un
file `tei_utils.py` e copiaci dentro le quattro costanti e le quattro funzioni
(con `from lxml import etree` in cima solo se lo usi). Poi, dalla stessa
cartella:

```python
>>> from tei_utils import q, ln
>>> q("seg")
'{http://www.tei-c.org/ns/1.0}seg'
```

Hai il tuo primo modulo condiviso. Tienilo: venerdì diventa un pacchetto.

## 9. Verifica e diario

1. Una guardia, dopo un refactoring, trova le stesse segnalazioni ma in ordine diverso. Il refactoring è riuscito?
2. Perché la nostra `seg_of` restituisce `None` invece di `"(fuori-seg)"`?
3. Che cosa restituisce `None or "-"`? E `"s2" or "-"`?
4. Vuoi che una guardia che usa `T("seg")` passi a `tei_utils` cambiando il meno possibile. Che import scrivi?

<details>
<summary>Risposte</summary>

1. No: l'output è cambiato. Forse il cambiamento è innocuo, ma va capito e dichiarato a parte; un refactoring deve dare un output identico.
2. Perché trovare il `<seg>` e decidere che cosa stampare quando manca sono due compiti diversi: il secondo spetta allo script, che scrive `seg_of(el) or "(fuori-seg)"`.
3. `'-'`; `'s2'`.
4. `from tei_utils import q as T` (più gli altri nomi che servono, come `XMLID`).
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 8 · G2».
