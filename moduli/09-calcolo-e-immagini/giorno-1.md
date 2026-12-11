# Settimana 10 · Giorno 1 · Contare e raggruppare: `Counter` e `defaultdict`

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- contare quante volte compare ogni valore con `collections.Counter`, senza scrivere il conteggio a mano;
- chiedere a un `Counter` i valori più frequenti con `most_common`;
- raggruppare valori sotto una chiave con `defaultdict(list)`, `defaultdict(set)` e `defaultdict(int)`;
- leggere la forma `defaultdict(Counter)`, un conteggio dentro un raggruppamento, che `manink` usa per le mani;
- riconoscere la trappola di `defaultdict`: anche *leggere* una chiave che non c'è la crea.

Questa settimana è **facoltativa**. Serve se vuoi mettere le mani nelle parti numeriche
dei tuoi strumenti: l'indice d'impatto, la coesione delle catene, `manink`. I primi tre
giorni usano solo la libreria standard; il quarto e il quinto usano numpy.

---

## 1. Il problema: contare è il gesto più frequente

Gran parte del Python dei tuoi repository fa una cosa sola: **conta**. Quanti `<seg>` per
banda d'impatto, quante catene per libro, quanti `<add>` hanno una `@hand`, quanti pixel di
ciascun inchiostro ha scritto una mano. Nella settimana 2 hai scritto `conta_valori` così:

```python
def conta_valori(valori):
    conteggi = {}
    for v in valori:
        conteggi[v] = conteggi.get(v, 0) + 1
    return conteggi
```

Funziona, e ora capisci ogni riga: `conteggi.get(v, 0)` vuol dire «il conteggio di `v`, o
0 se non c'è ancora». Ma questo schema compare decine di volte nel tuo codice, e ogni volta
bisogna rileggerlo per essere sicuri che sia giusto. La libreria standard ha un modulo,
`collections`, con due strumenti fatti apposta: `Counter` per contare, `defaultdict` per
raggruppare. Non fanno niente che tu non sappia già fare a mano; lo fanno in meno righe, e
soprattutto in un modo che chi legge riconosce al primo sguardo.

## 2. `Counter`: un dizionario che conta

Un `Counter` (letteralmente «contatore») è un dizionario in cui le chiavi sono le cose
contate e i valori sono numeri interi. Si importa dal modulo `collections`:

```python
>>> from collections import Counter
>>> bande = ["low", "medium", "low", "critical", "low", "medium"]
>>> c = Counter(bande)
>>> c
Counter({'low': 3, 'medium': 2, 'critical': 1})
```

Una riga sola al posto del ciclo con `get`. Nota che Python mostra il contenuto **dal più
frequente al meno frequente**: è una cortesia di `Counter`, non dell'ordine originale.

Si legge come un dizionario:

```python
>>> c["low"]
3
>>> "medium" in c
True
```

Con una differenza importante: chiedere una chiave che non c'è **non** dà errore, dà 0.

```python
>>> c["high"]
0
>>> "high" in c
False
```

Con un dizionario normale la stessa richiesta fermerebbe il programma:

```python
>>> d = {"low": 3}
>>> d["high"]
Traceback (most recent call last):
  ...
KeyError: 'high'
```

Per un contatore è il comportamento giusto: quante volte ho visto `high`? Zero volte.
E nota che chiedere `c["high"]` non ha aggiunto `high` al contatore: `"high" in c` resta
`False`.

### Contare passo per passo

Spesso i valori non sono già pronti in una lista: li trovi uno alla volta dentro un ciclo.
Allora si parte da un contatore vuoto e si aggiunge 1 con `+=`:

```python
>>> c = Counter()
>>> for token in "#impact-high #op-precisatio #impact-high".split():
...     c[token] += 1
...
>>> c
Counter({'#impact-high': 2, '#op-precisatio': 1})
```

`c[token] += 1` vuol dire «prendi il valore di `c[token]`, aggiungi 1, rimettilo lì». Su un
dizionario normale, la prima volta che compare un token darebbe `KeyError`, perché non c'è
niente a cui aggiungere 1. Su un `Counter` la chiave mancante vale 0, quindi la prima volta
diventa 1. È esattamente il `get(v, 0) + 1` della settimana 2, scritto in modo più breve.

Non serve aggiungere sempre 1: si può sommare qualsiasi numero. `manink` somma i **pixel**:

```python
>>> pixel = Counter()
>>> pixel["ink1"] += 300
>>> pixel["ink2"] += 50
>>> pixel["ink1"] += 100
>>> pixel
Counter({'ink1': 400, 'ink2': 50})
```

