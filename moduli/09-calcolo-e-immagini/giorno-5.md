# Settimana 10 · Giorno 5 · Immagini e raggruppamenti: leggere `manink`

**Tempo:** circa un'ora: 30 minuti di lettura guidata, 25 di esercizi e mini-progetto, 5 per il diario.

**Alla fine di oggi saprai:**
- che un'immagine è un array di forma `(altezza, larghezza, 3)` e come si leggono i suoi pixel e i suoi canali;
- passare dal colore al grigio e dal grigio a una **maschera dell'inchiostro** (binarizzazione);
- estrarre i colori dei soli pixel d'inchiostro con una maschera;
- che cos'è un **clustering** e come funziona il passo base: assegnare ogni punto al centro più vicino;
- leggere, almeno nelle grandi linee, `binarizza.py`, `inchiostri.py` e `mani.py` di `manink`.

Oggi si legge più di quanto si scriva. `manink` usa OpenCV, scikit-image e scikit-learn, che
qui non installiamo: l'obiettivo non è riscriverlo, ma capire **che cosa fa con i numeri**,
abbastanza da sapere dove guardare quando un risultato non ti convince.

---

## 1. Un'immagine è un array

Per numpy una fotografia a colori è un array a **tre** dimensioni: righe, colonne, canali.
Costruiamone una piccolissima, una «carta» 4 × 6 di colore giallino con un tratto bruno:

```python
>>> import numpy as np
>>> img = np.full((4, 6, 3), (228, 214, 180), dtype=np.uint8)
>>> img[1:3, 1:5] = (78, 52, 30)
>>> img.shape
(4, 6, 3)
>>> img.dtype
dtype('uint8')
```

- `np.full((4, 6, 3), (228, 214, 180), ...)` riempie ogni pixel con quel colore RGB: numpy
  ripete la terna su tutte le 4 × 6 posizioni;
- `img[1:3, 1:5] = (78, 52, 30)`: righe 1–2, colonne 1–4 diventano brune. È il rettangolo di
  ieri, con un colore al posto di un numero;
- `uint8`: ogni canale va da 0 a 255, come nei file PNG e JPEG.

Un pixel si legge con `[riga, colonna]` e restituisce i suoi tre canali:

```python
>>> img[0, 0].tolist()
[228, 214, 180]
>>> img[1, 2].tolist()
[78, 52, 30]
```

Attenzione all'ordine: **prima la riga (la y), poi la colonna (la x)**. In molti programmi di
grafica e in OpenCV le coordinate si scrivono invece (x, y). È una fonte classica di errori:
un riquadro `(x0, y0, x1, y1)` come quelli di `manink` si ritaglia con `img[y0:y1, x0:x1]`.

Un **canale** intero si prende con un indice sull'ultima dimensione:

```python
>>> rosso = img[..., 0]
>>> rosso.shape
(4, 6)
>>> rosso
array([[228, 228, 228, 228, 228, 228],
       [228,  78,  78,  78,  78, 228],
       [228,  78,  78,  78,  78, 228],
       [228, 228, 228, 228, 228, 228]], dtype=uint8)
```

I tre puntini `...` vogliono dire «tutte le dimensioni prima»: `img[..., 0]` è lo stesso di
`img[:, :, 0]`, ma funziona anche se le dimensioni sono quattro. Il risultato è
un'immagine in bianco e nero del solo canale rosso.

### Come `manink` legge un file

In [immagine.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/immagine.py)
(righe 38–39 e 89):

```python
    dati = np.fromfile(percorso, dtype=np.uint8)          # gestisce anche percorsi non ASCII
    img = cv2.imdecode(dati, cv2.IMREAD_COLOR if colore else cv2.IMREAD_GRAYSCALE)
    ...
    rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
```

- `np.fromfile` legge i byte del file in un array di `uint8`: sono ancora i byte compressi del
  JPEG, non i pixel. Il commento spiega perché non si usa la funzione di lettura diretta di
  OpenCV: con percorsi che contengono lettere accentate (la settimana 3!), su Windows, fallisce;
