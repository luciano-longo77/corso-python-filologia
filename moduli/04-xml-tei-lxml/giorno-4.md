# Settimana 5 · Giorno 4 · Modificare e serializzare

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- cambiare, aggiungere e togliere attributi (`set`, `del el.attrib[...]`, `attrib.pop`);
- aggiungere un elemento nuovo con `etree.SubElement`;
- togliere un elemento **senza perdere il testo che lo segue**, cioè la sua coda;
- perché non si toglie niente da un albero mentre lo si sta percorrendo, e il rimedio `list(...)`;
- scrivere l'albero come testo o su file (`etree.tostring`, `write`), e perché
  `pretty_print` è pericoloso per un TEI;
- leggere le correzioni automatiche F1–F5 di `migrate.py`, e trovarci un errore.

Finora hai solo letto. Oggi modifichi: è quello che fanno `migrate.py` e tutti gli
script che preparano una bozza. Ricorda che ogni modifica avviene sull'albero in
memoria: il file su disco non cambia finché non lo riscrivi tu, alla fine.

---

## 0. Preparare l'interprete

```python
>>> from lxml import etree
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> XMLID = "{http://www.w3.org/XML/1998/namespace}id"
>>> NS = {"tei": TEI}
>>> def q(nome):
...     return "{" + TEI + "}" + nome
...
>>> albero = etree.parse("dati/capitolo.xml")
>>> radice = albero.getroot()
```

## 1. Gli attributi: cambiare, aggiungere, togliere

`set` lo conosci da lunedì: cambia il valore di un attributo, o lo aggiunge se non
c'è. Per **togliere** un attributo si usa `del` sul dizionario `.attrib`:

```python
>>> div = radice.find(".//tei:div", NS)
>>> div.set("rend", "prova")
>>> div.get("rend")
'prova'
>>> del div.attrib["rend"]
>>> print(div.get("rend"))
None
```

`del` è un'istruzione di Python che cancella: qui cancella una chiave dal dizionario
degli attributi. Se l'attributo non c'è, però, si rompe:

```python
>>> del div.attrib["rend"]
Traceback (most recent call last):
  ...
KeyError: 'rend'
```

`KeyError` è lo stesso errore che dà un dizionario quando chiedi una chiave che non
esiste (settimana 2). Due rimedi: controllare prima (`if el.get("rend") is not None:`),
oppure usare `pop` con un valore di ripiego, che toglie la chiave se c'è e altrimenti
restituisce il ripiego senza protestare:

```python
>>> print(div.attrib.pop("rend", None))
None
```

Per togliere un attributo da **tutti** gli elementi del file, si percorre l'albero con
`iter()`:

```python
>>> for el in radice.iter():
...     if el.get("n") is not None:
...         print(etree.QName(el).localname, el.get("n"))
...
div 1
pb 1r
pb 1v
```

Al posto della `print`, un `del el.attrib["n"]` toglierebbe `@n` dappertutto (non
farlo adesso: ci servono). Nota che qui `el.get(...)` sui commenti non dà problemi:
un commento non ha attributi e `get` restituisce `None`. È `QName` che si rompe, ma
viene chiamata solo dentro l'`if`, cioè su elementi veri.

## 2. Il testo: assegnare `.text` e `.tail`

`.text` e `.tail` non si leggono soltanto: si assegnano come una variabile.

```python
>>> nota = radice.find(".//tei:note", NS)
>>> nota.text
'Apertura del capitolo.'
>>> nota.text = "Apertura del capitolo: la miseria dell'uomo."
>>> nota.text
"Apertura del capitolo: la miseria dell'uomo."
```

Assegnare `None` svuota. Assegnare a `.tail` cambia il testo **dopo** l'elemento: se
ti sembra strano, rileggi il disegno di ieri.

## 3. Aggiungere un elemento: `SubElement`