**Prova tu.** Costruisci un `Counter` dalle lettere di una parola: `Counter("castello")`.
Che cosa conta? (Una stringa è una sequenza di caratteri, quindi conta i caratteri.)

### I più frequenti: `most_common`

```python
>>> c = Counter(["low", "medium", "low", "critical", "low", "medium"])
>>> c.most_common()
[('low', 3), ('medium', 2), ('critical', 1)]
>>> c.most_common(1)
[('low', 3)]
>>> c.most_common(1)[0][0]
'low'
```

`most_common()` restituisce una **lista di tuple** `(valore, conteggio)`, dalla più alta
alla più bassa. Con un numero fra parentesi, solo le prime n. L'ultima riga si legge da
sinistra a destra: la lista con il primo; il suo elemento `[0]`, cioè la tupla
`('low', 3)`; di questa, l'elemento `[0]`, cioè `'low'`. È il modo per dire «il valore
più frequente», e lo ritroverai fra poco nel codice di `manink`.

> **A parità di conteggio** `most_common` mantiene l'ordine in cui i valori sono comparsi
> la prima volta. Non è un ordine alfabetico: se ti serve un risultato stabile da scrivere
> in un file, ordina tu.

### Totale, somma, conversione

Un `Counter` è un dizionario: ha `items()`, `keys()`, `values()`. Per il totale si sommano
i valori con `sum`, che somma tutti gli elementi di una sequenza:

```python
>>> sum(c.values())
6
>>> sum([1, 2, 3])
6
```

E si può trasformare in un dizionario normale con `dict(...)`, come fa `sensitivity.py`
quando stampa le bande:

```python
>>> dict(c)
{'low': 3, 'medium': 2, 'critical': 1}
```

Due contatori si confrontano con `==` come due dizionari: contano le coppie chiave-valore,
non l'ordine.

```python
>>> Counter(["a", "b", "a"]) == Counter({"a": 2, "b": 1})
True
```

È così che i test di oggi controllano le tue funzioni.

## 3. Un insieme dentro il ciclo: contare *categorie* di cose

A volte non si contano i valori, ma una **categoria** che si ricava da un gruppo di valori.
È il caso delle catene semantiche del Castello: ogni catena ha dei membri, cioè id di `<seg>`
come `seg-b1-c1p6-davide-non-satio`, e la domanda è «a quale libro appartiene la catena?».
La cifra dopo `seg-b` è il libro. Una catena può stare tutta in un libro, oppure attraversarne
più d'uno.

Il ragionamento è in due passi: per ogni catena raccogli l'**insieme** dei libri dei suoi
membri (un insieme, perché ogni libro conta una volta sola); poi decidi la categoria in base
a quanti libri ci sono. Per estrarre la cifra usi `re.match`, che conosci dalla settimana 3:

```python
>>> import re
>>> m = re.match(r"#?seg-b(\d)", "#seg-b1-c1p6-davide-non-satio")
>>> m.group(1)
'1'
>>> re.match(r"#?seg-b(\d)", "figura-1") is None
True
```

`#?` vuol dire «un `#` facoltativo», `(\d)` cattura una cifra. Se l'id non ha questa forma,
`re.match` restituisce `None`.

Mettiamo insieme, su una catena di prova:

```python
>>> membri = ["seg-b1-c1p6-davide", "seg-b3-c1p1-croce", "seg-b1-c2p1-x"]
>>> libri = set()
>>> for seg in membri:
...     m = re.match(r"#?seg-b(\d)", seg)
...     if m:
...         libri.add(m.group(1))
...
>>> sorted(libri)
['1', '3']
>>> "misto:" + "".join(sorted(libri))
'misto:13'
```