- `cv2.imdecode` decomprime e restituisce l'array dei pixel;
- OpenCV, per ragioni storiche, mette i canali in ordine **BGR** (blu, verde, rosso).
  `cvtColor(..., COLOR_BGR2RGB)` li rimette in ordine RGB;
- `.astype(np.float32) / 255`: da 0–255 a 0–1, lontano dalla trappola di `uint8` di ieri.

Da qui in poi, per `manink` un'immagine è un array di decimali fra 0 e 1.

## 2. Dal colore al grigio

Per decidere dov'è l'inchiostro basta, in prima battuta, la **luminosità**: l'inchiostro è più
scuro della carta. La luminosità si ottiene da R, G, B con una media **pesata**:

grigio = 0.299 · R + 0.587 · G + 0.114 · B

Il verde pesa di più perché l'occhio umano è più sensibile al verde; il blu pesa poco. Sono i
pesi standard della televisione, e quelli che usa `cv2.cvtColor(..., COLOR_RGB2GRAY)` nella
funzione `_grigio` di `binarizza.py`. In numpy, con le operazioni vettoriali di ieri:

```python
>>> x = img.astype(np.float64) / 255
>>> grigio = 0.299 * x[..., 0] + 0.587 * x[..., 1] + 0.114 * x[..., 2]
>>> grigio.shape
(4, 6)
>>> np.round(grigio, 2)
array([[0.84, 0.84, 0.84, 0.84, 0.84, 0.84],
       [0.84, 0.22, 0.22, 0.22, 0.22, 0.84],
       [0.84, 0.22, 0.22, 0.22, 0.22, 0.84],
       [0.84, 0.84, 0.84, 0.84, 0.84, 0.84]])
```

La forma passa da `(4, 6, 3)` a `(4, 6)`: tre canali diventano uno. La carta vale circa 0.84,
il tratto circa 0.22.

## 3. Dal grigio alla maschera: binarizzare

**Binarizzare** vuol dire decidere, per ogni pixel, sì o no: inchiostro o carta. Il modo più
semplice è una **soglia** globale:

```python
>>> m = grigio < 0.5
>>> m.astype(int)
array([[0, 0, 0, 0, 0, 0],
       [0, 1, 1, 1, 1, 0],
       [0, 1, 1, 1, 1, 0],
       [0, 0, 0, 0, 0, 0]])
>>> int(m.sum())
8
>>> float(m.mean())
0.3333333333333333
```

`m.astype(int)` serve solo a stamparla in modo leggibile, con 0 e 1. `m.sum()` è il numero di
pixel d'inchiostro; `m.mean()`, la media di una maschera, è la **quota** di pixel d'inchiostro
sul totale: qui un terzo.

Su una carta vera la soglia unica non basta. Ricordi la carta sintetica di ieri, con la luce
che cala dall'alto in basso? In basso la carta è più scura, e una soglia fissa la scambierebbe
per inchiostro; in alto un inchiostro sbiadito sembrerebbe carta. Servono **soglie
adattive**: per ogni pixel, una soglia calcolata sui pixel *intorno*.

### Lettura guidata: `binarizza.py`

In [binarizza.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/binarizza.py)
(righe 30–48):

```python
def maschera(norm_rgb: np.ndarray, metodo: str = "sauvola", finestra: int = 0, k: float = 0.2) -> np.ndarray:
    g = _grigio(norm_rgb)
    h, w = g.shape
    if not finestra:
        finestra = max(25, (min(h, w) // 30) | 1)
    if metodo == "sauvola":
        m = g < threshold_sauvola(g, window_size=finestra, k=k)
    elif metodo == "otsu":
        m = g < threshold_otsu(g)
    elif metodo in ("wolf", "nick", "su"):
        m = _doxa((g * 255).astype(np.uint8), metodo, finestra, k)
    else:
        raise ValueError(f"Metodo di binarizzazione sconosciuto: {metodo}")
    m &= g < 0.85                                   # mai la carta chiara, qualunque cosa dica la soglia
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    tieni = np.zeros(n, bool)
    tieni[1:] = st[1:, cv2.CC_STAT_AREA] >= max(4, int(h * w * 2e-6))
    return tieni[lab]
```

