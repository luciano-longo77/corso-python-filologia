# Settimana 2 · Giorno 5 · Comprehension, e una lettura di `impact_index.py`

**Tempo:** circa un'ora: 20 minuti di lettura e prove, 30 di lettura guidata ed
esercizi, 10 di ripasso e diario.

**Alla fine di oggi saprai:**
- scrivere e soprattutto leggere le *comprehension* di lista, di dizionario e di insieme;
- quali valori Python considera «falsi» e che cosa fanno `if not x` e `x or ""`;
- usare `any`, `all` e `join` con un'espressione generatrice;
- riconoscere quando una forma compatta è troppo compatta;
- leggere le prime 62 righe di `impact_index.py`, una per una, e riscrivere il
  controllo che lo script fa su ogni segmento.

---

## 1. La list comprehension

Martedì hai imparato lo schema «lista nuova»: lista vuota, ciclo, `append`.

```python
>>> toks = ["T1", "#T2", "##Tc"]
>>> new = []
>>> for t in toks:
...     new.append("#" + t.lstrip("#"))
...
>>> new
['#T1', '#T2', '#Tc']
```

È così frequente che Python ha una forma abbreviata, la **list comprehension**
(«comprensione di lista», ma tutti usano il termine inglese):

```python
>>> ["#" + t.lstrip("#") for t in toks]
['#T1', '#T2', '#Tc']
```

È la riga 78 di `migrate.py`, che martedì hai letto come un ciclo. I pezzi sono
gli stessi del ciclo, in un ordine diverso:

```
[ "#" + t.lstrip("#")    for t in toks ]
  ───────┬──────────     ──────┬──────
  che cosa mettere       per ogni elemento
  nella lista nuova      di quale sequenza
```

Il trucco per leggerla: **parti dal `for`**, poi torna all'inizio. «Per ogni `t`
in `toks`, metti nella lista `"#" + t.lstrip("#")`.» Le parentesi quadre dicono
che il risultato è una lista.

### Con un filtro

Si può aggiungere un `if` in fondo: l'elemento entra nella lista solo se la
condizione è vera. È lo schema «filtrare» di martedì.

```python
>>> righe = ["<TEI>", "", "  <text>", "   "]
>>> [r for r in righe if r.strip() != ""]
['<TEI>', '  <text>']
>>> need = ["D1_lem", "D1_rdg", "dD1"]
>>> colonne = ["D1_lem", "dD1"]
>>> [c for c in need if c not in colonne]
['D1_rdg']
```

Il secondo esempio è quasi identico alla riga 131 di `rubriche_bands_guard.py`:
«le colonne necessarie che mancano».

> **Il nome dentro la comprehension è locale.** La `t` o la `r` esistono solo
> dentro le parentesi quadre, come le variabili locali di una funzione. Puoi
> chiamarle come vuoi; per convenzione, nomi brevi.

## 2. Comprehension di dizionario e di insieme

Con le graffe al posto delle quadre si costruisce un dizionario o un insieme.

**Dizionario:** l'espressione iniziale è una coppia `chiave: valore`.

```python
>>> head = ["id", "fase", "mano"]
>>> {nome: i for i, nome in enumerate(head)}
{'id': 0, 'fase': 1, 'mano': 2}
>>> segmenti = [{"id": "s1", "mano": "M1"}, {"id": "s2", "mano": None}]
>>> {s["id"]: s for s in segmenti}["s2"]
{'id': 's2', 'mano': None}
```

Il primo esempio è la riga 129 di `rubriche_bands_guard.py`: dall'intestazione di
un file tabellare, un dizionario che dice in quale colonna sta ciascun nome. Il
secondo costruisce un **indice**: da una lista di segmenti a un dizionario in cui
ogni segmento si ritrova subito dal suo `id`.

**Insieme:** l'espressione iniziale è un valore solo, e le ripetizioni spariscono.

```python
>>> segmenti = [{"mano": "M2"}, {"mano": "M1"}, {"mano": "M2"}]
>>> sorted({s["mano"] for s in segmenti})
['M1', 'M2']
```

## 3. Il vero e il falso dei valori

Prima di andare avanti serve un'idea che nel tuo codice compare dappertutto, spesso
senza che te ne accorga. In un `if` (o dopo `and`, `or`, `not`) Python accetta
**qualunque valore**, non solo `True` e `False`. Alcuni valori contano come falsi:

- `None`;
- lo zero: `0`, `0.0`;
- le raccolte vuote: `""` (stringa vuota), `[]`, `{}`, `set()`.

