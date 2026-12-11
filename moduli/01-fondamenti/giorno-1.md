# Settimana 2 · Giorno 1 · Le stringhe a fondo

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- prendere un carattere di una stringa contando dall'inizio o dalla fine;
- ritagliare un pezzo di stringa con una *fetta*, come `token[10:]`;
- perché una stringa non si può modificare e che cosa fanno davvero i suoi metodi;
- usare `split`, `join`, `replace`, `startswith`, `lstrip` sui valori dei tuoi attributi TEI;
- scrivere una riga di riepilogo con colonne allineate e percentuali, con le f-string.

---

Prima di cominciare, rileggi nel diario le cose della settimana scorsa che non ti
erano chiare. Molte torneranno oggi e nei prossimi giorni, viste da più vicino.

Questa settimana non introduce strumenti nuovi da installare: lavora sul Python
«di tutti i giorni», quello che compone il novanta per cento delle righe dei tuoi
script. Si comincia dal tipo di valore che maneggi di più: il testo.

## 1. Una stringa è una fila di caratteri

Una stringa è una sequenza: i caratteri stanno in fila, ciascuno al suo posto, e
ogni posto ha un numero, l'**indice**. Come per le tuple della settimana scorsa,
si conta da 0:

```python
>>> s = "Castello"
>>> s[0]
'C'
>>> s[1]
'a'
>>> s[7]
'o'
>>> len(s)
8
```

`"Castello"` ha 8 caratteri, quindi gli indici vanno da 0 a 7. Se chiedi un
indice che non esiste, Python si ferma con un errore:

```python
>>> s[8]
IndexError: string index out of range
```

> **Come si legge un errore.** Nell'interprete, prima di questa riga Python
> stampa qualche riga che comincia con `Traceback (most recent call last):` e
> indica dove si è fermato. Il messaggio che conta è **l'ultima riga**: il tipo
> dell'errore (`IndexError`, «errore di indice») e una spiegazione (*string
> index out of range*, «indice fuori dall'intervallo della stringa»). Nelle
> lezioni riporto solo l'ultima riga.

Ogni carattere conta, anche gli spazi e la punteggiatura:

```python
>>> "c. 12r"[2]
' '
```

### Contare dalla fine: gli indici negativi

Spesso ti interessa la fine di una stringa: l'ultima lettera di una carta, l'ultima
parte di un nome. Invece di calcolare `len(s) - 1`, puoi usare un indice negativo:
`-1` è l'ultimo carattere, `-2` il penultimo, e così via.

```python
>>> s[-1]
'o'
>>> s[-2]
'l'
>>> carta = "112v"
>>> carta[-1]
'v'
```

È lo stesso indice che avresti ottenuto con `len(s) - 1`; Python fa il conto per
te. Il modo più semplice di ricordarlo: davanti al meno c'è implicitamente la
lunghezza, quindi `s[-1]` vuol dire `s[len(s) - 1]`.

Gli indici funzionano allo stesso modo su tutto ciò che è una sequenza, in
particolare sulle **liste** che restituisce `split` (le vediamo a fondo domani):

```python
>>> "T1 T2 Tc".split()
['T1', 'T2', 'Tc']
>>> "T1 T2 Tc".split()[-1]
'Tc'
```

## 2. Le fette

Una **fetta** (in inglese *slice*) prende un pezzo intero di una stringa, non un
solo carattere. Si scrive con due indici separati da due punti:

```python
>>> s = "Castello"
>>> s[0:4]
'Cast'
>>> s[4:8]
'ello'
```

La regola, da imparare a memoria: **l'inizio è incluso, la fine è esclusa**.
`s[0:4]` prende i caratteri 0, 1, 2 e 3, non il 4. Sembra scomodo, ma ha due
vantaggi:

- la lunghezza della fetta è la differenza fra i due numeri: `s[4:8]` ha 8 − 4 = 4
  caratteri;
- due fette che si toccano si incastrano senza buchi e senza sovrapposizioni:
  `s[:4] + s[4:]` è di nuovo `s`.

Uno dei due numeri si può omettere:

- `s[:4]` vuol dire «dall'inizio fino al 4 escluso»: i primi 4 caratteri;
- `s[4:]` vuol dire «dal 4 fino alla fine»: tutto tranne i primi 4.

```python
>>> s[:4]
'Cast'
>>> s[4:]
'ello'
>>> s[:4] + s[4:]
'Castello'
```

È la fetta che hai visto la settimana scorsa in `sys.argv[1:]`: «tutto tranne il
primo elemento». Funziona sulle liste esattamente come sulle stringhe.

Anche nelle fette si possono usare gli indici negativi:

```python
>>> carta = "112v"
>>> carta[:-1]
'112'
>>> carta[-1]
'v'
>>> "castello-anima-teiText.xml"[-4:]
'.xml'
```

`carta[:-1]` è «tutto tranne l'ultimo carattere»: il numero della carta senza il
lato. `[-4:]` è «gli ultimi quattro caratteri».

A differenza degli indici singoli, le fette **non danno mai errore** se vai oltre
i limiti: prendono quello che c'è.

```python
>>> s[5:100]
'llo'
>>> s[20:]
''
```

`''` è la **stringa vuota**: una stringa che esiste ma non contiene caratteri.

> **Il terzo numero.** Una fetta ammette un terzo numero, il *passo*: `s[::2]`
> prende un carattere sì e uno no, `s[::-1]` rovescia la stringa. Nei tuoi
> script non compare quasi mai; se lo incontri, ora sai che cos'è.

### Una fetta lunga quanto un'altra stringa

Ecco il caso che ti serve davvero. Nel tuo `@ana` compaiono valori come
`operation-precisatio`, e vuoi sapere solo `precisatio`. La parte da togliere,
`operation-`, è lunga 10 caratteri; la fetta `[10:]` prende tutto dal decimo in poi:

```python
>>> token = "operation-precisatio"
>>> len("operation-")
10
>>> token[10:]
'precisatio'
>>> token[len("operation-"):]
'precisatio'
```

La seconda forma è migliore: non devi contare a mano, e se un giorno il prefisso
cambia, il conto si aggiorna da solo. È esattamente come lo scrive
`impact_index.py`, come vedremo venerdì.

**Prova tu.** Con `nome = "castello-anima-teiText.xml"`, ottieni con una fetta
`"castello-anima-teiText"` (cioè il nome senza `.xml`), poi solo `"teiText"`.

## 3. Le stringhe non cambiano

Prova a correggere la prima lettera di una stringa:

```python
>>> s = "castello"
>>> s[0] = "C"
TypeError: 'str' object does not support item assignment
```

Python si rifiuta: «un oggetto `str` non permette di assegnare un elemento». Le
stringhe sono **immutabili**: una volta create, non cambiano più. È una scelta di
sicurezza: se passi una stringa a una funzione, sei certo che la funzione non te
la rovina.

Ma allora che cosa fanno `upper` o `strip`? Non modificano la stringa: ne
**costruiscono una nuova** e te la restituiscono. Quella di partenza resta com'era:

```python
>>> s = "  castello  "
>>> s.strip()
'castello'
>>> s
'  castello  '
```

Se vuoi tenere il risultato, devi dargli un nome, magari lo stesso di prima:

```python
>>> s = s.strip()
>>> s
'castello'
```

> **Errore tipico.** Scrivere `riga.strip()` da solo, su una riga, e aspettarsi
> che `riga` sia cambiata. Non succede niente: il risultato viene calcolato e
> buttato via. Ci vuole `riga = riga.strip()`, come nel tuo `leggi_requisiti`
> della settimana scorsa.

Per «correggere» la prima lettera, quindi, si costruisce una stringa nuova con
una fetta:

```python
>>> s = "castello"
>>> "C" + s[1:]
'Castello'
```

## 4. I metodi che ti servono

Un **metodo**, ricordi, è un'operazione che si chiede a un valore con il punto:
`valore.metodo(...)`. Le stringhe ne hanno una quarantina; quelli che seguono
coprono quasi tutto il tuo codice.

### `split` con e senza argomento

