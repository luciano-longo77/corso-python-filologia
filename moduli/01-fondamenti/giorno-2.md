# Settimana 2 · Giorno 2 · Liste e cicli

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- creare una lista, leggerla con indici e fette, e modificarla con `append`;
- costruire una lista nuova a partire da un'altra, elemento per elemento;
- numerare gli elementi con `enumerate` e contare con `range`;
- ripetere qualcosa finché una condizione è vera, con `while`;
- fermare un ciclo appena hai trovato quello che cercavi, con `break` o `return`.

---

Ieri hai visto che `split` restituisce una lista. Oggi la lista diventa la
protagonista: è il contenitore in cui finiscono le righe di un file, i token di
un attributo, le celle di un foglio Excel, gli errori trovati da una guardia. E
con le liste arrivano i **cicli**, cioè il modo di fare la stessa cosa su ogni
elemento.

## 1. Le liste

Una **lista** è una sequenza di valori fra parentesi quadre, separati da virgole:

```python
>>> sigle = ["T1", "T2", "Tc"]
>>> sigle
['T1', 'T2', 'Tc']
>>> len(sigle)
3
>>> vuota = []
>>> len(vuota)
0
```

Una lista può contenere qualunque cosa, anche valori di tipi diversi e `None`.
È il caso tipico di una riga letta da un foglio Excel, dove le celle vuote valgono
`None`:

```python
>>> riga = ["s12", "fase-2", None, None]
>>> len(riga)
4
```

Tutto quello che hai imparato ieri su indici e fette vale identico:

```python
>>> sigle[0]
'T1'
>>> sigle[-1]
'Tc'
>>> sigle[1:]
['T2', 'Tc']
>>> sigle[5]
IndexError: list index out of range
```

E `in` chiede se un valore è nella lista:

```python
>>> "Tc" in sigle
True
>>> "T3" in sigle
False
```

Per le liste di numeri ci sono tre funzioni comode: `sum` (la somma), `min` e
`max`:

```python
>>> pesi = [4, 2, 1]
>>> sum(pesi)
7
>>> max(pesi)
4
```

## 2. Le liste, a differenza delle stringhe, cambiano

Ieri hai visto che una stringa non si può modificare. Una lista sì: si dice che è
**mutabile**. Puoi sostituire un elemento:

```python
>>> sigle = ["T1", "T2", "Tc"]
>>> sigle[0] = "#T1"
>>> sigle
['#T1', 'T2', 'Tc']
```

E soprattutto puoi **aggiungere** un elemento in fondo con il metodo `append`:

```python
>>> sigle.append("Tb1")
>>> sigle
['#T1', 'T2', 'Tc', 'Tb1']
```