Riga per riga, con quello che sai:

- `norm_rgb` è l'immagine già **normalizzata** rispetto alla carta (in `immagine.py`, la
  funzione `normalizza` divide ogni pixel per il colore stimato della carta intorno a lui: così
  la carta vale circa 1 ovunque, anche dove la luce è più debole);
- `h, w = g.shape`: altezza e larghezza dell'immagine in grigio;
- la **finestra** è il lato del quadrato di pixel su cui si calcola la soglia locale: se non
  la dai, è 1/30 del lato corto, almeno 25. `| 1` rende il numero dispari (una finestra ha
  bisogno di un pixel centrale): è un trucco sui bit, non ti serve altro;
- tre famiglie di metodi: `sauvola` (adattivo, il predefinito), `otsu` (una soglia unica
  scelta automaticamente guardando l'istogramma dei grigi), e tre metodi di una libreria
  facoltativa. In tutti i casi il risultato è una **maschera** `g < soglia`, come la tua;
- `else: raise ValueError(...)`: un nome di metodo sbagliato ferma il programma con un
  messaggio chiaro (settimana 6), invece di produrre una maschera vuota in silenzio;
- `m &= g < 0.85`: «e inoltre» il pixel dev'essere sotto 0.85. È `m = m & (g < 0.85)`, scritto
  sul posto: qualunque cosa dica la soglia adattiva, la carta chiara non è mai inchiostro;
- `cv2.morphologyEx(..., MORPH_OPEN, ...)`: un'**apertura** morfologica cancella i puntini
  isolati più piccoli di 2 × 2 pixel (polvere, rumore della carta);
- le ultime quattro righe sono le **componenti connesse** del giorno 3, sui pixel: ogni gruppo
  di pixel d'inchiostro che si toccano riceve un numero (`lab` è un'immagine di etichette),
  `st` contiene per ciascuno l'area. `tieni` è un array di vero/falso, uno per componente:
  si tengono solo le componenti abbastanza grandi (la 0 è lo sfondo, e resta falsa);
- `tieni[lab]`: si usa l'immagine delle etichette come **indice** dell'array `tieni`. Per ogni
  pixel, numpy va a leggere `tieni` alla posizione della sua etichetta: il risultato è una
  maschera grande come l'immagine, vera solo sui pixel delle componenti tenute.

Hai riconosciuto, in un file di `manink`, il dizionario di insiemi del giorno 3 diventato una
funzione di OpenCV, e le maschere di ieri. È questa la lettura che conta: sapere che cosa
succede a ogni riga, anche se non sapresti scrivere `threshold_sauvola` da zero.

## 4. I colori dei soli pixel d'inchiostro

Con una maschera 2D si possono selezionare i pixel di un'immagine 3D: il risultato ha una riga
per ogni pixel selezionato e una colonna per canale.

```python
>>> colori = img[m]
>>> colori.shape
(8, 3)
>>> colori[0].tolist()
[78, 52, 30]
```

Da `(4, 6, 3)` a `(8, 3)`: gli otto pixel d'inchiostro, ciascuno con i suoi tre canali. È il
passaggio chiave di tutta l'analisi degli inchiostri: da qui in poi la posizione dei pixel non
conta più, conta solo il loro **colore**. Ogni pixel è un **punto** in uno spazio a tre
dimensioni (R, G, B), e la domanda diventa: questi punti formano un gruppo solo o più gruppi
distinti? Un gruppo per inchiostro.

In `manink` la riga corrispondente è `px = norm[nucleo]` in `campiona` (riga 84 di
`inchiostri.py`): `nucleo` è la maschera dei pixel **interni** ai tratti, lontani dal bordo,
dove il colore non è mescolato a quello della carta.

## 5. Raggruppare: l'idea del clustering

Un **clustering** (raggruppamento) cerca gruppi di punti vicini fra loro, **senza** sapere in
anticipo a quale gruppo appartiene ciascuno. È ciò che fai quando, guardando una carta,
distingui due inchiostri senza conoscerne la composizione: metti insieme ciò che si somiglia.