`etree.SubElement(genitore, nome)` crea un elemento nuovo e lo aggiunge come **ultimo
figlio** del genitore. Restituisce l'elemento creato, su cui poi metti attributi e testo.
Aggiungiamo un testimone alla `<listWit>`:

```python
>>> lw = radice.find(".//tei:listWit", NS)
>>> nuovo = etree.SubElement(lw, q("witness"))
>>> nuovo.set(XMLID, "txt-1")
>>> nuovo.text = "T1, riscrittura"
>>> len(lw)
3
```

Il nome va dato completo (`q("witness")`), altrimenti il nuovo elemento sarebbe un
`witness` senza namespace, cioè un'altra cosa. E l'`xml:id` si mette con `XMLID`, per
il solito motivo.

Ora guarda come appare la `<listWit>` scritta come testo (il come lo vediamo al
paragrafo 6):

```python
>>> print(etree.tostring(lw, encoding="unicode", with_tail=False))
<listWit xmlns="http://www.tei-c.org/ns/1.0">
          <witness xml:id="txt-b0">Tb0, testo base</witness>
          <witness xml:id="txt-c">Tc, testo finale</witness>
        <witness xml:id="txt-1">T1, riscrittura</witness></listWit>
```

Il nuovo testimone è al posto giusto, ma l'impaginazione è storta: rientrato male e
attaccato a `</listWit>`. Perché? Con la regola della sinistra: l'a capo e gli spazi
prima di `</listWit>` erano la **coda** di `txt-c`. Il nuovo elemento è stato messo
dopo `txt-c`, cioè dopo la sua coda, e lui non ne ha una. Se ti importa
dell'impaginazione, la sistemi tu con le code: `nuovo.tail = lw[1].tail` e
`lw[1].tail = lw[0].tail`. Per il significato del file non cambia niente: fra un
`<witness>` e l'altro gli spazi non contano.

(`xmlns="..."` in cima compare perché la `<listWit>`, scritta da sola, deve dichiarare
il suo namespace: nel file intero la dichiarazione sta una volta sola, sulla radice.)

Se non vuoi aggiungere in fondo, c'è `genitore.insert(posizione, elemento)`, che
inserisce nella posizione indicata (0 = primo figlio); e `genitore.append(elemento)`
aggiunge in fondo un elemento già creato.

## 4. Togliere un elemento, e la coda che se ne va con lui

Per togliere un elemento si chiede al **genitore** di toglierlo:
`genitore.remove(el)`. Di solito si scrive `el.getparent().remove(el)`.

Proviamo con il `<pb n="1v"/>` dentro `seg-p3`. Mercoledì hai visto che la sua coda è
mezza frase:

```python
>>> seg3 = radice.xpath("//tei:seg[@xml:id='seg-p3']", namespaces=NS)[0]
>>> pb = seg3[0]
>>> pb.tail
'questa vita, che non combatta con le '
>>> "".join(seg3.itertext())
"Non v'è creatura in questa vita, che non combatta con le proprie passioni."
>>> seg3.remove(pb)
>>> "".join(seg3.itertext())
"Non v'è creatura in proprie passioni."
```

«questa vita, che non combatta con le» è sparito. Non è un difetto di lxml: è il
modello. La coda è una proprietà del `<pb/>`, e quando il `<pb/>` esce dall'albero se
la porta via. Nessun errore, nessun avviso: il file resta valido e il testo è rovinato.
È l'**errore classico** di chi modifica TEI con lxml.