**Tutti gli altri** contano come veri. Puoi chiederlo a Python con `bool`:

```python
>>> bool("")
False
>>> bool(" ")
True
>>> bool([])
False
>>> bool(None)
False
>>> bool("0")
True
```

Attenzione agli ultimi casi: una stringa fatta di uno spazio non è vuota, quindi è
vera; e la stringa `"0"` è un carattere, non il numero zero, quindi è vera.

Ecco perché nel tuo codice trovi:

- `if not m: continue` (`migrate.py`, riga 104): «se `m` è `None` o vuoto, salta»;
- `if errors:` in tutte le tue guardie: «se la lista degli errori non è vuota»;
- `if s.mano` nella comprehension di `manink`: «se la mano è assegnata».

### `or` restituisce un valore

`a or b` non restituisce `True` o `False`: restituisce **`a` se è vero,
altrimenti `b`**. Questo dà un modo compatto per sostituire un valore mancante:

```python
>>> valore_ana = None
>>> valore_ana or ""
''
>>> (valore_ana or "").split()
[]
>>> "#impact-high" or ""
'#impact-high'
```

`(el.get("ana") or "")` si legge «il valore di `@ana`, o una stringa vuota se
manca». Così lo `split()` che segue funziona sempre: su `None` darebbe errore.

```python
>>> None.split()
AttributeError: 'NoneType' object has no attribute 'split'
```

(«l'oggetto `None` non ha un metodo `split`»: è l'errore che vedrai più spesso
lavorando con attributi TEI che a volte mancano.)

E `return bands or None`, alla fine di `parse_rubric_table` che hai letto martedì,
vuol dire «il dizionario delle bande, oppure `None` se è vuoto».

## 4. Le espressioni generatrici: `any`, `all`, `join`

`any` riceve una sequenza e risponde `True` se **almeno un** elemento è vero;
`all` se lo sono **tutti**.

```python
>>> any([False, True, False])
True
>>> all([True, True, False])
False
>>> any([])
False
```

La loro forza viene quando la sequenza è una comprehension **senza parentesi
quadre**, scritta direttamente dentro le tonde della funzione. Questa forma si
chiama **espressione generatrice**: produce i valori uno alla volta, e `any` si
ferma appena ne trova uno vero, senza costruire la lista intera.

```python
>>> riga = [None, "  ", "s12"]
>>> any(c is not None and c.strip() != "" for c in riga)
True
>>> riga = [None, "  "]
>>> any(c is not None and c.strip() != "" for c in riga)
False
```

Si legge: «c'è almeno una cella `c` che non è `None` e non è fatta di soli
spazi?». Nota la protezione con `and` che conosci da martedì: per una cella
`None`, la prima condizione è falsa e `c.strip()` non viene chiamato, quindi
niente `AttributeError`.

Allo stesso modo con `join`, `sum`, `all`:

```python
>>> " ".join("#" + t for t in ["T1", "T2"])
'#T1 #T2'
>>> sum(1 for t in ["del", "add", "del"] if t == "del")
2
>>> all(t.startswith("#") for t in "#T1 #T2 T3".split())
False
```

## 5. Quando non usarle

Le comprehension sono comode quando l'operazione è semplice. Diventano un
problema quando ci si mette dentro troppo. Ecco le righe 47–57 di
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py),
lo script che hai letto venerdì scorso:

```python
def righe_utili(foglio):
    """Le righe non vuote del foglio, senza le colonne vuote in coda."""
    righe = [r for r in foglio.iter_rows(values_only=True)
             if any(c is not None and str(c).strip() for c in r)]
    if not righe:
        return []
    larghezza = max(
        len(r) - next((i for i, c in enumerate(reversed(r)) if c is not None), len(r))
        for r in righe
    )
    return [[valore(c) for c in r[:larghezza]] for r in righe]
```

- La prima comprehension si legge bene con quello che sai: «le righe del foglio
  in cui almeno una cella non è `None` e, trasformata in testo e ripulita dagli
  spazi, non è vuota». (Qui `str(c).strip()` è usato direttamente come condizione:
  una stringa vuota è falsa.) È il tuo esercizio `righe_non_vuote`.
- `if not righe: return []`: se non è rimasto niente, lista vuota.
- Il calcolo di `larghezza` è il caso da **non** imitare: un'espressione
  generatrice dentro `next`, dentro un'altra espressione generatrice, dentro
  `max`, con due strumenti che non hai ancora visto (`next` e `reversed`). Fa la
  stessa cosa del tuo `larghezza_utile` di martedì, per ogni riga, e prende la
  larghezza massima. Il tuo `while` di quattro righe è molto più facile da
  controllare.
