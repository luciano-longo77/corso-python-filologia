# Settimana 10 · Giorno 4 · numpy: calcolare su tutti i valori insieme

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- installare numpy e creare un **array**, leggendone forma (`shape`) e tipo (`dtype`);
- fare un calcolo su migliaia di valori in una riga, senza ciclo `for` (operazioni **vettoriali**);
- prendere righe, colonne e rettangoli di un array 2D con le fette, come `m[:, :20]`;
- usare le **maschere booleane** per contare, selezionare e controllare (`.sum()`, `.any()`, `.all()`);
- produrre numeri casuali **ripetibili** con `np.random.default_rng(seme)`;
- leggere i test di `manink` che usano tutto questo.

---

## 1. Perché numpy

Una fotografia di una carta del Castello, a 3000 pixel di lato, è fatta di 3000 × 3000 × 3 =
27 milioni di numeri (rosso, verde e blu per ogni pixel). Con le liste di Python e un ciclo
`for` per ogni pixel, `manink` impiegherebbe minuti per ogni passaggio. **numpy** è la libreria
che rende Python adatto al calcolo: tiene i numeri in un blocco compatto di memoria, tutti
dello stesso tipo, e fa le operazioni **su tutti insieme**, con codice scritto in C che gira
decine o centinaia di volte più veloce di un ciclo Python.

Ma numpy non serve solo per le immagini. Anche l'indice d'impatto di ieri, calcolato su 944 seg,
si scrive in numpy in una riga. È da lì che partiamo.

### Installarlo

numpy **non** fa parte della libreria standard e non è in `requirements.txt` del corso
(serve solo a questa settimana facoltativa). Con l'ambiente attivo, `(.venv)` all'inizio della
riga, sia su Mac sia su Windows:

```bash
pip install numpy
```

Poi verifica:

```bash
python3 -c "import numpy; print(numpy.__version__)"
```

(Su Windows `python` invece di `python3`.) Se i test di oggi risultano tutti `skipped`
(saltati), numpy non è installato nell'ambiente che stai usando: il file dei test chiede
`pytest.importorskip("numpy")`, che salta il test invece di farlo fallire.

Per convenzione, ovunque, numpy si importa con il nome corto `np`:

```python
>>> import numpy as np
```

> **Una nota sulle versioni.** Gli esempi sono stati provati con numpy 2. Con numpy 1 alcuni
> risultati si stampano in modo un po' diverso: dove qui vedi `np.int64(6)` o `np.float64(0.5)`,
> numpy 1 scrive semplicemente `6` o `0.5`. Il valore è lo stesso. Per questo, negli esempi,
> spesso converto il risultato con `int(...)`, `float(...)` o `.tolist()`.

## 2. L'array: forma e tipo

Un **array** si crea da una lista:

```python
>>> f = np.array([1, 3, 2, 1])
>>> f
array([1, 3, 2, 1])
>>> f.shape
(4,)
>>> f.dtype
dtype('int64')
>>> len(f)
4
```

Due attributi da guardare **sempre** quando un array ti sorprende:

- `shape` (forma) è una tupla con la lunghezza di ogni dimensione. `(4,)` vuol dire «una
  dimensione, di 4 elementi». La virgola c'è perché è una tupla di un solo elemento;
- `dtype` (*data type*, tipo dei dati) dice che tipo di numeri contiene. Tutti gli elementi di
  un array hanno lo **stesso** tipo: è la differenza fondamentale rispetto a una lista.

Da una lista di liste nasce un array a **due** dimensioni, cioè una tabella:

```python
>>> m = np.array([[0, 0, 1], [0, 1, 1]])
>>> m
array([[0, 0, 1],
       [0, 1, 1]])
>>> m.shape
(2, 3)
>>> m.ndim
2
```

Forma `(2, 3)`: 2 righe, 3 colonne. **Prima le righe, poi le colonne**: è l'ordine di numpy
per tutto, comprese le immagini, che hanno forma `(altezza, larghezza)` o, a colori,
`(altezza, larghezza, 3)`. `ndim` è il numero di dimensioni.

Array già pieni si creano senza scrivere i valori:

```python
>>> np.zeros(3)
array([0., 0., 0.])
>>> np.zeros((2, 4), dtype=bool)
array([[False, False, False, False],
       [False, False, False, False]])
>>> np.full((2, 2), 7)
array([[7, 7],
       [7, 7]])
>>> np.arange(5)
array([0, 1, 2, 3, 4])
```