L'algoritmo più semplice, **k-means** (*k medie*), alterna due passi:

1. **assegna** ogni punto al centro più vicino;
2. **sposta** ogni centro nella media dei punti che gli sono stati assegnati;

e ripete finché i centri non si muovono più. Il passo 1 è il tuo esercizio di oggi, ed è anche
una funzione vera di `manink`. Vediamolo su punti a due dimensioni, per poterli immaginare su
un foglio:

```python
>>> punti = np.array([[1.0, 1.0], [9.0, -1.0], [4.9, 0.0], [5.1, 0.0]])
>>> centri = np.array([[0.0, 0.0], [10.0, 0.0]])
>>> punti.shape, centri.shape
((4, 2), (2, 2))
```

Quattro punti, due centri. Ci servono le distanze di **ogni** punto da **ogni** centro: una
tabella 4 × 2. Il trucco di numpy è aggiungere dimensioni con `None` perché le forme si
allarghino l'una sull'altra (il *broadcasting* di ieri):

```python
>>> differenze = punti[:, None, :] - centri[None, :, :]
>>> differenze.shape
(4, 2, 2)
```

Si legge: per ciascuno dei 4 punti, per ciascuno dei 2 centri, la differenza nelle 2
coordinate. Poi la lunghezza di ogni differenza, cioè la distanza, con `np.linalg.norm` lungo
l'ultimo asse (`axis=2`, le coordinate):

```python
>>> distanze = np.linalg.norm(differenze, axis=2)
>>> distanze.shape
(4, 2)
>>> np.round(distanze, 2)
array([[1.41, 9.06],
       [9.06, 1.41],
       [4.9 , 5.1 ],
       [5.1 , 4.9 ]])
```

Una riga per punto, una colonna per centro. Resta da scegliere, riga per riga, la colonna con
la distanza minima. `argmin` dà la **posizione** del minimo (non il minimo stesso), e con
`axis=1` lo fa riga per riga:

```python
>>> distanze.argmin(axis=1)
array([0, 1, 0, 1])
```

Il primo e il terzo punto vanno al centro 0, gli altri al centro 1. Il punto (4.9, 0) è a un
soffio dal confine: con `argmin` vince chi è più vicino, anche di poco. Ricordi i seg di
frontiera del giorno 2? È lo stesso problema: chi sta sul confine merita un controllo umano.

> **Il parametro `axis`.** Molte funzioni di numpy (`sum`, `mean`, `min`, `argmin`,
> `linalg.norm`) accettano `axis`, l'asse **lungo il quale** si calcola, che poi sparisce dalla
> forma. Su una tabella `(4, 2)`, `axis=1` lavora lungo le colonne di ogni riga e lascia 4
> risultati; `axis=0` lavora lungo le righe di ogni colonna e lascia 2 risultati. Senza `axis`,
> sull'array intero.

Il passo 2, spostare i centri, è una media con una maschera per ogni gruppo:

```python
>>> etichette = distanze.argmin(axis=1)
>>> punti[etichette == 0].mean(axis=0)
array([2.95, 0.5 ])
```

Il centro 0 si sposta nella media dei suoi due punti. Ripetendo i due passi i centri si
assestano nel mezzo dei loro gruppi.

### Le quote: `np.bincount`

Infine, la domanda del filologo: **quanta parte** del testo è in ciascun inchiostro?
`np.bincount` conta quante volte compare ogni intero 0, 1, 2…: è il `Counter` del giorno 1 per
array di etichette.

```python
>>> np.bincount(np.array([0, 0, 1, 0]))
array([3, 1])
>>> np.bincount(np.array([0, 2, 2]), minlength=4)
array([1, 0, 2, 0])
>>> np.bincount(np.array([0, 0, 1, 0])) / 4
array([0.75, 0.25])
```

`minlength` garantisce una casella anche ai gruppi vuoti in fondo: senza, un inchiostro che
in quella carta non compare sparirebbe dal risultato invece di valere 0. È proprio la riga 51
di [confronto.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/confronto.py):

```python
        q = np.bincount(et[et >= 0], minlength=len(ids)) / max(1, (et >= 0).sum())
```

