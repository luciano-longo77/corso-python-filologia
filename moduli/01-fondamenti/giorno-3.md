# Settimana 2 · Giorno 3 · Dizionari e insiemi: i vocabolari controllati

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- leggere un dizionario senza farlo esplodere quando la chiave manca (`get`, `in`);
- scorrere un dizionario coppia per coppia con `items`;
- che cos'è un insieme e perché è la forma naturale di un vocabolario chiuso;
- trovare i valori fuori vocabolario con una differenza fra insiemi, e metterli in
  ordine con `sorted`;
- contare le occorrenze e trovare i duplicati, gli `xml:id` ripetuti per esempio.

---

## 1. Due domande, due strumenti

Ogni progetto TEI ha i suoi **vocabolari controllati**: i valori ammessi per
`@medium`, per `@type` di `<add>` e `<del>`, per `@rend`, per `@cert`. E ogni
volta che un programma controlla o corregge un file, si fa una di queste due
domande:

1. **«Questo valore è ammesso?»** La risposta è sì o no. Per rispondere basta
   l'elenco dei valori validi, senza ordine e senza ripetizioni: in Python è un
   **insieme** (*set*).
2. **«Con che cosa lo sostituisco?»** Qui ogni valore vecchio va associato a un
   valore nuovo: è una tabella a due colonne, cioè un **dizionario**.

`migrate.py` degli Scartafacci usa esattamente questa coppia per `@medium`:
`MEDIUM_VALIDI` è un insieme, `MEDIUM_MAP` un dizionario. Oggi li costruisci e li
usi entrambi. Cominciamo dal dizionario, che conosci già un po'.

## 2. I dizionari a fondo

Un dizionario associa a ogni **chiave** un **valore**. Si scrive fra graffe, con
coppie `chiave: valore` separate da virgole. Quando è lungo, si va a capo dopo
le virgole: dentro le parentesi Python non si preoccupa degli a capo.

```python
>>> medium_map = {
...     "black_ink": "inchiostro-nero",
...     "pencil": "matita-grigia",
...     "typescript": "dattiloscritto",
... }
>>> medium_map["pencil"]
'matita-grigia'
>>> len(medium_map)
3
```

### Quando la chiave non c'è

Chiedere una chiave che non esiste con le parentesi quadre è un errore:

```python
>>> medium_map["seppia"]
KeyError: 'seppia'
```

`KeyError` vuol dire «chiave assente», e il messaggio ti dice quale. In uno
script che legge dati veri, dove prima o poi compare un valore inatteso, questo
errore ferma tutto. Hai due modi per evitarlo.

**Chiedere prima, con `in`.** Su un dizionario, `in` controlla le **chiavi** (non
i valori):

```python
>>> "pencil" in medium_map
True
>>> "seppia" in medium_map
False
>>> "matita-grigia" in medium_map
False
```

L'ultimo è `False` perché `"matita-grigia"` è un valore, non una chiave.

**Usare `get`.** Il metodo `get` restituisce il valore se la chiave c'è, e `None`
se non c'è, senza errori:

```python
>>> medium_map.get("pencil")
'matita-grigia'
>>> print(medium_map.get("seppia"))
None
```

(Nell'interprete, un risultato `None` non viene mostrato: per vederlo serve
`print`.)

A `get` si può dare un secondo argomento: il valore da restituire al posto di
`None` quando la chiave manca.

```python
>>> medium_map.get("seppia", "(da verificare)")
'(da verificare)'
```