`np.zeros` riempie di zeri (in virgola mobile, se non dici altro: `0.` è uno zero decimale);
la forma si passa come tupla. `np.full` riempie con il valore che scegli. `np.arange(n)` è il
`range` di numpy.

### I tipi che incontrerai

| `dtype` | Che cosa contiene | Dove lo trovi |
|---|---|---|
| `int64` | interi | conteggi, etichette dei gruppi |
| `float64` | decimali | indici, distanze, immagini normalizzate fra 0 e 1 |
| `float32` | decimali, metà memoria | le immagini in `manink` |
| `bool` | `True`/`False` | maschere: dov'è l'inchiostro, dov'è il foglio |
| `uint8` | interi da 0 a 255 | le immagini come escono dal file |

Il tipo si cambia con `astype`, che restituisce un array nuovo:

```python
>>> pixel = np.array([0, 128, 255], dtype=np.uint8)
>>> pixel.astype(float) / 255
array([0.        , 0.50196078, 1.        ])
```

> **La trappola di `uint8`.** Un `uint8` va solo da 0 a 255. Se sommi due pixel chiari, il
> risultato **ricomincia da zero** invece di crescere, senza nessun errore:
>
> ```python
> >>> np.array([200], dtype=np.uint8) + np.array([100], dtype=np.uint8)
> array([44], dtype=uint8)
> ```
>
> 200 + 100 = 300, ma 300 − 256 = 44. Per questo `manink` converte subito le immagini in
> decimali (`.astype(np.float32) / 255`) prima di fare qualsiasi calcolo. È la prima cosa da
> controllare quando un'immagine elaborata ha colori assurdi.

## 3. Operazioni vettoriali: niente cicli

Ecco il punto. Con un array, un'operazione aritmetica si applica a **ogni elemento**:

```python
>>> f = np.array([1, 3, 2])
>>> f / 3
array([0.33333333, 1.        , 0.66666667])
>>> f * 4
array([ 4, 12,  8])
```

E fra due array della stessa forma, elemento per elemento:

```python
>>> n = np.array([0.30, 0.75, 0.90])
>>> a = np.array([0.40, 0.85, 0.85])
>>> n + a
array([0.7 , 1.6 , 1.75])
```

L'indice d'impatto per tre seg in una riga:

```python
>>> i = (4 * f / 3 + 2 * n + a) / 7
>>> np.round(i, 3)
array([0.333, 0.907, 0.76 ])
```

È **la stessa formula** che hai scritto ieri per un seg alla volta; numpy la applica a tutti.
Con 944 seg o con 27 milioni di pixel la riga resta la stessa. `np.round` arrotonda ogni
elemento (il `round` di Python non funziona su un array intero).

Attenzione: con le **liste** gli stessi segni fanno altre cose.

```python
>>> [1, 3, 2] * 2
[1, 3, 2, 1, 3, 2]
>>> [0.3, 0.75] + [0.4, 0.85]
[0.3, 0.75, 0.4, 0.85]
```

Su una lista, `* 2` ripete e `+` attacca. Se un calcolo «vettoriale» ti dà una lista lunga il
doppio, stai lavorando con liste e non con array: manca un `np.array(...)`.

Gli array hanno anche i loro metodi di **riepilogo**:

```python
>>> float(i.max())
0.9071428571428571
>>> float(i.mean())
0.6666666666666666
>>> int(f.sum())
6
```

(`mean` è la media. Senza `float(...)` vedresti `np.float64(0.9071428571428571)` con numpy 2.)

**Prova tu.** Crea `x = np.arange(10)` e calcola `x * x`, `x.sum()`, `x / x.max()`.

## 4. Indici e fette in due dimensioni

Su un array 2D l'indice ha due posizioni, separate da una virgola: `[riga, colonna]`.

```python
>>> m = np.arange(12).reshape(3, 4)
>>> m
array([[ 0,  1,  2,  3],
       [ 4,  5,  6,  7],
       [ 8,  9, 10, 11]])
>>> int(m[1, 2])
6
```

(`reshape(3, 4)` rimodella i 12 numeri in 3 righe da 4: comodo per fare esempi.)

Ogni posizione accetta una **fetta**, con le stesse regole delle stringhe (settimana 2):

```python
>>> m[0]
array([0, 1, 2, 3])
>>> m[:, 0]
array([0, 4, 8])
>>> m[:, :2]
array([[0, 1],
       [4, 5],
       [8, 9]])
>>> m[-1:]
array([[ 8,  9, 10, 11]])
>>> m[:, -1:].shape
(3, 1)
```

