# Settimana 5 · Giorno 1 · L'albero e i namespace

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- guardare un file TEI come lo guarda Python: un **albero** di elementi, e disegnarlo;
- aprire un file XML con lxml e arrivare alla sua radice (`etree.parse`, `getroot`);
- leggere il nome, gli attributi e i figli di un elemento (`.tag`, `.get`, `.set`, `len`, `[0]`, `for`);
- perché il tag di un `<seg>` per lxml è `{http://www.tei-c.org/ns/1.0}seg` e perché
  `el.get("xml:id")` non trova niente;
- scrivere le tre funzioni di comodo (`q`, `ln`, `xml_id`) che userai per tutta la settimana.

Questa è la settimana centrale del corso. Le tue guardie, `migrate.py`,
`impact_index.py`: quasi tutto il tuo Python lavora su file TEI con lxml. Il TEI lo
conosci meglio di chiunque scriva quei programmi; quello che manca è il modo in cui
**lxml** se lo rappresenta. Oggi costruiamo proprio questo: un'immagine chiara
dell'albero. Tutto il resto della settimana poggia su questa immagine.

---

## 1. Lo stesso file, visto in due modi

Quando apri un file TEI in un editor vedi **testo**: caratteri, parentesi angolari,
rientri. Tu lo leggi già come una struttura: sai che il `<seg>` sta dentro il `<p>`,
che il `<p>` sta dentro il `<div>`, e che `</seg>` chiude il `<seg>` aperto prima.

Un programma non può lavorare sul testo così com'è: dovrebbe ogni volta ricontare
le parentesi per capire che cosa sta dentro che cosa. Per questo lxml fa una cosa
sola, all'inizio: **legge tutto il file e costruisce in memoria un albero**. Da quel
momento in poi non si lavora più sul testo, ma sull'albero.

Prendi questo pezzo del file di prova (senza attributi, per ora):

```xml
<text>
  <body>
    <div>
      <pb/>
      <p>
        <seg>...</seg>
        <seg>...</seg>
        <seg>...</seg>
      </p>
    </div>
  </body>
</text>
```

Disegnato come albero diventa:

```
text
└── body
    └── div
        ├── pb
        └── p
            ├── seg
            ├── seg
            └── seg
```

Ogni casella è un **elemento**: non un tag, ma tutto quello che va dal tag d'apertura
a quello di chiusura, contenuto compreso. Le parole per parlarne sono quelle di un
albero genealogico, e le userai di continuo:

| Parola | Significato | Nel disegno |
|---|---|---|
| **radice** (*root*) | l'elemento che contiene tutti gli altri | `text` |
| **genitore** (*parent*) | l'elemento che ne contiene direttamente un altro | `p` è il genitore dei tre `seg` |
| **figli** (*children*) | gli elementi contenuti direttamente | i figli di `div` sono `pb` e `p` |
| **fratelli** (*siblings*) | elementi con lo stesso genitore | i tre `seg` |
| **discendenti** | figli, figli dei figli e così via | tutti i discendenti di `body` |
| **antenati** | genitore, genitore del genitore... | gli antenati di un `seg` sono `p`, `div`, `body`, `text` |

Una distinzione che conta: i figli sono solo quelli **diretti**. Il `seg` è un
discendente di `div`, ma non un suo figlio.

> **Su carta.** Prima di andare avanti, prendi un foglio e disegna l'albero completo di
> `dati/capitolo.xml` (lo apri fra un attimo), fino ai `seg`. Non serve disegnare il
> contenuto dei `seg`: lo facciamo mercoledì, ed è lì che lxml diventa diverso da come
> te lo aspetti. Questo disegno ti servirà per tutta la settimana.

## 2. I file di prova

Nella cartella del modulo c'è una cartella `dati/` con quattro file:

| File | Che cos'è |
|---|---|
| `capitolo.xml` | un TEI piccolo ma vero: namespace TEI, `<listWit>` con due testimoni, tre `<seg>` con `xml:id` e `@ana`, un `<app>` con `<lem>` e `<rdg>`, un `<subst>` dentro una parola, due `<pb>`, due `<note>` con `@target` |
| `capitolo-rotto.xml` | la stessa cosa, rovinata apposta: ogni errore è annunciato da un commento `ERRORE` |
| `capitolo.rng` | un piccolo schema RelaxNG per questi file (giorno 5) |
| `capitolo.sch` | un piccolo Schematron (giorno 5) |