`if m:` è un modo breve per dire `if m is not None:`: un oggetto «match» conta come vero,
`None` come falso. `"".join(...)` attacca gli elementi di una lista senza niente in mezzo
(l'hai visto nella settimana 2).

Se l'insieme ha un solo elemento, come lo tiri fuori? Un insieme non ha posizioni, quindi
`libri[0]` non funziona:

```python
>>> solo = {"1"}
>>> solo[0]
Traceback (most recent call last):
  ...
TypeError: 'set' object is not subscriptable
```

(«subscriptable» vuol dire «si può indicizzare con le parentesi quadre».) La via più
semplice è ordinarlo, che produce una lista, e prendere il primo:

```python
>>> sorted(solo)[0]
'1'
```

Nel tuo codice troverai invece `next(iter(books))`: fa la stessa cosa senza ordinare
(«dammi il primo elemento che trovi»). Per un insieme di un solo elemento il risultato è
identico.

## 4. `defaultdict`: raggruppare senza controllare

Contare è un caso particolare di un gesto più generale: **raggruppare**. Per esempio,
mettere gli id dei `<seg>` sotto la loro banda d'impatto. Con un dizionario normale bisogna
controllare ogni volta se la lista per quella banda esiste già:

```python
>>> segmenti = [("s1", "low"), ("s2", "high"), ("s3", "low")]
>>> gruppi = {}
>>> for seg, banda in segmenti:
...     if banda not in gruppi:
...         gruppi[banda] = []
...     gruppi[banda].append(seg)
...
>>> gruppi
{'low': ['s1', 's3'], 'high': ['s2']}
```

(Nota `for seg, banda in segmenti:`: ogni elemento è una tupla di due valori, e il `for` la
spacchetta in due nomi, come `a, b = ...` della settimana 1.)

Quelle due righe con `if ... not in` sono il punto in cui ci si sbaglia. `defaultdict`
(«dizionario con un valore predefinito») le toglie:

```python
>>> from collections import defaultdict
>>> gruppi = defaultdict(list)
>>> for seg, banda in segmenti:
...     gruppi[banda].append(seg)
...
>>> gruppi
defaultdict(<class 'list'>, {'low': ['s1', 's3'], 'high': ['s2']})
```

Come funziona: `defaultdict(list)` riceve una **fabbrica**, cioè qualcosa che, chiamato
senza argomenti, produce il valore iniziale. Quando chiedi una chiave che non c'è, il
`defaultdict` chiama la fabbrica, ottiene un valore nuovo, lo mette sotto quella chiave e
te lo restituisce. `list()` produce una lista vuota:

```python
>>> list()
[]
>>> set()
set()
>>> int()
0
```

Quindi:

| Scrivi | Valore iniziale | Lo usi per |
|---|---|---|
| `defaultdict(list)` | `[]` | raggruppare in ordine, con ripetizioni (`append`) |
| `defaultdict(set)` | `set()` | raggruppare senza ripetizioni (`add`, `\|=`) |
| `defaultdict(int)` | `0` | contare (`+= 1`): è quasi un `Counter` |
| `defaultdict(Counter)` | `Counter()` | contare **dentro** ciascun gruppo |

> **Attenzione alle parentesi.** Si scrive `defaultdict(list)`, **senza** parentesi dopo
> `list`: si passa la fabbrica, non una lista. `defaultdict([])` dà un errore:
> `TypeError: first argument must be callable or None` («il primo argomento deve essere
> qualcosa che si può chiamare»).

Il risultato si stampa in modo un po' diverso (`defaultdict(<class 'list'>, {...})`), ma è
un dizionario a tutti gli effetti, e si confronta con `==` come un dizionario:

```python
>>> gruppi == {"low": ["s1", "s3"], "high": ["s2"]}
True
```

### La trappola: anche leggere crea

Ecco il prezzo della comodità. Su un `defaultdict` basta **guardare** una chiave per crearla:

```python
>>> gruppi["critical"]
[]
>>> gruppi
defaultdict(<class 'list'>, {'low': ['s1', 's3'], 'high': ['s2'], 'critical': []})
```

Volevi solo sapere se c'erano seg critici, e ora nel dizionario c'è una banda `critical` con
una lista vuota. Se poi scrivi il risultato in un CSV, quella riga vuota comparirà. Due regole:

1. per **chiedere** se una chiave c'è, usa `in` (che non crea niente) o `.get(...)`;
2. quando hai finito di raggruppare, **restituisci un dizionario normale** con `dict(...)`.
   Così chi riceve il risultato non può creare chiavi per sbaglio:

```python
>>> normale = dict(gruppi)
>>> normale["medium"]
Traceback (most recent call last):
  ...
KeyError: 'medium'
```

Ed è giusto così: una banda senza seg *non c'è*, e il programma deve dirlo.

### `defaultdict(Counter)`: un conteggio per gruppo

L'ultima riga della tabella è la più potente. Immagina di avere i segmenti di una carta
analizzata da `manink`, ciascuno con la sua mano, il suo inchiostro e i suoi pixel, e di
voler sapere, **per ogni mano**, quanti pixel ha scritto con ciascun inchiostro:

```python
>>> per_mano = defaultdict(Counter)
>>> per_mano["h1"]["ink1"] += 300
>>> per_mano["h1"]["ink2"] += 50
>>> per_mano["h2"]["ink1"] += 120
>>> per_mano["h1"]["ink1"] += 100
>>> dict(per_mano)
{'h1': Counter({'ink1': 400, 'ink2': 50}), 'h2': Counter({'ink1': 120})}
```

Si legge in due tempi: `per_mano["h1"]` è il contatore della mano h1 (creato vuoto la prima
volta); `["ink1"] += 300` aggiunge 300 a quel contatore. Due livelli, nessun `if`. E per ogni
mano puoi chiedere l'inchiostro prevalente:

```python
>>> per_mano["h1"].most_common(1)[0][0]
'ink1'
```

**Prova tu.** Con `defaultdict(set)`, raggruppa queste coppie (testimone, carta) in modo da
avere per ciascun testimone l'insieme delle carte:
`[("T1", "1r"), ("T2", "3v"), ("T1", "1r"), ("T1", "2v")]`. Quante carte ha T1? (Due:
l'insieme ha eliminato il doppione.)

## 5. Nel tuo codice

### `delta_cohesion.py`: i vicini di un seg

In [delta_cohesion.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/delta_cohesion.py)
(righe 91–97), dentro la funzione `analyze`, c'è questo:

```python
    neighbors = defaultdict(int)
    for c in touched:
        for m in c[2]:
            if m != seg:
                neighbors[m] += 1
    degree = len(neighbors)
    delta_connectivity = sum(neighbors.values())
```

- `touched` è la lista delle catene di cui il seg studiato fa parte; ogni catena è una
  tupla `(tipo, sottotipo, membri)`, quindi `c[2]` sono i membri;
- `neighbors = defaultdict(int)`: un contatore fatto con `defaultdict`. Si poteva scrivere
  `Counter()` con lo stesso effetto;
- per ogni membro diverso dal seg stesso, `neighbors[m] += 1`: «quante catene ho in comune
  con `m`»;
- `degree = len(neighbors)`: il numero di **chiavi**, cioè di vicini distinti;
- `delta_connectivity = sum(neighbors.values())`: la somma dei conteggi, cioè quanti legami
  si perdono togliendo il seg.

Due misure diverse dallo stesso dizionario: quante chiavi, e quanto fanno i valori. Il
giorno 3 riprendiamo questa funzione per intero.

### `conteggi_guard.py`: le catene per libro

In [conteggi_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/conteggi_guard.py)
(righe 134–150) trovi il ragionamento del paragrafo 3, applicato all'albero TEI con lxml:

```python
    chains_by_book = Counter()
    for lg in root.iter():
        if not (isinstance(lg.tag, str) and ln(lg) == "linkGrp"):
            continue
        books = set()
        for lk in lg.iter():
            if isinstance(lk.tag, str) and ln(lk) == "link":
                for tok in (lk.get("target") or "").split():
                    m = re.match(r"#?seg-b(\d)", tok)
                    if m:
                        books.add(m.group(1))
        if len(books) == 1:
            chains_by_book[next(iter(books))] += 1
        elif books:
            chains_by_book["misto:" + "".join(sorted(books))] += 1
        else:
            chains_by_book["?"] += 1
```

- il primo `for` scorre tutti gli elementi e salta (`continue`) quelli che non sono
  `<linkGrp>`; `isinstance(lg.tag, str)` esclude commenti e istruzioni di elaborazione, il
  cui `.tag` non è una stringa (settimana 5);
- `books = set()`: un insieme nuovo per ogni catena;
- `(lk.get("target") or "")`: se `@target` manca, `get` dà `None`, e `None or ""` vale
  `""`, così `.split()` non va in errore;
- le tre righe finali sono le tre categorie: un libro solo, più libri, nessuno riconosciuto.
  `elif books:` vuol dire «se l'insieme non è vuoto».

L'esercizio `catene_per_libro` di oggi è questa funzione, senza lxml: ricevi già le liste
dei membri.

### `rapporto.py` di manink: mani e inchiostri

In [rapporto.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/rapporto.py)
(righe 94–97 e 105–108):

```python
    per_mano = defaultdict(Counter)
    for s in r.segmenti:
        if s.mano:
            per_mano[s.mano][s.inchiostro] += s.pixel
    ...
    for mano, cnt in sorted(per_mano.items()):
        tot = sum(cnt.values())
        dom = cnt.most_common(1)[0][0]
        usi = ", ".join(f"{nomi[k].nome} ({k}) {v / tot:.0%}" for k, v in cnt.most_common())
```

È l'esempio del paragrafo 4 quasi parola per parola. `s.mano` è un attributo di un oggetto
`Segmento` (una dataclass, settimana 8): si legge come `s["mano"]` nei tuoi esercizi. Poi,
per ogni mano in ordine alfabetico: il totale dei pixel, l'inchiostro dominante (`dom`) e una
stringa con le percentuali, costruita con un'espressione generatrice dentro `join` e un
f-string con il formato `:.0%`. Il risultato finisce nell'attributo `@medium` di un
`<handNote>` TEI: un conteggio diventa una proposta di codifica.

## 6. Gli esercizi di oggi

Apri `moduli/09-calcolo-e-immagini/esercizi.py`, sezione `G1`.

```bash
pytest moduli/09-calcolo-e-immagini -k g1
```

### Esercizio 1 · `conta_token_ana`

Riceve una lista di valori `@ana` (stringhe come `"#impact-high #op-precisatio"`) e
restituisce un `Counter` dei token, **senza** il `#` iniziale. Una stringa vuota non conta
niente.

<details>
<summary>Suggerimento 1</summary>

Due cicli uno dentro l'altro: per ogni valore, per ogni token di `valore.split()`. Per
togliere il `#` iniziale c'è `token.lstrip("#")` (settimana 2).
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    conteggi = Counter()
    for valore in valori_ana:
        for token in valore.split():
            conteggi[___] += 1
    return conteggi
```
</details>

### Esercizio 2 · `catene_per_libro`

Il blocco di `conteggi_guard.py` del paragrafo 5, senza lxml: ricevi una lista di catene,
ciascuna lista di id. Leggi bene la docstring per le tre categorie.

<details>
<summary>Suggerimento 1 · la struttura</summary>

```python
    conteggi = Counter()
    for membri in catene:
        libri = set()
        for seg in membri:
            ...  # paragrafo 3
        if len(libri) == 1:
            ...
        elif libri:
            ...
        else:
            ...
    return conteggi
```
</details>

<details>
<summary>Suggerimento 2 · i tre rami</summary>

```python
        if len(libri) == 1:
            conteggi[sorted(libri)[0]] += 1
        elif libri:
            conteggi["misto:" + "".join(sorted(libri))] += 1
        else:
            conteggi["?"] += 1
```
</details>

### Esercizio 3 · `seg_per_banda`

Riceve una lista di dizionari con `"id"` e `"banda"` e restituisce `{banda: [id, ...]}`.
Usa `defaultdict(list)` e ricorda di restituire un dizionario **normale**: un test controlla
che chiedere una banda assente dia `KeyError`.

<details>
<summary>Suggerimento</summary>

```python
    gruppi = defaultdict(list)
    for s in segmenti:
        gruppi[s["banda"]].append(___)
    return ___(gruppi)
```
</details>

### Esercizio 4 · `pixel_per_mano`

La versione da esercizio di `rapporto.py`: per ogni mano, un `Counter` dei pixel per
inchiostro. I segmenti con `"mano"` uguale a `None` si saltano.

<details>
<summary>Suggerimento</summary>

```python
    per_mano = defaultdict(Counter)
    for s in segmenti:
        if s["mano"] is None:
            ___
        per_mano[s["mano"]][s["inchiostro"]] += ___
    return dict(per_mano)
```

Nota: `dict(per_mano)` trasforma in dizionario normale solo il livello esterno. I valori
restano `Counter`, ed è quello che chiede la docstring.
</details>

## 7. Verifica e diario

1. Che cosa restituisce `Counter("anna")["n"]`? E `Counter("anna")["z"]`?
2. Hai un `defaultdict(list)` chiamato `gruppi` senza la chiave `"high"`. Che differenza c'è
   fra `"high" in gruppi` e `gruppi["high"]`?
3. Perché si scrive `defaultdict(list)` e non `defaultdict([])`?
4. In `delta_cohesion.py`, che differenza c'è fra `len(neighbors)` e `sum(neighbors.values())`?

<details>
<summary>Risposte</summary>

1. `2` e `0`. Una chiave assente in un `Counter` vale 0, senza errore e senza essere creata.
2. `in` risponde `False` e non cambia niente; `gruppi["high"]` restituisce `[]` e **crea** la
   chiave `"high"` con una lista vuota.
3. Perché `defaultdict` vuole una fabbrica da chiamare ogni volta che manca una chiave, così
   ogni chiave riceve una lista nuova. `[]` è una lista sola, non una fabbrica, e Python la rifiuta.
4. `len` conta le chiavi, cioè i vicini distinti (il grado); `sum` dei valori conta i legami,
   cioè quante volte ciascun vicino condivide una catena con il seg.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 10 · G1».