Si leggono così:

- `m[0]`: la prima riga;
- `m[:, 0]`: `:` da solo vuol dire «tutte»; quindi tutte le righe, colonna 0: la prima colonna;
- `m[:, :2]`: tutte le righe, colonne dalla 0 alla 1: la **striscia di sinistra** larga 2;
- `m[-1:]`: dall'ultima riga fino alla fine: la **striscia in basso**, alta 1;
- `m[:, -1:]`: la striscia di destra, larga 1. Forma `(3, 1)`: tre righe, una colonna.

Adesso `m[:, :20]` nei test di `manink` non ha più segreti: **le prime 20 colonne di tutte le
righe**, cioè la striscia di 20 pixel lungo il bordo sinistro dell'immagine.

Le fette servono anche per **scrivere**: si assegna un valore a un rettangolo intero.

```python
>>> foglio = np.zeros((4, 6), dtype=int)
>>> foglio[1:3, 2:5] = 1
>>> foglio
array([[0, 0, 0, 0, 0, 0],
       [0, 0, 1, 1, 1, 0],
       [0, 0, 1, 1, 1, 0],
       [0, 0, 0, 0, 0, 0]])
```

Righe 1 e 2, colonne da 2 a 4: un rettangolo di uni. È così che i test di `manink` (e i tuoi)
disegnano pagine sintetiche.

## 5. Le maschere booleane

Un confronto fra un array e un numero produce un array di `True`/`False`, uno per elemento.
Si chiama **maschera**:

```python
>>> i = np.array([0.333, 0.563, 0.907, 0.635, 0.76])
>>> i < 0.50
array([ True, False, False, False, False])
>>> i >= 0.82
array([False, False,  True, False, False])
```

Con una maschera si fanno tre cose.

**Contare.** In un calcolo, `True` vale 1 e `False` vale 0. Quindi la somma di una maschera è
il numero dei `True`:

```python
>>> int((i < 0.50).sum())
1
>>> int((i >= 0.50).sum())
4
```

**Selezionare.** Una maschera messa fra parentesi quadre tiene solo gli elementi dove è `True`:

```python
>>> i[i >= 0.60]
array([0.907, 0.635, 0.76 ])
```

**Combinare.** Due condizioni si uniscono con `&` («e»), `|` («o»), e si rovesciano con `~`
(«non»). Ogni condizione va **fra parentesi**:

```python
>>> medium = (i >= 0.50) & (i < 0.66)
>>> medium
array([False,  True, False,  True, False])
>>> int(medium.sum())
2
>>> int((~medium).sum())
3
```

> **Due errori tipici.** Primo: senza parentesi, `i >= 0.50 & i < 0.66` viene letto in un
> ordine diverso da quello che intendi (Python calcola prima `0.50 & i`) e dà un errore che
> comincia con `TypeError: ufunc 'bitwise_and' not supported`. Se lo vedi, mancano le parentesi. Secondo: con un array **non** si usano
> `and`, `or`, `not`:
>
> ```python
> >>> (i >= 0.50) and (i < 0.66)
> Traceback (most recent call last):
>   ...
> ValueError: The truth value of an array with more than one element is ambiguous. Use a.any() or a.all()
> ```
>
> Python chiede «è vero?» all'array intero, e numpy risponde che non può saperlo: alcuni
> elementi sono veri, altri no. Il messaggio suggerisce le due domande giuste.

### `any` e `all`

Le due domande suggerite dall'errore sono proprio quelle che servono nei controlli:

```python
>>> bool((i > 0.9).any())
True
>>> bool((i > 0.3).all())
True
>>> bool((i > 0.5).all())
False
```

- `.any()`: c'è **almeno un** `True`?
- `.all()`: sono **tutti** `True`?

Su una maschera 2D funzionano allo stesso modo, sull'array intero o su una sua fetta:

```python
>>> bool(foglio[:, :2].any())
False
>>> bool(foglio[1:3, 2:5].all())
True
```

La striscia di sinistra larga 2 è vuota; il rettangolo disegnato è tutto pieno.

## 6. Numeri casuali ripetibili

`manink` usa il caso in vari punti: per estrarre un **campione** di pixel quando sono troppi
(non serve guardarne 27 milioni per capire di che colore è un inchiostro), per generare
pagine sintetiche nei test. Ma un risultato scientifico deve essere **ripetibile**: lanciando
due volte l'analisi sulla stessa carta si deve ottenere lo stesso risultato.