Quale scegliere? Le parentesi quadre quando la chiave **deve** esserci (e se non
c'è, è giusto che il programma si fermi: è un errore nei dati o nel codice); `get`
quando l'assenza è un caso normale, da gestire.

### Aggiungere e sostituire

L'assegnazione con le parentesi quadre aggiunge la chiave se non c'è, e
sostituisce il valore se c'è già. Le chiavi sono **uniche**: un dizionario non
può avere due volte la stessa chiave.

```python
>>> medium_map["nero"] = "inchiostro-nero"
>>> medium_map["pencil"] = "matita"
>>> medium_map["pencil"]
'matita'
>>> len(medium_map)
4
```

### Scorrere un dizionario

Un `for` su un dizionario scorre le chiavi, nell'ordine in cui sono state
inserite. Più spesso ti servono chiave e valore insieme: il metodo `items()`
fornisce le coppie, che spacchetti in due nomi come con `enumerate`.

```python
>>> ancore = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
>>> for banda in ancore:
...     print(banda)
...
alta
media
bassa
>>> for banda, valore in ancore.items():
...     print(f"{banda:<6} {valore:.3f}")
...
alta   0.850
media  0.675
bassa  0.400
```

Esistono anche `keys()` (solo le chiavi) e `values()` (solo i valori). Per vederli
come lista, si passano a `list`:

```python
>>> list(ancore.values())
[0.85, 0.675, 0.4]
```

### Che cosa può essere una chiave, che cosa un valore

Un valore può essere qualunque cosa: un numero, una stringa, una lista, un altro
dizionario. Una chiave invece deve essere un valore che **non cambia**: stringhe,
numeri, tuple vanno bene; liste no.

Le tuple come chiave sono utilissime quando la chiave ha due parti. Le vedrai fra
poco in `attr_values_guard.py`, dove la chiave è la coppia (elemento, attributo):

```python
>>> ammessi = {("del", "rend"): "strikethrough erased", ("hi", "rend"): "italic bold"}
>>> ammessi[("del", "rend")]
'strikethrough erased'
```

### Contare con un dizionario

Ecco uno schema che userai spesso: contare quante volte compare ogni valore.
Parti da un dizionario vuoto e, per ogni valore, aumenti di uno il suo conteggio.
Il problema è la prima volta: il valore non è ancora nel dizionario, e
`conteggi[v] + 1` darebbe `KeyError`. Con `get(v, 0)` la prima volta ottieni 0.

```python
>>> conteggi = {}
>>> for tipo in ["del", "add", "del"]:
...     conteggi[tipo] = conteggi.get(tipo, 0) + 1
...
>>> conteggi
{'del': 2, 'add': 1}
```

Segui il ciclo a mano:

| giro | `tipo` | `conteggi.get(tipo, 0)` | dopo l'assegnazione |
|---|---|---|---|
| 1 | `"del"` | 0 | `{'del': 1}` |
| 2 | `"add"` | 0 | `{'del': 1, 'add': 1}` |
| 3 | `"del"` | 1 | `{'del': 2, 'add': 1}` |

> Python ha uno strumento già pronto per contare, `collections.Counter`: lo
> vedremo nella settimana 10. Saper scrivere il conteggio a mano ti serve per
> capire che cosa fa, e per leggere il codice che non lo usa.

## 3. Gli insiemi

Un **insieme** è una raccolta di valori **senza ripetizioni** e **senza ordine**.
Si scrive fra graffe, come un dizionario, ma con valori singoli invece di coppie:

```python
>>> medium_validi = {"inchiostro-nero", "inchiostro-blu", "matita-grigia", "dattiloscritto"}
>>> "matita-grigia" in medium_validi
True
>>> "seppia" in medium_validi
False
>>> len(medium_validi)
4
```

Le ripetizioni spariscono da sole, ed è uno degli usi più comuni: trasformare una
lista in insieme con `set(...)` per togliere i doppioni.

```python
>>> testimoni = ["T1", "T2", "T1", "T1"]
>>> len(set(testimoni))
2
```

> **L'insieme vuoto.** `{}` non è un insieme vuoto: è un **dizionario** vuoto (i
> dizionari sono venuti prima, e si sono presi le graffe). L'insieme vuoto si
> scrive `set()`.
>
> ```python
> >>> type({})
> <class 'dict'>
> >>> type(set())
> <class 'set'>
> ```

### Senza ordine vuol dire senza indici

Un insieme non ha un primo elemento, quindi niente indici:

```python
>>> sigle = {"T1", "T2"}
>>> sigle[0]
TypeError: 'set' object is not subscriptable
```