- L'ultima riga è una comprehension **dentro** un'altra: per ogni riga, la lista
  dei valori delle sue celle fino alla larghezza utile. Ancora leggibile, al limite.

La regola pratica:

> **Se per capire una comprehension devi rileggerla più di due volte, scrivi un
> ciclo.** E non mettere mai dentro una comprehension qualcosa che *fa* un'azione
> (un `print`, un `append` su un'altra lista): una comprehension serve a
> **costruire** un valore.

## 6. Lettura guidata: `impact_index.py`, righe 1–62

Apri
[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py)
nell'editor. Oggi leggiamo tutto fino alla riga 62: con quello che hai imparato
questa settimana, puoi capire ogni riga.

### Righe 1–24: presentazione

```python
#!/usr/bin/env python3
"""
Indice d'impatto TEI+IA — calcolo deterministico e audit su documento intero.
Progetto: castello-anima-TEI-IA.

USO
  python3 impact_index.py TEIFILE [--bands bands.csv] [--rng schema.rng] [--sch rules.sch]
...
"""
```

La riga *shebang* e la docstring del modulo, come in `xlsx_to_csv.py`. La docstring
spiega l'uso (fra parentesi quadre le opzioni facoltative), le due **modalità**
(`audit`, che ricontrolla le classi già scritte nel file, e `authoring`, che le
calcola da una tabella di bande fornita dal filologo) e l'elenco dei controlli
di validazione. È una buona docstring: dopo averla letta, sai che cosa aspettarti
dal resto.

### Righe 25–26: gli import

```python
import sys, csv, argparse
from lxml import etree
```

Tre moduli della libreria standard sulla stessa riga: funziona, ma è lo stile che
ruff segnala come `E401` (un import per riga, ricordi?). `etree` è la parte di
lxml che legge l'XML: la studi nella settimana 5.

### Righe 28–45: la griglia

L'hai letta ieri riga per riga: tre dizionari, i pesi, le tre funzioni di banda
con l'espressione condizionale incatenata, e `compute` che restituisce un
dizionario con la classe calcolata sul valore pieno.

### Righe 47–50: strumenti per l'XML

```python
# ---------- parsing tollerante ai namespace ----------
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
def ln(el): return etree.QName(el).localname
def local_iter(root, name): return (e for e in root.iter() if isinstance(e.tag,str) and ln(e)==name)
```

- `XMLID` è il nome completo dell'attributo `xml:id` come lo scrive lxml, con il
  namespace fra graffe: è la stessa forma che lunedì hai tagliato con
  `split("}")[-1]`;
- `ln(el)` restituisce il nome locale di un elemento (`seg`, `fs`), come il tuo
  `nome_locale`, ma usando uno strumento di lxml. Corpo sulla stessa riga del `def`:
  compatto, non vietato;
- `local_iter` restituisce un'**espressione generatrice** (le tonde, non le
  quadre): «tutti gli elementi `e` dell'albero che hanno un nome vero (`isinstance(e.tag, str)`:
  i commenti XML non ce l'hanno) e il cui nome locale è `name`». Si usa come una
  lista in un `for`: `for s in local_iter(root, "seg"):`.

Del contenuto XML ti occuperai fra tre settimane; per ora basta che tu riconosca
la **forma**: una funzione che restituisce una sequenza filtrata.

### Righe 52–62: leggere `@ana`

```python
def ana_tokens(el):
    return [t.lstrip("#") for t in (el.get("ana") or "").split()]
def operation_of(el):
    for t in ana_tokens(el):
        if t.startswith("operation-"): return t[len("operation-"):]
    return None
def impact_of(el):
    for t in ana_tokens(el):
        if t.startswith("impact-"): return t
    return None
```

Sono le tre funzioni che hai riscritto lunedì e martedì. Confrontale con le tue.

**`ana_tokens`.** Leggila dall'interno verso l'esterno:

1. `el.get("ana")`: il valore dell'attributo `@ana` dell'elemento, o `None` se
   manca (gli elementi lxml hanno un `get` come i dizionari);
2. `... or ""`: se manca, la stringa vuota (paragrafo 3);
3. `.split()`: i puntatori, separati da qualunque spazio;
4. `[t.lstrip("#") for t in ...]`: per ogni puntatore, senza i `#` iniziali.