La soluzione è il **seme** (*seed*): un numero da cui il generatore di numeri casuali parte.
Stesso seme, stessa sequenza di numeri, ogni volta, su ogni computer.

```python
>>> rng = np.random.default_rng(42)
>>> a = rng.integers(0, 100, 5)
>>> rng = np.random.default_rng(42)
>>> b = rng.integers(0, 100, 5)
>>> bool((a == b).all())
True
```

`np.random.default_rng(seme)` crea un **generatore** (in gergo *rng*, *random number
generator*). I suoi metodi principali:

- `rng.integers(basso, alto, quanti)`: interi da `basso` incluso ad `alto` escluso;
- `rng.normal(media, dispersione, forma)`: decimali distribuiti intorno a una media, come il
  rumore della carta nei test;
- `rng.choice(n, k, replace=False)`: `k` numeri **distinti** fra 0 e n−1, cioè un campione
  senza ripetizioni. `replace=False` vuol dire «senza rimettere nell'urna».

```python
>>> rng = np.random.default_rng(0)
>>> scelti = rng.choice(10, 4, replace=False)
>>> len(set(scelti.tolist()))
4
>>> np.sort(np.array([7, 2, 9]))
array([2, 7, 9])
```

`np.sort` restituisce una copia ordinata dell'array. `.tolist()` trasforma un array in una
lista Python, utile per confrontarlo o stamparlo.

> **Attenzione:** il generatore va avanti a ogni chiamata. Se chiami `rng.integers` due volte
> sullo stesso `rng`, ottieni due sequenze diverse; è ricreando il generatore con lo stesso
> seme che si torna all'inizio. Per questo, nelle funzioni di `manink`, il generatore si crea
> **dentro** la funzione, dal seme ricevuto come parametro.

Vedrai anche, in codice più vecchio, `np.random.seed(0)` seguito da `np.random.rand(...)`: è
l'interfaccia precedente, con un unico generatore condiviso da tutto il programma. Funziona,
ma una funzione può cambiare di nascosto i numeri di un'altra. `default_rng` è il modo
raccomandato oggi.

## 7. Nel tuo codice

### Il test del foglio

In [tests/test_foglio.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_foglio.py)
(righe 15–19):

```python
def test_foglio_su_cartella():
    img, vero = S.su_cartella(S.pagina([("A", S.BRUNO)] * 12, seme=3))
    m, box = foglio.rileva(img.astype(np.float32) / 255)
    assert box is not None and _iou(box, vero) > 0.9
    assert not m[:, :20].any()                       # la striscia di carta al bordo resta fuori
```

- `S.pagina(...)` disegna una pagina sintetica con 12 righe della mano A in inchiostro bruno,
  con seme 3: sempre la stessa pagina. `S.su_cartella` la appoggia su una cartella di cartone
  e aggiunge, sul bordo sinistro, una striscia di un'altra carta;
- `img.astype(np.float32) / 255`: l'immagine passa da `uint8` (0–255) a decimali fra 0 e 1,
  come al paragrafo 2;
- `foglio.rileva` restituisce `m`, una maschera booleana grande come l'immagine (`True` dove
  c'è il foglio), e il riquadro del foglio;
- `assert not m[:, :20].any()`: nella striscia delle prime 20 colonne **non** deve esserci
  nessun `True`. In parole: la carta estranea sul bordo non è stata scambiata per il foglio.

Il test accanto (righe 22–25) chiede il contrario con `m.all()`: in una scansione a piena
pagina la maschera deve essere **tutta** vera.

### La carta sintetica

In [tests/sintetico.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/sintetico.py)
(righe 23–28):

```python
def carta(h=1400, w=1100, seme=0):
    rng = np.random.default_rng(seme)
    base = np.array([228, 214, 180], np.float32)              # carta ingiallita
    gy = np.linspace(1.0, 0.85, h)[:, None, None]             # luce non uniforme
    gx = np.linspace(0.92, 1.0, w)[None, :, None]
    return base * gy * gx + rng.normal(0, 4, (h, w, 3))
```

- il generatore nasce dal seme: la stessa carta a ogni test;
- `base` è un colore RGB (un array di 3 numeri): un giallino;
- `np.linspace(1.0, 0.85, h)` produce `h` numeri equidistanti da 1.0 a 0.85: la luce che cala
  dall'alto in basso. `[:, None, None]` gli dà la forma `(h, 1, 1)`, cioè «una colonna»;
  `gx` ha forma `(1, w, 1)`, «una riga»;
