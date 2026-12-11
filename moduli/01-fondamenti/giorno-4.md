# Settimana 2 · Giorno 4 · Le funzioni a fondo

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- passare gli argomenti per posizione o per nome, e dare valori predefiniti ai parametri;
- restituire più valori insieme, e perché una funzione senza `return` restituisce `None`;
- che cosa vuol dire che le variabili di una funzione sono *locali*;
- leggere l'espressione compatta `a if condizione else b` e riscriverla con `if`/`elif`;
- costruire un calcolo componendo funzioni piccole: la griglia dell'indice d'impatto.

---

La settimana scorsa hai scritto le prime funzioni, sapendo il minimo indispensabile:
`def`, i parametri, la docstring, `return`. Oggi le guardiamo da vicino, perché
sono il mattone di ogni tuo script. Il caso di studio è `impact_index.py` del
Castello: un calcolo delicato (l'indice d'impatto di ogni intervento) costruito
con funzioni di una o due righe.

## 1. Perché spezzare in funzioni

Una funzione dà un **nome** a un'operazione. Questo ha tre vantaggi, che oggi
vedrai tutti e tre:

1. **si legge meglio**: `banda_impatto(i)` dice che cosa succede, mentre tre
   confronti di fila vanno decifrati;
2. **si scrive una volta sola**: se la soglia di `impact-high` cambia, la cambi in
   un punto e vale ovunque;
3. **si prova da sola**: puoi chiamare `banda_impatto(0.66)` nell'interprete, o in
   un test, senza dover lanciare tutto lo script su un file TEI vero.

Il terzo punto è quello che fa la differenza quando il codice lo scrive l'AI: una
funzione piccola con una docstring chiara si **verifica**; uno script di trecento
righe senza funzioni, no.

## 2. Parametri e argomenti

Due parole che si confondono spesso:

- i **parametri** sono i nomi scritti fra parentesi nella riga `def`;
- gli **argomenti** sono i valori che passi quando chiami la funzione.

```python
>>> def media_pesata(valori, pesi=(4, 2, 1)):
...     totale = 0
...     for posizione in range(len(valori)):
...         totale = totale + pesi[posizione] * valori[posizione]
...     return totale / sum(pesi)
...
```

Qui `valori` e `pesi` sono parametri. Nella chiamata `media_pesata((1.0, 0.5, 0.0))`
l'argomento è la tupla `(1.0, 0.5, 0.0)`.

### Per posizione e per nome

Gli argomenti si possono passare **per posizione** (il primo argomento al primo
parametro, e così via) o **per nome**, scrivendo `parametro=valore`:

```python
>>> media_pesata((1.0, 0.5, 0.0))
0.7142857142857143
>>> media_pesata((1.0, 0.0), (1, 1))
0.5
>>> media_pesata((1.0, 0.0), pesi=(1, 1))
0.5
>>> media_pesata(pesi=(1, 1), valori=(1.0, 0.0))
0.5
```

Le ultime tre chiamate fanno la stessa cosa. Per nome, l'ordine non conta, e la
chiamata si spiega da sola: `pesi=(1, 1)` è più chiaro di un `(1, 1)` anonimo.
È quello che hai fatto ieri l'altro con `enumerate(righe, start=1)`.

La regola è una sola: gli argomenti per posizione vengono **prima** di quelli per
nome.

### I valori predefiniti

`pesi=(4, 2, 1)` nella riga `def` è un **valore predefinito**: se chi chiama non
passa `pesi`, vale `(4, 2, 1)`. Un parametro senza valore predefinito, invece, è
obbligatorio:

```python
>>> media_pesata()
TypeError: media_pesata() missing 1 required positional argument: 'valori'
>>> media_pesata((1.0,), (1,), 3)
TypeError: media_pesata() takes from 1 to 2 positional arguments but 3 were given
```

Il primo messaggio dice «manca un argomento obbligatorio, `valori`»; il secondo
«accetta da 1 a 2 argomenti per posizione, ma ne ha ricevuti 3». Sono gli errori
più comuni quando si chiama una funzione, e il messaggio dice sempre quale.

Nella riga `def`, i parametri con valore predefinito vanno **dopo** quelli
obbligatori: `def f(valori, pesi=(4, 2, 1))` va bene, `def f(pesi=(4, 2, 1), valori)`
è un errore di sintassi.