Il testo è preso dal primo capitolo del *Castello*, molto accorciato. Aprilo adesso in
VS Code e guardalo per un paio di minuti: è il materiale di tutta la settimana.

## 3. Aprire un file con lxml

Apri il terminale nella cartella del corso, attiva l'ambiente virtuale (`(.venv)`
all'inizio della riga) e spostati nella cartella del modulo, così i percorsi dei file
di prova sono corti:

```bash
cd moduli/04-xml-tei-lxml
```

```bash
python3
```

Poi, nell'interprete:

```python
>>> from lxml import etree
>>> albero = etree.parse("dati/capitolo.xml")
>>> albero
<lxml.etree._ElementTree object at 0x...>
>>> radice = albero.getroot()
>>> radice
<Element {http://www.tei-c.org/ns/1.0}TEI at 0x...>
```

(Al posto di `0x...` vedrai un numero esadecimale come `0x7f084aa67880`: è
l'indirizzo dell'oggetto in memoria, cambia ogni volta e non ha importanza.)

Riga per riga:

- `from lxml import etree`: dalla libreria lxml prendi il modulo `etree` (*element
  tree*, albero di elementi). Tutto quello che faremo passa da lì.
- `etree.parse("dati/capitolo.xml")` legge il file e costruisce l'albero. *Parse*
  vuol dire «analizzare»: è la lettura con il conteggio delle parentesi, fatta una
  volta per tutte. Accetta un percorso come stringa (oppure un `Path`, come quelli
  della settimana scorsa).
- Il risultato è un **documento** (`_ElementTree`), non ancora un elemento.
- `.getroot()` dà la **radice**, l'elemento `<TEI>`.

Perché due passaggi? Perché un file XML contiene qualcosa in più della radice: la
dichiarazione `<?xml version="1.0"...?>` e, nel nostro file, un'istruzione
`<?xml-model ...?>` che sta **prima** di `<TEI>`, fuori dall'albero degli elementi.
Il documento tiene tutto; la radice è l'albero vero e proprio. Quasi sempre si
lavora sulla radice. Ci torniamo giovedì, quando scriveremo il file su disco.

Due errori che incontrerai. Se sbagli il nome del file:

```python
>>> etree.parse("dati/capitolo.xm")
Traceback (most recent call last):
  ...
OSError: Error reading file 'dati/capitolo.xm': failed to load "dati/capitolo.xm": No such file or directory
```

Se il file non è XML ben formato, `parse` si rifiuta di costruire l'albero e ti dice
dove si è fermato. Per provare senza rovinare un file, c'è `etree.fromstring`, che
costruisce un albero da una stringa invece che da un file:

```python
>>> etree.fromstring("<seg>Povir'huomo</sge>")
Traceback (most recent call last):
  ...
lxml.etree.XMLSyntaxError: Opening and ending tag mismatch: seg line 1 and sge, line 1, column 23
```

«Il tag d'apertura `seg` e quello di chiusura `sge` non corrispondono, riga 1,
colonna 23.» È lo stesso messaggio che ti dà oXygen, con le stesse parole.

> Le prime righe di un errore Python (il *traceback*) dicono in quale punto del
> programma è successo; per un errore nell'interprete puoi saltarle e leggere
> **l'ultima riga**, che dice che cosa è successo. Nel corso le abbrevio con `...`.
> Il testo esatto dei messaggi può cambiare un poco con la versione di lxml.

`fromstring` ti sarà utilissimo questa settimana: per capire una cosa, invece di
cercarla nel file grande, la riscrivi in piccolo in una stringa e la provi.

## 4. Un elemento è un oggetto con delle proprietà

Ogni casella del tuo disegno, in Python, è un **oggetto** `Element`. Un oggetto è un
valore che porta con sé dei dati (che si leggono con il punto: `radice.tag`) e delle
operazioni (che si chiamano con il punto e le parentesi: `radice.getroot()`,
`radice.get("n")`). Lo conosci già: anche una stringa è un oggetto, e `"teresa".upper()`
è un'operazione sua.

Il nome dell'elemento sta in `.tag`:

```python
>>> radice.tag
'{http://www.tei-c.org/ns/1.0}TEI'
```

Quella parte fra graffe la spieghiamo al paragrafo 6. Intanto guardiamo i figli.
Un elemento si comporta come una **lista dei suoi figli diretti**:

```python
>>> len(radice)
2
>>> radice[0].tag
'{http://www.tei-c.org/ns/1.0}teiHeader'
>>> radice[1].tag
'{http://www.tei-c.org/ns/1.0}text'
>>> radice[-1].tag
'{http://www.tei-c.org/ns/1.0}text'
```

`len` conta i figli, `[0]` prende il primo, `[-1]` l'ultimo: esattamente come con le
liste della settimana 2. E come con una lista, si può fare un ciclo:

```python
>>> for figlio in radice:
...     print(figlio.tag)
...
{http://www.tei-c.org/ns/1.0}teiHeader
{http://www.tei-c.org/ns/1.0}text
```

Solo due righe: i figli di `<TEI>` sono `<teiHeader>` e `<text>`. Tutto il resto
(`fileDesc`, `body`, i `seg`...) sono discendenti più lontani, e il ciclo non li vede.

Per scendere, si combinano gli indici: il figlio 0 di `text` è `body`, il figlio 0 di
`body` è il `div`:

```python
>>> div = radice[1][0][0]
>>> div.tag
'{http://www.tei-c.org/ns/1.0}div'
>>> len(div)
2
```

Il `div` ha due figli: il `<pb/>` e il `<p>`. Confronta con il tuo disegno.

> **Attenzione.** Scendere con gli indici (`radice[1][0][0]`) va bene per esplorare,
> ma è fragile: basta che qualcuno aggiunga un `<front>` prima del `<body>` e l'indice
> punta all'elemento sbagliato, senza nessun errore. Domani impariamo a **cercare** gli
> elementi per nome, che è il modo giusto.