Rimettiamo a posto (ricarichiamo il file: l'albero in memoria è da buttare) e facciamolo
bene. Prima di togliere l'elemento, la sua coda va **attaccata a quello che c'è prima**:

```
prima:                                   dopo:
seg   .text = "Non v'è creatura in "     seg   .text = "Non v'è creatura in questa vita, che non combatta con le "
├── pb   .tail = "questa vita, ..."      └── app   .tail = " passioni."
└── app  .tail = " passioni."
```

Il «prima» del `<pb/>` è, con la regola di mercoledì:

- la **coda del fratello precedente**, se il `<pb/>` ne ha uno;
- altrimenti il **`.text` del genitore** (qui è il caso: il `<pb/>` è il primo figlio del `seg`).

```python
>>> radice = etree.parse("dati/capitolo.xml").getroot()
>>> seg3 = radice.xpath("//tei:seg[@xml:id='seg-p3']", namespaces=NS)[0]
>>> pb = seg3[0]
>>> print(pb.getprevious())
None
>>> seg3.text = (seg3.text or "") + (pb.tail or "")
>>> seg3.remove(pb)
>>> "".join(seg3.itertext())
"Non v'è creatura in questa vita, che non combatta con le proprie passioni."
```

Ora il testo è intatto. Gli `or ""` servono perché sia `.text` sia `.tail` possono
essere `None`, e `None + "..."` si rompe. Nell'esercizio 3 scriverai la funzione
completa, con tutti e due i casi.

> **Regola.** Ogni volta che togli un elemento da un TEI, chiediti: «ha una coda?».
> Se il codice (tuo o generato) fa `getparent().remove(...)` senza toccare il
> `.tail`, è un errore finché non dimostri il contrario.

## 5. Non togliere mentre percorri

C'è un secondo modo di rovinare un albero, più sottile. Togli elementi **mentre**
`iter()` lo sta percorrendo:

```python
>>> p = etree.fromstring("<p><a><pb/></a><a><pb/></a><b/></p>")
>>> visti = []
>>> for el in p.iter():
...     visti.append(el.tag)
...     if el.tag == "a":
...         p.remove(el)
...
>>> visti
['p', 'a', 'pb']
>>> etree.tostring(p)
b'<p><a><pb/></a><b/></p>'
```

Il ciclo doveva visitare sei elementi e togliere i due `<a>`. Ne ha visitati tre e ha
tolto solo il primo: dopo averlo tolto, `iter` ha continuato **dentro l'elemento
staccato** (il suo `<pb/>`), e lì l'albero finiva. Il secondo `<a>` e il `<b/>` non
sono mai stati visti. Anche qui: nessun errore.

Il rimedio è separare le due fasi: prima **raccogli** in una lista gli elementi da
toccare, poi li modifichi percorrendo la lista, che non cambia mentre togli:

```python
>>> p = etree.fromstring("<p><a><pb/></a><a><pb/></a><b/></p>")
>>> for el in list(p.iter("a")):
...     p.remove(el)
...
>>> etree.tostring(p)
b'<p><b/></p>'
```

`list(...)` esegue tutto il percorso **prima** che cominci il ciclo. Vale lo stesso per
`findall` e `xpath`, che restituiscono già una lista: con loro sei al sicuro.

## 6. Dall'albero al testo: `tostring`

`etree.tostring(el)` trasforma un elemento (con tutto quello che contiene) in testo
XML: si dice **serializzare**. Senza altre indicazioni restituisce **byte** (settimana
3) e scrive i caratteri non ASCII come riferimenti numerici:

```python
>>> e = etree.fromstring("<w>perché</w>")
>>> etree.tostring(e)
b'<w>perch&#233;</w>'
>>> etree.tostring(e, encoding="unicode")
'<w>perché</w>'
```

Con `encoding="unicode"` ottieni una stringa Python normale, con le lettere vere. È la
forma da usare quasi sempre.

Due dettagli che contano:

**`tostring` include la coda dell'elemento.** Per un elemento in mezzo alla frase,
questo vuol dire mezza frase in più. Per escluderla, `with_tail=False`:

```python
>>> pb = radice.xpath("//tei:pb[@n='1r']", namespaces=NS)[0]
>>> etree.tostring(pb, encoding="unicode", with_tail=False)
'<pb xmlns="http://www.tei-c.org/ns/1.0" n="1r"/>'
```

**Documento o radice?** `tostring(albero)` serializza il documento intero, con le
istruzioni che stanno prima della radice; `tostring(radice)` comincia dalla radice e
le lascia fuori:

```python
>>> albero = etree.parse("dati/capitolo.xml")
>>> etree.tostring(albero, encoding="unicode")[:13]
'<?xml-model h'
>>> etree.tostring(albero.getroot(), encoding="unicode")[:13]
'<TEI xmlns="h'
```

`[:13]` prende solo i primi 13 caratteri, per non riempire lo schermo.

### La dichiarazione XML

La riga `<?xml version="1.0" encoding="UTF-8"?>` dice in che codifica sono i byte del
file. Con `encoding="unicode"` lxml si rifiuta di scriverla, e a ragione: una stringa
Python non ha ancora una codifica, la riceverà quando la scriverai su disco.

```python
>>> etree.tostring(albero, encoding="unicode", xml_declaration=True)
Traceback (most recent call last):
  ...
ValueError: Serialisation to unicode must not request an XML declaration
```

Due strade. La prima: far scrivere il file direttamente a lxml, con il metodo `write`
del documento:

```python
>>> albero.write("bozza.xml", encoding="UTF-8", xml_declaration=True)
>>> from pathlib import Path
>>> Path("bozza.xml").read_text(encoding="utf-8")[:38]
"<?xml version='1.0' encoding='UTF-8'?>"
```

(Poi cancella `bozza.xml`: è solo una prova.) Nota gli apici semplici: lxml scrive la
dichiarazione a modo suo. La seconda strada è quella di `migrate.py`: costruire tu la
stringa, con la dichiarazione scritta a mano, e salvarla con `write_text` (settimana
4). Così controlli ogni byte, ed è quello che serve per avere file sempre identici a
ogni esecuzione. È l'esercizio 4.

### `pretty_print`: perché no

`tostring` e `write` accettano `pretty_print=True`, che rientra l'XML per renderlo
leggibile. lxml è prudente: dove c'è testo mescolato agli elementi non aggiunge spazi.
Ma basta un `seg` che contiene **solo** un apparato, senza testo attorno:

```python
>>> seg = etree.fromstring("<p><seg><app><lem>quante</lem><rdg><subst><del>queste</del><add>quante</add></subst></rdg></app></seg></p>")
>>> print(etree.tostring(seg, pretty_print=True, encoding="unicode"))
<p>
  <seg>
    <app>
      <lem>quante</lem>
      <rdg>
        <subst>
          <del>queste</del>
          <add>quante</add>
        </subst>
      </rdg>
    </app>
  </seg>
</p>
<BLANKLINE>
```

(L'ultima riga vuota è l'a capo finale che `pretty_print` aggiunge; nell'interprete
compare come una riga bianca.) Guarda il `<subst>`: a capo e rientri fra `<del>` e
`<add>`. È la corruzione di ieri, prodotta questa volta da Python invece che da un
editor. **Sui file di edizione non usare mai `pretty_print`**: conserva gli spazi che
il file ha già, e basta.

## 7. Nel tuo codice

[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py#L53-L112)
(bertolucci-scartafacci-TEI-edition), le correzioni automatiche F1–F5, righe 53–112.
Le leggiamo a blocchi.

**F1, righe 53–55: l'istruzione `<?xml-stylesheet?>`.**

```python
    if root.getprevious() is not None or tree.xpath('//processing-instruction("xml-stylesheet")'):
        fixes.append("Rimossa la PI <?xml-stylesheet?> (Versioning Machine).")
```

Non toglie niente: **registra** che la PI sparirà. Sparirà perché, alla fine, il file
viene serializzato dalla radice (riga 187), e le PI prima della radice restano fuori:
è il `tostring(radice)` del paragrafo 6. `root.getprevious()` sulla radice dà il nodo
che la precede, cioè proprio la PI, se c'è.

**F2, righe 57–72: `<facsimile>`, `<pb>` e `@facs`.**

```python
    for fac in root.findall(q("facsimile")):
        fac.getparent().remove(fac)
        ...
    npb = 0
    for pb in list(root.iter(q("pb"))):
        if pb.get("ed") or pb.get("facs"):
            pb.getparent().remove(pb); npb += 1
    ...
    nfacs = 0
    for el in root.iter():
        if el.get("facs"):
            del el.attrib["facs"]; nfacs += 1
```

- `findall` restituisce già una lista: togliere i `<facsimile>` mentre la si percorre è
  sicuro.
- Per i `<pb>` c'è `list(root.iter(...))`: è il rimedio del paragrafo 5. Bene.
- **Ma la riga 64 toglie il `<pb>` senza salvarne la coda.** Se un `<pb>` con `@facs`
  fosse seguito da testo (`fine riga <pb facs="..."/>inizio della pagina`), quel testo
  sparirebbe dalla bozza. Non so dirti se nei file della Versioning Machine succeda
  (non sono nel repository), ma il codice non lo impedisce, e nessun messaggio lo
  segnalerebbe. È esattamente il caso dell'esercizio 3.
- Ultimo ciclo: `del el.attrib["facs"]` dopo aver controllato `el.get("facs")`: il
  controllo evita il `KeyError`. Il `;` mette due istruzioni sulla stessa riga: si può,
  ma ruff lo segnala, ed è meglio andare a capo.

**F3, righe 74–82: il `#` in `@wit`.**

```python
    for el in root.xpath("//*[@wit]"):
        toks = el.get("wit").split()
        new = ["#" + t.lstrip("#") for t in toks]
        if new != toks:
            el.set("wit", " ".join(new)); nwit += 1
```

- `//*[@wit]`: tutti gli elementi, di qualsiasi nome, che hanno un `@wit`. Il `*` senza
  prefisso in XPath vale per qualsiasi elemento, con o senza namespace.
- Per ogni puntatore: `lstrip("#")` toglie tutti i `#` iniziali, poi se ne rimette uno
  solo. `txt-b0`, `#txt-b0` e `##txt-b0` diventano tutti `#txt-b0`.
- Si riscrive l'attributo solo se qualcosa è cambiato, così il conteggio `nwit` è giusto.
  Lo riscriverai identico nell'esercizio 2.

**F4, righe 84–99: il codice di lingua.** Tre cose da riconoscere: `lang.set("ident",
"it")` cambia un attributo; `f"{{{XML}}}lang"` è il nome completo di `xml:lang`, con le
tre graffe di lunedì; e un ciclo interno sui tre attributi (`xml:lang`, `mainLang`,
`otherLangs`) per ogni elemento.

**F5, righe 101–112: il vocabolario di `@medium`.** Una mappa da valori vecchi a nuovi
(il dizionario `MEDIUM_MAP`, righe 32–38), applicata con `set`; i valori che non si
sanno correggere non si toccano, ma finiscono fra le segnalazioni (`flags`). Questa
divisione, «correggo quello che è sicuro, segnalo il resto», è il cuore dello script,
ed è un ottimo modello.

## 8. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`.

### Esercizio 1 · `togli_attributo`

Toglie un attributo da tutti gli elementi che ce l'hanno e restituisce quanti ne ha
modificati. Con `"facs"` è la terza parte di F2. Paragrafo 1.

<details>
<summary>Suggerimento</summary>

```python
    n = 0
    for el in radice.iter():
        if el.get(nome) is not None:
            del el.attrib[nome]
            n += 1
    return n
```

`n += 1` è un modo breve di scrivere `n = n + 1`.
</details>

### Esercizio 2 · `normalizza_wit`

La correzione F3: ogni puntatore di ogni `@wit` deve cominciare con un solo `#`, e i
puntatori devono essere separati da uno spazio solo. Restituisci il numero di elementi
il cui `@wit` è cambiato. Rileggi F3 riga per riga, poi chiudi `migrate.py` e scrivila
tu.

<details>
<summary>Suggerimento</summary>

Lo schema è lo stesso dell'esercizio 1: un contatore, un ciclo (qui su
`radice.xpath("//*[@wit]")`), e dentro il ciclo il blocco di F3 con `vecchi` e `nuovi`.
Un test passa `wit="  #txt-2   txt-3 "`: `split()` senza argomenti si occupa anche degli
spazi doppi e di quelli ai lati.
</details>

### Esercizio 3 · `rimuovi_conservando_tail`

Toglie l'elemento dall'albero, attaccando la sua coda al «prima»: alla coda del
fratello precedente, se c'è, altrimenti al `.text` del genitore. Paragrafo 4. La funzione
non restituisce niente: modifica l'albero.

```python
    genitore = el.getparent()
    precedente = el.getprevious()
    coda = el.tail or ""
    if precedente is not None:
        ___
    else:
        ___
    genitore.remove(el)
```

<details>
<summary>Suggerimento</summary>

```python
        precedente.tail = (precedente.tail or "") + coda
    else:
        genitore.text = (genitore.text or "") + coda
```
</details>

I test provano i tre casi: un elemento in mezzo, uno all'inizio, uno alla fine (senza
coda). Prova anche a disegnare a mano il caso «in mezzo», `a<hi>b</hi>c<pb/>d`, prima e
dopo.