Nota la differenza con i metodi delle stringhe: `append` **non restituisce**
niente (nell'interprete infatti non compare nessuna risposta), ma cambia la lista
su cui lo chiami. Per questo non si scrive `sigle = sigle.append(...)`: sarebbe
un errore, perché `append` restituisce `None` e la tua lista andrebbe persa.

```python
>>> prova = ["a"]
>>> risultato = prova.append("b")
>>> print(risultato)
None
>>> prova
['a', 'b']
```

> **Due nomi, una lista sola.** Se scrivi `copia = sigle`, non hai fatto una
> copia: hai dato un secondo nome alla **stessa** lista. Un `append` su `copia`
> cambia anche `sigle`. Con le stringhe il problema non esiste, perché non
> cambiano mai; con le liste sì. Per una copia vera si usa la fetta intera,
> `copia = sigle[:]`.
>
> ```python
> >>> a = ["T1"]
> >>> b = a
> >>> b.append("T2")
> >>> a
> ['T1', 'T2']
> ```

Si possono confrontare due liste con `==` e `!=`: sono uguali se hanno gli stessi
elementi nello stesso ordine.

```python
>>> ["T1", "T2"] == ["T1", "T2"]
True
>>> ["T1", "T2"] == ["T2", "T1"]
False
```

## 3. Il ciclo `for`, e lo schema «lista nuova»

Il ciclo `for` lo conosci dalla settimana scorsa: ripete il blocco rientrato una
volta per ogni elemento, e ogni volta il nome dopo `for` indica l'elemento corrente.

```python
>>> for sigla in ["T1", "T2", "Tc"]:
...     print("testimone", sigla)
...
testimone T1
testimone T2
testimone Tc
```

(Nell'interprete, dopo la riga con `for` compaiono i `...`: scrivi la riga
rientrata, poi premi Invio su una riga vuota per far partire il ciclo.)

Funziona su qualunque sequenza: una lista, il risultato di `split()` o di
`splitlines()`, e perfino una stringa, carattere per carattere.

Lo schema che userai più spesso è **costruire una lista nuova** a partire da
un'altra. Si fa in tre tempi:

1. prima del ciclo, crei una lista vuota;
2. dentro il ciclo, calcoli il nuovo elemento e lo aggiungi con `append`;
3. dopo il ciclo, la lista è pronta.

```python
>>> sigle = ["T1", "#T2", "Tc"]
>>> con_cancelletto = []
>>> for sigla in sigle:
...     con_cancelletto.append("#" + sigla.lstrip("#"))
...
>>> con_cancelletto
['#T1', '#T2', '#Tc']
```

La lista di partenza non è cambiata: ne hai costruita una nuova. È quasi sempre
la scelta più sicura, perché se qualcosa va storto hai ancora l'originale.

Lo stesso schema serve a **filtrare**, cioè a tenere solo alcuni elementi: basta
mettere l'`append` sotto un `if`.

```python
>>> righe = ["<TEI>", "", "  <text>", "   "]
>>> piene = []
>>> for riga in righe:
...     if riga.strip() != "":
...         piene.append(riga)
...
>>> piene
['<TEI>', '  <text>']
```

E una variante serve a **contare** o **sommare**: invece di una lista vuota, si
parte da 0 e si aggiorna un numero.

```python
>>> totale = 0
>>> for peso in [4, 2, 1]:
...     totale = totale + peso
...
>>> totale
7
```

`totale = totale + peso` si legge: «il nuovo `totale` è il vecchio `totale` più
`peso`». Nei programmi trovi spesso la forma abbreviata `totale += peso`, che
vuol dire la stessa cosa.

## 4. Numerare con `enumerate`

A volte non ti basta l'elemento: ti serve anche la sua **posizione**. Per esempio,
per dire «l'errore è alla riga 12». La funzione `enumerate` accompagna ogni
elemento con il suo numero d'ordine:

```python
>>> righe = ["<TEI>", "<teiHeader>", "<text>"]
>>> for numero, riga in enumerate(righe):
...     print(numero, riga)
...
0 <TEI>
1 <teiHeader>
2 <text>
```

Ogni giro, `enumerate` produce una coppia (numero, elemento), e `for numero, riga
in ...` la spacchetta in due nomi, come facevi la settimana scorsa con
`nome, versione = ...`.

Il numero parte da 0, come gli indici. Ma i numeri di riga, per un essere umano e
per gli editor, cominciano da 1. Si chiede allora a `enumerate` di partire da 1:

```python
>>> for numero, riga in enumerate(righe, start=1):
...     print(numero, riga)
...
1 <TEI>
2 <teiHeader>
3 <text>
```

`start=1` è un **argomento con nome**: invece di passare il valore per posizione,
dici a quale parametro va. Lo hai già visto nei test della settimana scorsa,
in `versione_ok((3, 9), minima=(3, 8))`; giovedì ci torniamo.

## 5. Contare con `range`

`range` produce una fila di numeri interi. Per vederli tutti insieme, si
trasforma il risultato in lista con `list(...)`:

```python
>>> list(range(5))
[0, 1, 2, 3, 4]
>>> list(range(1, 4))
[1, 2, 3]
```

Le regole sono quelle delle fette: **l'inizio è incluso, la fine è esclusa**;
se l'inizio manca, si parte da 0. `range(5)` sono cinque numeri, da 0 a 4.

L'uso tipico è `range(len(lista))`: tutti gli indici validi di una lista. Ti
serve quando devi guardare **due liste in parallelo**, o due elementi vicini
della stessa lista. Ecco le differenze fra valori-ancora consecutivi:

```python
>>> ancore = [1.0, 0.75, 0.5, 0.25]
>>> passi = []
>>> for i in range(len(ancore) - 1):
...     passi.append(ancore[i] - ancore[i + 1])
...
>>> passi
[0.25, 0.25, 0.25]
```

Perché `len(ancore) - 1`? Perché per ogni `i` si guarda anche `ancore[i + 1]`:
l'ultimo `i` utile è il penultimo indice, altrimenti `i + 1` uscirebbe dalla lista
con un `IndexError`.

> **I decimali di un computer.** Prova le stesse differenze con le ancore della
> banda N di `impact_index.py`:
>
> ```python
> >>> 0.90 - 0.75
> 0.15000000000000002
> >>> round(0.90 - 0.75, 10)
> 0.15
> ```
>
> Il computer rappresenta i decimali in base 2, e molti decimali che in base 10
> sono semplici, come 0.9, in base 2 non si scrivono esattamente (0.75, 0.5 e
> 0.25 invece sì: per questo il primo esempio era pulito). Il risultato ha un
> errore minuscolo, all'ultima cifra.
> Per questo il tuo `rubriche_bands_guard.py` arrotonda le differenze con
> `round(..., 10)` prima di confrontarle. **Regola pratica:** non confrontare mai
> due decimali calcolati con `==`; arrotonda prima, o controlla che la differenza
> sia piccolissima.

**Quando usare `range` e quando `enumerate`.** Se ti serve l'elemento e il suo
numero, `enumerate` è più chiaro. Se ti servono gli indici per raggiungere altri
elementi (il successivo, o quello nella stessa posizione di un'altra lista),
`range(len(...))`.

## 6. Ripetere finché serve: `while`

Il `for` ripete «per ogni elemento». A volte invece non sai quante volte devi
ripetere: sai solo **quando fermarti**. Per questo c'è `while` («finché»):

```python
>>> n = 3
>>> while n > 0:
...     print(n)
...     n = n - 1
...
3
2
1
```

Si legge: «finché `n` è maggiore di zero, stampa `n` e poi diminuiscilo di uno».
Prima di ogni giro Python controlla la condizione: se è vera esegue il blocco, se
è falsa salta oltre. Il blocco deve **cambiare qualcosa** da cui dipende la
condizione, altrimenti la condizione resta vera per sempre.

> **Il ciclo infinito.** Se dimentichi `n = n - 1`, il ciclo non finisce mai e il
> terminale continua a stampare. Niente panico: premi `Ctrl+C` (anche su Mac è
> `Ctrl`, non `Cmd`). Python si ferma con `KeyboardInterrupt`.

### Un `while` utile: togliere le celle vuote in coda

Una riga di Excel letta da `openpyxl` ha spesso celle vuote (`None`) in fondo,
perché qualcuno ha formattato le colonne a destra. Vuoi sapere quante celle
restano togliendo i `None` in coda. Non sai quanti sono: è un lavoro da `while`.

L'idea: parti dalla lunghezza intera e, **finché** l'ultima cella considerata è
`None`, accorci di uno.

```python
>>> riga = ["s12", None, "fase-2", None, None]
>>> larghezza = len(riga)
>>> while larghezza > 0 and riga[larghezza - 1] is None:
...     larghezza = larghezza - 1
...
>>> larghezza
3
>>> riga[:larghezza]
['s12', None, 'fase-2']
```

Due dettagli:

- l'ultima cella considerata è `riga[larghezza - 1]`, perché gli indici partono
  da 0;
- la condizione `larghezza > 0` viene **prima**. Senza, una riga fatta solo di
  `None` porterebbe `larghezza` a 0, poi a −1: e `riga[-1]`, ricordi, è di nuovo
  l'ultima cella. Il ciclo continuerebbe a contare all'indietro con gli indici
  negativi fino a uscire dalla lista con un `IndexError`; con una riga vuota,
  `riga[-1]` darebbe errore subito. Con `and`, invece, Python valuta le
  condizioni da sinistra e **si ferma alla prima falsa**: quando `larghezza > 0`
  è falso, la seconda parte non viene nemmeno calcolata. È un'abitudine
  preziosa: metti prima il controllo che protegge il secondo.

## 7. Fermarsi prima: `break` e `return`

Spesso cerchi **il primo** elemento che soddisfa una condizione. Appena l'hai
trovato, continuare il ciclo è uno spreco, e a volte un errore (troveresti il
secondo, il terzo...). `break` interrompe il ciclo subito e passa alla riga dopo
il ciclo:

```python
>>> righe = ["# Titolo", "testo", "## Banda N", "| alta | 0.75 |", "## Banda A"]
>>> inizio = None
>>> for i, riga in enumerate(righe):
...     if riga.startswith("## Banda N"):
...         inizio = i
...         break
...
>>> inizio
2
```

Lo schema ha tre parti, e lo ritroverai identico nel tuo codice fra poco:

1. una variabile che vale `None` prima del ciclo («non ancora trovato»);
2. dentro il ciclo, quando trovi, la imposti e fai `break`;
3. dopo il ciclo, se vale ancora `None`, non hai trovato niente.

Non confondere `break` con `continue`, che conosci dalla settimana scorsa:

- `continue` salta **il resto di questo giro** e passa all'elemento successivo;
- `break` esce **dall'intero ciclo**.

Dentro una funzione c'è un modo ancora più diretto: `return` esce dalla
funzione, e quindi anche dal ciclo. Se lo scopo della funzione è proprio trovare
il primo elemento, si scrive così:

```python
def prima_sezione(righe, titolo):
    for i, riga in enumerate(righe):
        if riga.startswith(titolo):
            return i
    return None
```

Il `return None` finale si raggiunge solo se il ciclo è finito senza trovare
niente. È la forma che userai negli esercizi.

> **Errore tipico: il `return` rientrato troppo.** Se scrivi il `return None`
> allo stesso livello dell'`if` (cioè dentro il `for`), la funzione esce già al
> primo giro in cui la condizione è falsa, senza guardare il resto. Il rientro
> del `return None` deve essere quello del `for`, non quello dell'`if`.

## 8. Nel tuo codice

### Cercare una sezione: `rubriche_bands_guard.py`

In
[rubriche_bands_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/rubriche_bands_guard.py)
(righe 57–74), la funzione `parse_rubric_table` legge la tabella delle bande da un
file Markdown. Ecco le righe, tranne due che usano le espressioni regolari (le
vediamo nella settimana 3):

```python
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if ln.strip().startswith("## " + header_marker):
            start = i
            break
    if start is None:
        return None
    bands = {}
    ...
    for ln in lines[start + 1:]:
        s = ln.strip()
        if s.startswith("## "):      # sezione successiva
            break
        ...
    return bands or None
```

Riga per riga:

- `lines = text.splitlines()`: il file diventa una lista di righe;
- `start = None` e il primo ciclo con `enumerate` e `break`: è lo schema del
  paragrafo 7. Cerca la riga che comincia con `## ` seguito dal titolo della
  sezione (per esempio `## Banda N`), si ricorda il suo **indice** e si ferma;
- `if start is None: return None`: se la sezione non c'è, la funzione si arrende
  subito;
- `lines[start + 1:]`: una fetta, «tutte le righe dopo il titolo»;
- il secondo ciclo legge le righe della sezione, e si ferma con `break` quando
  incontra il titolo della sezione successiva. Nelle righe omesse riconosce le
  righe di tabella e riempie il dizionario `bands`;
- `return bands or None` lo leggerai venerdì.

Due cicli, due `break`, una fetta: tutto quello che hai visto oggi.

### Una lista nuova: la correzione F3 di `migrate.py`

In
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
(righe 74–82) la correzione F3 fa in modo che ogni sigla di `@wit` cominci con un
solo `#`:

```python
    # — F3. @wit: ogni sigla deve iniziare con un solo '#' ----------------------
    nwit = 0
    for el in root.xpath("//*[@wit]"):
        toks = el.get("wit").split()
        new = ["#" + t.lstrip("#") for t in toks]
        if new != toks:
            el.set("wit", " ".join(new)); nwit += 1
    if nwit:
        fixes.append(f"Normalizzato @wit (aggiunto '#') su {nwit} letture.")
```

- `nwit = 0` e `nwit += 1`: un contatore, come `totale` nel paragrafo 3;
- `for el in root.xpath("//*[@wit]")`: per ogni elemento che ha un `@wit` (le
  espressioni XPath le studi nella settimana 5);
- `toks = el.get("wit").split()`: il valore dell'attributo, spezzato con `split()`
  senza argomento;
- la riga `new = [...]` è una forma compatta dello schema «lista nuova» del
  paragrafo 3. Si chiama *list comprehension* e la studi venerdì; per ora leggila
  come il ciclo equivalente:

  ```python
  new = []
  for t in toks:
      new.append("#" + t.lstrip("#"))
  ```

- `if new != toks:` confronta le due liste: se sono diverse, almeno una sigla è
  stata corretta, e allora riscrive l'attributo con `" ".join(new)` e aumenta il
  contatore. Il punto e virgola mette due istruzioni sulla stessa riga: si può,
  ma è meglio di no;
- alla fine, se il contatore non è zero, registra la correzione nel rapporto.

Oggi scrivi il cuore di questo blocco come funzione: `normalizza_wit`.

## 9. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`.

```bash
pytest moduli/01-fondamenti -k g2
```

### Esercizio 1 · `normalizza_wit`

Da `"T1 #T2 ##Tc"` deve restituire `"#T1 #T2 #Tc"`. Usa lo schema «lista nuova»
e poi `join`.

<details>
<summary>Suggerimento</summary>

```python
    nuove = []
    for sigla in valore.split():
        nuove.append(___)
    return " ".join(nuove)
```

Il buco è l'espressione di `migrate.py`: un `#` più la sigla senza i `#` iniziali.
</details>

### Esercizio 2 · `prima_riga_con`

Riceve una lista di righe e una parola; restituisce il **numero di riga**
(contando da 1, come un editor) della prima riga che contiene la parola, oppure
`None` se nessuna la contiene.

<details>
<summary>Suggerimento 1</summary>

È la funzione `prima_sezione` del paragrafo 7, con due differenze: si conta da 1
(quale argomento di `enumerate`?) e la condizione è «contiene», non «comincia con».
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    for numero, riga in enumerate(righe, start=1):
        if parola in riga:
            return numero
    return None
```
</details>

### Esercizio 3 · `larghezza_utile`

Quante celle restano togliendo i `None` in coda: `["a", None, "b", None, None]`
dà 3, `[None, None]` dà 0, `[]` dà 0. Usa un `while`, come nel paragrafo 6.

<details>
<summary>Suggerimento</summary>

```python
    larghezza = len(riga)
    while ___ and ___:
        larghezza = larghezza - 1
    return larghezza
```

Le due condizioni, in quest'ordine: c'è ancora almeno una cella; l'ultima cella
considerata è `None`.
</details>

### Esercizio 4 · `valore_con_prefisso`

Mette insieme due funzioni di ieri. Dato un valore di `@ana` e un prefisso,
restituisce il valore del **primo** token che comincia con quel prefisso, senza
il prefisso:

- `("#impact-high #operation-precisatio", "operation-")` dà `"precisatio"`;
- se nessun token corrisponde, o il valore è `None`, dà `None`.

Per ogni token di `ana_tokens(valore_ana)`, prova `togli_prefisso`: appena il
risultato non è `None`, restituiscilo.

<details>
<summary>Suggerimento</summary>

```python
    for token in ana_tokens(valore_ana):
        resto = togli_prefisso(token, prefisso)
        if resto ___:
            return resto
    return None
```

Una funzione che hai scritto si chiama da un'altra come qualunque funzione di
Python. Ricorda che per `None` si usa `is` (qui `is not`).
</details>

## 10. Verifica e diario

1. Che cosa stampa questo codice?

   ```python
   sigle = ["T1"]
   sigle.append("T2")
   print(len(sigle), sigle[-1])
   ```

2. Che numeri produce `range(2, 5)`?
3. Che differenza c'è fra `break` e `continue`?
4. In `while larghezza > 0 and riga[larghezza - 1] is None:`, perché il controllo
   `larghezza > 0` deve venire per primo?

<details>
<summary>Risposte</summary>

1. `2 T2`.
2. 2, 3 e 4: il 5 è escluso.
3. `continue` salta al giro successivo; `break` esce dal ciclo.
4. Perché `and` si ferma alla prima condizione falsa: quando `larghezza` è 0, la seconda condizione non viene calcolata. Senza quel controllo, con una riga di soli `None` (o vuota) si arriverebbe a indici negativi e infine a un `IndexError`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 2 · G2».
