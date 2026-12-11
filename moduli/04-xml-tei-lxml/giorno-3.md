# Settimana 5 · Giorno 3 · `.text` e `.tail`: dove sta il testo

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- dove mette lxml il testo di un elemento a contenuto misto: `.text` e `.tail`;
- disegnare l'albero di `D<subst><del>e</del><add>i</add></subst>venne`, testo compreso,
  e dire a chi appartiene ogni lettera;
- ottenere tutto il testo di un elemento con `itertext()`;
- costruire il **testo di lettura** di un `<seg>`, scegliendo `<add>` e scartando `<del>`;
- capire riga per riga come `whitespace_guard.py` riconosce la corruzione «d e i venne».

Oggi è il giorno più importante della settimana. Il modello del testo di lxml è
diverso da quello di quasi tutti gli altri strumenti XML (XSLT, XPath, oXygen, il DOM
dei browser), e quasi tutti gli errori sottili che troverai nel codice TEI, tuo o
scritto dall'AI, nascono qui. Vale la pena andare piano e disegnare.

---

## 0. Preparare l'interprete

```python
>>> from lxml import etree
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> NS = {"tei": TEI}
```

## 1. La domanda: dove va a finire il testo?

Lunedì hai disegnato l'albero fino ai `<seg>`, lasciando fuori il contenuto. Ora
entriamo. Il TEI è fatto di **contenuto misto**: dentro un `<seg>` ci sono testo ed
elementi mescolati. Prendi la parola che `whitespace_guard.py` usa come esempio,
«divenne» corretta su «devenne»:

```xml
<seg>D<subst><del>e</del><add>i</add></subst>venne</seg>
```

Gli elementi sono quattro, e l'albero è questo:

```
seg
└── subst
    ├── del
    └── add
```

Ma il testo, `D`, `e`, `i`, `venne`, dove sta? Nell'albero ci sono solo caselle di
elementi. Molti strumenti (XPath, XSLT, oXygen) risolvono il problema con dei **nodi di
testo**: caselle in più, fatte solo di testo, messe fra gli elementi. lxml **no**.
In lxml il testo non ha caselle sue: è **appeso agli elementi**, in due posti.

## 2. I due posti: `.text` e `.tail`

Ogni elemento di lxml ha due proprietà per il testo:

- **`.text`**: il testo che viene **subito dopo il tag d'apertura** dell'elemento,
  fino al primo figlio (o fino alla chiusura, se non ha figli);
- **`.tail`** (coda): il testo che viene **subito dopo il tag di chiusura**
  dell'elemento, fino al prossimo tag, qualunque esso sia.

Ecco l'albero completo, con il testo:

```
seg      .text = "D"
└── subst    .text = None        .tail = "venne"
    ├── del    .text = "e"       .tail = None
    └── add    .text = "i"       .tail = None
```

Leggilo con calma, perché contiene la sorpresa di tutta la settimana: **`venne`
non appartiene al `<seg>`, ma al `<subst>`**. È la sua coda. Il `<seg>`, dal canto
suo, contiene direttamente solo la `D`.

Proviamo:

```python
>>> seg = etree.fromstring("<seg>D<subst><del>e</del><add>i</add></subst>venne</seg>")
>>> subst = seg[0]
>>> seg.text
'D'
>>> subst.text
>>> subst.tail
'venne'
>>> subst[0].text
'e'
>>> subst[1].text
'i'
>>> print(subst[1].tail)
None
```

(`subst.text` non stampa niente: è `None`, perché fra `<subst>` e `<del>` non c'è
testo.)

### La regola per non sbagliare: guarda a sinistra

Per sapere a chi appartiene un pezzo di testo, guarda il **tag immediatamente alla sua
sinistra**:

- se è un tag d'**apertura** `<x>`, il testo è `x.text`;
- se è un tag di **chiusura** `</x>`, oppure un elemento vuoto `<x/>`, il testo è `x.tail`.

Applicala alla stringa, pezzo per pezzo:

| Testo | Tag a sinistra | Appartiene a |
|---|---|---|
| `D` | `<seg>` (apertura) | `seg.text` |
| `e` | `<del>` (apertura) | `del.text` |
| `i` | `<add>` (apertura) | `add.text` |
| `venne` | `</subst>` (chiusura) | `subst.tail` |