`et` sono le etichette d'inchiostro di una carta, con −1 per i pixel di carta; `et[et >= 0]`
tiene solo i pixel d'inchiostro; la divisione per il loro numero dà le quote; `max(1, ...)`
evita di dividere per zero su una carta senza inchiostro.

## 6. Lettura guidata: come `manink` raggruppa inchiostri e mani

### Gli inchiostri

In [inchiostri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/inchiostri.py)
la funzione `assegna` (righe 182–189) è il tuo esercizio con una precauzione in più:

```python
def assegna(F: np.ndarray, centri: np.ndarray) -> np.ndarray:
    if len(F) == 0:
        return np.zeros(0, int)
    out = np.empty(len(F), int)
    for s in range(0, len(F), 500000):
        b = F[s:s + 500000]
        out[s:s + 500000] = np.linalg.norm(b[:, None] - centri[None], axis=2).argmin(1)
    return out
```

La riga dentro il ciclo è la tua, con `None` al posto di `:` sugli assi finali (è lo stesso).
Il ciclo a blocchi di 500000 punti esiste per la **memoria**: la tabella delle differenze ha
forma `(N, K, D)`, e con 20 milioni di pixel, 4 inchiostri e 2 coordinate sarebbero 160
milioni di numeri tutti insieme. A blocchi, la memoria resta sotto controllo.

Ma attenzione: `manink` **non** raggruppa i colori RGB. Raggruppa la **firma** dell'inchiostro
(funzione `firma`, righe 47–50): la *direzione* del colore, indipendente da quanto
inchiostro c'è sulla carta. La docstring in testa al file lo spiega con la legge di
Beer-Lambert: un tratto calcato e uno leggero dello stesso inchiostro hanno colori RGB diversi
ma la stessa firma. Raggruppare l'RGB, come fai tu oggi, separerebbe il tratto pieno dal bordo
sfumato come se fossero due inchiostri.

E il raggruppamento vero (`raggruppa`, righe 125–179) non è un k-means. La sua docstring
riassume tre passi:

1. una **miscela gaussiana** (`GaussianMixture` di scikit-learn) prova da 1 a 6 gruppi e sceglie
   il numero con un criterio statistico (il BIC);
2. poiché sulle immagini reali quel criterio sceglie quasi sempre **troppi** gruppi, i gruppi
   si **fondono** finché possibile: prima quelli con centri più vicini di 4 gradi, poi quelli
   fra cui non c'è una «valle» di densità (funzione `valle`);
3. i gruppi minuscoli (meno dello 0,2% dei pixel) si fondono nel più vicino.

La filosofia è chiara anche senza conoscere la statistica: **diffidare dei gruppi in più**.
Il test `test_valle_fra_due_inchiostri_sovrapposti` (in `tests/test_foglio.py`, righe 37–46)
la verifica con due nubi di punti casuali (seme 0) che si toccano, che devono restare due, e
una sola nube allungata, che deve restare una.

### Le mani

In [mani.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/mani.py)
(righe 55–75) il raggruppamento delle mani:

```python
def raggruppa(X: np.ndarray, numero: int = 0, k_max: int = 6, silhouette_min: float = 0.25):
    """Clustering gerarchico di Ward. Senza numero dato, k per silhouette; più di una
    mano solo se la separazione è netta (silhouette >= silhouette_min)."""
    n = len(X)
    if n < 3:
        return np.zeros(n, int), 0.0
    ...
    migliore, sil_max = np.zeros(n, int), 0.0
    for k in range(2, min(k_max, n - 1) + 1):
        lab = AgglomerativeClustering(n_clusters=k, linkage="ward").fit_predict(X)
        if np.bincount(lab).min() < 2:
            continue
        s = silhouette_score(X, lab)
        if s > sil_max:
            migliore, sil_max = lab, s
    if sil_max < silhouette_min:
        return np.zeros(n, int), float(sil_max)
    return _ordina(migliore), float(sil_max)
```

Qui i punti sono i **segmenti di scrittura** (righe o parti di riga), descritti da numeri che
misurano la forma dei tratti (inclinazioni, curvature). Le cose da notare:

- `X` ha una riga per segmento: la stessa forma `(N, D)` dei tuoi punti;
- **clustering gerarchico** (`AgglomerativeClustering`): parte da ogni segmento da solo e unisce
  passo passo i gruppi più simili. Si prova con 2, 3, … gruppi;
- `np.bincount(lab).min() < 2`: se un gruppo ha un solo segmento, quella divisione si scarta.
  Una «mano» con una riga sola non è una mano;
- la **silhouette** è un punteggio da −1 a 1 che misura quanto i gruppi sono separati: alto se
  ogni segmento è molto più vicino ai suoi compagni che agli altri;
- la regola decisiva è alla fine: se la separazione migliore resta sotto 0.25, la risposta è
  **una mano sola** (`np.zeros(n, int)`: tutti nel gruppo 0).

È una scelta di prudenza editoriale tradotta in codice: in assenza di prove forti, non si
moltiplicano le mani. Come ogni soglia, 0.25 è una scelta: e ora sapresti come farne
un'analisi di sensibilità.

## 7. Il mini-progetto: dalla pagina alle quote d'inchiostro

Il test `test_g5_dalla_pagina_agli_inchiostri` mette in fila le quattro funzioni di oggi.
Quando le hai scritte, rifallo a mano nell'interprete, con le tue funzioni. Dalla cartella
del corso:

```python
>>> import importlib.util, numpy as np
>>> spec = importlib.util.spec_from_file_location("es", "moduli/09-calcolo-e-immagini/esercizi.py")
>>> es = importlib.util.module_from_spec(spec)
>>> spec.loader.exec_module(es)
```

(Sono le stesse righe con cui il `conftest.py` alla radice del corso carica il tuo file per i
test: un modo per importare un file `.py` dato il suo percorso.) Poi una pagina sintetica con un tratto bruno e uno rosso:

```python
>>> img = np.full((40, 60, 3), (228, 214, 180), dtype=np.uint8)
>>> img[10:14, 5:45] = (78, 52, 30)
>>> img[25:27, 10:50] = (170, 40, 30)
```

e la catena:

```python
>>> m = es.binarizza(es.in_grigio(img))
>>> colori = img[m].astype(float)
>>> centri = np.array([[80.0, 50.0, 30.0], [170.0, 40.0, 30.0]])
>>> es.quote(es.assegna(colori, centri), 2)
[0.667, 0.333]
```

Due terzi dei pixel d'inchiostro sono bruni (4 righe × 40 colonne = 160 pixel), un terzo
rosso (2 × 40 = 80). Qui i centri li hai dati tu; in `manink` li trova `raggruppa`.

**Prova tu.** Aggiungi un terzo tratto nero, `img[32:34, 5:25] = (28, 26, 30)`, un terzo
centro `[28.0, 26.0, 30.0]`, e ricalcola con `k = 3`. Poi prova a togliere il centro nero
lasciandone due: dove finiscono i pixel neri? (Al centro bruno, il più vicino. Un
raggruppamento con il numero sbagliato di gruppi **non** protesta: assegna lo stesso. Per
questo `manink` dedica tanto codice a scegliere il numero.)

## 8. Gli esercizi di oggi

Sezione `G5` di `esercizi.py`.

```bash
pytest moduli/09-calcolo-e-immagini -k g5
```

### Esercizio 1 · `in_grigio`

Da `uint8` RGB a grigio fra 0 e 1, con i pesi del paragrafo 2. Converti **prima** in decimali.

<details>
<summary>Suggerimento</summary>

```python
    x = rgb.astype(np.float64) / 255
    return 0.299 * x[..., 0] + ___ * x[..., 1] + ___ * x[..., 2]
```
</details>

### Esercizio 2 · `binarizza`

Una riga: la maschera dei pixel sotto la soglia.

### Esercizio 3 · `assegna`

Il paragrafo 5: differenze con `None`, `np.linalg.norm(..., axis=2)`, `argmin(axis=1)`.

<details>
<summary>Suggerimento</summary>

