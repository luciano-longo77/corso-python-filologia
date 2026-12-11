# Settimana 5 · Giorno 5 · Puntatori, validazione e una guardia nuova

**Tempo:** circa un'ora: 20 minuti di lettura e prove, 35 per il mini-progetto, 5 per il diario.

**Alla fine di oggi saprai:**
- controllare che ogni puntatore `#...` di un file risolva a un `xml:id` esistente;
- perché un puntatore che risolve può essere comunque sbagliato;
- validare un documento con RelaxNG e con Schematron da Python, e leggerne gli errori
  (`error_log`, il rapporto SVRL);
- che cosa ciascun controllo vede e che cosa non vede;
- scrivere da zero una guardia nuova, come funzione che restituisce la lista degli
  errori più un piccolo script con i codici d'uscita giusti.

Oggi metti insieme tutta la settimana. Alla fine avrai scritto una guardia che non
esiste nei tuoi repository, e che potresti aggiungere domani a quello del Castello.

---

## 0. Preparare l'interprete

```python
>>> from lxml import etree
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> XMLID = "{http://www.w3.org/XML/1998/namespace}id"
>>> NS = {"tei": TEI}
>>> def ln(el):
...     return etree.QName(el).localname
...
>>> buono = etree.parse("dati/capitolo.xml")
>>> rotto = etree.parse("dati/capitolo-rotto.xml")
```

Questa volta teniamo i **documenti** (`buono`, `rotto`) e non le radici: per validare
serve il documento. Quando serve la radice, `.getroot()`.

Apri anche `dati/capitolo-rotto.xml` in VS Code e rileggi i commenti `ERRORE`: oggi li
troviamo tutti, ciascuno con lo strumento adatto.

## 1. Che cos'è un puntatore, per un programma

Lo sai già: in `<note target="#seg-p1">` il valore `#seg-p1` rimanda all'elemento con
`xml:id="seg-p1"`, nello stesso documento. Molti attributi TEI funzionano così (`@target`,
`@corresp`, `@wit`, `@ana`, `@ref`, `@hand`, `@resp`...) e molti ammettono più
puntatori separati da spazi: `target="#seg-p2 #seg-p3"`.

Per un programma, «risolvere» un puntatore vuol dire:

1. prendere il valore dell'attributo e separarlo agli spazi;
2. per ogni pezzo che comincia con `#`, togliere il `#`;
3. controllare che quel nome sia fra gli `xml:id` del documento.

I pezzi **senza** `#` possono essere altre cose: un altro file (`cap2.xml#seg-p1`), un
indirizzo web, o un errore di codifica. Un controllo generico di solito li lascia stare.
Tienilo a mente: tornerà utile fra poco.

## 2. Primo passo: tutti gli `xml:id`

Si raccolgono in un **insieme** (settimana 2), con una comprensione:

```python
>>> radice = rotto.getroot()
>>> ids = {e.get(XMLID) for e in radice.iter() if isinstance(e.tag, str) and e.get(XMLID)}
>>> sorted(ids)
['cap-1', 'n1', 'n2', 'seg-p1', 'seg-p2', 'seg-p3', 'txt-b0', 'txt-c']
```

Perché un insieme e non una lista? Perché a noi serve solo chiedere «c'è?», e `in` su
un insieme è immediato anche con decine di migliaia di identificatori (il tuo
`teiText.xml` ne ha migliaia), mentre su una lista Python dovrebbe scorrerla tutta, ogni
volta.

Una curiosità utile: due `xml:id` uguali, lxml non li fa nemmeno passare. È una regola
dello standard XML, e il parser la controlla da solo:

```python
>>> etree.fromstring('<a><b xml:id="x"/><c xml:id="x"/></a>')
Traceback (most recent call last):
  ...
lxml.etree.XMLSyntaxError: ID x already defined, line 1, column 32
```

## 3. Secondo passo: ogni puntatore di ogni attributo

