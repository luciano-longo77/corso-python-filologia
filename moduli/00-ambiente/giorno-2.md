# Settimana 1 · Giorno 2 · Ambienti virtuali e dipendenze

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è una libreria e perché va installata;
- che cosa fa un ambiente virtuale e perché ogni progetto ne ha uno;
- leggere un `requirements.txt` e capire la differenza fra `==` e `>=`;
- usare tre strumenti sulle stringhe (`split`, `strip`, `in`), la scelta con
  `if`/`elif`/`else` e un primo ciclo `for`.

---

## 1. Librerie: il codice che non scrivi tu

Python da solo sa fare molte cose: conti, testo, file. Questa parte si chiama
**libreria standard** ed è sempre disponibile: `sys`, che hai usato ieri, ne fa
parte, come `csv`, `json`, `re`, `unicodedata`.

Altre cose le hanno scritte altri e vanno installate a parte. Nei tuoi
repository le più importanti sono:

| Libreria | A che cosa ti serve | Dove la usi |
|---|---|---|
| `lxml` | leggere, interrogare e modificare XML/TEI | tutte le guardie, `migrate.py` |
| `openpyxl` | leggere file Excel `.xlsx` | `xlsx_to_csv.py` |
| `numpy`, `opencv`, `scikit-learn` | calcolo su immagini | `manink` |
| `pytest` | lanciare i test | i test di `manink` e di questo corso |

Le librerie si installano con **pip**, il programma di installazione di Python:
`pip install lxml` scarica lxml da internet e la rende disponibile.

## 2. Il problema: versioni diverse, progetti diversi

Immagina questa situazione, che è la tua:

- il Castello fissa `lxml==6.1.3` perché solo con quella versione i file
  generati (data dictionary, SKOS) restano identici byte per byte;
- `manink` chiede `numpy>=1.24`, cioè «almeno la 1.24, va bene qualsiasi più
  recente»;
- un domani un altro progetto potrebbe aver bisogno di una lxml diversa.

Se installi tutto «nel computer», un progetto finisce per rompere l'altro. La
soluzione è un **ambiente virtuale**: una cartella (di solito `.venv`) che
contiene una copia di Python con le *sue* librerie, separata da tutto il resto.
Ogni progetto ha la sua `.venv`, e quello che installi lì non tocca gli altri.

## 3. I tre comandi, spiegati

Ieri li hai lanciati alla cieca. Eccoli di nuovo, con il loro significato.

```bash
python3 -m venv .venv
```

«Python, usa il tuo modulo `venv` per creare un ambiente virtuale nella
cartella `.venv`.» Il punto all'inizio del nome la rende nascosta: su Mac non la
vedi nel Finder, ma c'è (`ls -a` la mostra).

```bash
source .venv/bin/activate
```

(Windows: `.venv\Scripts\Activate.ps1`.) **Attiva** l'ambiente: da questo
momento, in *questa* finestra del terminale, i comandi `python3` e `pip` usano
la copia dentro `.venv`. Il segnale è `(.venv)` all'inizio della riga. Se chiudi
il terminale, l'attivazione si perde: va rifatta ogni volta. Per disattivarla
senza chiudere: `deactivate`.

```bash
pip install -r requirements.txt
```

«pip, installa tutto quello che è elencato nel file `requirements.txt`.» Il
`-r` vuol dire «leggi l'elenco da questo file».

**Prova tu**, con `(.venv)` attivo:

```bash
pip list
```

Elenca le librerie installate nell'ambiente, con la versione. Dovresti trovare
`lxml`, `openpyxl`, `pytest`, `ruff`. Poi:

```bash
pip show lxml
```

mostra i dettagli di una sola libreria. Infine:

```bash
python3 -c "import lxml; print('lxml funziona')"
```

`-c` esegue una riga di Python senza aprire l'interprete. Se risponde «lxml
funziona», l'ambiente è a posto. Se dice `ModuleNotFoundError: No module named
'lxml'`, quasi sempre l'ambiente non è attivo.

> **Da non fare:** non mettere mai la cartella `.venv` su GitHub. È pesante,
> dipende dal tuo computer e si ricrea in un minuto. Per questo il file
> `.gitignore` del corso contiene la riga `.venv/`: dice a git di ignorarla.

## 4. Leggere un `requirements.txt`

Ecco quello del Castello,
[requirements-ci.txt](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/requirements-ci.txt),
semplificato:

```
# Dipendenze Python della CI — versioni FISSATE per riproducibilità.
lxml==6.1.3