**Prova tu.** Arriva al `<p>` del capitolo e conta i suoi figli. Ti aspetti 3 (i tre
`seg`), ma Python risponde un altro numero. Perché? (La risposta è nel paragrafo 1
di domani; se hai aperto il file, forse l'hai già vista.)

## 5. Gli attributi

Gli attributi di un elemento si leggono con `.get(nome)`:

```python
>>> div.get("type")
'chapter'
>>> div.get("n")
'1'
>>> print(div.get("rend"))
None
>>> div.get("rend", "nessuno")
'nessuno'
```

- Se l'attributo c'è, `get` restituisce il suo valore, **sempre come stringa**:
  `n="1"` dà `'1'`, non il numero 1. Se ti serve un numero, `int(div.get("n"))`.
- Se l'attributo non c'è, `get` restituisce `None` (nell'interprete non stampa nulla,
  per questo ho usato `print`). Nessun errore.
- Con un secondo argomento, `get` restituisce quello al posto di `None`: è lo stesso
  `get` dei dizionari della settimana 2.

Tutti gli attributi insieme stanno in `.attrib`, che si comporta come un dizionario:

```python
>>> div.attrib
{'type': 'chapter', 'n': '1', '{http://www.w3.org/XML/1998/namespace}id': 'cap-1'}
```

Ecco di nuovo le graffe, questa volta sul nome di `xml:id`. Ci arriviamo.

Per **cambiare** o **aggiungere** un attributo c'è `.set(nome, valore)`:

```python
>>> div.set("rend", "prova")
>>> div.get("rend")
'prova'
```

Il valore deve essere una stringa. La modifica avviene **solo nell'albero in memoria**:
il file su disco resta com'era finché non lo riscrivi tu (giovedì). Puoi quindi
sperimentare quanto vuoi.

## 6. I namespace: perché il tag è così lungo

Guarda la radice del file di prova:

```xml
<TEI xmlns="http://www.tei-c.org/ns/1.0" xml:lang="it">
```

`xmlns="..."` dichiara il **namespace predefinito**: da quel punto in giù, ogni
elemento senza prefisso appartiene al namespace `http://www.tei-c.org/ns/1.0`. Il
`<seg>` del tuo file, quindi, non è un `seg` qualunque: è il `seg` **del TEI**.

A che cosa serve? Pensa ai nomi come a nomi propri: «Teresa» da sola è ambigua; con il
cognome non lo è più. Il namespace è il cognome degli elementi. Esistono molti
vocabolari XML, e alcuni nomi si ripetono: c'è un `<title>` in TEI e uno in XHTML, un
`<seg>` in TEI e magari uno in un formato inventato da qualcun altro. Il namespace li
distingue. L'indirizzo `http://www.tei-c.org/ns/1.0` sembra un sito, ma **nessuno lo
visita**: è solo un nome lungo e unico, scelto dal TEI Consortium.

lxml, per essere sempre esatto, scrive il nome completo di ogni elemento così:

```
{http://www.tei-c.org/ns/1.0}seg
 └────── namespace ──────┘└┬┘
                      nome locale
```

Fra graffe il namespace, poi il **nome locale** (quello che scrivi nel tag). Questa
scrittura si chiama **notazione di Clark**, dal nome di James Clark che l'ha proposta.
È l'unico modo in cui lxml conosce i nomi: per lui `"seg"` e
`"{http://www.tei-c.org/ns/1.0}seg"` sono due nomi diversi.

Da qui nasce l'errore più comune in assoluto con lxml e TEI:

```python
>>> radice.tag == "TEI"
False
>>> radice.tag == "{http://www.tei-c.org/ns/1.0}TEI"
True
```

Il confronto con `"TEI"` non dà errore: dà semplicemente `False`. In un programma
vero vuol dire un ciclo che non trova mai niente, e una guardia che passa sempre.
Ricordalo: **se una ricerca in un file TEI non trova nulla, il primo sospetto è il
namespace.**

### Il prefisso non conta, il namespace sì

A volte il namespace si dichiara con un prefisso: `xmlns:tei="..."`, e allora i tag si
scrivono `<tei:seg>`. Per lxml è esattamente lo stesso elemento:

```python
>>> a = etree.fromstring('<seg xmlns="http://www.tei-c.org/ns/1.0">x</seg>')
>>> b = etree.fromstring('<tei:seg xmlns:tei="http://www.tei-c.org/ns/1.0">x</tei:seg>')
>>> a.tag == b.tag
True
>>> b.tag
'{http://www.tei-c.org/ns/1.0}seg'
```

Il prefisso è solo un'abbreviazione locale, valida dentro quel file; quello che conta
è l'indirizzo a cui rimanda. Lo rivedremo domani con XPath, dove il prefisso lo
sceglierai tu.

### Separare i due pezzi: `QName`

Per avere il nome locale senza namespace, lxml offre `etree.QName` (*qualified name*,
nome qualificato):

```python
>>> nome = etree.QName(radice)
>>> nome.localname
'TEI'
>>> nome.namespace
'http://www.tei-c.org/ns/1.0'
```

Si può ottenere lo stesso risultato anche lavorando sulla stringa, tagliando dopo la
graffa chiusa:

```python
>>> radice.tag.split("}")[-1]
'TEI'
```

Funziona, ed è quello che fa `whitespace_guard.py`. `QName` è più leggibile e non
dipende dal formato della stringa: nel corso usiamo quello.

## 7. `xml:id`, l'attributo con il prefisso riservato

C'è un prefisso che non si dichiara mai: `xml:`. È riservato dallo standard XML ed è
legato per sempre al namespace `http://www.w3.org/XML/1998/namespace`. Per questo
`xml:id` e `xml:lang` funzionano in ogni file senza nessun `xmlns`.

Ma per lxml anche questo è un nome con namespace, e quindi si scrive in notazione di
Clark. Ecco l'errore silenzioso più insidioso della settimana:

```python
>>> print(div.get("xml:id"))
None
>>> div.get("{http://www.w3.org/XML/1998/namespace}id")
'cap-1'
```

`div.get("xml:id")` non dà errore: dice tranquillamente che l'attributo non c'è.
Una guardia che controlla gli `xml:id` scritta così troverebbe zero identificatori in
un file che ne ha centinaia, e segnalerebbe ogni puntatore come rotto (o, peggio, non
ne controllerebbe nessuno).

**Prova tu.** Leggi `xml:lang` della radice. Che nome devi passare a `get`?

## 8. Le funzioni di comodo: `q`, `ln`, `xml_id`

Scrivere `"{http://www.tei-c.org/ns/1.0}seg"` ogni volta è lungo e facile da
sbagliare. Per questo ogni tuo script comincia definendo delle **costanti** e delle
piccole funzioni di comodo. In questo modulo le chiamiamo così (sono già in cima a
`esercizi.py`):

```python
TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
XMLID = "{" + XML + "}id"
NS = {"tei": TEI}
```

- `TEI` e `XML` sono i due namespace;
- `XMLID` è il nome completo di `xml:id`, già pronto per `get`;
- `NS` è un dizionario che useremo domani con XPath.

E le tre funzioni che scrivi oggi:

| Funzione | Che cosa fa | Esempio |
|---|---|---|
| `q(nome)` | dal nome locale al nome completo TEI | `q("seg")` → `'{http://www.tei-c.org/ns/1.0}seg'` |
| `ln(el)` | dall'elemento al suo nome locale | `ln(radice)` → `'TEI'` |
| `xml_id(el)` | l'`xml:id` dell'elemento, o `None` | `xml_id(div)` → `'cap-1'` |

`q` sta per *qualified*, `ln` per *local name*: sono i nomi che usi già in
`migrate.py`. Nella settimana 8 raccoglieremo queste funzioni, e quelle dei prossimi
giorni, in un modulo unico, `tei_utils`, da importare in tutti i tuoi script invece di
riscriverle ogni volta. Per questo conviene sceglierne adesso **un nome solo**, chiaro,
e tenerlo.

Un dettaglio di scrittura. Per costruire `{...}seg` con una f-string c'è un problema:
in una f-string le graffe servono già a inserire valori. Per scrivere una graffa
**vera** bisogna raddoppiarla:

```python
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> nome = "seg"
>>> f"{{{TEI}}}{nome}"
'{http://www.tei-c.org/ns/1.0}seg'
>>> "{" + TEI + "}" + nome
'{http://www.tei-c.org/ns/1.0}seg'
```

Nella prima, `{{` è una graffa vera, `{TEI}` inserisce il valore, `}}` è un'altra
graffa vera: tre graffe di fila, che si leggono male. La seconda forma, con il `+`, fa
la stessa cosa ed è più chiara: scegli quella che ti è più leggibile.

## 9. Un primo modo di cercare: `iter`

Domani studiamo la ricerca a fondo. Per gli esercizi di oggi ti basta un solo
strumento: `radice.iter(nome)` percorre **tutti i discendenti** (a qualsiasi
profondità, radice compresa) e ti dà, uno dopo l'altro, quelli con quel nome, nell'ordine
in cui compaiono nel file.

```python
>>> SEG = "{http://www.tei-c.org/ns/1.0}seg"
>>> XMLID = "{http://www.w3.org/XML/1998/namespace}id"
>>> for seg in radice.iter(SEG):
...     print(seg.get(XMLID), seg.get("ana"))
...
seg-p1 #operation-delimitazione #impact-low
seg-p2 #legittimazione-biblica #operation-precisatio #impact-medium
seg-p3 #operation-delimitazione #impact-low
```

Nota che il nome va dato **completo**: con `radice.iter("seg")` il ciclo non
stamperebbe niente, per il motivo del paragrafo 6.

Per contarli, si raccolgono in una lista con `list(...)` e si misura la lista:

```python
>>> len(list(radice.iter(SEG)))
3
```

`list(...)` prende tutti i valori che `iter` produce uno alla volta e li mette in una
lista vera, su cui `len` funziona.

## 10. Nel tuo codice

Ecco le stesse funzioni di comodo in due dei tuoi script.

[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py#L32-L34)
(castello-anima-TEI-IA), righe 32–34:

```python
TEI = "http://www.tei-c.org/ns/1.0"
def T(t): return "{%s}%s" % (TEI, t)
XMLID = "{http://www.w3.org/XML/1998/namespace}id"
```

- Riga 32: la costante del namespace, come la nostra `TEI`.
- Riga 33: una funzione scritta tutta su una riga (`def ... : return ...`). Python lo
  permette, ma la convenzione di stile di Python (la PEP 8) vuole il corpo a capo,
  rientrato: si legge meglio. `"{%s}%s" % (TEI, t)` è il modo **vecchio** di costruire
  stringhe: ogni `%s` viene sostituito, in ordine, dai valori della tupla dopo il `%`.
  Fa esattamente quello che fa la nostra `q`. Oggi si preferiscono le f-string, e
  infatti ruff, con la configurazione del corso, segnala questa riga (regola `UP031`).
- Riga 34: il nome completo di `xml:id`, scritto per intero.

[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py#L25-L28)
(bertolucci-scartafacci-TEI-edition), righe 25–28:

```python
TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
def q(tag): return f"{{{TEI}}}{tag}"            # nome qualificato TEI
def ln(el): return etree.QName(el).localname     # local-name
```

- Righe 25–26: i due namespace, come le nostre `TEI` e `XML`.
- Riga 27: la stessa `T` di prima, ma con il nome `q` e una f-string con le tre graffe
  del paragrafo 8.
- Riga 28: `ln` con `QName`, esattamente come la scriverai tu.

Stessa idea, nomi diversi (`T` in un file, `q` nell'altro), costruzione diversa. E
queste righe, con piccole varianti, si ripetono in 22 file dei tuoi repository. Non è
un errore, ma vuol dire che una correzione va fatta 22 volte: è il problema che
risolveremo nella settimana 8.

## 11. Gli esercizi di oggi

Sezione `G1` di `esercizi.py`. Le costanti `TEI`, `XML`, `XMLID` e `NS` sono già
scritte in cima al file: usale.

### Esercizio 1 · `q`

Dal nome locale al nome completo TEI: `q("seg")` deve dare
`"{http://www.tei-c.org/ns/1.0}seg"`. Una riga, con la costante `TEI`.

<details>
<summary>Suggerimento</summary>

```python
    return "{" + TEI + "}" + nome
```
</details>

### Esercizio 2 · `ln`

Il nome locale di un elemento. Rileggi il paragrafo 6, «Separare i due pezzi».

<details>
<summary>Suggerimento</summary>

`etree.QName(el)` costruisce il nome qualificato; il suo `.localname` è quello che ti
serve. Una riga con `return`.
</details>

### Esercizio 3 · `xml_id`

Il valore di `xml:id`, oppure `None` se l'elemento non ce l'ha. Ricordati quale nome
va dato a `get` (paragrafo 7). Ti basta `get`, che restituisce già `None` da solo
quando l'attributo manca.

<details>
<summary>Suggerimento</summary>

```python
    return el.get(XMLID)
```
</details>

### Esercizio 4 · `ana_dei_seg`

Riceve una radice e restituisce un dizionario: per ogni `<seg>` TEI, la chiave è il
suo `xml:id` e il valore è il suo `@ana`. Con il file di prova:

```python
{"seg-p1": "#operation-delimitazione #impact-low",
 "seg-p2": "#legittimazione-biblica #operation-precisatio #impact-medium",
 "seg-p3": "#operation-delimitazione #impact-low"}
```

Due casi particolari, che i test controllano:

- un `<seg>` **senza** `@ana` va nel dizionario con la stringa vuota `""` come valore;
- un `<seg>` **senza** `xml:id` si salta (non avrebbe una chiave).

Uno scheletro da completare:

```python
    risultato = {}
    for seg in radice.iter(___):
        identificatore = xml_id(seg)
        if identificatore is None:
            ___
        risultato[identificatore] = seg.get(___, ___)
    return risultato
```

<details>
<summary>Suggerimento 1</summary>

Il nome da dare a `iter` è il nome completo del `seg`: usa la tua `q`.
Per saltare al prossimo `seg` dentro un ciclo c'è `continue` (settimana 1, giorno 2).
</details>

<details>
<summary>Suggerimento 2</summary>

I quattro buchi sono: `q("seg")`, `continue`, `"ana"`, `""`.
</details>

Lancia i test:

```bash
pytest moduli/04-xml-tei-lxml -k g1
```

(Il comando va dato dalla cartella del corso: se sei ancora in `moduli/04-xml-tei-lxml`,
torna su con `cd ../..`.)

Un test controlla anche che `el.get("xml:id")` restituisca `None`: è lì per
ricordarti l'errore del paragrafo 7.

## 12. Verifica e diario

1. Nel tuo disegno, qual è il genitore del `<pb n="1r"/>`? E quanti figli ha `<body>`?
2. Che cosa restituisce `radice.tag == "TEI"` per il file di prova, e perché?
3. Perché `el.get("xml:id")` restituisce `None` anche se l'attributo c'è?
4. Qual è la differenza fra `etree.parse(...)` e `etree.parse(...).getroot()`?

<details>
<summary>Risposte</summary>

1. Il genitore del `<pb>` è il `<div>`. `<body>` ha un solo figlio, il `<div>`.
2. `False`: il tag completo è `'{http://www.tei-c.org/ns/1.0}TEI'`, perché il file
   dichiara il namespace TEI, e lxml confronta sempre i nomi completi.
3. Perché per lxml il nome dell'attributo è `{http://www.w3.org/XML/1998/namespace}id`:
   il prefisso `xml:` corrisponde a un namespace, come tutti i prefissi.
4. `parse` dà il documento intero (che comprende anche ciò che sta fuori dalla radice,
   come l'istruzione `<?xml-model?>`); `getroot()` dà l'elemento radice, `<TEI>`,
   su cui di solito si lavora.
</details>

Scrivi la tua riga in `DIARIO.md` alla voce «Settimana 5 · G1». Conserva il disegno
dell'albero: domani e mercoledì lo completiamo.