Lo conosci già, ma c'è una differenza importante da vedere. Con un argomento,
`split` taglia esattamente a ogni occorrenza del separatore, anche quando due
separatori sono attaccati:

```python
>>> "#a   b".split(" ")
['#a', '', '', 'b']
```

I due `''` sono le stringhe vuote che stanno fra uno spazio e l'altro. **Senza
argomento**, invece, `split` taglia su qualsiasi sequenza di spazi (anche tab e
a capo) e ignora quelli all'inizio e alla fine:

```python
>>> "  #a   b ".split()
['#a', 'b']
>>> "".split()
[]
```

Per i valori degli attributi TEI che contengono più puntatori (`@ana`, `@wit`,
`@target`), usa **sempre `split()` senza argomento**: un doppio spazio sfuggito a
mano non produce token vuoti.

### `join`: il contrario di `split`

`join` fa l'operazione inversa: rimette insieme i pezzi di una lista, con una
stringa in mezzo. La forma è un po' strana: il metodo si chiede al **separatore**,
e la lista va fra parentesi.

```python
>>> " ".join(["#T1", "#T2", "#Tc"])
'#T1 #T2 #Tc'
>>> ", ".join(["lxml", "openpyxl"])
'lxml, openpyxl'
>>> "".join(["12", "r"])
'12r'
```

Si legge: «usa `" "` per unire questi pezzi». I pezzi devono essere tutti
stringhe; con un numero in mezzo, Python protesta:

```python
>>> " ".join(["T", 1])
TypeError: sequence item 1: expected str instance, int found
```

(«elemento 1 della sequenza: mi aspettavo una stringa, ho trovato un intero».)

### `startswith` ed `endswith`

Rispondono `True` o `False`:

```python
>>> "operation-precisatio".startswith("operation-")
True
>>> "impact-high".startswith("operation-")
False
```

### `replace`: sostituire

`replace(vecchio, nuovo)` sostituisce **tutte** le occorrenze:

```python
>>> "#operation-precisatio #impact-high".replace("#", "")
'operation-precisatio impact-high'
>>> "0,75".replace(",", ".")
'0.75'
```

Il secondo esempio viene dal tuo `rubriche_bands_guard.py`: le rubriche scrivono
i decimali con la virgola, Python li vuole con il punto.

### `strip`, `lstrip`, `rstrip`

`strip()` toglie gli spazi ai due lati; `lstrip()` solo a sinistra (*left*),
`rstrip()` solo a destra (*right*). Tutti e tre accettano un argomento: i
caratteri da togliere al posto degli spazi.

```python
>>> "##Tc".lstrip("#")
'Tc'
>>> "#T1".lstrip("#")
'T1'
>>> "T1".lstrip("#")
'T1'
>>> " ;".rstrip(" ;")
''
```

`"##Tc".lstrip("#")` toglie **tutti** i `#` all'inizio, quanti che siano; se non
ce ne sono, non fa niente. È il modo in cui `migrate.py` ripulisce le sigle di
`@wit` (lo rivedi domani).

> **Attenzione: `lstrip` toglie caratteri, non un prefisso.** L'argomento è
> trattato come un *insieme di caratteri*, non come una parola:
>
> ```python
> >>> "#Tc".lstrip("#T")
> 'c'
> ```
>
> Ha tolto il `#` **e** la `T`, perché sono entrambi nell'insieme. Per togliere
> un prefisso preciso si usano `startswith` e una fetta, come nel paragrafo 2.
> (Da Python 3.9 esiste anche `removeprefix`, che fa la stessa cosa in una
> parola; nei tuoi repository non compare.)

### Concatenare i metodi

Ogni metodo restituisce una stringa nuova, quindi se ne può chiedere subito un
altro, da sinistra a destra:

```python
>>> "  Black_Ink ".strip().lower()
'black_ink'
>>> "{http://www.tei-c.org/ns/1.0}seg".split("}")
['{http://www.tei-c.org/ns/1.0', 'seg']
>>> "{http://www.tei-c.org/ns/1.0}seg".split("}")[-1]
'seg'
```