# rdflib  # OPZIONALE: solo per validare il Turtle SKOS
```

- Le righe che cominciano con `#` sono commenti.
- `lxml==6.1.3` vuol dire «esattamente la 6.1.3».
- `rdflib` è commentata, quindi **non** viene installata.

E il `pyproject.toml` di `manink` dichiara:

```
dependencies = [
  "numpy>=1.24",
  "opencv-python-headless>=4.8",
  ...
]
```

`>=` vuol dire «questa o una più recente». Perché due scelte diverse?

- **`==` (versione fissata)** quando ti serve che il risultato sia identico
  ogni volta: la CI del Castello rigenera file e controlla che non cambino.
- **`>=` (versione minima)** per un programma che altri installeranno accanto
  ad altre librerie: fissare tutto creerebbe conflitti.

Oggi scriverai proprio il codice che legge un file come questo.

## 5. Tre strumenti sulle stringhe

### `strip`: togliere gli spazi ai lati

```python
>>> "   lxml==6.1.3  \n".strip()
'lxml==6.1.3'
```

Toglie spazi, tab e ritorni a capo (`\n` è il ritorno a capo) all'inizio e alla
fine. Quelli in mezzo restano.

### `split`: spezzare una stringa

```python
>>> "lxml==6.1.3".split("==")
['lxml', '6.1.3']
>>> "lxml==6.1.3   # fissata".split("#")
['lxml==6.1.3   ', ' fissata']
>>> "# solo commento".split("#")
['', ' solo commento']
>>> "numpy>=1.24".split("#")
['numpy>=1.24']
```

`split` taglia la stringa ogni volta che trova il separatore e restituisce i
pezzi in una **lista** (le parentesi quadre). Se il separatore non c'è, la lista
contiene un pezzo solo: la stringa intera.

Il primo pezzo è sempre `[0]`. Quindi `riga.split("#")[0]` è «tutto quello che
c'è prima del primo `#`»: esattamente la riga senza commento. E si possono
concatenare le operazioni:

```python
>>> "lxml==6.1.3   # fissata".split("#")[0].strip()
'lxml==6.1.3'
```

Si legge da sinistra a destra: spezza al `#`, prendi il primo pezzo, togli gli
spazi.

### `in`: c'è o non c'è?

```python
>>> "==" in "lxml==6.1.3"
True
>>> ">=" in "lxml==6.1.3"
False
```

### `lower`: minuscolo

```python
>>> "OpenPyXL".lower()
'openpyxl'
```

I nomi delle librerie non distinguono maiuscole e minuscole: `Pytest` e
`pytest` sono la stessa cosa. Per confrontarli, si portano tutti in minuscolo.

## 6. Scegliere con `if`, `elif`, `else`

```python
def tipo_vincolo(riga):
    if "==" in riga:
        return "fissata"
    elif ">=" in riga:
        return "minima"
    else:
        return "nessuno"
```

Python controlla le condizioni **dall'alto in basso** e si ferma alla prima vera:

- se c'è `==` restituisce `"fissata"` e non guarda altro;
- altrimenti (`elif` = *else if*) se c'è `>=` restituisce `"minima"`;
- altrimenti (`else`) `"nessuno"`.

Ogni riga `if`/`elif`/`else` finisce con **due punti**, e quello che dipende da
lei è rientrato di quattro spazi in più.

## 7. Prendere due valori in una volta

Quando sai che una lista ha esattamente due elementi, puoi dare un nome a
ciascuno in una riga sola:

```python
>>> nome, versione = "lxml==6.1.3".split("==")
>>> nome
'lxml'
>>> versione
'6.1.3'
```

Allo stesso modo una funzione può **restituire due valori**, separati da una
virgola. Python li impacchetta in una tupla:

```python
def separa_semplice(riga):
    nome, versione = riga.split("==")
    return nome, "==" + versione
```

```python
>>> separa_semplice("lxml==6.1.3")
('lxml', '==6.1.3')
```

## 8. Ripetere con `for`, e un dizionario