Tre cicli uno dentro l'altro: per ogni elemento, per ogni attributo da controllare, per
ogni puntatore dentro l'attributo.

```python
>>> for el in radice.iter():
...     if not isinstance(el.tag, str):
...         continue
...     for attr in ("target", "corresp", "wit"):
...         for ref in el.get(attr, "").split():
...             if ref.startswith("#") and ref[1:] not in ids:
...                 print(ln(el), attr, ref)
...
rdg wit #txt-b9
note target #seg-p9
```

Due puntatori pendenti: gli errori 1 e 7 del file rotto. `ref[1:]` è la fetta che
toglie il primo carattere, il `#`. Nell'esercizio 1, invece di stamparli, li metterai in
una lista di tuple.

Ora guarda che cosa **non** ha trovato:

- `<rdg wit="txt-b0">` (errore 5): senza `#`, il controllo non lo guarda;
- `<lem wit="#cap-1">` (errore 4): `cap-1` esiste, è l'`xml:id` del `<div>`. Il
  puntatore **risolve**. Ma un `@wit` deve puntare a un **testimone**, non a un capitolo.

Un controllo generico dei puntatori sa dire se la freccia arriva da qualche parte; non
sa dire se arriva nel posto **giusto**. Per questo servono controlli specifici: «ogni
`@wit` punta a un `<witness>`», «ogni `term/@ref` punta a una categoria di
`#stati-mistici`». La tua `guardia_puntatori.py` ne ha due, e oggi ne scrivi uno tu.

## 4. Validare con RelaxNG

Uno schema RelaxNG descrive la **struttura** permessa: quali elementi possono stare
dentro quali, in che ordine, con quali attributi obbligatori. Lo usi già in oXygen e
in CI (con jing). lxml sa eseguirlo direttamente:

```python
>>> schema = etree.RelaxNG(etree.parse("dati/capitolo.rng"))
>>> schema.validate(buono)
True
>>> schema.validate(rotto)
False
```

- Lo schema è anch'esso un file XML: prima lo si legge con `etree.parse`, poi
  `etree.RelaxNG(...)` lo trasforma in un oggetto capace di validare.
- `validate(documento)` risponde solo `True` o `False`.
- I motivi sono nell'**`error_log`** dello schema, una lista di voci; ogni voce ha un
  `.message` e un `.line`:

```python
>>> for errore in schema.error_log:
...     print(errore.line, errore.message)
...
0 Element seg failed to validate attributes
38 Expecting an element app, got nothing
27 Element p has extra content: seg
```

I messaggi dei validatori RelaxNG sono spesso indiretti, e vale la pena imparare a
leggerli. Il primo è la causa vera: un `<seg>` con attributi sbagliati (lo schema vuole
l'`xml:id`, ed è l'errore 6). Gli altri due sono conseguenze: il validatore, non
riuscendo a far tornare quel `<seg>`, prova altre strade e si lamenta di quelle. Il
numero di riga a volte è `0` (non disponibile); la riga 38 è proprio quella del `<seg>`
senza `xml:id`, la 27 quella del `<p>` che lo contiene. **Regola pratica:** parti dal
primo messaggio e dalle righe indicate, e dopo ogni correzione rivalida.

Nota che cosa lo schema **non** ha visto: gli spazi nel `<subst>`, i puntatori
pendenti, il `#` mancante. Per lui sono tutti attributi e testo leciti. È quello che
dice la docstring di `whitespace_guard.py`: «RelaxNG, Schematron e il controllo NFC
NON intercettano questa corruzione».

## 5. Validare con Schematron

Lo Schematron esprime **regole** con XPath: «in ogni `<seg>`, questa condizione deve
essere vera; se no, dì questo messaggio». È adatto alle cose che uno schema
strutturale non sa dire. Apri `dati/capitolo.sch`: la prima regola chiede che ogni
`<seg>` abbia una classe d'impatto in `@ana`:

```xml
<rule context="tei:seg">
  <assert test="contains(@ana, '#impact-')">Il seg <value-of select="@xml:id"/> non ha una classe d'impatto in @ana.</assert>
</rule>
```

Lo Schematron sta in un modulo a parte di lxml, `isoschematron`:

```python
>>> from lxml.isoschematron import Schematron
>>> regole = Schematron(etree.parse("dati/capitolo.sch"), store_report=True)
>>> regole.validate(buono)
True
>>> regole.validate(rotto)
False
```

Anche lo Schematron ha un `error_log`, ma i suoi messaggi sono pezzi di XML poco
leggibili:

```python
>>> regole.error_log[0].message[:60]
'<svrl:failed-assert xmlns:svrl="http://purl.oclc.org/dsdl/sv'
```

Molto meglio leggere il **rapporto**. Lo Schematron produce il suo risultato in un
formato XML standard, SVRL (*Schematron Validation Report Language*); con
`store_report=True` lxml lo conserva in `.validation_report`, ed è un documento come
gli altri, da interrogare con XPath. I messaggi stanno negli elementi `svrl:text`
dentro ogni `svrl:failed-assert`:

```python
>>> SVRL = {"svrl": "http://purl.oclc.org/dsdl/svrl"}
>>> rapporto = regole.validation_report
>>> [t.text for t in rapporto.xpath("//svrl:failed-assert/svrl:text", namespaces=SVRL)]
["Il seg seg-p2 non ha una classe d'impatto in @ana."]
```

È l'errore 3. Tutto quello che hai imparato lunedì e martedì (namespace, prefissi
scelti da te, XPath) serve anche qui, su un documento che non è TEI.

> **Un limite da conoscere.** Lo Schematron di lxml usa XPath 1.0. Le regole scritte per
> XPath 2 (`queryBinding="xslt2"`, come quelle che spesso escono da un ODD) non le sa
> eseguire. È uno dei motivi per cui `guardia_puntatori.py` ricontrolla in Python i
> vincoli Schematron dell'ODD: lo dice nella sua docstring.

## 6. Chi vede che cosa

Ecco gli errori del file rotto e gli strumenti che li trovano:

| Errore | RelaxNG | Schematron | puntatori | spazi (G3) | guardia testimoni |
|---|---|---|---|---|---|
| 1 · `@wit` verso `#txt-b9`, che non esiste | | | sì | | sì |
| 2 · spazi nel `<subst>` | | | | sì | |
| 3 · `@ana` senza classe d'impatto | | sì | | | |
| 4 · `@wit` verso `#cap-1`, che non è un testimone | | | | | sì |
| 5 · `@wit` senza `#` | | | | | sì |
| 6 · `<seg>` senza `xml:id` | sì | | | | |
| 7 · `@target` verso `#seg-p9` | | | sì | | |

Nessuno strumento li vede tutti. È per questo che i tuoi repository hanno una
**batteria** di guardie, ciascuna stretta e precisa, invece di un controllo unico. L'ultima
colonna è quella che scrivi oggi.

## 7. Nel tuo codice