> **Mai una lista come valore predefinito.** Il valore predefinito viene creato
> una volta sola, quando Python legge la riga `def`, e riusato a ogni chiamata.
> Se è una lista e la funzione ci fa `append`, la lista cresce da una chiamata
> all'altra, con risultati misteriosi. Per questo i pesi sono una **tupla**, che
> non cambia. Se ti serve davvero una lista, il modo standard è `pesi=None` e,
> dentro la funzione, `if pesi is None: pesi = [...]`.

## 3. Che cosa restituisce una funzione

### Più valori insieme

Una funzione restituisce sempre **un** valore; ma quel valore può essere una
tupla, e così ne restituisce più d'uno. Chi chiama può spacchettarla o prendere
solo il pezzo che gli serve:

```python
>>> def calcola(f):
...     i = f / 3
...     return round(i, 3), i >= 0.5
...
>>> calcola(2)
(0.667, True)
>>> valore, alto = calcola(2)
>>> valore
0.667
>>> calcola(2)[1]
True
```

### Senza `return`: `None`

Una funzione che arriva in fondo senza incontrare un `return` restituisce `None`.
Questo produce l'errore più frequente di chi comincia: **stampare invece di
restituire**.

```python
>>> def banda_sbagliata(x):
...     if x >= 0.85:
...         print("critica")
...
>>> risultato = banda_sbagliata(0.9)
critica
>>> print(risultato)
None
```

Sullo schermo compare `critica`, e sembra funzionare. Ma `print` scrive sul
terminale e basta: il valore non torna a chi ha chiamato, che riceve `None`. Un
test che controlla `banda_sbagliata(0.9) == "critica"` fallisce con un messaggio
come `AssertionError: assert None == 'critica'`. Quando vedi `None` dove ti
aspettavi un valore, cerca il `return` mancante.

Allo stesso modo, una funzione con un `if` senza `else` restituisce `None` in
tutti i casi che l'`if` non copre. A volte è voluto: `togli_prefisso` e
`valore_con_prefisso` restituiscono `None` per dire «non trovato», e in quel caso
è meglio scriverlo esplicitamente con `return None`, perché chi legge capisca che
è una scelta e non una dimenticanza.

### Il `return` chiude la funzione

Appena Python incontra un `return`, la funzione finisce. È quello che permette
l'«uscita anticipata» che hai visto in `valore` della settimana scorsa, e una
serie di controlli dall'alto in basso:

```python
def banda_impatto(i):
    if i < 0.50:
        return "impact-low"
    if i < 0.66:
        return "impact-medium"
    ...
```

Quando si arriva al secondo `if`, si sa già che `i` non è minore di 0.50:
altrimenti la funzione sarebbe finita prima. Per questo la seconda condizione
non deve ripetere `i >= 0.50`.

## 4. Le variabili di una funzione sono locali

I nomi creati dentro una funzione (i parametri e le variabili assegnate nel corpo)
esistono **solo dentro la funzione**, e solo mentre è in esecuzione. Dopo, spariscono:

```python
>>> def somma_pesi():
...     totale = 4 + 2 + 1
...     return totale
...
>>> somma_pesi()
7
>>> totale
NameError: name 'totale' is not defined
```

(«il nome `totale` non è definito».) Si dice che `totale` è una variabile
**locale**. È una protezione: due funzioni diverse possono usare entrambe una
variabile `totale` senza pestarsi i piedi.

Una funzione può invece **leggere** i nomi definiti fuori, al livello del file: è
così che `calcola_impatto` legge `N_ANCORA` e `A_ANCORA`. Per questo le tabelle
della griglia stanno in cima al file, in maiuscolo: sono **costanti**, si leggono
da ovunque e non si modificano mai.

La buona regola che ne viene:

> **Una funzione dovrebbe dipendere solo dai suoi argomenti e dalle costanti.**
> Allora, a parità di argomenti, dà sempre lo stesso risultato: si può provare,
> e ci si può fidare. Una funzione che legge o cambia variabili esterne che
> cambiano nel tempo è molto più difficile da verificare.

## 5. Funzioni che chiamano funzioni

Il calcolo dell'indice d'impatto, nella sua forma più semplice, è:

1. F (da 1 a 3) si porta fra 0 e 1 dividendo per 3;
2. N e A sono i valori-ancora delle bande scelte dal filologo;
3. I è la media pesata di questi tre numeri, con pesi 4, 2 e 1;
4. la classe dipende da I, secondo tre soglie.

Ognuno di questi passi è una funzione, o una tabella. E la funzione finale non fa
altro che **comporle**:

```python
def calcola_impatto(f, n_banda, a_banda):
    i = media_pesata((f / 3, N_ANCORA[n_banda], A_ANCORA[a_banda]))
    return round(i, 3), banda_impatto(i)
```

Si legge quasi come la descrizione a parole. Se un giorno cambiano i pesi, tocchi
`PESI`; se cambiano le soglie, tocchi `banda_impatto`; `calcola_impatto` resta
uguale.

**`round`.** `round(numero, cifre)` arrotonda a quel numero di decimali e
restituisce un numero (a differenza del formato `:.3f` di lunedì, che restituisce
testo):

```python
>>> round(0.6595238095238095, 3)
0.66
>>> round(0.95, 3)
0.95
```

Nota che `0.660` diventa `0.66`: per Python sono lo stesso numero, e gli zeri
finali non si scrivono. Se vuoi vedere tre decimali, è un problema di
**formato**, non di arrotondamento: `f"{0.66:.3f}"` dà `'0.660'`.

## 6. L'espressione condizionale e come riscriverla

Nel codice vero trovi spesso una forma compatta di `if`, che non è un'istruzione
ma un'**espressione**: produce un valore e si può mettere dove serve un valore,
per esempio dopo `return` o dentro una f-string.

```python
>>> ok = True
>>> "OK" if ok else "DIVERGE"
'OK'
>>> ok = False
>>> "OK" if ok else "DIVERGE"
'DIVERGE'
```

Si legge: «`"OK"` se `ok` è vero, altrimenti `"DIVERGE"`». L'ordine è
insolito: il valore del caso vero viene **prima** della condizione. Con una sola
condizione è chiaro ed elegante; lo hai visto lunedì nell'ultima graffa della
tabella di `impact_index.py`.

Il problema nasce quando le espressioni si **incatenano**: dopo `else` ne comincia
un'altra, e così via.

```python
def n_band_of(x):
    return "critica" if x >= 0.85 else "alta" if x >= 0.65 else "media" if x >= 0.45 else "bassa"
```

Per leggerla, spezzala a ogni `else`:

```
"critica"   if x >= 0.85
else "alta" if x >= 0.65
else "media" if x >= 0.45
else "bassa"
```

ed è esattamente una catena di `if`/`elif`/`else`:

```python
def banda_n(x):
    if x >= 0.85:
        return "critica"
    elif x >= 0.65:
        return "alta"
    elif x >= 0.45:
        return "media"
    else:
        return "bassa"
```

Fanno la stessa cosa. La seconda è lunga il triplo, ma si legge una condizione
per riga, si confronta a colpo d'occhio con la rubrica delle bande, e se c'è un
errore il messaggio di Python indica la riga giusta. Il criterio pratico: **una
condizione, espressione compatta; due o più, `if`/`elif`**.

Le condizioni si controllano dall'alto in basso e vince la prima vera: per questo
basta `x >= 0.65` nel secondo ramo, senza aggiungere `and x < 0.85`. E per questo
l'**ordine** delle soglie conta: se scrivessi prima `x >= 0.45`, anche 0.95
finirebbe in `"media"`.

**Prova tu.** Riscrivi con `if`/`elif`/`else` questa funzione di
`impact_index.py` (righe 37–38), e provala con 0.85, 0.60 e 0.30:

```python
def a_band_of(x):
    return "alta" if x >= 0.80 else "media" if x >= 0.55 else "bassa"
```

## 7. Un caso al bordo: arrotondare prima o dopo?

Ecco un dettaglio di `impact_index.py` che vale la pena di capire bene, perché
riguarda il risultato filologico, non solo il codice.

Prendi un intervento con F = 2, banda N `media` (0.55) e banda A `alta` (0.85):

```python
>>> i = (4 * (2 / 3) + 2 * 0.55 + 1 * 0.85) / 7
>>> i
0.6595238095238095
>>> round(i, 3)
0.66
```

La soglia fra `impact-medium` e `impact-high` è 0.66. Il valore vero è appena
**sotto** la soglia; il valore arrotondato è **esattamente** sulla soglia. Quale
classe è giusta?