(«l'oggetto `set` non si può indicizzare».) E se stampi un insieme di più
elementi, l'ordine in cui li vedi può cambiare da un'esecuzione all'altra. Per
questo, quando un insieme deve finire in un messaggio o in un file, lo si passa
prima a **`sorted`**, che restituisce una **lista** ordinata:

```python
>>> sorted({"seppia", "nero", "matita"})
['matita', 'nero', 'seppia']
```

`sorted` funziona su qualunque raccolta (liste, insiemi, le chiavi di un
dizionario) e restituisce sempre una lista nuova, senza toccare l'originale. Le
stringhe si ordinano carattere per carattere, secondo il codice di ogni carattere,
il che ha due conseguenze da conoscere:

```python
>>> sorted(["t1", "T2", "Tc"])
['T2', 'Tc', 't1']
>>> sorted(["s10", "s2", "s1"])
['s1', 's10', 's2']
```

Le maiuscole vengono prima delle minuscole, e i numeri dentro le stringhe **non**
si ordinano come numeri: `"s10"` viene prima di `"s2"` perché `"1"` viene prima
di `"2"`. Per un controllo va benissimo (l'importante è che l'ordine sia sempre
lo stesso); per un indice da pubblicare, no.

### Aggiungere

Un insieme cambia, come una lista: si aggiunge con `add` (non `append`, perché non
c'è un «in fondo»).

```python
>>> visti = set()
>>> visti.add("s1")
>>> visti.add("s1")
>>> visti
{'s1'}
```

Aggiungere un valore che c'è già non fa niente.

### Le operazioni fra insiemi

Qui gli insiemi mostrano tutta la loro forza. Con due insiemi, puoi chiedere:

- **differenza** `a - b`: gli elementi di `a` che **non** sono in `b`;
- **unione** `a | b`: gli elementi che sono in almeno uno dei due;
- **intersezione** `a & b`: gli elementi che sono in tutti e due.

```python
>>> nel_file = {"matita-grigia", "nero", "seppia"}
>>> sorted(nel_file - medium_validi)
['nero', 'seppia']
>>> sorted(nel_file & medium_validi)
['matita-grigia']
>>> sorted({"T1", "T2"} | {"T2", "Tc"})
['T1', 'T2', 'Tc']
```

La prima riga risponde in un colpo alla domanda di ogni guardia: **quali valori
del file sono fuori vocabolario?** Nessun ciclo, nessun `if`.

Le operazioni vogliono un insieme da entrambi i lati. Con una lista, Python
protesta:

```python
>>> ["nero", "seppia"] - medium_validi
TypeError: unsupported operand type(s) for -: 'list' and 'set'
```

(«operazione `-` non supportata fra una lista e un insieme».) La correzione è
trasformare prima la lista: `set(["nero", "seppia"]) - medium_validi`.

Due insiemi si confrontano con `==`: sono uguali se contengono gli stessi elementi,
in qualunque ordine siano stati scritti.

```python
>>> {"T1", "T2"} == {"T2", "T1"}
True
```

**Prova tu.** Con `header = {"alta", "media", "bassa"}` e
`rubrica = {"alta", "media", "bassa", "critica"}`, trova con un'operazione le
bande che sono nella rubrica ma non nell'header.

## 4. Lo schema «visti»: trovare i doppioni

Gli insiemi servono anche a ricordarsi che cosa si è già incontrato durante un
ciclo. È lo schema per trovare gli `xml:id` duplicati:

```python
>>> ids = ["s1", "s2", "s1", "s3", "s1"]
>>> visti = set()
>>> doppi = set()
>>> for i in ids:
...     if i in visti:
...         doppi.add(i)
...     visti.add(i)
...
>>> sorted(doppi)
['s1']
```

Ogni giro: se l'identificativo è già fra i `visti`, è un doppione; in ogni caso,
da adesso è visto. `doppi` è anch'esso un insieme, così `s1`, che compare tre
volte, viene segnalato una volta sola.

Perché un insieme e non una lista per `visti`? Funzionerebbe anche una lista, ma
`in` su una lista guarda gli elementi uno per uno, mentre su un insieme (e sulle
chiavi di un dizionario) trova la risposta quasi subito, comunque sia grande.
Con le migliaia di `xml:id` del Castello la differenza si sente.

## 5. Nel tuo codice

### Il vocabolario di `@medium` in `migrate.py`

In
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
(righe 30–38) il vocabolario è dichiarato una volta, in cima al file:

```python
# Vocabolari controllati del progetto
MEDIUM_VALIDI = {"inchiostro-nero", "inchiostro-blu", "matita-grigia", "dattiloscritto"}
MEDIUM_MAP = {
    "black_ink_1": "inchiostro-nero", "black_ink": "inchiostro-nero",
    "inchiostro_nero": "inchiostro-nero", "nero": "inchiostro-nero",
    "grey_pencil_1": "matita-grigia", "grey_pencil": "matita-grigia",
    "pencil": "matita-grigia", "matita": "matita-grigia",
    "blue_ink": "inchiostro-blu", "typescript": "dattiloscritto",
}
```

Un insieme per «è ammesso?», un dizionario per «con che cosa lo sostituisco?».
I nomi in maiuscolo dicono che sono costanti. Più valori vecchi portano allo
stesso valore nuovo: le chiavi sono uniche, i valori no.

E alle righe 101–112, la correzione F5 li usa:

```python
    # — F5. handNote/@medium: vocabolario controllato ---------------------------
    for hn in root.iter(q("handNote")):
        m = hn.get("medium")
        if not m:
            continue
        if "+" in m or ("ink" in m.lower() and "pencil" in m.lower()):
            flags.append(f'handNote/@medium="{m}" composito: nel nuovo modello le mani sono '
                         f'due (#pen1 inchiostro-nero, #pen2 matita-grigia) nell\'header di corpus.')
        elif m in MEDIUM_MAP:
            hn.set("medium", MEDIUM_MAP[m]); fixes.append(f'@medium "{m}" → "{MEDIUM_MAP[m]}".')
        elif m not in MEDIUM_VALIDI:
            flags.append(f'handNote/@medium="{m}" fuori vocabolario: mappare su {sorted(MEDIUM_VALIDI)}.')
```

- per ogni `<handNote>`, `m` è il valore di `@medium` (`hn.get("medium")` legge un
  attributo; dà `None` se manca, proprio come `get` dei dizionari);
- `if not m: continue`: se l'attributo manca, passa al successivo;
- primo caso: un valore composito come `"black_ink+pencil"` non si può correggere
  in automatico, e diventa una **segnalazione** (`flags`) per il filologo;
- secondo caso: `m in MEDIUM_MAP` chiede se c'è una sostituzione; se sì, la
  applica con `MEDIUM_MAP[m]` (qui le parentesi quadre sono sicure: hai appena
  controllato che la chiave c'è) e registra la **correzione** (`fixes`);
- terzo caso: se non è nemmeno un valore valido, segnalazione, con l'elenco dei
  valori ammessi messo in ordine da `sorted`, perché il messaggio sia sempre uguale.

Nota l'ordine: i valori già validi non sono in `MEDIUM_MAP` e non sono «fuori
vocabolario», quindi non entrano in nessun ramo: sono a posto e restano come sono.

Il tuo esercizio `mappa_medium` è una versione più tollerante: prima di cercare
nel dizionario, toglie gli spazi e porta in minuscolo, così `"  Pencil "` viene
riconosciuto. Il codice vero cerca il valore esattamente com'è scritto.

### Due elenchi a confronto: `rubriche_bands_guard.py`

In
[rubriche_bands_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/rubriche_bands_guard.py)
(righe 105–108) la guardia controlla che le bande dichiarate nel teiHeader siano
le stesse della rubrica:

```python
    hs, rs = set(header_list), set(rubric_bands or [])
    if hs != rs:
        errors.append(f"[B] {name}: teiHeader {sorted(hs)} != rubrica {sorted(rs)} "
                      f"(solo_header={sorted(hs - rs)} solo_rubrica={sorted(rs - hs)})")
```

Due liste diventano due insiemi; se sono diversi, il messaggio dice esattamente
che cosa c'è solo da una parte (`hs - rs`) e solo dall'altra (`rs - hs`), sempre
in ordine alfabetico. È il messaggio d'errore ideale: non solo «non va», ma
«ecco dove».

### Una tabella di vocabolari: `attr_values_guard.py`

In
[attr_values_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/attr_values_guard.py)
(righe 37–60) tutti i vocabolari della guida di codifica stanno in un solo
dizionario, la cui chiave è la coppia (elemento, attributo) e il cui valore è
l'insieme dei valori ammessi. Eccone l'inizio e la fine:

```python
ALLOWED = {
    ("div", "type"):      {"book", "preface", "proem", "chapter", "section", "sub-section"},
    ("add", "type"):      {"correction", "substitution", "addition", "integration", "punctuation"},
    ...
    ("head", "type"):     {"main", "sub"},
}
CERT = {"low", "medium", "high"}  # attributo globale
```

Con questa tabella, la domanda «`<del rend="erased">` è ammesso?» diventa
`"erased" in ALLOWED[("del", "rend")]`. Aggiungere un valore al vocabolario vuol
dire aggiungere una parola in un insieme.

E alle righe 87–92 la stessa guardia usa lo schema «visti» per togliere i
messaggi ripetuti, conservando l'ordine in cui sono comparsi:

```python
if errors:
    # deduplica mantenendo l'ordine
    seen, uniq = set(), []
    for e in errors:
        if e not in seen:
            seen.add(e); uniq.append(e)
```

Un insieme per ricordare, una lista per conservare l'ordine.

## 6. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`. In cima alla sezione trovi già le costanti
`MEDIUM_VALIDI` e `MEDIUM_MAP`, copiate da `migrate.py`.

```bash
pytest moduli/01-fondamenti -k g3
```

### Esercizio 1 · `mappa_medium`

- se il valore è già in `MEDIUM_VALIDI`, restituiscilo così com'è;
- altrimenti cercalo in `MEDIUM_MAP`, dopo aver tolto gli spazi ai lati e
  portato in minuscolo, e restituisci il valore trovato;
- se non c'è nemmeno lì, restituisci `None`.

<details>
<summary>Suggerimento 1</summary>

Il terzo punto si ottiene gratis con il metodo giusto del dizionario: quale
metodo restituisce `None` quando la chiave manca?
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    if valore in MEDIUM_VALIDI:
        return valore
    return MEDIUM_MAP.get(valore.strip().lower())
```
</details>

### Esercizio 2 · `fuori_vocabolario`

Riceve una lista di valori (con eventuali ripetizioni) e un vocabolario (un
insieme). Restituisce i valori non ammessi, senza ripetizioni, in ordine alfabetico.
Una riga sola.

<details>
<summary>Suggerimento</summary>

Trasforma la lista in insieme, fai la differenza con il vocabolario, metti in
ordine il risultato: `return sorted(set(valori) - vocabolario)`.
</details>

### Esercizio 3 · `conta_valori`

Da `["del", "add", "del", "del"]` a `{"del": 3, "add": 1}`. È lo schema del
paragrafo 2, «Contare con un dizionario».

<details>
<summary>Suggerimento</summary>

```python
    conteggi = {}
    for v in valori:
        conteggi[v] = ___
    return conteggi
```
</details>

### Esercizio 4 · `id_duplicati`

Gli `xml:id` che compaiono più di una volta, ciascuno una volta sola, in ordine
alfabetico. È lo schema «visti» del paragrafo 4; alla fine ricordati di
restituire una lista ordinata, non un insieme.

<details>
<summary>Suggerimento</summary>

Copia lo schema del paragrafo 4 dentro la funzione, sostituisci la lista di
esempio con il parametro `ids` e chiudi con `return sorted(doppi)`.
</details>

## 7. Verifica e diario

1. Con `d = {"nero": "inchiostro-nero"}`, che cosa danno `d.get("blu")`,
   `d.get("blu", "?")` e `d["blu"]`?
2. Come si scrive un insieme vuoto? Che cos'è invece `{}`?
3. Che cosa restituisce `sorted({"Tc", "T2"} - {"T2"})`?
4. In `conteggi[v] = conteggi.get(v, 0) + 1`, a che cosa serve lo `0`?

<details>
<summary>Risposte</summary>

1. `None`; `'?'`; un errore `KeyError: 'blu'`.
2. `set()`. `{}` è un dizionario vuoto.
3. `['Tc']`: una lista, perché `sorted` restituisce sempre una lista.
4. È il valore di partenza la prima volta che `v` compare, quando non è ancora una chiave del dizionario: senza, `get` darebbe `None`, e `None + 1` è un errore.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 2 · G3».