[guardia_puntatori.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_puntatori.py#L32-L57)
(castello-dell-anima-edizione), righe 32–33 e 46–57:

```python
def toks(v):
    return [t[1:] for t in (v or "").split() if t.startswith("#")]
...
ids = {e.get(XMLID) for e in root.iter() if isinstance(e.tag, str) and e.get(XMLID) is not None}
errors = []

# 1) integrità referenziale
for el in root.iter():
    if not isinstance(el.tag, str):
        continue  # salta commenti / processing-instruction
    ln = etree.QName(el).localname
    for a in POINTER_ATTRS:
        for t in toks(el.get(a)):
            if t not in ids:
                errors.append(f"[integrità] @{a}=\"#{t}\" pendente in <{ln}>")
```

- `toks` fa in una riga i passi 1 e 2 del paragrafo 1: separa, tiene solo i pezzi con
  `#`, toglie il `#` (`t[1:]`). Una comprensione con un `if` in fondo, che filtra.
- La riga 46 è l'insieme del paragrafo 2.
- Il ciclo è quello del paragrafo 3, con la lista `POINTER_ATTRS` (righe 27–28) al posto
  della nostra tupla: dodici attributi invece di tre.
- Gli errori non si stampano subito: si **raccolgono** in `errors`, e solo alla fine
  (righe 75–79) si decide se uscire con 1. È il modello di tutte le guardie, e quello
  del mini-progetto.

Le righe 59–66 fanno il controllo specifico «ogni `term/@ref` punta a una categoria di
`#stati-mistici`»: cercano con XPath le categorie di quella tassonomia, ne fanno un
insieme, e controllano ogni puntatore contro **quell'**insieme, non contro tutti gli
`xml:id`. È esattamente lo schema della guardia di oggi.

[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py#L108-L121)
(castello-anima-TEI-IA), righe 108–121, `run_schema`:

```python
def run_schema(tree, rng, sch):
    out = []
    if rng:
        try:
            rl = etree.RelaxNG(etree.parse(rng))
            out.append(("RelaxNG", rl.validate(tree), rl.error_log))
        except Exception as ex: out.append(("RelaxNG", None, str(ex)))
    if sch:
        try:
            from lxml.isoschematron import Schematron
            sc = Schematron(etree.parse(sch), error_finder=Schematron.ASSERTS_AND_REPORTS)
            out.append(("Schematron", sc.validate(tree), sc.error_log))
        except Exception as ex: out.append(("Schematron", None, str(ex)))
    return out
```

- `etree.RelaxNG(etree.parse(rng))`, `validate`, `error_log`: le tre mosse del paragrafo 4.
- `Schematron(..., error_finder=Schematron.ASSERTS_AND_REPORTS)`: di base lxml considera
  errori solo le `assert` fallite; con questa opzione anche le `report` scattate. Qui si
  passa `error_log`, i messaggi in SVRL grezzo del paragrafo 5.
- `try: ... except Exception as ex:` intercetta qualsiasi errore (per esempio uno
  schema che non si riesce a leggere) e lo trasforma in un messaggio, invece di far
  cadere lo script. Lo studiamo nella settimana 6; per ora basta sapere che
  `except Exception` prende **tutto**, ed è una rete molto larga.
- L'`import` dentro la funzione: il modulo si carica solo se serve davvero.

Infine, la promessa di mercoledì:
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py#L166-L175),
righe 166–175, cerca le sigle dei testimoni con l'espressione regolare `SIGLA_RE`
(settimana 3) nel testo **completo** di ogni `<witness>` e di ogni `<note>`, ottenuto
con `"".join(w.itertext())`. Qui `itertext` è la scelta giusta: in una nota si vuole
tutto il testo, cancellature comprese. Poi la differenza fra insiemi
`usate - dichiarate` dà le sigle «fantasma».

## 8. Gli esercizi di oggi: tre funzioni di controllo

Sezione `G5` di `esercizi.py`. Le costanti `ATTRIBUTI_PUNTATORE` e `SVRL` sono già
scritte.

### Esercizio 1 · `puntatori_pendenti`

Il controllo dei paragrafi 2 e 3, come funzione: restituisce una lista di tuple
`(nome locale, attributo, puntatore)`, per esempio `("note", "target", "#seg-p9")`.
L'argomento `attributi` ha già un valore predefinito: usalo nel ciclo al posto della
tupla scritta a mano.

<details>
<summary>Suggerimento</summary>

Prima la riga dell'insieme `ids` (usa la tua `xml_id`), poi `pendenti = []`, poi i tre
cicli del paragrafo 3 con `pendenti.append((ln(el), attr, ref))` al posto della
`print`, e infine `return pendenti`.
</details>

### Esercizio 2 · `valida_relaxng`

Riceve un documento e il percorso di uno schema; restituisce la lista dei messaggi
(`.message`), vuota se il documento è valido. Il percorso può arrivare come `Path`:
passalo a `etree.parse` come `str(percorso_rng)`, che va bene in ogni caso.

<details>
<summary>Suggerimento</summary>

```python
    schema = etree.RelaxNG(etree.parse(str(percorso_rng)))
    if schema.validate(documento):
        return []
    return [errore.message for errore in schema.error_log]
```
</details>

### Esercizio 3 · `valida_schematron`

Lo stesso per lo Schematron, ma i messaggi si prendono dal rapporto SVRL, come alla
fine del paragrafo 5, togliendo gli spazi ai lati con `strip()`.

<details>
<summary>Suggerimento</summary>

La struttura è identica all'esercizio 2. Lo schema si crea con
`Schematron(etree.parse(str(percorso_sch)), store_report=True)`; se non è valido,
`rapporto = schema.validation_report` e poi la comprensione su
`rapporto.xpath("//svrl:failed-assert/svrl:text", namespaces=SVRL)` con `t.text.strip()`.
</details>

```bash
pytest moduli/04-xml-tei-lxml -k "g5 and (pendenti or valida)"
```

(`-k` accetta anche condizioni: qui «i test di g5 che contengono `pendenti` o `valida`».)

## 9. Mini-progetto: la guardia dei testimoni

### La regola

Scrivi la regola in italiano prima di scrivere il codice. Questa:

> Ogni `<lem>` e ogni `<rdg>` deve avere un `@wit`. Ogni puntatore di `@wit` deve
> cominciare con `#` e deve rimandare a un `<witness>` dichiarato nel documento.

Tre controlli, tre messaggi (il formato esatto è nella docstring di `guardia_testimoni`):

```
<lem> in seg-p3: @wit mancante
<rdg> in seg-p3: @wit "txt-b0" senza #
<rdg> in seg-p1: @wit "#txt-b9" non è un <witness> dichiarato
```

Ogni messaggio dice **che cosa** (l'elemento), **dove** (il `seg`, con la tua `seg_of`
di martedì) e **perché**. Chi legge il messaggio in una pagina di GitHub Actions deve
poter andare dritto al punto, senza rilanciare niente.

### Perché una funzione che restituisce una lista

Le tue guardie attuali sono script che stampano ed escono. La guardia di oggi è divisa in
due:

1. `guardia_testimoni(radice)`: **fa il controllo** e restituisce la lista degli
   errori. Non stampa niente, non esce.
2. `main(argv)`: **fa lo script**: legge i file, chiama la funzione, stampa, decide il
   codice d'uscita.

Perché? Perché la prima si può **provare** con un test (come fanno i test del corso)
e si può **riusare** (in un'altra guardia, in un rapporto, in `tei_utils`). È lo stesso
motivo per cui nella settimana 1 hai separato `conta_righe` da `main`.

### Esercizio 4 · `guardia_testimoni`

Procedi a piccoli passi, lanciando i test dopo ciascuno:

```bash
pytest moduli/04-xml-tei-lxml -k guardia_testimoni
```

**Passo 1 · i testimoni dichiarati.** Un insieme con gli `xml:id` di tutti i
`<witness>`. Una riga, come l'insieme del paragrafo 2 ma con `radice.iter(q("witness"))`
(qui non servono controlli sui commenti: perché?).

**Passo 2 · il ciclo.** Su tutti i `<lem>` e `<rdg>`, nell'ordine del documento:
`iter` con due nomi (martedì). Per ognuno prepara l'inizio del messaggio:

```python
        dove = f"<{ln(el)}> in {seg_of(el) or '(fuori-seg)'}"
```

**Passo 3 · `@wit` mancante.** Se `el.get("wit")` è `None`, aggiungi il messaggio e
passa al prossimo elemento (`continue`).

**Passo 4 · i puntatori.** Per ogni pezzo di `@wit`: se non comincia con `#`, primo
messaggio; altrimenti, se tolto il `#` non è fra i testimoni, secondo messaggio.

<details>
<summary>Suggerimento 1 · lo scheletro</summary>

```python
    testimoni = {___ for w in radice.iter(q("witness"))}
    errori = []
    for el in radice.iter(___, ___):
        dove = f"<{ln(el)}> in {seg_of(el) or '(fuori-seg)'}"
        wit = el.get("wit")
        if wit is None:
            errori.append(f"{dove}: @wit mancante")
            continue
        for t in wit.split():
            if ___:
                errori.append(f'{dove}: @wit "{t}" senza #')
            elif ___:
                errori.append(f'{dove}: @wit "{t}" non è un <witness> dichiarato')
    return errori
```

Le f-string dei messaggi sono fra apici semplici perché contengono le virgolette doppie.
</details>

<details>
<summary>Suggerimento 2 · i buchi</summary>

`xml_id(w)`; `q("lem"), q("rdg")`; `not t.startswith("#")`; `t[1:] not in testimoni`.
</details>

Quando è verde sul file rotto, rispondi a mente: perché per `#cap-1` la tua guardia dà
errore e `puntatori_pendenti` no?

### Esercizio 5 · `main`

Lo script. È il `main` della settimana 1, giorno 3, con lxml al posto del conteggio
delle righe. La docstring dice tutto; uno scheletro:

```python
    if len(argv) == 0:
        print(___, file=sys.stderr)
        return 2
    esito = 0
    for nome in argv:
        if not Path(nome).exists():
            print("manca: " + nome, file=sys.stderr)
            esito = 1
            continue
        radice = ___
        for errore in guardia_testimoni(radice):
            print(f"::error::{nome}: {errore}")
            esito = 1
    if esito == 0:
        print(___)
    return esito
```

<details>
<summary>Suggerimento</summary>

`"uso: esercizi.py FILE.xml..."`; `etree.parse(nome).getroot()`;
`f"Guardia testimoni superata: {len(argv)} file"`.
</details>

```bash
pytest moduli/04-xml-tei-lxml -k g5
```

### Provala come la proverebbe GitHub

Dalla cartella del corso:

```bash
python3 moduli/04-xml-tei-lxml/esercizi.py moduli/04-xml-tei-lxml/dati/capitolo.xml
```

```bash
python3 moduli/04-xml-tei-lxml/esercizi.py moduli/04-xml-tei-lxml/dati/capitolo-rotto.xml
```

Dopo ciascuno, `echo $?` (Mac) o `echo $LASTEXITCODE` (Windows): devi vedere 0 e 1. Il
secondo comando stampa tre righe `::error::...`: in GitHub Actions comparirebbero in
rosso, con la X sul commit.

Se hai il clone del Castello, prova anche sul file vero (adatta il percorso):

```bash
python3 moduli/04-xml-tei-lxml/esercizi.py ../castello-anima-TEI-IA/tei/text/castello-anima-teiText.xml
```

Sorpresa: quasi trecento righe `::error::`, una per ogni `@wit` del file. Il file non è
rotto: la `<listWit>` del Castello sta nel file dell'header
(`tei/header/castello-anima-teiHeader.xml`), che il testo richiama con un
`<xi:include>` e che entra nel documento solo quando l'inclusione viene **risolta**. È
esattamente il problema che `guardia_puntatori.py` affronta con `tree.xinclude()` (riga
37) prima di controllare.

**Per andare oltre.** Nel tuo `main`, separa `etree.parse(nome)` da `.getroot()` e
chiama `.xinclude()` sul documento in mezzo, come fa `guardia_puntatori.py`. Sul file
del Castello gli errori scendono a zero (l'ho provato); sui file di prova non cambia
niente, perché non hanno inclusioni, e i test restano verdi. Una guardia scritta bene
deve sapere **su quale documento** lavora: il file così com'è, o con le inclusioni
risolte.

> Se un file non è XML ben formato, `etree.parse` dentro `main` si interrompe con un
> `XMLSyntaxError` e lo script esce con codice 1 e un messaggio lungo. Il risultato per
> GitHub è giusto (X rossa), il messaggio no. Nella settimana 6 impareremo a intercettare
> questo errore con `try`/`except` e a trasformarlo in una riga `::error::` pulita.

## 10. Ripasso della settimana

Prima del diario, rileggi `whitespace_guard.py` dall'inizio alla fine, in VS Code.
Dovresti riconoscere ogni riga. In particolare, sapresti dire:

- che cosa fanno `T()` e `XMLID` (lunedì);
- perché `seg_of` usa `getparent()` in un `while` (martedì);
- che cosa sono `el.text` e `ch.tail`, e perché la guardia controlla proprio quelli
  (mercoledì);
- se la guardia, invece di segnalare, **correggesse** da sola assegnando `None` a ogni
  testo spurio, perché sarebbe pericoloso (pensa a un testo che contiene un a capo
  **e** delle lettere: che cosa si perderebbe?) (giovedì);
- perché nessuno schema può sostituirla (oggi).

Le funzioni che hai scritto questa settimana, e che nella settimana 8 diventeranno il
modulo `tei_utils`:

| Funzione | Giorno | Che cosa fa |
|---|---|---|
| `q(nome)` | 1 | nome locale → nome completo TEI |
| `ln(el)` | 1 | elemento → nome locale |
| `xml_id(el)` | 1 | l'`xml:id` o `None` |
| `local_iter(radice, nome)` | 2 | elementi per nome locale, senza commenti |
| `ana_tokens(el)` | 2 | i valori di `@ana`, senza `#` |
| `seg_of(el)` | 2 | l'`xml:id` del `<seg>` che contiene `el` |
| `testo_lettura(el)` | 3 | il testo, scartando `<del>` e `<rdg>` |
| `rimuovi_conservando_tail(el)` | 4 | togliere un elemento senza perdere testo |
| `puntatori_pendenti(radice)` | 5 | i puntatori `#...` che non risolvono |

### Verifica

1. Perché `puntatori_pendenti` non segnala `<lem wit="#cap-1">`?
2. Che cosa contiene l'`error_log` di uno schema RelaxNG, e da quale messaggio conviene
   partire?
3. Perché nella guardia dei testimoni la funzione restituisce una lista invece di
   stampare gli errori?
4. Quale degli errori del file rotto non viene trovato né dagli schemi né dai controlli
   sui puntatori, e quale strumento lo trova?

<details>
<summary>Risposte</summary>

1. Perché `cap-1` è un `xml:id` esistente: il puntatore risolve. Che punti a un
   `<div>` invece che a un `<witness>` lo può dire solo un controllo specifico.
2. Una voce per ogni problema, con `.message` e `.line`. Conviene partire dal primo
   messaggio: gli altri sono spesso conseguenze del primo.
3. Perché così si può provare con un test e riusare altrove; stampare e scegliere il
   codice d'uscita è compito di `main`.
4. Gli spazi nel `<subst>` (errore 2): li trova solo la logica di `whitespace_guard.py`,
   cioè la tua `spazi_spuri` di mercoledì. (Anche gli errori 4 e 5 sfuggono a schemi e
   puntatori: li trova la guardia dei testimoni.)
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario quale dei cinque giorni ti è rimasto meno
chiaro. Se è mercoledì, rifai il disegno di `D<subst><del>e</del><add>i</add></subst>venne`
senza guardare: è la chiave di tutto il resto.