- se la classe si calcola sul valore vero (0.6595…), è `impact-medium`;
- se si calcola sul valore arrotondato (0.66), è `impact-high`.

`impact_index.py` sceglie la prima strada: arrotonda I solo per **mostrarlo**, ma
decide la classe sul valore pieno. La tabella stampa quindi `0.660` accanto a
`impact-medium`, che a prima vista sembra un errore e non lo è. È anche il senso
del messaggio finale dello script (riga 163): «classe ai bordi -> il decimale
contava».

Non c'è una risposta giusta in assoluto: è una **scelta di metodo**, e quello che
conta è che sia consapevole, documentata e uguale ovunque. Nell'esercizio
`calcola_impatto` di oggi riproduci la scelta dello script, e un test controlla
proprio questo caso.

## 8. Nel tuo codice: la griglia di `impact_index.py`

Apri
[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py)
alle righe 28–45:

```python
# ---------- GRIGLIA (dichiarata una volta) ----------
F_BY_OPERATION = {"delimitazione": 1, "attenuatio": 2, "precisatio": 2,
                  "riequilibrio": 2, "declaratio": 3}
N_ANCHOR = {"critica": 0.90, "alta": 0.75, "media": 0.55, "bassa": 0.30}
A_ANCHOR = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
WF, WN, WA = 4, 2, 1; WSUM = WF + WN + WA

def n_band_of(x):   # decimale -> banda N
    return "critica" if x >= 0.85 else "alta" if x >= 0.65 else "media" if x >= 0.45 else "bassa"
def a_band_of(x):   # decimale -> banda A
    return "alta" if x >= 0.80 else "media" if x >= 0.55 else "bassa"
def impact_band(I):
    return "impact-low" if I < 0.50 else "impact-medium" if I < 0.66 else "impact-high" if I < 0.82 else "impact-critical"

def compute(F, n_band, a_band):
    Fnorm = F/3; N = N_ANCHOR[n_band]; A = A_ANCHOR[a_band]
    I = (WF*Fnorm + WN*N + WA*A)/WSUM
    return dict(F=F, Fnorm=round(Fnorm,3), N=N, A=A, I=round(I,3), impact=impact_band(I))
```

Riga per riga:

- **«dichiarata una volta»**: il commento dice la cosa più importante. Tutta la
  griglia (forza per operazione, ancore di N e A, pesi) sta in cima, in costanti.
  Il resto dello script le legge e basta;
- `F_BY_OPERATION`: un dizionario che è un vocabolario controllato con un numero
  per valore. Un'operazione che non c'è non ha F: lo script lo segnalerà con
  `F_BY_OPERATION.get(op)` che dà `None` (riga 143);
- `N_ANCHOR`, `A_ANCHOR`: da banda a valore-ancora;
- `WF, WN, WA = 4, 2, 1`: assegnazione multipla, tre nomi in una riga. Dopo il
  punto e virgola, una seconda istruzione: `WSUM`, la somma dei pesi, 7;
- le tre funzioni di banda: ciascuna in una riga sola, con l'espressione
  condizionale incatenata del paragrafo 6. Il commento dopo `#` dice che cosa
  entra e che cosa esce. Il corpo sta sulla riga dopo il `def`, senza righe
  vuote fra una funzione e l'altra: funziona, ma è uno stile compatto che le
  convenzioni di Python sconsigliano (di solito fra due funzioni si lasciano due
  righe vuote);