**Su carta.** Riprendi il disegno di lunedì e aggiungi, per il `<seg>` `seg-p3` del file
di prova, il testo con la regola della sinistra:

```xml
<seg xml:id="seg-p3" ...>Non v'è creatura in <pb n="1v"/>questa vita, che non combatta con le <app><lem wit="#txt-c">proprie</lem><rdg wit="#txt-b0"/></app> passioni.</seg>
```

Poi controlla nell'interprete:

```python
>>> radice = etree.parse("dati/capitolo.xml").getroot()
>>> seg3 = radice.xpath("//tei:seg[@xml:id='seg-p3']", namespaces=NS)[0]
>>> seg3.text
"Non v'è creatura in "
>>> seg3[0].tail
'questa vita, che non combatta con le '
>>> seg3[1].tail
' passioni.'
```

Il testo dopo il `<pb/>` è la coda del `<pb/>`: un elemento vuoto, che non ha niente
dentro, si porta dietro mezza frase. Tienilo a mente per domani: se togli quel `<pb/>`
dall'albero nel modo ingenuo, «questa vita, che non combatta con le» sparisce con lui.

## 3. Tre conseguenze

**`.text` non è «il testo dell'elemento».** È solo il primo pezzo. Per un `<seg>` con
elementi dentro, `seg.text` è il testo fino al primo figlio: `'D'`, non `'Divenne'`.
È l'errore più frequente nel codice generato in fretta: `seg.text` usato come se
fosse tutto il testo. Su un `seg` senza figli funziona, sul primo `seg` con un `<pb/>`
o un `<subst>` restituisce un pezzo di frase.

**La coda viaggia con l'elemento.** Il `.tail` è una proprietà dell'elemento come
`.tag` o `.attrib`: se sposti o togli l'elemento, la coda va con lui. Domani lo
vedremo bene.

**La coda non è contenuto dell'elemento.** `venne` è `subst.tail`, ma non sta *dentro*
il `<subst>`. Quando chiedi il testo contenuto nel `<subst>`, ottieni `ei`, senza `venne`.

## 4. Tutto il testo: `itertext()`

Per avere tutto il testo contenuto in un elemento, nell'ordine, c'è `itertext()`: dà
uno dopo l'altro tutti i pezzi di `.text` e di `.tail` dei discendenti, nell'ordine di
lettura. Si incollano con `"".join(...)`:

```python
>>> list(seg.itertext())
['D', 'e', 'i', 'venne']
>>> "".join(seg.itertext())
'Deivenne'
>>> "".join(subst.itertext())
'ei'
```

Il secondo risultato è il testo del `<seg>`; il terzo conferma la terza conseguenza:
il testo del `<subst>` non comprende la sua coda.

`itertext` salta il contenuto dei commenti, ma non le loro code: il testo che segue un
commento fa parte della frase, e resta.

`itertext` è il modo giusto quando vuoi davvero **tutto** il testo, per esempio per
contare le parole o cercare le sigle in una nota (lo fa `migrate.py`, lo vedremo
venerdì). Ma per un `seg` con un apparato o una correzione, «tutto il testo» non è
quello che legge un lettore:

```python
>>> seg1 = radice.xpath("//tei:seg[@xml:id='seg-p1']", namespaces=NS)[0]
>>> "".join(seg1.itertext())
"Povir'huomo, in quantequestequante miserie giace."
```

