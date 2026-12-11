# Settimana 9 · Giorno 1 · pytest: il test come affermazione verificabile

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è un test automatico e perché è lo strumento che ti permette di accettare codice scritto dall'AI;
- usare `assert` e leggere l'`AssertionError` che produce;
- scrivere un file `test_*.py`, lanciarlo con pytest e leggere un fallimento riga per riga;
- usare le opzioni `-v`, `-k`, `-x` e `@pytest.mark.parametrize`;
- scegliere i casi di prova: tipici, limite, di soglia;
- come funzionano gli esercizi di questa settimana, in cui sei tu a scrivere i test.

---

## 1. Perché questa settimana è diversa

Da otto settimane lanci test scritti da altri: `pytest moduli/... -k g3`, punti
verdi, `F` rosse. Questa settimana li scrivi tu.

Il motivo è pratico. Quando l'AI ti propone una funzione, il codice *sembra*
giusto: è ordinato, ha una docstring, usa i nomi giusti. Ma «sembra giusto» non
è una prova. Un **test** è un'affermazione scritta in Python che il computer può
controllare da solo, oggi, domani e dopo ogni modifica:

> «se a questa funzione do `"#T2 #T1"`, deve restituire `["T2", "T1"]`».

Se l'affermazione è vera, il test è verde. Se una modifica futura (tua o
dell'AI) la rende falsa, il test diventa rosso e te lo dice *prima* che il
problema arrivi nel TEI pubblicato.

C'è un'analogia che conosci bene: la collazione. Non ti fidi di una copia perché
ha una bella grafia; la confronti con un testimone di cui sei sicuro, luogo per
luogo. Un test è un luogo di collazione: un ingresso di cui conosci la lezione
giusta.

## 2. `assert`: la forma più semplice di test

`assert` è un'istruzione di Python (non una funzione, quindi niente parentesi
obbligatorie): controlla che una condizione sia vera. Se lo è, non succede
niente. Se non lo è, Python solleva un errore, `AssertionError`.

```python
>>> assert 2 + 2 == 4
>>> assert 2 + 2 == 5
Traceback (most recent call last):
  ...
AssertionError
```

La prima riga non stampa niente: il silenzio vuol dire «vero». La seconda si
ferma con un errore. Puoi aggiungere, dopo una virgola, un messaggio che spiega
che cosa è andato storto:

```python
>>> sigle = ["T1", "T2", "T2"]
>>> assert len(sigle) == len(set(sigle)), "ci sono sigle doppie"
Traceback (most recent call last):
  ...
AssertionError: ci sono sigle doppie
```

`len(set(sigle))` conta le sigle *diverse* (un insieme non ha doppioni): se è
più piccolo di `len(sigle)`, qualche sigla è ripetuta.

> **Attenzione a una trappola.** Non mettere la condizione e il messaggio fra
> parentesi insieme: `assert (x == 1, "messaggio")` è *sempre* vero, perché
> Python vede una tupla di due elementi, e una tupla non vuota conta come
> vera. Le versioni recenti di Python ti avvisano con un `SyntaxWarning`,
> ma è facile non vederlo. Scrivi sempre `assert condizione, "messaggio"`.

`assert` da solo basterebbe per controllare qualcosa al volo. Per controllare
decine di cose, ogni volta che cambi il codice, serve uno strumento che li
raccolga, li lanci tutti e ti dica quali falliscono: pytest.

## 3. Il tuo primo file di test

Lavoriamo fuori dal corso, in una cartella di prova. Nel terminale, **con
l'ambiente del corso attivo** (`(.venv)` all'inizio della riga: pytest è
installato lì), crea la cartella ed entraci. Il comando è lo stesso su Mac e
su Windows (PowerShell):

```bash
mkdir ~/prove-pytest
```

```bash
cd ~/prove-pytest
```

L'attivazione resta valida anche se cambi cartella, finché non chiudi il
terminale.

Con VS Code crea il file `puntatori.py`. Contiene una funzione presa quasi
uguale dalla tua `guardia_puntatori.py` (la vediamo nel paragrafo 8):

