# Settimana 9 · Giorno 2 · Fixture, file temporanei e errori attesi

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è una *fixture* e come pytest la passa ai test che la chiedono;
- usare `tmp_path` per scrivere file di prova senza sporcare il repository;
- a che cosa serve un `conftest.py`, leggendo quello del corso e quello di `manink`;
- controllare che una funzione *dia* l'errore giusto, con `pytest.raises`;
- scrivere i test per una funzione che legge un file.

---

## 1. Il problema della preparazione

Ieri i test erano di una riga: un ingresso, un `assert`. Ma molte delle tue
funzioni lavorano su cose che vanno *preparate*: un albero TEI già letto con
lxml, un file di sigle, una cartella con tre XML dentro.

Potresti preparare tutto dentro ogni test, ricopiando le stesse righe. Funziona,
ma è il problema dei 22 helper della settimana scorsa: lo stesso codice in tanti
posti, che prima o poi diverge. pytest ha una soluzione apposta: le **fixture**.

Una fixture è una funzione che prepara qualcosa per i test. Un test la *chiede*
scrivendo il suo nome fra i propri parametri; pytest se ne accorge, chiama la
fixture e passa al test quello che la fixture ha restituito.

## 2. La prima fixture

Torna nella cartella di prova di ieri (`cd ~/prove-pytest`, con `(.venv)`
attivo) e crea `conteggi.py`:

```python
from lxml import etree

TEI = "http://www.tei-c.org/ns/1.0"


def conta_seg(radice):
    """Quanti <seg> TEI ci sono sotto radice."""
    return len(radice.findall(f".//{{{TEI}}}seg"))
```

(Le tre graffe di `{{{TEI}}}` le spieghiamo domani; per ora fidati: producono
`{http://www.tei-c.org/ns/1.0}seg`.)

Poi `test_conteggi.py`:

```python
import pytest
from lxml import etree

from conteggi import conta_seg

DOC = """<TEI xmlns="http://www.tei-c.org/ns/1.0"><text><body>
<p><seg xml:id="s1">Nacque</seg> <seg xml:id="s2">questa</seg></p>
</body></text></TEI>"""


@pytest.fixture
def radice():
    """Un piccolo documento TEI già letto, pronto per ogni test che lo chiede."""
    return etree.fromstring(DOC)


def test_conta_seg(radice):
    assert conta_seg(radice) == 2


def test_conta_seg_dopo_una_cancellazione(radice):
    primo = radice.find(".//{http://www.tei-c.org/ns/1.0}seg")
    primo.getparent().remove(primo)
    assert conta_seg(radice) == 1
```

Riga per riga:

- `@pytest.fixture` è il decoratore che trasforma `radice` in una fixture.
  Senza, sarebbe una funzione qualunque e pytest non la passerebbe a nessuno;
- `def test_conta_seg(radice):` il test chiede la fixture **per nome**. Non la
  chiami tu: nel test, `radice` è già il valore restituito, cioè l'elemento
  `<TEI>` letto da lxml;
- il secondo test **modifica** l'albero: toglie il primo `<seg>`. Non disturba
  il primo test, perché pytest chiama la fixture di nuovo per ogni test che la
  chiede: ogni test riceve un albero nuovo, appena letto.

Quest'ultimo punto è fondamentale: **i test non devono dipendere l'uno
dall'altro.** Se il secondo test potesse rovinare l'albero del primo, il
risultato cambierebbe secondo l'ordine in cui pytest li lancia, e un test rosso
non ti direbbe più niente di affidabile.

```bash
pytest -v test_conteggi.py
```

```
test_conteggi.py::test_conta_seg PASSED                                  [ 50%]
test_conteggi.py::test_conta_seg_dopo_una_cancellazione PASSED           [100%]
```

> **Un errore tipico.** Se scrivi il nome della fixture sbagliato nel test
> (`def test_conta_seg(radici):`), pytest non lancia il test e risponde
> `fixture 'radici' not found`, con l'elenco delle fixture disponibili. Leggi
> l'elenco: di solito il nome giusto è lì.

## 3. Le fixture che pytest ti regala: `tmp_path`

