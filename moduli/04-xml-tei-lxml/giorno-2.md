# Settimana 5 · Giorno 2 · Cercare: `iter`, `findall`, XPath

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che nell'albero di lxml ci sono anche i commenti, e perché le tue guardie controllano
  `isinstance(e.tag, str)`;
- trovare elementi a qualsiasi profondità con `iter`, anche più nomi insieme;
- usare `find` e `findall` con il dizionario dei namespace;
- scrivere interrogazioni XPath con condizioni, e leggere attributi e testo con XPath;
- risalire l'albero con `getparent` (e trovare il `<seg>` che contiene un elemento);
- scegliere lo strumento giusto fra i tre.

---

## 0. Preparare l'interprete

Come ieri: dalla cartella del corso, con `(.venv)` attivo, `cd moduli/04-xml-tei-lxml`
e poi `python3`. Ricrea le cose di ieri (le funzioni si possono scrivere direttamente
nell'interprete, come la `raddoppia` della settimana 1):

```python
>>> from lxml import etree
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> XMLID = "{http://www.w3.org/XML/1998/namespace}id"
>>> NS = {"tei": TEI}
>>> def q(nome):
...     return "{" + TEI + "}" + nome
...
>>> def ln(el):
...     return etree.QName(el).localname
...
>>> radice = etree.parse("dati/capitolo.xml").getroot()
```

> **Scorciatoia.** Se ieri hai completato gli esercizi e i test sono verdi, al posto
> delle due funzioni puoi scrivere `from esercizi import q, ln, xml_id, NS`: Python
> carica il tuo `esercizi.py` (che sta nella cartella corrente) e ne prende le funzioni.
> È il primo assaggio di quello che faremo nella settimana 8.

## 1. Nell'albero ci sono anche i commenti

Ieri ti ho chiesto di contare i figli del `<p>` del capitolo. Ti aspettavi 3, i tre
`<seg>`. Ecco che cosa risponde Python:

```python
>>> p = radice[1][0][0][1]
>>> len(p)
6
>>> p[0]
<!-- P1 apertura: miseria dell'uomo -->
>>> p[1].tag
'{http://www.tei-c.org/ns/1.0}seg'
```

Sei figli: prima di ogni `<seg>` c'è un **commento** (`<!-- ... -->`), e lxml lo mette
nell'albero come un nodo a sé, fratello dei `<seg>`. Lo stesso vale per le
**istruzioni di elaborazione** (*processing instruction*, PI), le cose come
`<?xml-model ...?>` o `<?xml-stylesheet ...?>`. Correggi il disegno di ieri: sotto il
`<p>` ci sono sei caselle, alternate.

Commenti e PI sono oggetti simili agli elementi, ma non uguali. Hanno un `.text` (il
contenuto del commento), ma il loro `.tag` **non è una stringa**: è una funzione
interna di lxml.

```python
>>> p[0].text
" P1 apertura: miseria dell'uomo "
>>> p[0].tag
<cyfunction Comment at 0x...>
>>> isinstance(p[0].tag, str)
False
>>> isinstance(p[1].tag, str)
True
```

Perché la cosa ti riguarda? Perché alcune operazioni sugli elementi, applicate a un
commento, si rompono:

```python
>>> ln(p[0])
Traceback (most recent call last):
  ...
ValueError: Invalid input tag of type ...
```

`QName` non sa che farsene di un tag che non è un nome. E un ciclo che passa per
tutti i nodi del file prima o poi incontra un commento: il tuo `teiText.xml` ne ha uno
prima di quasi ogni `<seg>`. Ecco perché i tuoi script sono pieni di questa riga:

```python
if not isinstance(e.tag, str):
    continue
```

Si legge: «se il tag di questo nodo non è una stringa, cioè se non è un elemento vero
ma un commento o una PI, passa al prossimo». È la stessa `isinstance` della settimana
1, usata per riconoscere un tipo.

## 2. `iter`: tutti i discendenti

Ieri hai visto `radice.iter(q("seg"))`. Vediamolo a fondo.

**Senza argomenti**, `iter()` percorre **tutti** i nodi sotto un elemento (lui
compreso), a qualsiasi profondità, nell'ordine in cui compaiono nel file: è come
leggere il file dall'alto in basso e fermarsi a ogni tag d'apertura. Commenti e PI
compresi:

```python
>>> len(list(radice.iter()))
39
>>> len([e for e in radice.iter() if isinstance(e.tag, str)])
36
```

39 nodi, di cui 36 elementi veri: la differenza sono i tre commenti.

**Con un nome**, `iter` restituisce solo gli elementi con quel nome. I commenti non
hanno mai un nome, quindi in questo caso non c'è niente da filtrare:

```python
>>> [n.get("n") for n in radice.iter(q("pb"))]
['1r', '1v']
```

Il primo `<pb>` sta nel `<div>`, il secondo dentro il `<seg>` `seg-p3`: `iter` li
trova tutti e due, alla profondità a cui stanno.

**Con più nomi**, li cerca tutti insieme, sempre nell'ordine del file:

```python
>>> [ln(e) for e in radice.iter(q("lem"), q("rdg"))]
['lem', 'rdg', 'lem', 'rdg']
```

E `iter` parte **dall'elemento su cui lo chiami**: `seg.iter(...)` cerca solo dentro
quel `seg`. È il modo più semplice di limitare una ricerca a un pezzo del documento:

```python
>>> seg1 = radice[1][0][0][1][1]
>>> seg1.get(XMLID)
'seg-p1'
>>> [ln(e) for e in seg1.iter()]
['seg', 'app', 'lem', 'rdg', 'subst', 'del', 'add']
```

Nota che il primo della lista è il `seg` stesso. Nessun commento qui, quindi `ln`
non si rompe. (E di nuovo: l'indice `radice[1][0][0][1][1]` è fragile, fra poco lo
sostituiamo con una ricerca.)

### `local_iter`: cercare senza namespace

`iter(q("seg"))` trova solo i `seg` **del TEI**. A volte vuoi un programma che
funzioni anche su file senza namespace, o con un namespace sbagliato (capita con file
vecchi o esportati male). Allora si confronta il **nome locale**, e si saltano i
commenti:

```python
>>> [e.get(XMLID) for e in radice.iter() if isinstance(e.tag, str) and ln(e) == "seg"]
['seg-p1', 'seg-p2', 'seg-p3']
```

L'ordine delle due condizioni conta: `and` valuta la seconda **solo se** la prima è
vera. Così `ln(e)` non viene mai chiamata su un commento. Se le inverti, il ciclo si
rompe al primo commento con il `ValueError` di prima.

Il prezzo di questa tolleranza è che trova anche i `seg` di altri vocabolari, se ce ne
sono. Nei tuoi file non succede, ma sappi che è una scelta.

## 3. `find` e `findall`: percorsi semplici

`find` e `findall` accettano un **percorso**, scritto in un piccolo linguaggio
(*ElementPath*) che somiglia ai percorsi delle cartelle:

| Percorso | Significato |
|---|---|
| `"nome"` | i figli diretti con quel nome |
| `".//nome"` | i discendenti, a qualsiasi profondità |
| `"a/b"` | i figli `b` dei figli `a` |

`findall` restituisce la lista di tutti quelli che trova; `find` solo il primo, oppure
`None`.

Il nome, come sempre, va completo. Ma qui c'è una comodità: si può passare un
dizionario di **prefissi** e scrivere `tei:seg` invece del nome lungo:

```python
>>> len(radice.findall(".//" + q("seg")))
3
>>> len(radice.findall(".//tei:seg", NS))
3
>>> radice.findall("tei:seg", NS)
[]
```

L'ultima riga cerca solo fra i figli **diretti** della radice, e lì di `seg` non ce
ne sono. Il dizionario `NS = {"tei": TEI}` dice: «quando scrivo `tei:`, intendo il
namespace TEI». Il prefisso lo scegli tu: potresti scrivere `{"t": TEI}` e poi `t:seg`.
Non deve coincidere con quello del file (che infatti non ne usa nessuno).

Se usi un prefisso senza passare il dizionario:

```python
>>> radice.findall(".//tei:seg")
Traceback (most recent call last):
  ...
SyntaxError: prefix 'tei' not found in prefix map
```

E l'errore più comune con `find`: quando non trova niente, restituisce `None`, e il
programma si rompe **alla riga dopo**, non lì:

```python
>>> lacuna = radice.find(".//tei:lacuna", NS)
>>> print(lacuna)
None
>>> lacuna.text
Traceback (most recent call last):
  ...
AttributeError: 'NoneType' object has no attribute 'text'
```

«L'oggetto `None` non ha l'attributo `text`.» Quando vedi questo messaggio, risali di
una riga: quasi sempre è un `find` che non ha trovato nulla, spesso per il namespace.
La cura è controllare: `if lacuna is not None: ...`.

## 4. XPath: il linguaggio completo

XPath lo conosci forse da oXygen, da XSLT o dalle regole Schematron: è il linguaggio
standard per indicare parti di un documento XML. lxml lo esegue con il metodo
`.xpath(...)`, che restituisce **sempre una lista**. I prefissi si passano con
`namespaces=`:

```python
>>> len(radice.xpath("//tei:seg", namespaces=NS))
3
```

`//` all'inizio vuol dire «ovunque nel documento». Fin qui è come `findall`. La
differenza è tutto il resto che XPath sa fare. Le **condizioni** fra parentesi quadre
(*predicati*):

```python
>>> [ln(e) for e in radice.xpath("//tei:*[@wit='#txt-b0']", namespaces=NS)]
['rdg', 'rdg']
>>> len(radice.xpath("//tei:seg[@corresp]", namespaces=NS))
1
```

`tei:*` vuol dire «qualsiasi elemento TEI»; `[@wit='#txt-b0']` «il cui `@wit` vale
esattamente `#txt-b0`»; `[@corresp]` «che ha un `@corresp`».

XPath sa anche restituire **valori invece di elementi**: attributi, testo, numeri.

```python
>>> radice.xpath("//tei:seg/@xml:id", namespaces=NS)
['seg-p1', 'seg-p2', 'seg-p3']
>>> radice.xpath("//tei:lem/text()", namespaces=NS)
['quante', 'proprie']
>>> radice.xpath("count(//tei:seg)", namespaces=NS)
3.0
```

Nota due cose. Il prefisso `xml:` in XPath funziona senza dichiararlo: è il prefisso
riservato di ieri. E `count` restituisce un numero decimale (`3.0`), perché in XPath
tutti i numeri sono decimali.

### Tre trappole di XPath

**Il prefisso è obbligatorio.** In XPath 1.0 (quello di lxml) un nome senza prefisso
indica un elemento **senza namespace**. Nei tuoi file non ce ne sono, e quindi:

```python
>>> radice.xpath("//seg")
[]
```

Nessun errore, lista vuota. È la stessa trappola di ieri, in un'altra forma. Se usi
il prefisso ma dimentichi `namespaces=`, almeno l'errore è chiaro:

```python
>>> radice.xpath("//tei:seg")
Traceback (most recent call last):
  ...
lxml.etree.XPathEvalError: Undefined namespace prefix
```

**`//` parte sempre dalla cima del documento**, anche se chiami `.xpath` su un elemento
interno. Per cercare **dentro** un elemento si mette un punto davanti: `.//`.

```python
>>> seg3 = radice.xpath("//tei:seg[@xml:id='seg-p3']", namespaces=NS)[0]
>>> len(seg3.xpath("//tei:pb", namespaces=NS))
2
>>> len(seg3.xpath(".//tei:pb", namespaces=NS))
1
```

Il `seg-p3` contiene un solo `<pb>`, ma `//tei:pb` li ha trovati tutti e due, anche
quello fuori. In una guardia è un errore silenzioso: conti i `<pb>` di ogni `seg` e
ottieni sempre il totale del file.

**`contains` lavora sulle lettere, non sui puntatori.** Viene voglia di cercare le
letture di un testimone con `contains(@wit, '#txt-b0')`. Ma `contains` dice solo se
una stringa ne contiene un'altra:

```python
>>> app = etree.fromstring('<app><rdg wit="#txt-b01">a</rdg><rdg wit="#txt-b0">b</rdg></app>')
>>> [r.text for r in app.xpath("//rdg[contains(@wit, '#txt-b0')]")]
['a', 'b']
```

Ha trovato anche `#txt-b01`, che è un altro testimone. Per i valori fatti di più
puntatori separati da spazi (`@wit`, `@ana`, `@target`...) conviene prendere l'attributo
e separarlo in Python con `split()`, poi confrontare pezzo per pezzo:

```python
>>> [r.text for r in app.iter("rdg") if "#txt-b0" in r.get("wit", "").split()]
['b']
```

Qui `in` lavora su una **lista** di puntatori interi, non su una stringa: `"#txt-b0"`
deve essere uguale a uno degli elementi. (Questo frammento non ha namespace, per questo
`iter("rdg")` e `//rdg` funzionano senza prefisso.)

## 5. Quale strumento, quando

| Strumento | Quando | Esempio |
|---|---|---|
| `iter(nome)` | tutti gli elementi con un nome, ovunque | tutti i `<seg>`, tutti i `<pb>` |
| `iter()` + `isinstance` | tutti gli elementi, qualunque nome | controllare un attributo su ogni elemento |
| `find` / `findall` | percorsi semplici e precisi | il `<listWit>` dentro il `<sourceDesc>` |
| `xpath` | condizioni, attributi, testo, conteggi | i `<seg>` con `@corresp`; tutti gli `@xml:id` |

Non c'è una scelta sbagliata se il risultato è giusto. Una regola pratica: comincia da
`iter`; passa a `xpath` quando ti serve una condizione che `iter` non sa esprimere.

## 6. Salire: `getparent`, `getprevious`, `getnext`

Finora siamo scesi. Ogni elemento sa anche **salire** e muoversi fra i fratelli:

- `el.getparent()`: il genitore (`None` per la radice);
- `el.getprevious()`: il fratello precedente (`None` se è il primo);
- `el.getnext()`: il fratello successivo (`None` se è l'ultimo).

```python
>>> add = radice.find(".//tei:add", NS)
>>> ln(add.getparent())
'subst'
>>> ln(add.getprevious())
'del'
>>> print(add.getnext())
None
>>> print(radice.getparent())
None
```

Attenzione: anche qui i commenti contano come fratelli. Il fratello precedente del
primo `<seg>` non è un elemento: è il commento che lo precede.

### Trovare il `<seg>` che contiene un elemento

Una guardia che trova un problema dentro un `<subst>` deve dire **dove**: e per te
«dove» vuol dire «in quale `<seg>`». Si risale di genitore in genitore finché non si
trova un `<seg>`, o finché non si arriva sopra la radice. Il ciclo adatto è `while`
(settimana 2): «continua finché la condizione è vera».

```python
>>> el = add
>>> while el is not None:
...     print(ln(el), el.get(XMLID))
...     el = el.getparent()
...
add None
subst None
rdg None
app None
seg seg-p1
p None
div cap-1
body None
text None
TEI None
```

Ogni giro stampa l'elemento e poi passa al genitore. Dopo `TEI`, `getparent()` dà
`None`, la condizione `el is not None` diventa falsa e il ciclo si ferma. Se invece di
stampare tutti gli antenati ti fermi al primo `seg` con `return`, hai la funzione
`seg_of` di stasera. Ripercorri il cammino sul tuo disegno: `add` → `subst` → `rdg` →
`app` → `seg`.

## 7. I valori di `@ana`

L'`@ana` dei tuoi `seg` è una lista di puntatori separati da spazi, ciascuno con il suo
`#`. Per lavorarci si separa e si toglie il `#`:

```python
>>> seg1.get("ana")
'#operation-delimitazione #impact-low'
>>> [t.lstrip("#") for t in seg1.get("ana").split()]
['operation-delimitazione', 'impact-low']
```

`lstrip("#")` toglie i `#` all'inizio della stringa (solo a sinistra: *left strip*).
Se il `seg` non ha `@ana`, `get` darebbe `None`, e `None.split()` si rompe: per questo
nell'esercizio userai `get("ana", "")`, che con un attributo mancante dà una stringa
vuota, e `"".split()` dà una lista vuota.

**Prova tu.** Scrivi una comprensione di lista che dia gli `xml:id` dei `seg` il cui
`@ana` contiene il valore `impact-low`. Ti aspetti `['seg-p1', 'seg-p3']`.

<details>
<summary>Una soluzione</summary>

```python
[s.get(XMLID) for s in radice.iter(q("seg"))
 if "impact-low" in [t.lstrip("#") for t in s.get("ana", "").split()]]
```

Con la funzione `ana_tokens` di stasera diventa molto più leggibile:
`if "impact-low" in ana_tokens(s)`.
</details>

## 8. Nel tuo codice

[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py#L47-L61)
(castello-anima-TEI-IA), righe 47–61:

```python
# ---------- parsing tollerante ai namespace ----------
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
def ln(el): return etree.QName(el).localname
def local_iter(root, name): return (e for e in root.iter() if isinstance(e.tag,str) and ln(e)==name)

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

Adesso lo leggi tutto:

- Riga 47: il commento dice la scelta di fondo, «tollerante ai namespace»: lo script
  cerca per nome locale, come al paragrafo 2.
- Riga 50: `local_iter` è la comprensione del paragrafo 2, con `isinstance` **prima**
  di `ln` per non rompersi sui commenti. È fra parentesi tonde invece che quadre: è
  un'*espressione generatrice*, che produce gli elementi uno alla volta invece di
  costruire subito la lista (l'hai vista nella settimana 2 dentro `any` e `join`). Per
  un ciclo `for` il risultato è lo stesso. Nell'esercizio restituirai una lista, che è
  più facile da controllare e da contare.
- Riga 53: `(el.get("ana") or "")` fa la stessa cosa del nostro `get("ana", "")`: se
  `get` dà `None`, `or` prende la stringa vuota.
- Righe 54–57: `operation_of` cerca fra i valori di `@ana` quello che comincia con
  `operation-` e restituisce il resto: `t[len("operation-"):]` è una fetta che salta i
  primi 10 caratteri. Da `operation-delimitazione` resta `delimitazione`.
- Righe 58–61: `impact_of`, stessa idea, ma restituisce il valore intero.

E in
[guardia_puntatori.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_puntatori.py#L43-L46)
(castello-dell-anima-edizione), righe 43–46:

```python
def xp(q):
    return root.xpath(q, namespaces={"t": NS})

ids = {e.get(XMLID) for e in root.iter() if isinstance(e.tag, str) and e.get(XMLID) is not None}
```

- `xp` è una scorciatoia per non ripetere `namespaces=` a ogni chiamata; il prefisso
  scelto qui è `t`, non `tei`: è il prefisso «tuo» del paragrafo 3. (Attenzione: in
  questo file `NS` è il namespace TEI come stringa, mentre nel corso `NS` è il
  dizionario. Quando i nomi non sono uniformi fra file, bisogna rileggere ogni volta
  che cosa vogliono dire: un altro motivo per `tei_utils`.)
- La riga 46 è una comprensione d'**insieme** (graffe): raccoglie tutti gli `xml:id`
  del documento, saltando i commenti. La userai venerdì.

## 9. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`. Puoi usare le funzioni di ieri (`q`, `ln`, `xml_id`):
stanno nello stesso file.

### Esercizio 1 · `local_iter`

Tutti gli elementi con un certo nome locale, in qualsiasi namespace, saltando
commenti e PI. Restituisci una **lista**. È la comprensione del paragrafo 2, dentro
una funzione.

<details>
<summary>Suggerimento</summary>

```python
    return [e for e in radice.iter() if ___ and ln(e) == nome]
```

Nel buco va il controllo che `e` sia un elemento vero.
</details>

### Esercizio 2 · `ana_tokens`

Da `<seg ana="#operation-delimitazione #impact-low">` a
`["operation-delimitazione", "impact-low"]`; senza `@ana`, una lista vuota. Il
paragrafo 7 ha tutti i pezzi.

<details>
<summary>Suggerimento</summary>

```python
    return [t.lstrip("#") for t in el.get("ana", "").split()]
```
</details>

### Esercizio 3 · `letture_del_testimone`

Riceve la radice e una sigla (per esempio `"txt-b0"`, **senza** `#`) e restituisce la
lista degli elementi `<lem>` e `<rdg>` il cui `@wit` contiene il puntatore
`"#txt-b0"`. Usa XPath per trovare tutti i `<lem>` e `<rdg>`, poi controlla `@wit` in
Python, come alla fine del paragrafo 4.

In XPath la barra verticale `|` unisce due ricerche: `"//tei:lem | //tei:rdg"` dà
tutti i `lem` e tutti gli `rdg`, nell'ordine del documento.

```python
    trovati = []
    for el in radice.xpath(___, namespaces=NS):
        if ___ in el.get("wit", "").split():
            trovati.append(el)
    return trovati
```

<details>
<summary>Suggerimento</summary>

Il primo buco è la stringa XPath con la `|`. Il secondo è il puntatore da cercare: la
sigla con il `#` davanti, cioè `"#" + sigla`.
</details>

Un test controlla proprio la trappola di `contains`: con `wit="#txt-b01"` e la sigla
`txt-b0`, quell'elemento **non** deve comparire.

### Esercizio 4 · `seg_of`

L'`xml:id` del `<seg>` più vicino che contiene l'elemento (o dell'elemento stesso, se
è un `<seg>` con `xml:id`); `None` se non c'è. I `<seg>` **senza** `xml:id` si saltano:
si continua a salire. È il ciclo `while` del paragrafo 6, con un `return` al posto
della `print`.

```python
    p = el
    while p is not None:
        if ___ and ___:
            return xml_id(p)
        p = ___
    return None
```

<details>
<summary>Suggerimento 1</summary>

La condizione ha due parti: il tag di `p` è quello del `seg` TEI (`p.tag == q("seg")`),
**e** `p` ha un `xml_id`.
</details>

<details>
<summary>Suggerimento 2</summary>

```python
        if p.tag == q("seg") and xml_id(p):
            return xml_id(p)
        p = p.getparent()
```

`and xml_id(p)` funziona perché `None` (e la stringa vuota) contano come «falso» in una
condizione.
</details>

```bash
pytest moduli/04-xml-tei-lxml -k g2
```

## 10. Verifica e diario

1. Perché `len(p)` per il `<p>` del capitolo dà 6 e non 3?
2. Che cosa restituisce `radice.xpath("//seg")` su un file TEI, e perché?
3. Hai un elemento `seg` e scrivi `seg.xpath("//tei:note", namespaces=NS)`. Trovi le
   note dentro quel `seg`?
4. In `isinstance(e.tag, str) and ln(e) == nome`, che cosa succede se inverti le due
   condizioni?

<details>
<summary>Risposte</summary>

1. Perché i commenti sono nodi dell'albero: ci sono tre commenti e tre `seg`.
2. Una lista vuota: in XPath un nome senza prefisso indica un elemento senza namespace,
   e nel file TEI tutti gli elementi sono nel namespace TEI.
3. No: `//` parte dalla cima del documento e trova tutte le note del file. Per cercare
   dentro il `seg` serve `.//tei:note`.
4. Al primo commento `ln(e)` si rompe con un `ValueError`, perché `and` valuta la
   seconda condizione solo dopo la prima: messa prima, viene valutata anche per i commenti.
</details>

Scrivi la tua riga in `DIARIO.md` alla voce «Settimana 5 · G2».