```python
def puntatori(valore):
    """Gli identificatori a cui punta un attributo come @wit: "#T1 #T2" -> ["T1", "T2"]."""
    return [t[1:] for t in (valore or "").split() if t.startswith("#")]
```

Poi, accanto, il file `test_puntatori.py`:

```python
from puntatori import puntatori


def test_due_testimoni():
    assert puntatori("#T1 #T2") == ["T1", "T2"]


def test_valore_mancante():
    assert puntatori(None) == []
```

E lancia:

```bash
pytest
```

```
============================= test session starts ==============================
platform darwin -- Python 3.12.4, pytest-9.1.1, pluggy-1.6.0
rootdir: /Users/tu/prove-pytest
collected 2 items

test_puntatori.py ..                                                     [100%]

============================== 2 passed in 0.02s ===============================
```

(I numeri di versione e il percorso saranno i tuoi.)

Che cosa è successo:

1. pytest ha cercato nella cartella i file il cui nome comincia con `test_` e
   finisce con `.py`: questa regola si chiama **raccolta** (*collection*);
2. in ogni file ha cercato le funzioni il cui nome comincia con `test`: ne ha
   trovate due (*collected 2 items*);
3. le ha chiamate una per una. Ogni funzione che finisce senza errori è un
   punto verde; ogni funzione che si ferma con un errore, di qualunque tipo, è
   una `F` rossa;
4. il codice d'uscita è 0 se tutti i test passano, 1 se almeno uno fallisce:
   è così che GitHub Actions decide la spunta verde o la X rossa, come per le
   tue guardie.

Nota due cose:

- un test pytest è **una funzione normale**, senza argomenti speciali e senza
  `return`. Dentro ci sono uno o più `assert`;
- la riga `from puntatori import puntatori` funziona perché pytest, prima di
  leggere il file di test, aggiunge la sua cartella a quelle in cui Python
  cerca i moduli (`sys.path`, che hai visto la settimana scorsa).

> **Un nome per ogni affermazione.** Il nome della funzione di test è la prima
> cosa che leggi quando fallisce. `test_valore_mancante` dice subito che cosa
> si è rotto; `test_2` no.

## 4. Leggere un fallimento

Ora simuliamo un errore tipico dell'AI. Apri `puntatori.py` e cambia la riga
del `return` così (ordina le sigle: sembra un miglioramento innocuo):

```python
    return sorted(t[1:] for t in (valore or "").split() if t.startswith("#"))
```

E in `test_puntatori.py` aggiungi un terzo test, **fra i due che ci sono già**
(così i numeri di riga corrispondono a quelli qui sotto):

```python
def test_ordine_del_documento():
    assert puntatori("#T2 #T1") == ["T2", "T1"]
```

Rilancia `pytest`:

```
collected 3 items

test_puntatori.py .F.                                                    [100%]

=================================== FAILURES ===================================
__________________________ test_ordine_del_documento ___________________________

    def test_ordine_del_documento():
>       assert puntatori("#T2 #T1") == ["T2", "T1"]
E       AssertionError: assert ['T1', 'T2'] == ['T2', 'T1']
E         
E         At index 0 diff: 'T1' != 'T2'
E         Use -v to get more diff

test_puntatori.py:9: AssertionError
=========================== short test summary info ============================
FAILED test_puntatori.py::test_ordine_del_documento - AssertionError: assert ...
========================= 1 failed, 2 passed in 0.02s ==========================
```

Si legge dall'alto:

- `.F.`: il primo e il terzo test passano, il secondo (nell'ordine del file)
  fallisce;
- sotto `FAILURES`, il nome del test fallito, e il suo codice;
- la riga con `>` è l'istruzione che si è fermata;
- le righe con `E` (*error*) spiegano perché. Qui c'è la cosa più utile di
  pytest: non dice solo «falso», ma **mostra i due valori**. A sinistra quello
  che la funzione ha restituito davvero (`['T1', 'T2']`), a destra quello che
  ti aspettavi (`['T2', 'T1']`). Poi indica dove cominciano a differire:
  all'indice 0;
- `test_puntatori.py:9` è il file e la riga dell'`assert` fallito;
- l'ultima riga riassume: 1 fallito, 2 passati.

Pytest riesce a mostrarti i due valori perché, quando carica un file di test,
riscrive gli `assert` in modo da ricordare i pezzi del confronto. Per questo
nei test si usa `assert` e non un `if` con un `print`.

Il fallimento ti ha detto una cosa importante: la versione con `sorted` perde
l'ordine del documento. In un `@wit` l'ordine può non contare, ma in un
`@ana` o in un elenco di `@target` spesso conta. Un test che controlla solo
`"#T1 #T2"` (già in ordine) non se ne sarebbe mai accorto. Ci torniamo nel
paragrafo 7.

Rimetti la riga originale (senza `sorted`) e verifica che tutto torni verde.

## 5. Le opzioni che userai di più

| Comando | Che cosa fa |
|---|---|
| `pytest` | lancia tutti i test della cartella (e delle sottocartelle) |
| `pytest test_puntatori.py` | solo quel file |
| `pytest test_puntatori.py::test_ordine_del_documento` | solo quel test |
| `pytest -k ordine` | solo i test il cui nome contiene `ordine` |
| `pytest -k "g1 and not banda"` | `-k` accetta anche `and`, `or`, `not` |
| `pytest -v` | una riga per test, con il nome e `PASSED` / `FAILED` |
| `pytest -q` | uscita più corta (è quella che vedi nel corso) |
| `pytest -x` | si ferma al primo fallimento |

Con `-v` l'uscita di prima diventa:

```
test_puntatori.py::test_due_testimoni PASSED                             [ 33%]
test_puntatori.py::test_ordine_del_documento PASSED                      [ 66%]
test_puntatori.py::test_valore_mancante PASSED                           [100%]
```

`-x` è utile quando i fallimenti sono tanti e sono tutti conseguenza del primo:
correggi quello, rilancia, passa al successivo.

> **Il corso ha le sue impostazioni.** Nel `pyproject.toml` del corso c'è una
> sezione `[tool.pytest.ini_options]` con `addopts = "--import-mode=importlib -q"`:
> sono opzioni aggiunte a ogni lancio. Per questo nel corso l'uscita è sempre
> corta. Anche `manink` ha la sua sezione, come vedremo fra poco.

## 6. Molti casi, un test solo: `parametrize`

Spesso vuoi controllare la stessa cosa su molti ingressi. Potresti scrivere
molti `assert` nella stessa funzione, ma al primo che fallisce la funzione si
ferma e degli altri non sai niente. pytest offre un modo migliore: lo hai già
incontrato nei test della settimana 2, per `banda_n`.

Nella cartella di prova crea `banda.py`, con un errore nascosto (`>` invece di
`>=` sulla soglia 0.65):

```python
def banda_n(x):
    """Decimale -> banda N: >= 0.85 critica, >= 0.65 alta, >= 0.45 media, sotto bassa."""
    if x >= 0.85:
        return "critica"
    if x > 0.65:
        return "alta"
    if x >= 0.45:
        return "media"
    return "bassa"
```

e `test_banda.py`:

```python
import pytest

from banda import banda_n


@pytest.mark.parametrize("x, attesa", [
    (0.95, "critica"),
    (0.70, "alta"),
    (0.50, "media"),
    (0.10, "bassa"),
])
def test_banda(x, attesa):
    assert banda_n(x) == attesa
```

Riga per riga:

- `@pytest.mark.parametrize(...)` è un **decoratore**: la riga che comincia
  con `@` sopra una `def` (l'hai vista con `@dataclass`). Questo dice a pytest:
  «lancia la funzione qui sotto una volta per ogni elemento della lista»;
- il primo argomento, `"x, attesa"`, è una stringa con i nomi dei parametri,
  separati da virgole;
- il secondo è la lista dei casi: ogni tupla dà un valore a `x` e uno a
  `attesa`;
- la funzione riceve `x` e `attesa` come argomenti normali.

```bash
pytest -v test_banda.py
```

```
test_banda.py::test_banda[0.95-critica] PASSED                           [ 25%]
test_banda.py::test_banda[0.7-alta] PASSED                               [ 50%]
test_banda.py::test_banda[0.5-media] PASSED                              [ 75%]
test_banda.py::test_banda[0.1-bassa] PASSED                              [100%]
```

Quattro test distinti, ciascuno con il suo nome fra parentesi quadre. Tutti
verdi: **eppure la funzione è sbagliata.** Nessuno dei casi tocca la soglia
0.65, che è proprio dove sta l'errore.

Aggiungi il caso `(0.65, "alta"),` alla lista e rilancia, senza `-v`:

```
test_banda.py ..F..                                                      [100%]

=================================== FAILURES ===================================
____________________________ test_banda[0.65-alta] _____________________________

x = 0.65, attesa = 'alta'
...
>       assert banda_n(x) == attesa
E       AssertionError: assert 'media' == 'alta'
E         
E         - alta
E         + media
```

Con le stringhe pytest mostra le differenze come un confronto fra versioni:
la riga con `-` è quella attesa, la riga con `+` quella ottenuta. E sopra ti
ricorda i valori dei parametri: `x = 0.65, attesa = 'alta'`.

## 7. Scegliere i casi

L'esempio di `banda_n` contiene la lezione più importante di oggi: **un test
vale quanto i casi che sceglie.** Quattro casi «comodi» non hanno visto un
errore che un solo caso ben scelto ha trovato subito.

Per ogni funzione chiediti:

1. **Il caso tipico.** Quello della docstring: `"#T1 #T2"`. Serve, ma da solo
   non basta.
2. **I confini.** Dove il comportamento cambia: le soglie (`0.85`, `0.65`,
   `0.45`), e il valore subito sotto (`0.84`, `0.64`, `0.44`). Gli errori
   `>` / `>=` vivono lì e solo lì.
3. **Il vuoto.** `""`, `[]`, `{}`, un file vuoto, una cartella vuota.
4. **Il niente.** `None`, se la funzione può riceverlo (un attributo che manca:
   `el.get("wit")` restituisce `None`).
5. **Ciò che va escluso.** Se la docstring dice «solo i riferimenti locali»,
   dai un valore che contiene anche un riferimento esterno
   (`"#T2 http://example.org/a"`).
6. **Ciò che va conservato.** Se la docstring dice «nell'ordine in cui
   compaiono», dai un ingresso che *non* è già in ordine (`"#T2 #T1"`).

Ogni frase della docstring è una promessa; per ogni promessa serve almeno un
caso che la metterebbe in crisi se fosse falsa.

## 8. Nel tuo codice

**La funzione.** In
[guardia_puntatori.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_puntatori.py)
(righe 32–33) c'è la funzione da cui viene quella di oggi:

```python
def toks(v):
    return [t[1:] for t in (v or "").split() if t.startswith("#")]
```

Non ha docstring e non ha test: quello che fa lo sai solo leggendo la riga. Le
tre promesse nascoste (gestisce `None`, tiene solo i `#`, toglie il `#`)
sono esattamente quelle che i test del paragrafo 3 e gli esercizi di oggi
rendono esplicite.

E in
[tools/impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py)
(righe 35–36) c'è la `banda_n` originale, in una riga:

```python
def n_band_of(x):   # decimale -> banda N
    return "critica" if x >= 0.85 else "alta" if x >= 0.65 else "media" if x >= 0.45 else "bassa"
```

Tre soglie, tre possibili errori `>` / `>=`: almeno sei casi di confine.

**I test di manink.** Il pacchetto `manink` ha test veri, nella cartella
`tests/`. In
[tests/test_uscite.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_uscite.py)
(righe 10–14):

```python
def test_uscite_complete(risultato, tmp_path):
    rapporto.tutto(risultato, str(tmp_path))
    for f in ("analisi.json", "segmenti.csv", "proposte_tei.xml", "rapporto.html",
              "c2_inchiostri.png", "c2_mani.png", "c2_strato_ink2.png"):
        assert (tmp_path / f).exists(), f
```

- `def test_uscite_complete(...)`: il nome dice che cosa si promette, «le uscite
  sono complete». Gli argomenti `risultato` e `tmp_path` sono *fixture*: li
  vediamo domani;
- `rapporto.tutto(...)` produce tutti i file di uscita nella cartella;
- il ciclo controlla, file per file, che esista;
- `, f` è il messaggio dell'`assert`: se manca un file, l'errore dice *quale*.
  Senza, leggeresti solo `assert False`.

In [tests/test_mani.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_mani.py)
(righe 26–29) c'è lo stesso trucco con una tupla come messaggio:

```python
    assert len(set(trovate)) == 2
    for m in set(trovate):
        sel = vere[trovate == m]
        assert (sel == sel[0]).mean() >= 0.9, (m, sel)
```

«Le mani trovate sono due, e per ciascuna almeno il 90% delle righe
corrisponde alla stessa mano vera.» Se fallisce, il messaggio mostra quale mano
e quali righe.

Infine il
[pyproject.toml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/pyproject.toml)
di manink (righe 42–44):

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["tests"]
```

- `testpaths`: lanciando `pytest` dalla radice, i test si cercano in `tests/`;
- `pythonpath`: aggiunge `tests/` ai percorsi di Python. È per questo che i
  test possono scrivere `import sintetico` (un file dentro `tests/`, che
  leggeremo mercoledì).

## 9. Come funzionano gli esercizi di questa settimana

Fin qui gli esercizi erano funzioni da scrivere, e i test del corso le
controllavano. Questa settimana è il contrario: **scrivi tu i test**, e il
corso controlla i tuoi test.

Apri `moduli/08-verificare/esercizi.py`. Troverai funzioni come questa:

```python
def verifica_puntatori(f):
    """Test per una funzione f(valore) che fa questo:

        Gli identificatori a cui punta un attributo come @wit o @ana.
        ...
    """
    raise NotImplementedError("tocca a te")
```

`verifica_puntatori` è un test, con una sola differenza rispetto a quelli del
paragrafo 3: la funzione da controllare non la importi, **la ricevi come
argomento `f`**. Dentro scrivi gli `assert` su `f`:

```python
    assert f("#T1 #T2") == ["T1", "T2"]
```

Il file `test_esercizi.py` del corso prende il tuo `verifica_puntatori` e lo
lancia più volte, ogni volta con una `f` diversa, tutte nel file
[`bersagli.py`](bersagli.py):

- una volta con la **versione giusta** di `puntatori`: il tuo test deve
  passare. Se fallisce, hai scritto un `assert` che chiede una cosa sbagliata;
- poi con alcune **versioni sbagliate**, ognuna con un errore tipico (molti
  sono errori che l'AI commette davvero): il tuo test deve **diventare rosso**
  con ciascuna. Rosso vuol dire: un `assert` fallisce, oppure scatta un errore
  qualsiasi.

Se una versione sbagliata passa il tuo test, pytest te lo dice così:

```
____________________ test_g1_puntatori_boccia[prende-tutto] ____________________
Il tuo test lascia passare la versione sbagliata «prende-tutto», che prende anche i valori senza '#', come un URL esterno, e ne taglia la prima lettera. Aggiungi un assert che se ne accorga.
```

Questa tecnica ha un nome: si chiama **test per mutazioni**. Si prende la
funzione giusta, la si «muta» con un piccolo errore, e si controlla che i test
se ne accorgano. Se una mutazione sopravvive, ai test manca un caso. È
esattamente il principio della suite di regressione del Castello, che leggeremo
giovedì: «i dati buoni devono passare, quelli cattivi devono essere respinti».

> **Come lavorare.** Scrivi il test partendo dalla docstring, che è identica a
> quella della versione giusta, **senza** aprire `bersagli.py`. Lancia i test.
> Solo se una versione sbagliata sopravvive, leggi la descrizione nel messaggio
> (e, se serve, la versione sbagliata in `bersagli.py`) e aggiungi il caso che
> manca. È lo stesso lavoro che farai con il codice dell'AI: lì nessuno ti
> darà l'elenco degli errori.

## 10. Gli esercizi di oggi

Sezione `G1` di `esercizi.py`.

### Esercizio 1 · `verifica_puntatori`

Scrivi gli `assert` per una funzione `f` che fa ciò che dice la docstring. Le
versioni sbagliate da bocciare sono quattro. Rileggi il paragrafo 7: per ogni
promessa della docstring, un caso.

<details>
<summary>Suggerimento 1 · quali promesse ci sono</summary>

La docstring promette: (a) toglie il `#`; (b) tiene solo i valori che
cominciano con `#`; (c) conserva l'ordine; (d) `None` e `""` danno `[]`. Ti
serve almeno un `assert` per ciascuna. Per (c) l'ingresso non deve essere già
in ordine alfabetico; per (d) controlla che il risultato sia proprio `[]`, non
soltanto «qualcosa di vuoto».
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    assert f("#T1 #T2") == ["T1", "T2"]
    assert f("#T2 #T1") == ["T2", "T1"]  # l'ordine del documento conta
    assert f("#T2 http://example.org/a") == ["T2"]
    assert f(None) == []
    assert f("") == []
```
</details>

### Esercizio 2 · `casi_banda`

Qui non scrivi `assert`: scrivi **la tabella dei casi**, cioè la lista che
metteresti in un `parametrize`. `casi_banda()` deve restituire una lista di
coppie `(x, attesa)` per `banda_n`. Il test del corso controlla che tutti i
casi siano giusti per la versione corretta, e che ognuna delle quattro
versioni sbagliate ne sbagli almeno uno.

<details>
<summary>Suggerimento 1</summary>

Gli errori possibili stanno sulle soglie. Per ogni soglia metti il valore
esatto della soglia e un valore appena sotto (per esempio `0.65` e `0.64`).
Aggiungi un caso tipico per ogni banda, se vuoi, e gli estremi `0.0` e `1.0`.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    return [
        (1.0, "critica"),
        (0.85, "critica"),
        (0.84, "alta"),
        (0.65, "alta"),
        (0.64, "media"),
        (0.45, "media"),
        (0.44, "bassa"),
        (0.0, "bassa"),
    ]
```
</details>

Lancia i test di oggi:

```bash
pytest moduli/08-verificare -k g1
```

Quando sono verdi, fai una prova che ti farà capire il meccanismo: togli dal
tuo `verifica_puntatori` l'`assert` con `"#T2 #T1"` e rilancia. Quale versione
sbagliata sopravvive? Poi rimettilo.

> **Per i curiosi.** Il test del corso lancia la tua tabella così:
> `for x, attesa in casi: assert banda_n(x) == attesa`. Nella tua cartella di
> prova puoi usarla in un vero `parametrize`:
> `@pytest.mark.parametrize("x, attesa", casi_banda())`.

## 11. Verifica e diario

1. Che cosa stampa `assert 3 > 2`?
2. pytest raccoglie un file chiamato `prove_banda.py`? E una funzione chiamata
   `controlla_banda` dentro `test_banda.py`?
3. In un fallimento, che cosa indicano la riga con `>` e le righe con `E`?
4. Una funzione ha la soglia `if x >= 0.5`. Quali due casi la mettono alla prova?

<details>
<summary>Risposte</summary>

1. Niente: un `assert` vero è silenzioso.
2. No in entrambi i casi: i file devono cominciare con `test_` e le funzioni con `test`.
3. La riga con `>` è l'istruzione che si è fermata; le righe con `E` spiegano l'errore, con i due valori confrontati.
4. `0.5` (deve stare sopra la soglia) e un valore appena sotto, come `0.49`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 9 · G1».