```python
    distanze = np.linalg.norm(punti[:, None, :] - centri[None, :, :], axis=2)
    return distanze.argmin(axis=___)
```
</details>

### Esercizio 4 · `quote`

Quote per gruppo, come lista di float arrotondati a 3 decimali. Attenzione al caso vuoto: un
test passa un array senza etichette, e dividere per zero non va bene.

<details>
<summary>Suggerimento</summary>

```python
    if len(etichette) == 0:
        return [0.0] * k
    conti = np.bincount(etichette, minlength=k)
    return [round(float(c) / len(etichette), 3) for c in conti]
```

`[0.0] * k` è la ripetizione delle liste del paragrafo 3 di ieri, usata qui apposta: una lista
di `k` zeri.
</details>

## 9. Ripasso della settimana

Prima di chiudere, rileggi questo elenco: per ogni voce dovresti saper dire dove l'hai
incontrata nel tuo codice.

| Strumento | Che cosa fa | Dove |
|---|---|---|
| `Counter` | conta; chiave assente = 0; `most_common` | `conteggi_guard.py`, `rapporto.py`, `sensitivity.py` |
| `defaultdict(list/set/int/Counter)` | raggruppa senza controllare se la chiave c'è | `delta_cohesion.py`, `rapporto.py`, `confronto.py` |
| parametri con valori predefiniti | ricalcolare una misura sotto scenari diversi | `sensitivity.py` |
| `zip`, `min`, `max`, `abs` | confronti in parallelo, distanze, limiti | `sensitivity.py` |
| dizionario di insiemi | un grafo: nodi e vicini | la rete delle catene |
| `while` + `pop` + `extend` | esplorare una componente connessa | (estensione di `delta_cohesion.py`) |
| array, `shape`, `dtype`, `astype` | numeri compatti e dello stesso tipo | tutto `manink` |
| maschere, `&`, `.sum()`, `.any()`, `.all()` | contare, selezionare, controllare | i test di `manink`, `binarizza.py` |
| `default_rng(seme)` | caso ripetibile | `sintetico.py`, `inchiostri.py`, `mani.py` |
| `argmin(axis=1)`, `bincount` | assegnare al più vicino, contare per gruppo | `inchiostri.py`, `confronto.py` |

L'idea che attraversa tutta la settimana è una sola: **ogni numero che i tuoi strumenti
producono dipende da scelte** (pesi, soglie, il numero dei gruppi, il valore di silhouette).
Ora sai trovarle nel codice, ricalcolare il risultato cambiandole, e scrivere un test che
dica che cosa ti aspetti.

### Prima di chiudere

Lancia tutti i test del modulo:

```bash
pytest moduli/09-calcolo-e-immagini
```

Se numpy non è installato vedrai i giorni 4 e 5 come `skipped`: installalo con
`pip install numpy` e rilancia.

## 10. Verifica e diario

1. Che forma ha `img[m]` se `img` ha forma `(40, 60, 3)` e la maschera `m` contiene 240 `True`?
2. Perché `binarizza.py` usa una soglia adattiva invece di una soglia unica?
3. In `assegna`, che cosa restituirebbe `distanze.min(axis=1)` invece di `argmin`?
4. Che cosa fa `mani.raggruppa` se nessuna divisione in gruppi supera la silhouette 0.25?

<details>
<summary>Risposte</summary>

1. `(240, 3)`: una riga per pixel selezionato, una colonna per canale.
2. Perché la luce e il colore della carta cambiano da una zona all'altra della pagina: una
   soglia unica scambierebbe per inchiostro la carta in ombra e perderebbe l'inchiostro sbiadito
   nelle zone chiare.
3. Le distanze minime stesse (quanto è lontano ogni punto dal suo centro), non la posizione
   del centro. Utile per misurare la confidenza, non per assegnare.
4. Restituisce un solo gruppo (tutti zero): una mano sola. Più mani si propongono solo con una
   separazione netta.
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario quale parte dei tuoi strumenti vorresti verificare
per prima con un'analisi di sensibilità o con un test, e perché. È il punto di partenza per
il lavoro che viene dopo il corso.