La tua versione di lunedì toglieva **tutti** i `#` con `replace`. Per i valori
veri di `@ana` il risultato è lo stesso; ma in un token anomalo come `"#a#b"`, la
versione vera dà `"a#b"` e la tua `"ab"`. Quella vera è più precisa: toglie solo
il `#` che fa da puntatore, e lascia vedere un eventuale errore di codifica
invece di nasconderlo. **Prova tu:** riscrivi la tua `ana_tokens` in una riga,
con la comprehension e `or ""`, e rilancia i test di lunedì: devono restare verdi.

**`operation_of`.** È il tuo `valore_con_prefisso(valore_ana, "operation-")` di
martedì, scritto per un elemento: per ogni token, se comincia con `operation-`,
restituisce il resto (con la fetta di lunedì); se il ciclo finisce senza trovare,
`None`. L'`if` con il `return` sulla stessa riga è lo stile `E701` che ruff segnala.

**`impact_of`.** Quasi uguale, con una differenza: restituisce il token **intero**
(`"impact-high"`), non solo `"high"`. Perché? Perché lo deve confrontare con la
classe calcolata da `impact_band`, che è scritta proprio così.

### Dove porta tutto questo: le righe 142–158

Non leggiamo oggi `collect`, `check_pointers` e `main`, che usano lxml e
argparse. Ma il cuore del controllo, alle righe 142–158, lo puoi già seguire. Per
ogni segmento:

1. `op = s["operation"]; F = F_BY_OPERATION.get(op)`: dall'operazione alla forza
   F, con `get`, così un'operazione sconosciuta dà `None`;
2. se F è `None`, stampa `(F non derivabile)` e passa al segmento successivo
   (`continue`);
3. trova le bande N e A (dal file o dalla tabella del filologo);
4. `r = compute(F, nb, ab)`: il calcolo;
5. `decl = s["impact"] or "(assente)"`: la classe dichiarata, o un segnaposto;
6. `ok = (decl == r["impact"])`: coincidono?
7. stampa la riga di tabella che hai letto lunedì, con `'OK' if ok else 'DIVERGE'`.

È il mini-progetto di oggi.

## 7. Gli esercizi di oggi

Sezione `G5` di `esercizi.py`.

```bash
pytest moduli/01-fondamenti -k g5
```

### Esercizio 1 · `righe_non_vuote`

Solo le righe in cui almeno una cella non è `None` e non è fatta di soli spazi.
Le celle sono stringhe o `None`. Una list comprehension con `any`, come nel
paragrafo 4.

<details>
<summary>Suggerimento</summary>

```python
    return [r for r in righe if any(___ for c in r)]
```

Il buco è la condizione su una cella del paragrafo 4. Una riga vuota `[]` viene
scartata da sola: `any([])` è `False`.
</details>

### Esercizio 2 · `indice_per_id`

Da `[{"id": "s1", ...}, {"id": "s2", ...}]` a `{"s1": {...}, "s2": {...}}`, con
una dict comprehension.

<details>
<summary>Suggerimento</summary>

È il secondo esempio del paragrafo 2: `return {s["id"]: s for s in segmenti}`.
</details>

### Esercizio 3 · `mani_presenti`

Le mani che compaiono nei segmenti (la chiave `"mano"`), una volta ciascuna, in
ordine alfabetico; le mani `None` o `""` non contano. È la riga 61 di
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py)
di `manink`:

```python
    mani = sorted({s.mano for s in r.segmenti if s.mano})
```

con una differenza: lì ogni segmento ha un **attributo** `mano` (`s.mano`), qui
ogni segmento è un **dizionario** (`s["mano"]`).

<details>
<summary>Suggerimento</summary>

Una set comprehension con un filtro (paragrafo 3: `None` e `""` sono falsi),
dentro `sorted`.
</details>

### Esercizio 4 · `esito_segmento` (mini-progetto)

Il controllo di `impact_index.py` per un solo segmento. Riceve il valore di `@ana`
e le due bande, e restituisce una di tre stringhe:

1. trova l'operazione con `valore_con_prefisso(valore_ana, "operation-")` e la
   forza con `F_PER_OPERAZIONE.get(...)`; se la forza è `None`:
   `"F non derivabile"`;
2. calcola la classe con `calcola_impatto` (ti serve il secondo elemento della
   coppia);
3. trova la classe dichiarata con `valore_con_prefisso(valore_ana, "impact-")`;
   se non è `None` e `"impact-"` più il valore è uguale alla classe calcolata,
   `"OK"`; altrimenti `"DIVERGE"`.

Usi qui le funzioni di martedì e di ieri: se `esito_segmento` non passa, controlla
prima che i test di `g2` e `g4` siano verdi.

<details>
<summary>Suggerimento 1 · la struttura</summary>