Un file ha tante righe. Per trattarle tutte serve un **ciclo**:

```python
testo = "lxml==6.1.3\nnumpy>=1.24\npytest"
for riga in testo.splitlines():
    print("trovata:", riga)
```

```
trovata: lxml==6.1.3
trovata: numpy>=1.24
trovata: pytest
```

- `testo.splitlines()` spezza il testo in una lista di righe.
- `for riga in ...:` esegue il blocco rientrato **una volta per ogni elemento**,
  e ogni volta `riga` è l'elemento corrente.
- Dentro un ciclo, `continue` vuol dire «salta il resto e passa al prossimo».

Per raccogliere i risultati usiamo un **dizionario**: una tabella che associa a
ogni *chiave* un *valore*. Si scrive fra graffe:

```python
>>> requisiti = {}                  # dizionario vuoto
>>> requisiti["lxml"] = "==6.1.3"   # aggiungi una voce
>>> requisiti["numpy"] = ">=1.24"
>>> requisiti
{'lxml': '==6.1.3', 'numpy': '>=1.24'}
>>> requisiti["lxml"]
'==6.1.3'
```

La settimana prossima i dizionari avranno un giorno tutto per loro: sono la
forma naturale dei tuoi vocabolari controllati.

## 9. Gli esercizi di oggi

Apri `moduli/00-ambiente/esercizi.py` e scendi alla sezione `G2`. Ricorda di
avere `(.venv)` attivo prima di lanciare i test:

```bash
pytest moduli/00-ambiente -k g2
```

### Esercizio 1 · `pulisci_riga`

Deve togliere il commento e gli spazi ai lati. Il paragrafo 5 contiene già
tutto: è una riga sola.

<details>
<summary>Suggerimento</summary>

`return` seguito da: spezza `riga` al `#`, prendi il pezzo `[0]`, applica `strip()`.
</details>

### Esercizio 2 · `separa`

Deve restituire due valori: il nome in minuscolo e il vincolo, che comincia con
`==` o con `>=`, oppure è `""` (stringa vuota) se non c'è. Parti dalla funzione
`tipo_vincolo` del paragrafo 6 e da `separa_semplice` del paragrafo 7.

<details>
<summary>Suggerimento 1 · la struttura</summary>

```python
    if "==" in riga:
        ...
    elif ">=" in riga:
        ...
    else:
        ...
```
</details>

<details>
<summary>Suggerimento 2 · il primo caso completo</summary>

```python
    if "==" in riga:
        nome, versione = riga.split("==")
        return nome.lower(), "==" + versione
```

Il secondo caso è identico con `>=`. Nel terzo non c'è niente da spezzare:
restituisci `riga.lower()` e `""`.
</details>

### Esercizio 3 · `leggi_requisiti`

Mette insieme i due precedenti: per ogni riga del testo, pulisci; se resta
vuota, salta; altrimenti separa e registra nel dizionario. Ecco lo scheletro da
copiare e completare al posto dei `___`:

```python
    requisiti = {}
    for riga in testo.splitlines():
        riga = ___(riga)
        if riga == "":
            ___
        nome, vincolo = ___(riga)
        requisiti[___] = ___
    return requisiti
```

<details>
<summary>Suggerimento</summary>

I quattro buchi sono, in ordine: `pulisci_riga`, `continue`, `separa`, e poi
`nome` e `vincolo`. Una funzione che hai scritto si può usare dentro un'altra
semplicemente chiamandola per nome.
</details>

## 10. Verifica e diario

1. Perché il Castello usa `lxml==6.1.3` e `manink` usa `numpy>=1.24`?
2. Hai chiuso e riaperto il terminale: che cosa devi rifare prima di lanciare i test?
3. Che cosa restituisce `"T1 T2 Tc".split(" ")[1]`?
4. In un `if`/`elif`/`else`, se due condizioni sono vere, quale ramo viene eseguito?

<details>
<summary>Risposte</summary>

1. Il Castello vuole output identici byte per byte, quindi fissa la versione esatta; `manink` è un pacchetto che altri installano, quindi chiede solo una versione minima.
2. Attivare l'ambiente: `source .venv/bin/activate` (o `.venv\Scripts\Activate.ps1`).
3. `"T2"`.
4. Solo il primo dall'alto la cui condizione è vera.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 1 · G2».