### Esercizio 4 · `serializza`

Restituisce il documento come testo, come la riga 187 di `migrate.py`: la riga
`<?xml version="1.0" encoding="UTF-8"?>`, un a capo, la radice serializzata con
`encoding="unicode"`. In più, un a capo finale, che `migrate.py` non mette: è buona
norma che un file di testo finisca con un a capo, e git lo segnala quando manca.

<details>
<summary>Suggerimento</summary>

```python
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            + etree.tostring(radice, encoding="unicode") + "\n")
```

Le parentesi tonde attorno all'espressione permettono di andare a capo a metà; la
stringa della dichiarazione è fra apici semplici perché contiene le virgolette doppie.
</details>

```bash
pytest moduli/04-xml-tei-lxml -k g4
```

**Per finire, metti insieme i pezzi.** Nell'interprete (dalla cartella del modulo):
carica `capitolo.xml`, togli tutti i `<pb>` con la tua `rimuovi_conservando_tail`
(attento al paragrafo 5!), e stampa il testo di lettura del `seg-p3` con la funzione di
ieri. Deve essere identico a prima. Poi salva il risultato con `serializza` e
`Path(...).write_text(..., encoding="utf-8")` in un file `senza-pb.xml`, aprilo in VS
Code, e cancellalo.

## 9. Verifica e diario

1. Che cosa succede al testo se togli con `getparent().remove(pb)` un `<pb/>` che sta in
   mezzo a una frase?
2. Perché `migrate.py` scrive `for pb in list(root.iter(q("pb"))):` e non solo
   `for pb in root.iter(q("pb")):`?
3. `etree.tostring(el)` restituisce `b'<w>perch&#233;</w>'`. Che cosa devi aggiungere
   per avere `'<w>perché</w>'`?
4. Perché non usare `pretty_print=True` per salvare un file di edizione?

<details>
<summary>Risposte</summary>

1. Il testo che segue il `<pb/>` (la sua coda) sparisce con lui, senza nessun errore.
2. Perché lo script toglie i `<pb>` dall'albero dentro il ciclo: con `list(...)` il
   percorso è fatto tutto prima, e togliere non lo disturba.
3. `encoding="unicode"`.
4. Perché può aggiungere a capo e rientri dentro elementi come `<subst>` quando non c'è
   testo attorno, spezzando le parole: la corruzione che `whitespace_guard.py` cerca.
</details>

Scrivi la tua riga in `DIARIO.md` alla voce «Settimana 5 · G4».