Alcune fixture sono già pronte, fornite da pytest stesso. La più utile per te
è `tmp_path`: una **cartella temporanea nuova e vuota**, diversa per ogni test,
sotto forma di oggetto `Path`. L'hai già usata senza saperlo nei test della
settimana 1 (`test_g3_conta_righe`).

Aggiungi a `conteggi.py`:

```python
def conta_righe(percorso):
    """Quante righe non vuote ha il file (UTF-8)."""
    with open(percorso, encoding="utf-8") as f:
        return len([riga for riga in f if riga.strip()])
```

e a `test_conteggi.py` (importando anche `conta_righe` nella riga `from conteggi import ...`):

```python
def test_conta_righe(tmp_path):
    f = tmp_path / "sigle.txt"
    f.write_text("T1\n\nT2\n", encoding="utf-8")
    assert conta_righe(f) == 2
```

Il test crea il suo file, lo usa, e se ne dimentica. Perché è meglio che
scrivere `sigle.txt` nella cartella del progetto?

- **Non sporca il repository**: nessun file di prova finisce per sbaglio in un
  `git add`;
- **ogni test parte da zero**: la cartella è vuota, quindi un file lasciato da
  un test precedente non può falsare il risultato;
- **funziona dovunque**: sul tuo Mac, sul PC di un collega, su GitHub Actions.