```python
    operazione = valore_con_prefisso(valore_ana, "operation-")
    f = F_PER_OPERAZIONE.get(operazione)
    if f is None:
        return ___
    classe = calcola_impatto(f, n_banda, a_banda)[___]
    dichiarata = valore_con_prefisso(valore_ana, "impact-")
    ...
```
</details>

<details>
<summary>Suggerimento 2 · il confronto finale</summary>

```python
    if dichiarata is not None and "impact-" + dichiarata == classe:
        return "OK"
    return "DIVERGE"
```

Il controllo `is not None` va **prima**: se manca, `"impact-" + None` sarebbe un
`TypeError`. È di nuovo la protezione con `and`.
</details>

<details>
<summary>Perché F_PER_OPERAZIONE.get(operazione) funziona anche se operazione è None</summary>

`None` può essere una chiave di dizionario come un'altra. Non è fra le chiavi di
`F_PER_OPERAZIONE`, quindi `get` restituisce `None`: un'operazione mancante e
un'operazione sconosciuta finiscono nello stesso ramo, come nello script vero.
</details>

### Per finire: una tabella vera

Quando i test sono verdi, prova la tua funzione su più segmenti insieme, come fa
lo script. Dalla cartella del modulo apri l'interprete:

```bash
cd moduli/01-fondamenti
python3
```

```python
>>> from esercizi import esito_segmento
>>> segmenti = [
...     ("s1", "#operation-declaratio #impact-critical", "critica", "alta"),
...     ("s2", "#operation-attenuatio #impact-high", "media", "alta"),
...     ("s3", "#impact-low", "bassa", "bassa"),
... ]
>>> for sid, ana, nb, ab in segmenti:
...     print(f"{sid:5s} {nb:8s} {ab:6s} {esito_segmento(ana, nb, ab)}")
...
s1    critica  alta   OK
s2    media    alta   DIVERGE
s3    bassa    bassa  F non derivabile
```

`from esercizi import esito_segmento` carica la tua funzione dal file
`esercizi.py` della cartella corrente. Il segmento `s2` è il caso al bordo di
ieri: I arrotondato è 0.660, ma la classe calcolata è `impact-medium`, quindi chi
ha scritto `impact-high` nel file diverge. Aggiungi tu un segmento con
`#operation-precisatio` e prova bande diverse.

## 8. Ripasso della settimana

| Giorno | Che cosa | Lo ritrovi in |
|---|---|---|
| 1 | indici negativi, fette, `split()`/`join`/`replace`/`lstrip`, f-string con formati | `whitespace_guard.py`, `cli.py` di manink |
| 2 | liste, `append`, `for`, `enumerate`, `range`, `while`, `break` | `rubriche_bands_guard.py`, `migrate.py` F3 |
| 3 | dizionari (`get`, `in`, `items`), insiemi (`-`, `\|`, `&`), `sorted`, lo schema «visti» | `migrate.py` F5, `attr_values_guard.py` |
| 4 | argomenti per nome, valori predefiniti, `None` implicito, variabili locali, `a if c else b` | la griglia di `impact_index.py` |
| 5 | comprehension, vero e falso, `or`, `any`/`all` | `impact_index.py`, `xlsx_to_csv.py` |

Lancia tutti i test della settimana e ruff:

```bash
pytest moduli/01-fondamenti
```

```bash
ruff check moduli/01-fondamenti
```

Poi un commit e un `git push`, con il ciclo della settimana scorsa.

## 9. Verifica e diario

1. Riscrivi come list comprehension:

   ```python
   piene = []
   for r in righe:
       if r.strip() != "":
           piene.append(r.strip())
   ```

2. Che cosa restituiscono `None or "x"`, `"" or "x"`, `"a" or "x"`?
3. Che cosa restituisce `any(t.startswith("impact-") for t in ["operation-x", "impact-low"])`?
4. Nello script vero, perché `impact_of` restituisce `"impact-high"` e non `"high"`?

<details>
<summary>Risposte</summary>

1. `piene = [r.strip() for r in righe if r.strip() != ""]`
2. `'x'`, `'x'`, `'a'`.
3. `True`: almeno un token comincia con `impact-`.
4. Perché va confrontato con la classe restituita da `impact_band`, che ha la stessa forma (`"impact-high"`).
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario quali forme compatte ti costano ancora
fatica a leggere (le espressioni condizionali incatenate? le comprehension con
filtro? `or ""`?). La settimana prossima si lavora sul testo e sull'Unicode, e le
comprehension torneranno in ogni esercizio.