`quante` (il `<lem>`), poi `queste` (il `<del>` dentro il `<rdg>`), poi di nuovo `quante`
(l'`<add>`): tutte le lezioni, una dopo l'altra. Ci serve un'altra cosa.

## 5. Il testo di lettura

Il **testo di lettura** è quello che leggi tu: dalla correzione prendi la lezione
nuova (`<add>`) e lasci quella cassata (`<del>`); dall'apparato prendi il lemma
(`<lem>`) e lasci le varianti (`<rdg>`). In termini di albero:

> si legge tutto, tranne il **contenuto** di `<del>` e `<rdg>`; ma le loro **code** si
> leggono, perché le code non sono loro: sono il testo che viene dopo.

Prova ad applicarlo al disegno di `D<subst><del>e</del><add>i</add></subst>venne`,
partendo dal `seg`:

1. leggi `seg.text`: `D`;
2. passa al primo (e unico) figlio, il `subst`. Il `subst` non è da scartare, quindi
   leggi **il suo testo di lettura**, cioè rifai lo stesso lavoro su di lui:
   1. `subst.text`: niente;
   2. figlio `del`: è da scartare, il suo contenuto `e` non si legge; la sua coda
      (`None`) sì, ma è vuota;
   3. figlio `add`: non è da scartare, il suo testo di lettura è `i`; la sua coda è vuota;
   4. totale per il `subst`: `i`;
3. dopo il `subst` leggi la sua coda: `venne`;
4. totale per il `seg`: `D` + `i` + `venne` = `Divenne`.

Il punto 2 è il cuore: per leggere il `seg` devi leggere il `subst`, e per leggere il
`subst` fai **la stessa cosa** che stavi facendo per il `seg`. Una funzione che, per
fare il suo lavoro, chiama sé stessa su un pezzo più piccolo si dice **ricorsiva**.
Sembra un circolo vizioso, ma non lo è: ogni chiamata lavora su un sotto-albero più
piccolo, e quando arriva a un elemento senza figli (come `<add>`) il ciclo sui figli
è vuoto e la funzione restituisce subito il suo `.text`. È esattamente il modo in cui
hai letto il disegno, scendendo e risalendo.

In Python, il procedimento si scrive quasi parola per parola:

```python
>>> SCARTA = {"del", "rdg"}
>>> def testo_lettura(el):
...     parti = [el.text or ""]
...     for figlio in el:
...         if isinstance(figlio.tag, str) and etree.QName(figlio).localname not in SCARTA:
...             parti.append(testo_lettura(figlio))
...         parti.append(figlio.tail or "")
...     return "".join(parti)
...
>>> testo_lettura(seg)
'Divenne'
>>> testo_lettura(seg1)
"Povir'huomo, in quante miserie giace."
```

Riga per riga:

- `parti = [el.text or ""]`: la lista dei pezzi comincia con il `.text`. `or ""`
  sostituisce `None` con la stringa vuota, perché `join` vuole solo stringhe.
- `for figlio in el`: per ogni figlio diretto, in ordine.
- `if isinstance(...) and ... not in SCARTA`: se è un elemento vero (non un commento)
  e non è da scartare, aggiungi **il suo testo di lettura**: qui la funzione chiama sé
  stessa.
- `parti.append(figlio.tail or "")`: **in ogni caso**, anche per un `<del>` o un
  commento, aggiungi la coda del figlio. Questa riga è fuori dall'`if`: è il punto più
  importante di tutta la funzione.
- `return "".join(parti)`: incolla i pezzi.

Questa funzione è l'esercizio 2 di stasera: provala, ma poi riscrivila tu, senza
guardarla, partendo dal disegno.

Ecco perché quella riga conta, su una cancellatura con del testo dopo:

```python
>>> testo_lettura(etree.fromstring("<seg>Hor dico<del>,</del> voltiamoci</seg>"))
'Hor dico voltiamoci'
```

> **Prova tu.** Riscrivi la funzione nell'interprete spostando l'ultima
> `parti.append(...)` **dentro** l'`if` (rientrata come la riga sopra), e rilancia
> l'esempio qui sopra. Che cosa sparisce, e perché?

<details>
<summary>Risposta</summary>

Ottieni `'Hor dico'`: sparisce « voltiamoci», che era la coda del `<del>`. Con la riga
dentro l'`if`, le code si aggiungono solo per i figli non scartati, e così insieme al
`<del>` si butta anche il testo che lo segue. È l'errore classico: scartare un elemento
**con** la sua coda. Domani lo ritroverai quando toglieremo elementi dall'albero.
</details>

## 6. Gli spazi che rompono le parole

Adesso puoi capire il problema che ha fatto nascere `whitespace_guard.py`. Apri
`dati/capitolo-rotto.xml` e guarda il `seg-p2` (ERRORE 2):

```xml
<seg xml:id="seg-p2" ...>Come fa un Davide, che da guardar pecore d<subst>
              <del>e</del>
              <add>i</add>
            </subst>venne re.</seg>
```

È quello che succede quando un editor con il rientro automatico («Format Document»)
riformatta un file: va a capo e rientra **anche dentro** il `<subst>`. Per un occhio
umano non cambia niente. Per l'albero sì: con la regola della sinistra, quegli a capo
sono testo, e finiscono in `subst.text` e nelle code di `del` e `add`.

```python
>>> rotto = etree.parse("dati/capitolo-rotto.xml").getroot()
>>> seg2 = rotto.xpath("//tei:seg[@xml:id='seg-p2']", namespaces=NS)[0]
>>> s = seg2[0]
>>> s.text
'\n              '
>>> s[0].tail
'\n              '
>>> s[1].tail
'\n            '
```

(`\n` è il carattere «a capo», settimana 3.) E il testo, ripulito degli spazi in più
come fa qualsiasi programma di visualizzazione:

```python
>>> testo = "".join(seg2.itertext())
>>> " ".join(testo.split())
'Come fa un Davide, che da guardar pecore d e i venne re.'
```

«d e i venne»: è esattamente l'esempio nella docstring della tua guardia. La parola è
spezzata in quattro. E nota la cosa più grave: per uno schema RelaxNG il file è
**ancora valido**. Il contenuto misto ammette testo dappertutto, e uno schema non può
sapere che proprio quegli spazi rompono una parola. Lo vedrai venerdì con lo schema di
prova.

### Dove possono nascondersi gli spazi in un `<subst>`

In un `<subst>` codificato bene, «stretto» come dice la tua guardia, le lezioni si
toccano. Quindi devono essere vuoti:

- il `.text` del `<subst>` (fra `<subst>` e il primo figlio);
- il `.tail` di **ogni figlio** (fra `</del>` e `<add>`, fra `</add>` e `</subst>`).

Non conta invece il `.text` di `<del>` e `<add>`: è la lezione stessa, e può anche
contenere uno spazio vero (`<add>di lui</add>`). E non conta la coda del `<subst>`:
quella è fuori, e può cominciare con uno spazio fra parole.

### Spazio spurio, e saldato a una parola

Due domande, che sono anche due funzioni della guardia.

**Questo pezzo di testo è uno spazio spurio?** Sì se non è vuoto e o è fatto **solo**
di spazi, o contiene un a capo. È la `ha_spazio_spurio` che hai scritto nella settimana 3:

```python
>>> def spurio(s):
...     return bool(s) and (s.strip() == "" or "\n" in s)
...
>>> spurio(s.text), spurio(None), spurio("di lui")
(True, False, False)
```

`bool(s)` è `False` per `None` e per `""`.

**Questo `<subst>` è saldato a una parola?** Uno spazio dentro un `<subst>` rompe una
parola solo se il `<subst>` è attaccato a una lettera, prima o dopo. Un `<choice>` con
`<abbr>`/`<expan>` isolato fra due spazi (in un titolo, in un acrostico) può essere
riformattato senza danni. Per saperlo servono il carattere subito prima e quello
subito dopo. Guardiamoli sull'albero:

```
seg      .text = "Come fa un Davide, che da guardar pecore d"   <- ultimo carattere: "d"
└── subst    .tail = "venne re."                                <- primo carattere: "v"
```

- Il carattere **dopo** è facile: il primo della coda del `<subst>`.
- Il carattere **prima** dipende da che cosa c'è prima del `<subst>`. Se il `<subst>`
  ha un fratello precedente, il testo subito prima è **la coda di quel fratello**
  (regola della sinistra: a sinistra c'è un tag di chiusura). Se è il primo figlio,
  il testo subito prima è il **`.text` del genitore**.

```python
>>> prima = s.getprevious()
>>> print(prima)
None
>>> s.getparent().text[-1:]
'd'
>>> s.tail[:1]
'v'
>>> "d".isalpha()
True
```

`[-1:]` e `[:1]` (settimana 2) danno l'ultimo e il primo carattere, e funzionano
anche su una stringa vuota, dove `[-1]` darebbe errore. `isalpha()` (settimana 3)
riconosce anche le lettere accentate.

## 7. Nel tuo codice

Ora leggiamo
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py)
(castello-anima-TEI-IA) quasi per intero. Cominciamo dalla docstring, righe 13–14:

```
Questi contenitori sono SEMPRE tight (le lezioni si toccano, nessuno spazio):
in codifica corretta il .text del contenitore e il .tail di ogni figlio sono vuoti.
```

Adesso questa frase è chiara: sono i due posti del paragrafo 6.

Righe 39–45, `seg_of`, che hai scritto ieri:

```python
def seg_of(el):
    p = el
    while p is not None:
        if p.tag == T("seg") and p.get(XMLID):
            return p.get(XMLID)
        p = p.getparent()
    return "(fuori-seg)"
```

L'unica differenza con la tua: quando non trova un `seg` restituisce la stringa
`"(fuori-seg)"` invece di `None`. La tua è più generale (chi la usa può scrivere
`seg_of(el) or "(fuori-seg)"`), ed è quella che finirà in `tei_utils`.

Righe 57–67, `intra_word`:

```python
def intra_word(el):
    ...
    # carattere immediatamente precedente
    prev = el.getprevious()
    before = (prev.tail if prev is not None else el.getparent().text) or ""
    after = el.tail or ""
    left = before[-1:] if before else ""
    right = after[:1] if after else ""
    return left.isalpha() or right.isalpha()
```

- `prev.tail if prev is not None else el.getparent().text` è un `if` scritto in una
  riga sola (*espressione condizionale*): «la coda del fratello precedente, se c'è;
  altrimenti il testo del genitore». È il ragionamento del paragrafo 6.
- `or ""` trasforma un eventuale `None` in stringa vuota.
- `before[-1:] if before else ""`: anche questa è un'espressione condizionale, ma qui
  è superflua, perché `[-1:]` su una stringa vuota dà già `""`.

Righe 77–93, il cuore del controllo:

```python
        for el in root.iter():
            if el.tag not in TIGHT:
                continue
            if not intra_word(el):
                continue
            name = el.tag.split("}")[-1]
            sid = seg_of(el)
            if has_ws(el.text):
                errors.append(...)
            for ch in el:
                if has_ws(ch.tail):
                    errors.append(...)
```

(Ho tolto i commenti e accorciato i messaggi.) `TIGHT` è l'insieme `{T("subst"),
T("choice")}` (riga 37): il ciclo passa per tutti gli elementi e salta quelli che non
sono contenitori stretti. Poi salta quelli non saldati a una parola, e infine controlla
i due posti: `el.text` e il `.tail` di ogni figlio `ch`. Sono esattamente le
regole del paragrafo 6. Nota che qui `root.iter()` passa anche per i commenti, ma non
succede niente di male: il confronto `el.tag not in TIGHT` funziona anche se `el.tag`
non è una stringa (è semplicemente «non presente»), e i commenti vengono saltati.

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`. La costante `SCARTA = {"del", "rdg"}` è già scritta.