- `compute`: tre assegnazioni separate da punti e virgola nella prima riga, la
  formula nella seconda. Se lanci ruff su questo file, i punti e virgola
  vengono segnalati come `E702` (più istruzioni su una riga) e il nome `I` come
  `E741` (nome ambiguo: una I maiuscola si confonde con una l minuscola e con
  l'1). `N_ANCHOR[n_band]` usa le parentesi quadre: se la banda
  non esiste, `KeyError`, ed è giusto così, perché una banda sconosciuta è un
  errore nei dati;
- l'ultima riga restituisce un dizionario costruito con `dict(F=F, ...)`: è un
  altro modo di scrivere `{"F": F, "Fnorm": ..., ...}`, con gli argomenti per
  nome che diventano le chiavi. Nota `I=round(I,3)` (il valore mostrato) accanto
  a `impact=impact_band(I)` (la classe, sul valore pieno): è il caso al bordo
  del paragrafo 7, in una riga.

La tua versione negli esercizi è la stessa griglia con nomi italiani, le bande
riscritte con `if`/`elif`, la media pesata in una funzione a sé, e una tupla al
posto del dizionario finale.

## 9. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`. In cima alla sezione trovi le costanti
`F_PER_OPERAZIONE`, `N_ANCORA`, `A_ANCORA` e `PESI`.

```bash
pytest moduli/01-fondamenti -k g4
```

### Esercizio 1 · `banda_n`

Da un decimale alla banda N, con `if`/`elif`/`else`. Le soglie sono quelle di
`n_band_of`: da 0.85 in su `"critica"`, da 0.65 `"alta"`, da 0.45 `"media"`,
sotto `"bassa"`.

<details>
<summary>Suggerimento</summary>

È la riscrittura del paragrafo 6: prova prima a scriverla da solo guardando solo
la riga di `n_band_of`.
</details>

### Esercizio 2 · `banda_impatto`

Da I alla classe: sotto 0.50 `"impact-low"`, sotto 0.66 `"impact-medium"`, sotto
0.82 `"impact-high"`, altrimenti `"impact-critical"`. Attenzione al verso dei
confronti: qui è «minore di», non «maggiore o uguale».

<details>
<summary>Suggerimento</summary>

```python
    if i < 0.50:
        return "impact-low"
    elif ___:
        ...
```

Il test controlla anche i valori esattamente sulle soglie: 0.50 deve dare
`impact-medium`, 0.66 `impact-high`, 0.82 `impact-critical`.
</details>

### Esercizio 3 · `media_pesata`

Somma dei prodotti valore per peso, divisa per la somma dei pesi; i pesi
predefiniti sono `PESI`, cioè `(4, 2, 1)`. Il primo peso va con il primo valore,
il secondo con il secondo, e così via: ti serve `range(len(valori))`, come
nell'esempio dei passi fra le ancore di martedì. Non arrotondare.

<details>
<summary>Suggerimento 1</summary>

È lo schema «contare o sommare» di martedì: un totale che parte da 0 e cresce a
ogni giro. A ogni giro aggiungi `pesi[posizione] * valori[posizione]`.
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    totale = 0
    for posizione in range(len(valori)):
        totale = totale + pesi[posizione] * valori[posizione]
    return totale / sum(pesi)
```
</details>

### Esercizio 4 · `calcola_impatto`

Restituisce la coppia (I arrotondato a 3 decimali, classe). Componi le funzioni
che hai: `media_pesata` dei tre valori `f / 3`, l'ancora di N, l'ancora di A;
poi `round` per il primo elemento e `banda_impatto` per il secondo, **sul valore
non arrotondato** (paragrafo 7).

<details>
<summary>Suggerimento</summary>

È la funzione del paragrafo 5. Le doppie parentesi in
`media_pesata((f / 3, ...))` servono perché l'argomento è **una** tupla di tre
valori.
</details>

Se il test `test_g4_calcola_impatto_al_bordo` fallisce con
`assert (0.66, 'impact-high') == (0.66, 'impact-medium')`, hai calcolato la classe
sul valore arrotondato.

## 10. Verifica e diario

1. Con `def f(valori, pesi=(4, 2, 1))`, quali di queste chiamate funzionano?
   `f((1, 2, 3))`, `f(pesi=(1, 1))`, `f((1, 2), pesi=(1, 1))`.
2. Una funzione stampa il risultato con `print` ma non ha `return`. Che cosa
   riceve chi la chiama?
3. Riscrivi con `if`/`else`: `return "OK" if ok else "DIVERGE"`.
4. Perché `impact_index.py` mostra `0.660` accanto a `impact-medium`, se la
   soglia di `impact-high` è 0.66?

<details>
<summary>Risposte</summary>

1. La prima e la terza. La seconda no: manca `valori`, che è obbligatorio.
2. `None`.
3. ```python
   if ok:
       return "OK"
   else:
       return "DIVERGE"
   ```
4. Perché il valore vero è 0.6595…, sotto la soglia: la classe si decide sul valore pieno, e l'arrotondamento a tre decimali serve solo a mostrarlo.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 2 · G4».