Dove sta questa cartella? Da qualche parte nella cartella temporanea del
sistema, con un nome come `.../pytest-of-tuonome/pytest-36/test_conta_righe0`
(su Windows sotto `C:\Users\...\AppData\Local\Temp\`). pytest conserva solo
le ultime tre esecuzioni e cancella le più vecchie: se un test fallisce, puoi
andare a guardare i file che ha lasciato.

**Prova tu.** Aggiungi un test che stampa `tmp_path` e lancialo con `-s` (che
dice a pytest di non nascondere i `print`):

```python
def test_dove(tmp_path):
    print(tmp_path)
```

```bash
pytest -s test_conteggi.py -k dove
```

Poi cancella il test: un test senza `assert` non controlla niente.

## 4. `conftest.py`: fixture per tutta una cartella

Una fixture definita in un file di test vale solo per quel file. Se serve a
molti file, si mette in un file dal nome fisso, **`conftest.py`**: pytest lo
legge da solo (non va importato) e le sue fixture valgono per tutti i test
della cartella e delle sottocartelle.

Il corso ne ha uno, alla radice. È il file che fa funzionare `es` in tutti i
test che hai lanciato finora. Ora puoi leggerlo
([conftest.py](../../conftest.py), righe 13–21):

```python
@pytest.fixture
def es(request):
    cartella = request.path.parent
    nome = "soluzioni" if os.environ.get("CORSO_SOLUZIONI") else "esercizi"
    percorso = cartella / f"{nome}.py"
    spec = importlib.util.spec_from_file_location(f"{cartella.name}_{nome}", percorso)
    modulo = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo
```

- `def es(request):` anche una fixture può chiedere fixture. `request` è una
  fixture speciale di pytest che descrive *il test che sta chiedendo*;
- `request.path` è il percorso del file di test che ha chiesto `es`, e
  `.parent` la sua cartella: per questo ogni modulo trova il *suo* `esercizi.py`;
- `os.environ.get("CORSO_SOLUZIONI")` legge una variabile d'ambiente: se vale
  qualcosa, si carica `soluzioni.py` invece di `esercizi.py`. È quello che fa
  la CI del corso per controllare che le soluzioni passino i test;
- le tre righe con `importlib.util` caricano un file `.py` **dato il suo
  percorso**, senza bisogno che stia in `sys.path`. È un `import` fatto a mano:
  serve perché tutti i moduli hanno un file chiamato `esercizi.py`, e un
  `import esercizi` normale non saprebbe quale prendere;
- `return modulo`: il test riceve il modulo caricato, e per questo scrive
  `es.verifica_puntatori(...)`, come scriveresti `math.sqrt(...)`.

Lo stesso meccanismo `importlib` lo usa anche il `test_esercizi.py` di questa
settimana per caricare `bersagli.py`.

## 5. Le fixture di `manink`

Il
[conftest.py di manink](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/conftest.py)
(righe 6–22) mostra due idee in più:

```python
@pytest.fixture(scope="session")
def lotto(tmp_path_factory):
    """c1: mano A in bruno (12 righe); c2: mano A r.1-5, mano B r.6-12, tutto in bruno,
    con un'aggiunta interlineare rossa fra r.2 e r.3."""
    d = tmp_path_factory.mktemp("lotto")
    p1 = [("A", S.BRUNO)] * 12
    p2 = [("A", S.BRUNO)] * 5 + [("B", S.BRUNO)] * 7
    S.salva(d / "c1.png", S.pagina(p1, seme=1))
    S.salva(d / "c2.png", S.pagina(p2, seme=2, aggiunte=[(2, "et sic", S.ROSSO)]))
    return d, {"c1.png": p1, "c2.png": p2}


@pytest.fixture(scope="session")
def risultato(lotto):
    from manink import analisi
    d, _ = lotto
    return analisi.analizza([str(d / "c1.png"), str(d / "c2.png")])
```

- `scope="session"`: la fixture si prepara **una volta sola** per tutta
  l'esecuzione, e tutti i test ricevono lo stesso oggetto. Qui ha senso perché
  disegnare due pagine e analizzarle richiede secondi: rifarlo per ogni test
  sarebbe lentissimo. Il prezzo è che i test **non devono modificare** quello
  che ricevono, altrimenti si disturbano a vicenda (il problema del paragrafo 2);
- `tmp_path_factory` è la sorella di `tmp_path` per le fixture di sessione:
  `mktemp("lotto")` crea una cartella temporanea nuova;
- la fixture restituisce **due cose**: la cartella con le immagini, e la
  *verità*: quale mano e quale inchiostro ci sono in ogni riga. I test
  confrontano quello che l'analisi trova con questa verità (lo vediamo domani);
- `risultato` chiede `lotto`: una fixture costruita sopra un'altra. Un test che
  chiede `risultato` ottiene l'analisi già fatta; pytest prepara prima `lotto`
  da solo.

In `test_mani.py` trovi infatti test come `def test_righe_e_interlineo(risultato, lotto):`
che chiedono entrambe.

## 6. Controllare che arrivi l'errore giusto: `pytest.raises`

Alcune promesse di una funzione sono promesse di **fallire**: «se il file di
parametri contiene una chiave sconosciuta, dà `ValueError`». È una promessa
importante: una guardia o un caricatore di configurazione che, davanti a un
errore, va avanti in silenzio è peggio di uno che si ferma.

Come si scrive un test per questo? Se chiami la funzione e l'errore arriva, il
test si ferma con l'errore, e diventa rosso: il contrario di ciò che vuoi.
Serve un modo per dire «qui mi aspetto un errore»: è `pytest.raises`, che si usa
con `with`, come `open`.

```python
>>> import pytest
>>> with pytest.raises(ValueError):
...     int("dodici")
...
>>>
```

Nessun messaggio: l'errore è arrivato, era quello atteso, `pytest.raises` l'ha
«catturato» e tutto prosegue. Ora con un ingresso che **non** dà errore:

```python
>>> with pytest.raises(ValueError):
...     int("12")
...
Traceback (most recent call last):
  ...
Failed: DID NOT RAISE ValueError
```

«Non ha sollevato `ValueError`»: in un test, questo è un fallimento. (Con
versioni di pytest più vecchie il messaggio è `DID NOT RAISE <class 'ValueError'>`.)

Due dettagli utili:

- puoi controllare anche il **messaggio** dell'errore, con `match=`:
  `pytest.raises(ValueError, match="sconosciuto")` passa solo se il messaggio
  contiene «sconosciuto»;
- se arriva un errore di **tipo diverso** (un `KeyError` invece di un
  `ValueError`), `pytest.raises` non lo cattura: il test diventa rosso con quel
  `KeyError`. È giusto così: un errore diverso è un comportamento diverso.

> **Dentro il `with`, una riga sola.** Metti nel blocco solo la chiamata che
> deve fallire. Se ci metti anche la preparazione (scrivere il file, leggere
> l'XML), un errore *lì* farebbe passare il test per il motivo sbagliato.

**Prova tu.** Aggiungi a `conteggi.py`:

```python
def soglia(testo):
    """Converte "0.85" in 0.85; ValueError se il numero non sta fra 0 e 1."""
    x = float(testo)
    if x < 0 or x > 1:
        raise ValueError(f"soglia fuori intervallo: {x}")
    return x
```

(`or` è il fratello di `and`: basta che una delle due condizioni sia vera.)
E a `test_conteggi.py`, importando `soglia`:

```python
def test_soglia_fuori_intervallo():
    with pytest.raises(ValueError):
        soglia("1.5")
```

Lancia: verde. Ora cancella dalla funzione le due righe con `if` e `raise`,
come farebbe un'AI che «semplifica», e rilancia:

```
>       with pytest.raises(ValueError):
             ^^^^^^^^^^^^^^^^^^^^^^^^^
E       Failed: DID NOT RAISE ValueError
```

Il test ha visto che la promessa non è più mantenuta. Rimetti le due righe.

## 7. Nel tuo codice

In `manink`, il caricamento dei parametri da un file TOML rifiuta i parametri
sconosciuti. La funzione è `_applica`, in
[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py)
(righe 74–78):

```python
def _applica(obj, valori: dict, percorso: str = ""):
    nomi = {f.name: f for f in fields(obj)}
    for k, v in valori.items():
        if k not in nomi:
            raise ValueError(f"Parametro sconosciuto: {percorso}{k}")
```

E il test che la controlla è in
[tests/test_uscite.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_uscite.py)
(righe 42–49):

```python
def test_parametri_toml(tmp_path):
    p = tmp_path / "m.toml"
    p.write_text('[inchiostri]\nnumero = 3\n[mani]\ndescrittori = ["hinge"]\n', encoding="utf-8")
    par = parametri.carica(str(p))
    assert par.inchiostri.numero == 3 and par.mani.descrittori == ["hinge"]
    p.write_text("[inchiostri]\nnon_esiste = 1\n", encoding="utf-8")
    with pytest.raises(ValueError):
        parametri.carica(str(p))
```

È il modello completo di quello che farai oggi:

- `tmp_path`: il test scrive il suo file TOML in una cartella temporanea;
- prima la **promessa positiva**: un file giusto viene letto, e i valori
  arrivano dove devono (`numero == 3`);
- poi la **promessa negativa**: lo stesso file riscritto con una chiave che non
  esiste deve dare `ValueError`;
- dentro il `with` c'è solo la chiamata che deve fallire; la scrittura del file
  sta fuori.

Senza la seconda metà, un'AI che «semplificasse» `_applica` togliendo il
controllo (il codice diventerebbe più corto e più «tollerante») non verrebbe
fermata da nessuno, e un errore di battitura in un file di parametri
(`fusione_gradi` scritto `fusione_grad`) verrebbe ignorato in silenzio.

## 8. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`.

### Esercizio 1 · `scrivi_file`

Prima uno strumento che ti servirà oggi e domani: una funzione che, data una
cartella e un dizionario `{nome: testo}`, scrive i file. È il genere di
funzione che di solito sta in un `conftest.py` o in un file di aiuto per i
test. Leggi la docstring: il nome può contenere sottocartelle, che vanno create.

Ti servono cose già viste nella settimana 4: `Path(cartella) / nome`,
`.parent.mkdir(parents=True, exist_ok=True)` (crea la cartella e quelle sopra,
senza errore se esistono già), `.write_text(testo, encoding="utf-8")`, e
`sorted` su una lista di `Path`.

<details>
<summary>Suggerimento</summary>

```python
    percorsi = []
    for nome, testo in contenuti.items():
        p = Path(cartella) / nome
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(testo, encoding="utf-8")
        percorsi.append(p)
    return sorted(percorsi)
```
</details>

### Esercizio 2 · `verifica_leggi_sigle`

Il test per una funzione `f(percorso)` che legge un file di sigle dei testimoni
come questo:

```
# testimoni del Castello

T1 = Palermo, BCP, 2 Qq E 29
```

La tua `verifica_leggi_sigle(f, cartella)` riceve, oltre alla funzione da
controllare, una `cartella` vuota tutta per te: fa la parte di `tmp_path`. Il
test del corso te ne passa una nuova a ogni giro (una per la versione giusta,
una per ciascuna delle cinque sbagliate).

Il lavoro, in ordine:

1. con `scrivi_file` prepara nella cartella alcuni file di prova: uno buono che
   metta alla prova *tutte* le promesse della docstring (commento, riga vuota,
   spazi da togliere, una descrizione che contiene un `=`), uno vuoto, e un file
   rotto per ciascuno dei due errori promessi;
2. `assert` sul file buono e su quello vuoto;
3. `pytest.raises(ValueError)` sui due file rotti.

`pytest` è già importato in cima a `esercizi.py`.

<details>
<summary>Suggerimento 1 · le promesse</summary>

La docstring promette sei cose: salta i commenti; salta le righe vuote; toglie
gli spazi intorno a sigla e descrizione; separa solo al primo `=`; riga senza
`=` → `ValueError`; sigla ripetuta → `ValueError`. Il file buono può coprire le
prime quattro in tre righe, per esempio con una riga scritta male apposta:
`"  T2=copia = apografo  "`.
</details>

<details>
<summary>Suggerimento 2 · lo scheletro</summary>

```python
    cartella = Path(cartella)
    scrivi_file(cartella, {
        "buono.txt": ___,
        "vuoto.txt": "",
        "senza_uguale.txt": ___,
        "doppia.txt": ___,
    })
    assert f(cartella / "buono.txt") == ___
    assert f(cartella / "vuoto.txt") == {}
    with pytest.raises(ValueError):
        f(cartella / "senza_uguale.txt")
    with pytest.raises(ValueError):
        f(cartella / "doppia.txt")
```
</details>

<details>
<summary>Suggerimento 3 · il codice completo</summary>

```python
    cartella = Path(cartella)
    scrivi_file(cartella, {
        "buono.txt": "# testimoni del Castello\n\nT1 = Palermo, BCP, 2 Qq E 29\n"
                     "  T2=copia = apografo  \n",
        "vuoto.txt": "",
        "senza_uguale.txt": "T1 = Palermo\nT2 Roma\n",
        "doppia.txt": "T1 = Palermo\nT1 = Roma\n",
    })
    assert f(cartella / "buono.txt") == {
        "T1": "Palermo, BCP, 2 Qq E 29",
        "T2": "copia = apografo",
    }
    assert f(cartella / "vuoto.txt") == {}
    with pytest.raises(ValueError):
        f(cartella / "senza_uguale.txt")
    with pytest.raises(ValueError):
        f(cartella / "doppia.txt")
```

Due stringhe scritte una dopo l'altra, senza niente in mezzo, Python le unisce
in una sola: è il modo per spezzare una stringa lunga su due righe.
</details>

```bash
pytest moduli/08-verificare -k g2
```

Quando è tutto verde, prova a togliere uno dei due `pytest.raises` e guarda
quale versione sbagliata sopravvive.

## 9. Verifica e diario

1. Un test chiede la fixture `radice` e modifica l'albero. Il test successivo,
   che chiede anch'esso `radice`, vede la modifica?
2. E se la fixture avesse `scope="session"`?
3. Perché nei test si scrivono i file in `tmp_path` e non nella cartella del progetto?
4. Che cosa succede se dentro `with pytest.raises(ValueError):` la funzione non dà nessun errore? E se dà un `KeyError`?

<details>
<summary>Risposte</summary>

1. No: pytest chiama la fixture di nuovo per ogni test, e ognuno riceve un albero nuovo.
2. Sì: con `scope="session"` la fixture è preparata una volta sola e tutti ricevono lo stesso oggetto. Per questo i test non devono modificarlo.
3. Per non sporcare il repository, per partire ogni volta da una cartella vuota e per far funzionare i test su qualsiasi computer.
4. Nel primo caso il test fallisce con `DID NOT RAISE`; nel secondo il `KeyError` non viene catturato e il test fallisce con quello.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 9 · G2».