### Esercizio 1 · `testo_completo`

Tutto il testo contenuto nell'elemento, con `itertext`. Una riga.

<details>
<summary>Suggerimento</summary>

```python
    return "".join(el.itertext())
```
</details>

### Esercizio 2 · `testo_lettura`

Il testo di lettura del paragrafo 5. Prova prima a scriverlo **senza guardare**, solo
dal disegno: `.text`, poi per ogni figlio il suo testo di lettura (se non è da
scartare) e **sempre** la sua coda. Usa `ln` invece di `etree.QName(...).localname`.

Lo scheletro:

```python
    parti = [___]
    for figlio in el:
        if isinstance(figlio.tag, str) and ___ not in SCARTA:
            parti.append(___)
        parti.append(___)
    return "".join(parti)
```

<details>
<summary>Suggerimento 1</summary>

Il primo buco è il `.text` dell'elemento, con `or ""` per i `None`. Il terzo è la
chiamata ricorsiva: `testo_lettura(figlio)`.
</details>

<details>
<summary>Suggerimento 2</summary>

I quattro buchi: `el.text or ""`, `ln(figlio)`, `testo_lettura(figlio)`, `figlio.tail or ""`.
</details>

I test controllano «Divenne», i tre `seg` del file di prova, e un caso con un commento
e un `<pb/>` in mezzo alla frase.