- `base * gy * gx` moltiplica array di forme diverse: numpy li **allarga** automaticamente
  (si chiama *broadcasting*) fino alla forma comune `(h, w, 3)`. Non serve capirlo a fondo
  oggi: basta sapere che il risultato è un'immagine intera in cui ogni pixel ha il colore base
  scurito secondo la sua riga e la sua colonna;
- `rng.normal(0, 4, (h, w, 3))` aggiunge un rumore leggero, diverso pixel per pixel ma uguale
  a ogni esecuzione.

### Il campione di pixel

In [inchiostri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/inchiostri.py)
(righe 136–137), all'inizio di `raggruppa`:

```python
    rng = np.random.default_rng(seme)
    X = F if len(F) <= campione else F[rng.choice(len(F), campione, replace=False)]
```

Se i pixel sono al massimo `campione` (40000 di default) si usano tutti; altrimenti se ne
sceglie un campione casuale ripetibile. `F[indici]` con un array di indici fra quadre
seleziona quelle righe: è come la selezione con una maschera, ma per posizione. Il tuo
esercizio `campione` è questa riga.

## 8. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`. In cima al file c'è:

```python
try:
    import numpy as np
except ImportError:  # numpy serve solo ai giorni 4 e 5
    np = None
```

È il `try`/`except` della settimana 6: se numpy manca, il file si carica lo stesso (e i giorni
1–3 funzionano); `np` vale `None` e i test di oggi vengono saltati.

```bash
pytest moduli/09-calcolo-e-immagini -k g4
```

### Esercizio 1 · `impatto_vettoriale`

La formula del paragrafo 3, su tre array, arrotondata con `np.round(..., 3)`. Una riga.

<details>
<summary>Suggerimento</summary>

```python
    return np.round((4 * f / 3 + 2 * n + a) / 7, 3)
```
</details>

### Esercizio 2 · `conta_bande`

Quanti valori per banda, con le maschere del paragrafo 5. Il risultato è una lista di **int
Python**: un test controlla il tipo, quindi converti ogni somma con `int(...)`.

<details>
<summary>Suggerimento</summary>

```python
    s0, s1, s2 = soglie
    return [
        int((i < s0).sum()),
        int(((i >= s0) & (i < s1)).sum()),
        ___,
        ___,
    ]
```
</details>

### Esercizio 3 · `bordi_vuoti`

`True` se nessuno dei quattro bordi, larghi `larghezza`, contiene un `True`. Le quattro strisce
sono `m[:k]` (in alto), `m[-k:]` (in basso), `m[:, :k]` (a sinistra), `m[:, -k:]` (a destra).

<details>
<summary>Suggerimento</summary>

Chiedi `.any()` a ciascuna striscia, uniscile con `or` (qui sì: `.any()` restituisce un solo
valore vero o falso, non un array) e rovescia tutto con `not`:

```python
    k = larghezza
    return not (m[:k].any() or m[-k:].any() or ___ or ___)
```
</details>

### Esercizio 4 · `campione`

`k` indici distinti fra 0 e n−1, ripetibili con il seme, in ordine crescente. Se `k >= n`,
tutti gli indici (`np.arange(n)`).

<details>
<summary>Suggerimento</summary>

```python
    if k >= n:
        return np.arange(n)
    rng = np.random.default_rng(seme)
    return np.sort(rng.choice(___, ___, replace=False))
```
</details>

## 9. Verifica e diario

1. Che forma ha un'immagine a colori larga 1100 pixel e alta 1400?
2. Che differenza c'è fra `[1, 2] * 2` e `np.array([1, 2]) * 2`?
3. Che cosa vuol dire `assert not m[:, :20].any()`?
4. Perché si passa un seme a `default_rng`?

<details>
<summary>Risposte</summary>

1. `(1400, 1100, 3)`: prima l'altezza (le righe), poi la larghezza (le colonne), poi i tre canali.
2. La lista si ripete: `[1, 2, 1, 2]`. L'array si moltiplica elemento per elemento: `array([2, 4])`.
3. Che nelle prime 20 colonne della maschera, in tutte le righe, non c'è nessun `True`: la
   striscia di sinistra è vuota.
4. Perché i risultati siano ripetibili: con lo stesso seme il generatore produce sempre la
   stessa sequenza, quindi la stessa analisi dà lo stesso risultato.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 10 · G4».