L'ultimo esempio ti servirà fra poco: lxml scrive il nome di un elemento TEI con
il namespace fra graffe davanti (lo studierai a fondo nella settimana 5). Per
avere solo `seg`, si spezza alla graffa chiusa e si prende l'ultimo pezzo.

**Prova tu.** Che cosa restituisce `"seg".split("}")[-1]`? Pensaci, poi prova.
(Suggerimento: che cosa fa `split` quando il separatore non c'è?)

## 5. Le f-string: costruire testo con dei valori dentro

La settimana scorsa, per scrivere una versione, hai dovuto fare così:

```python
>>> versione = (3, 12, 4)
>>> str(versione[0]) + "." + str(versione[1]) + "." + str(versione[2])
'3.12.4'
```

Funziona, ma è faticoso da scrivere e da leggere. Una **f-string** (stringa
formattata) fa lo stesso in modo molto più chiaro: si mette una `f` subito prima
delle virgolette, e dentro la stringa ogni cosa fra graffe `{...}` viene
calcolata e inserita come testo.

```python
>>> f"{versione[0]}.{versione[1]}.{versione[2]}"
'3.12.4'
>>> segmenti = 412
>>> f"segmenti: {segmenti}"
'segmenti: 412'
>>> f"{segmenti} segmenti in {segmenti // 4} pagine"
'412 segmenti in 103 pagine'
```

Dentro le graffe puoi scrivere qualunque espressione: un nome, un conto, una
chiamata di funzione. Non serve `str()`: la conversione in testo la fa la f-string.

> **Errore tipico.** Dimenticare la `f`. Python non protesta: stampa le graffe
> così come sono.
>
> ```python
> >>> "segmenti: {segmenti}"
> 'segmenti: {segmenti}'
> ```

> **Virgolette dentro le graffe.** Se dentro le graffe ti servono delle
> virgolette (per esempio per leggere un dizionario), usa l'altro tipo rispetto
> a quelle esterne: `f"{d['segmenti']}"`. È quello che fa `manink` nel suo
> riepilogo.

### I formati: dopo i due punti

Dentro le graffe, dopo il valore, si possono mettere **due punti** e una
*specifica di formato*: un piccolo codice che dice come scrivere il valore. È
il modo per ottenere tabelle con le colonne allineate.

**Larghezza e allineamento.** Un numero dopo i due punti è la larghezza minima
della colonna; un segno prima del numero dice da che parte allineare: `<` a
sinistra, `>` a destra, `^` al centro.

```python
>>> nome = "bruno"
>>> f"[{nome:<12}]"
'[bruno       ]'
>>> f"[{nome:>12}]"
'[       bruno]'
>>> f"[{nome:^12}]"
'[   bruno    ]'
```

(Le parentesi quadre servono solo a farti vedere dove finiscono gli spazi.)

Se il valore è più lungo della larghezza, **non viene tagliato**: la colonna
semplicemente si allarga, e l'allineamento delle righe successive salta.

```python
>>> f"[{'nero ferrogallico':<12}]"
'[nero ferrogallico]'
```

Le stringhe senza segno si allineano a sinistra, i numeri a destra. Nei tuoi
script vedrai anche `{sid:28s}`: la `s` finale vuol dire «stringa» e non cambia
niente, è solo una conferma.

**Decimali.** Per i numeri con la virgola, `.3f` vuol dire «tre cifre dopo la
virgola» (`f` sta per *fixed point*, virgola fissa). Si arrotonda:

```python
>>> i = 0.6595238
>>> f"{i:.3f}"
'0.660'
>>> f"{i:.2f}"
'0.66'
>>> f"[{i:6.3f}]"
'[ 0.660]'
```

Nell'ultimo esempio `6.3f` vuol dire: larghezza 6, tre decimali.

**Percentuali.** Con `%` al posto di `f`, il numero viene moltiplicato per 100 e
seguito dal segno di percentuale:

```python
>>> quota = 0.734
>>> f"{quota:.1%}"
'73.4%'
>>> f"{quota:.0%}"
'73%'
>>> f"[{quota:6.1%}]"
'[ 73.4%]'
>>> f"[{0.05:6.1%}]"
'[  5.0%]'
```

La struttura completa, da sinistra a destra, è quindi: **allineamento,
larghezza, punto e cifre decimali, tipo**. Ogni pezzo si può omettere.

| Scrivi | Ottieni con `x = 0.734` o `nome = "bruno"` |
|---|---|
| `{nome:<12}` | `bruno` seguito da 7 spazi |
| `{nome:>12}` | 7 spazi, poi `bruno` |
| `{x:.3f}` | `0.734` |
| `{x:6.3f}` | ` 0.734` (larghezza 6) |
| `{x:.0%}` | `73%` |
| `{x:6.1%}` | ` 73.4%` (larghezza 6) |

**Prova tu.** Con `sid = "s12"` e `i = 0.95`, scrivi una f-string che produca
`"s12         0.950"`: `sid` allineato a sinistra su 10 caratteri, poi `i` con tre
decimali su una larghezza di 7.

> **Il vecchio modo con `%`.** In alcune tue guardie trovi righe come
> `"%s: <%s> in %s" % (path, name, sid)`. È il modo di formattare che si usava
> prima delle f-string: ogni `%s` viene sostituito, nell'ordine, da un valore
> della tupla. Funziona ancora, ma è più facile sbagliare l'ordine. Quando
> scrivi codice nuovo, usa le f-string.

## 6. Nel tuo codice

### Il nome di un elemento senza namespace

In
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py)
(riga 85) la guardia vuole scrivere il nome dell'elemento nel messaggio d'errore:

```python
            name = el.tag.split("}")[-1]
```

- `el.tag` è il nome dell'elemento come lo dà lxml, per esempio
  `"{http://www.tei-c.org/ns/1.0}subst"`;
- `.split("}")` lo spezza alla graffa chiusa: `["{http://...1.0", "subst"]`;
- `[-1]` prende l'ultimo pezzo, `"subst"`. Se il nome non ha namespace, la lista
  ha un pezzo solo, e l'ultimo è anche il primo: funziona comunque.

Alla riga 93 la stessa espressione torna su `ch.tag`, e il messaggio usa il
vecchio formato con `%`. Oggi scrivi questa funzione con il nome `nome_locale`.

### Il riepilogo di `manink`

In
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py)
(righe 58–60) `manink` stampa la tabella degli inchiostri trovati:

```python
    print("Inchiostri:")
    for d in r.inchiostri:
        print(f"  {d.id}: {d.nome:<26} {d.rgb_hex}  L*a*b*={d.lab}  {d.quota:6.1%}")
```

Riga per riga:

- `for d in r.inchiostri:` ripete la riga sotto per ogni inchiostro (`d` è
  l'inchiostro corrente; `d.id`, `d.nome` sono suoi *attributi*, come `.stem` per
  i percorsi);
- `{d.id}` inserisce la sigla, per esempio `I1`, senza formato;
- `{d.nome:<26}` il nome allineato a sinistra su 26 caratteri: così il resto
  della riga comincia sempre alla stessa colonna;
- `{d.quota:6.1%}` la quota (un decimale fra 0 e 1) come percentuale con un
  decimale, allineata a destra su 6 caratteri: `73.4%` e `5.0%` finiscono sulla
  stessa colonna.

L'esercizio `riga_riepilogo` di oggi ne è una versione ridotta.

### La tabella di `impact_index.py`

In
[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py)
(riga 158) ogni segmento produce una riga di tabella:

```python
        print(f"{sid:28s} {op:13s} {F} {nb:7s} {ab:6s} {r['I']:6.3f} {r['impact']:15s} {decl:15s} {'OK' if ok else 'DIVERGE'}")
```

Adesso puoi leggerne quasi tutto: l'identificativo su 28 colonne, l'operazione su
13, F senza formato, le due bande su 7 e 6, l'indice I con tre decimali su 6
colonne, poi le due classi su 15. Nota le virgolette semplici dentro le graffe di
una f-string a virgolette doppie: `{r['I']:6.3f}`. L'ultima graffa contiene
un'espressione che vedremo giovedì.