### Esercizio 3 · `saldato_a_parola`

Vero se il carattere subito prima di `el` o quello subito dopo è una lettera. Il
paragrafo 6 ha tutti i pezzi.

```python
    precedente = el.getprevious()
    if precedente is not None:
        prima = ___
    else:
        prima = ___
    dopo = el.tail or ""
    return ___
```

<details>
<summary>Suggerimento</summary>

`prima` è `precedente.tail or ""` nel primo caso, `el.getparent().text or ""` nel
secondo. Il risultato: `prima[-1:].isalpha() or dopo[:1].isalpha()`.
</details>

### Esercizio 4 · `spazi_spuri`

La guardia vera e propria, che restituisce i problemi invece di stamparli. Per ogni
`<subst>` e `<choice>` TEI saldato a una parola, controlla il suo `.text` e la coda di
ogni figlio; per ogni testo spurio aggiunge alla lista una tupla
`(seg, contenitore, dove)`:

- `seg`: il risultato di `seg_of`, oppure `"(fuori-seg)"`;
- `contenitore`: `"subst"` o `"choice"`;
- `dove`: `"text"` se lo spazio è nel `.text` del contenitore, altrimenti il nome del
  figlio **dopo** il quale si trova (cioè quello di cui è la coda).

Sul file rotto il risultato atteso è:

```python
[("seg-p2", "subst", "text"), ("seg-p2", "subst", "del"), ("seg-p2", "subst", "add")]
```

Uno scheletro, che prepara per ogni contenitore la lista dei testi da controllare,
ciascuno con il suo «dove»:

```python
    problemi = []
    for el in radice.iter(q("subst"), q("choice")):
        if not saldato_a_parola(el):
            continue
        seg = ___
        da_controllare = [("text", el.text)] + [(ln(figlio), figlio.tail) for figlio in el]
        for dove, s in da_controllare:
            if ___:
                problemi.append((seg, ln(el), dove))
    return problemi
```

`for dove, s in ...` separa ogni tupla nei suoi due pezzi, come `a, b = ...` della
settimana 1.

<details>
<summary>Suggerimento 1</summary>

`seg = seg_of(el) or "(fuori-seg)"`: se `seg_of` dà `None`, `or` prende la stringa.
</details>

<details>
<summary>Suggerimento 2</summary>

La condizione è quella di `spurio` del paragrafo 6, scritta direttamente:
`s and (s.strip() == "" or "\n" in s)`.
</details>

```bash
pytest moduli/04-xml-tei-lxml -k g3
```

Quando i test sono verdi, prova la tua funzione sul file vero, se hai il clone del
Castello accanto al corso:

```pycon
>>> from esercizi import spazi_spuri
>>> from lxml import etree
>>> r = etree.parse("../../../castello-anima-TEI-IA/tei/text/castello-anima-teiText.xml").getroot()
>>> spazi_spuri(r)
[]
```

(Il percorso dipende da dove hai clonato i repository: adattalo.) Una lista vuota vuol
dire che il file è sano, la stessa risposta che dà la guardia su GitHub.

## 9. Verifica e diario

1. In `<seg>in <pb n="1v"/>questa vita</seg>`, a chi appartiene «questa vita»?
2. Che cosa restituisce `seg.text` per `<seg>D<subst><del>e</del><add>i</add></subst>venne</seg>`?
3. Nella funzione `testo_lettura`, perché la riga che aggiunge la coda del figlio sta
   fuori dall'`if`?
4. Perché uno schema RelaxNG non si accorge della corruzione «d e i venne»?

<details>
<summary>Risposte</summary>

1. Al `<pb/>`: è la sua coda (`pb.tail`), perché il tag alla sua sinistra è l'elemento
   vuoto `<pb n="1v"/>`.
2. `'D'`: `.text` è solo il testo fra il tag d'apertura e il primo figlio.
3. Perché la coda non fa parte dell'elemento scartato: è il testo che viene dopo, e va
   letto anche quando il contenuto del `<del>` o del `<rdg>` si salta.
4. Perché il contenuto misto ammette testo (anche di soli spazi) fra gli elementi: per
   lo schema il file è valido. Il danno è nel significato, non nella struttura.
</details>

Scrivi la tua riga in `DIARIO.md` alla voce «Settimana 5 · G3». Se c'è una cosa da
rileggere domani mattina, è il disegno del paragrafo 2.