## 7. Gli esercizi di oggi

Apri `moduli/01-fondamenti/esercizi.py` e vai alla sezione `G1`. Quando hai
finito un esercizio, lancia:

```bash
pytest moduli/01-fondamenti -k g1
```

### Esercizio 1 · `ana_tokens`

Il valore di `@ana` è una fila di puntatori: `"#operation-precisatio #impact-high"`.
La funzione deve restituire la lista dei token **senza** `#`:
`["operation-precisatio", "impact-high"]`. Se l'attributo manca, lxml dà `None`:
in quel caso la funzione restituisce la lista vuota `[]`.

Ti servono tre cose del paragrafo 4: togliere tutti i `#`, spezzare senza
argomento, e un controllo su `None` come quello di `valore` della settimana scorsa.

<details>
<summary>Suggerimento 1</summary>

Comincia dal caso `None`, con un'uscita anticipata:

```python
    if valore_ana is None:
        return []
```
</details>

<details>
<summary>Suggerimento 2</summary>

Per il resto basta una riga: `replace` per togliere i `#`, poi `split()` senza
argomento. Si possono concatenare.

```python
    return valore_ana.replace("#", "").split()
```
</details>

### Esercizio 2 · `togli_prefisso`

Se il token comincia con il prefisso, restituisce quello che resta; altrimenti
`None`. Esempi: `("operation-precisatio", "operation-")` dà `"precisatio"`;
`("impact-high", "operation-")` dà `None`. Rileggi il paragrafo 2, «Una fetta
lunga quanto un'altra stringa».

<details>
<summary>Suggerimento</summary>

```python
    if token.startswith(___):
        return token[___:]
    return None
```

Il secondo buco è la lunghezza del prefisso, calcolata con `len`.
</details>

### Esercizio 3 · `nome_locale`

Da `"{http://www.tei-c.org/ns/1.0}seg"` deve restituire `"seg"`; da `"seg"`,
ancora `"seg"`. È la riga di `whitespace_guard.py` del paragrafo 6.

<details>
<summary>Suggerimento</summary>

`return tag.split("}")[-1]`
</details>

### Esercizio 4 · `riga_riepilogo`

Deve produrre, per esempio da `("I1", "bruno", 0.734)`:

```
  I1: bruno         73.4%
```

cioè: due spazi, la sigla, due punti e uno spazio, il nome allineato a sinistra
su 12 caratteri, uno spazio, la quota come percentuale con un decimale, allineata
a destra su 6 caratteri. Una sola f-string, sul modello di `cli.py`.

<details>
<summary>Suggerimento 1</summary>

Lo scheletro, da completare con i due formati:

```python
    return f"  {sigla}: {nome:___} {quota:___}"
```
</details>

<details>
<summary>Suggerimento 2</summary>

I formati sono `<12` per il nome e `6.1%` per la quota.
</details>

Se il test fallisce con un messaggio come
`AssertionError: assert '  I1: bruno        73.4%' == '  I1: bruno         73.4%'`,
confronta le due stringhe carattere per carattere: di solito manca o avanza uno
spazio.

## 8. Verifica e diario

1. Con `s = "Tb12"`, che cosa danno `s[-1]`, `s[:2]` e `s[2:]`?
2. Dopo `riga = "  T1 "` e poi `riga.strip()`, quanto vale `riga`?
3. Perché per `@wit` e `@ana` conviene `split()` e non `split(" ")`?
4. Che cosa stampa `f"{0.5:.0%}"`? E `f"{'Tc':>4}"`?

<details>
<summary>Risposte</summary>

1. `'2'`, `'Tb'`, `'12'`.
2. Ancora `"  T1 "`: le stringhe non cambiano, e il risultato di `strip()` non è stato salvato. Ci vuole `riga = riga.strip()`.
3. Perché `split(" ")` produce stringhe vuote quando ci sono due spazi di fila (o spazi ai lati); `split()` le ignora.
4. `'50%'`; `'  Tc'` (due spazi e poi `Tc`, allineato a destra su 4 caratteri).
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 2 · G1».
