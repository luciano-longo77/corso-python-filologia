# Settimana 1 · Giorno 1 · Python, il terminale e l'interprete

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- aprire il terminale e muoverti fra le cartelle;
- verificare quale versione di Python hai;
- usare l'interprete interattivo per provare istruzioni al volo;
- che cosa sono una *funzione*, un *valore* e una *tupla*, al livello che serve oggi;
- lanciare i test del corso e leggere il loro risultato.

---

## 1. Che cos'è Python, in pratica

Python è un programma che legge un testo scritto in un certo linguaggio e lo
esegue riga per riga. Quel testo si chiama *codice* e sta in file che finiscono
in `.py`. Quando una guardia del Castello controlla il TEI su GitHub, succede
esattamente questo: un computer lancia Python, Python legge il file
`whitespace_guard.py` ed esegue le istruzioni che contiene.

Python si usa in due modi:

1. **interattivo**: scrivi un'istruzione, premi Invio, vedi subito il risultato.
   È il modo per provare e capire;
2. **da file**: scrivi tante istruzioni in un file `.py` e le fai eseguire tutte
   insieme. È il modo in cui funzionano i tuoi script.

Oggi lavoriamo soprattutto nel primo modo.

## 2. Il terminale

Il terminale è una finestra in cui dai comandi al computer scrivendoli, invece
di cliccare.

- **Mac:** apri *Terminale* (Applicazioni → Utility → Terminale, oppure
  `Cmd+Spazio` e scrivi «Terminale»).
- **Windows:** apri *PowerShell* (menu Start, scrivi «PowerShell»).

Vedrai una riga che finisce con `%`, `$` o `>`: è il *prompt*, cioè il
terminale che aspetta un comando. Prova questi tre comandi, uno alla volta,
premendo Invio dopo ciascuno:

```bash
pwd
```

`pwd` (*print working directory*) ti dice in quale cartella ti trovi adesso.
Su Windows funziona lo stesso in PowerShell.

```bash
ls
```

`ls` elenca il contenuto della cartella in cui ti trovi.

```bash
cd Documents
```

`cd` (*change directory*) ti sposta in un'altra cartella. `cd ..` torna alla
cartella superiore. Se il nome contiene spazi, mettilo fra virgolette:
`cd "Il mio corso"`.

> **Trucco.** Scrivi le prime lettere di un nome e premi il tasto **Tab**: il
> terminale completa il nome da solo. Evita metà degli errori di battitura.

**Prova tu.** Usa `cd` per entrare nella cartella dove hai clonato il corso
(`corso-python-filologia`), poi `ls`. Devi vedere `README.md`, `moduli`,
`requirements.txt` e gli altri file.

## 3. Quale Python hai

Scrivi:

```bash
python3 --version
```

Su Windows il comando di solito è `python` invece di `python3`:

```bash
python --version
```

Risposta attesa: qualcosa come `Python 3.12.4`. Ti serve **almeno 3.11**.

Se il terminale risponde «command not found» o la versione è più vecchia,
installa Python 3.12 da [python.org/downloads](https://www.python.org/downloads/).
Su Windows, durante l'installazione, **spunta la casella «Add python.exe to PATH»**
nella prima schermata: senza quella spunta il terminale non trova Python.

> Da qui in avanti scrivo sempre `python3`. Se sei su Windows e funziona solo
> `python`, usa quello.

## 4. L'interprete interattivo

Scrivi soltanto:

```bash
python3
```

Compare qualcosa così:

```
Python 3.12.4 (main, ...) on darwin
Type "help", "copyright", "credits" or "license" for more information.
>>>
```

Quei tre segni `>>>` sono il prompt di Python: adesso non stai più parlando con
il terminale, ma con Python. Prova, una riga alla volta:

```python
>>> 2 + 3
5
>>> 7 * 6
42
>>> "Castello" + " dell'anima"
"Castello dell'anima"
>>> "teresa".upper()
'TERESA'
>>> len("Castello")
8
```

(Le righe con `>>>` le scrivi tu; quelle senza sono la risposta di Python.)

Che cosa hai visto:

- `2 + 3`, `7 * 6`: Python fa i conti.
- `"Castello"`: un testo fra virgolette si chiama **stringa**. Le virgolette
  possono essere doppie o semplici, `"ciao"` e `'ciao'` sono la stessa cosa.
- `+` fra due stringhe le **attacca**.
- `"teresa".upper()`: `upper` è un'operazione che si può chiedere a una stringa
  (si chiama *metodo*): restituisce lo stesso testo in maiuscolo. Le parentesi
  tonde alla fine dicono «eseguilo».
- `len("Castello")`: `len` è una **funzione** che conta gli elementi; per una
  stringa, i caratteri.

Per uscire dall'interprete scrivi `exit()` e premi Invio (oppure `Ctrl+D` su
Mac, `Ctrl+Z` e Invio su Windows).

## 5. Valori e variabili

Una **variabile** è un nome che dai a un valore, per riusarlo dopo:

```python
>>> testimone = "T1"
>>> carte = 112
>>> testimone
'T1'
>>> carte + 4
116
```

Il segno `=` **non** vuol dire «è uguale»: vuol dire «da adesso il nome
`testimone` indica il valore `"T1"`». Per *chiedere* se due cose sono uguali si
usano due uguali, `==`:

```python
>>> carte == 112
True
>>> carte == 113
False
```

`True` e `False` (con la maiuscola) sono i due valori di verità: vero e falso.
Si usano per prendere decisioni. Gli altri confronti sono `!=` (diverso), `<`,
`>`, `<=` (minore o uguale), `>=` (maggiore o uguale).

## 6. Le tuple

Una **tupla** è una piccola sequenza di valori fra parentesi tonde, separati da
virgole:

```python
>>> versione = (3, 12, 4)
>>> versione[0]
3
>>> versione[1]
12
>>> versione[2]
4
```

Le parentesi quadre con un numero prendono un elemento: **si conta da 0**, non
da 1. È la prima cosa strana di Python e di quasi tutti i linguaggi: il primo
elemento è `[0]`.

Due tuple si confrontano **elemento per elemento, da sinistra**, come si
confrontano le parole in ordine alfabetico:

```python
>>> (3, 12, 4) >= (3, 11)
True
>>> (3, 10, 9) >= (3, 11)
False
```

Nel primo caso: il primo elemento è uguale (3 e 3), allora Python guarda il
secondo: 12 è più grande di 11, quindi vero. Il terzo elemento non serve più.

Python ti dice la sua versione proprio come tupla:

```python
>>> import sys
>>> sys.version_info[:3]
(3, 12, 4)
```

`import sys` carica un *modulo*, cioè un pacchetto di strumenti già pronti, che
si chiama `sys`. `[:3]` vuol dire «i primi tre elementi»: lo vedremo meglio la
settimana prossima.

## 7. Nel tuo codice

Nel pacchetto `manink`, il file
[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py)
(righe 11–14) contiene questo:

```python
if sys.version_info >= (3, 11):
    import tomllib
else:  # pragma: no cover
    import tomli as tomllib
```

Adesso puoi leggerlo: «se la versione di Python è almeno 3.11, carica il modulo
`tomllib` (che da quella versione è incluso in Python); altrimenti carica
`tomli`, che fa la stessa cosa ma va installato a parte, e chiamalo comunque
`tomllib`». È lo stesso confronto fra tuple che hai appena provato.

Nota anche:
- `if ... :` e `else:` scelgono quale strada prendere;
- le righe sotto `if` e sotto `else` sono **rientrate** di quattro spazi. In
  Python il rientro non è estetica: indica che cosa appartiene a che cosa.
- `# pragma: no cover` è un **commento**: tutto ciò che segue `#` su una riga
  viene ignorato da Python. Serve a chi legge.

## 8. Le funzioni, quanto basta per gli esercizi

Una **funzione** è un pezzo di codice con un nome, che riceve dei valori e ne
restituisce uno. Ecco una funzione completa:

```python
def raddoppia(numero):
    """Restituisce il doppio di numero."""
    return numero * 2
```

Riga per riga:

1. `def` dice «sto definendo una funzione»; `raddoppia` è il nome; fra
   parentesi c'è il **parametro**, cioè il nome che il valore ricevuto avrà
   dentro la funzione; i **due punti** finali sono obbligatori.
2. Il testo fra tre virgolette è la **docstring**: la descrizione di che cosa fa
   la funzione. Non viene eseguita.
3. `return` restituisce il risultato a chi ha chiamato la funzione.

Tutto ciò che appartiene alla funzione è rientrato di quattro spazi.

Una volta definita, la funzione si usa (si *chiama*) così:

```python
>>> raddoppia(21)
42
```

**Prova tu**: nell'interprete scrivi la funzione riga per riga. Dopo la riga con
`def` vedrai `...` invece di `>>>`: Python aspetta il resto. Scrivi le righe
rientrate (quattro spazi all'inizio), poi una riga vuota per chiudere. Infine
chiama `raddoppia(21)`.

Negli esercizi di questo corso la prima riga e la docstring le trovi già
scritte; tu scrivi il corpo, cioè le righe con il `return`.

Due dettagli che compaiono negli esercizi:

```python
def versione_ok(versione, minima=(3, 11)):
```

- `minima=(3, 11)` è un **valore predefinito**: se chi chiama la funzione non
  lo specifica, `minima` vale `(3, 11)`.

```python
def versione_ok(versione: tuple, minima: tuple = (3, 11)) -> bool:
```

- `: tuple` e `-> bool` sono **annotazioni**: dicono a chi legge che tipo di
  valore ci si aspetta in entrata e in uscita. Python non le controlla, sono
  documentazione. Le trovi spesso nel codice di `manink`.

## 9. Preparare l'ambiente del corso (una volta sola)

Questa parte la spiega bene il giorno 2; oggi fai solo i comandi, in
ordine, dentro la cartella `corso-python-filologia`.

Mac:

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

Windows (PowerShell):

```bash
python -m venv .venv
```

```bash
.venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
```

Dopo il secondo comando, all'inizio della riga del terminale compare `(.venv)`.
Il terzo scarica e installa pytest, lxml e le altre librerie del corso: ci
mette un minuto. Se Windows rifiuta il secondo comando con un errore che parla
di *execution policy*, lancia prima
`Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` e rispondi «S».

> **Ogni volta che riapri il terminale** devi rifare solo il secondo comando
> (`source .venv/bin/activate` o `.venv\Scripts\Activate.ps1`). Se non vedi
> `(.venv)` all'inizio della riga, i test non trovano le librerie.

## 10. Gli esercizi di oggi

Apri il file `moduli/00-ambiente/esercizi.py` con un editor di testo (va bene
anche TextEdit o il Blocco note, ma dal giorno 4 useremo VS Code). Troverai
funzioni come questa:

```python
def saluto(nome: str) -> str:
    """Restituisce "Ciao, " seguito dal nome e da un punto esclamativo.

    saluto("Teresa") -> "Ciao, Teresa!"
    """
    raise NotImplementedError("tocca a te")
```

La riga `raise NotImplementedError("tocca a te")` è un segnaposto: vuol dire
«questa funzione non è ancora scritta». Il tuo compito è **cancellarla** e
scrivere al suo posto il codice giusto, con lo stesso rientro di quattro spazi.

### Esercizio 1 · `saluto`

Deve restituire `"Ciao, Teresa!"` se riceve `"Teresa"`. Ti basta attaccare tre
stringhe con `+`.

<details>
<summary>Suggerimento (aprilo solo se sei bloccato)</summary>

```python
    return "Ciao, " + nome + "!"
```
</details>

### Esercizio 2 · `versione_ok`

Deve restituire `True` se `versione` è almeno `minima`, altrimenti `False`.
Rileggi il paragrafo 6: basta una riga con `return` e un confronto.

<details>
<summary>Suggerimento</summary>

Un confronto produce già `True` o `False`: non serve un `if`. Scrivi `return`
seguito dal confronto fra `versione` e `minima` con l'operatore «maggiore o uguale».
</details>

### Esercizio 3 · `versione_testo`

Riceve una tupla di tre numeri come `(3, 12, 4)` e deve restituire la stringa
`"3.12.4"`.

Qui c'è un ostacolo: `+` attacca stringhe a stringhe, ma `versione[0]` è un
numero. Prova nell'interprete:

```python
>>> "versione " + 3
TypeError: can only concatenate str (not "int") to str
```

Python si rifiuta: non attacca un testo e un numero. Bisogna trasformare il
numero in testo con `str()`:

```python
>>> "versione " + str(3)
'versione 3'
```

Ora hai tutto: prendi i tre elementi con `[0]`, `[1]`, `[2]`, trasformali con
`str()` e attaccali con dei punti in mezzo.

<details>
<summary>Suggerimento</summary>

```python
    return str(versione[0]) + "." + str(versione[1]) + "." + str(versione[2])
```

Sembra lungo? Lo è. La settimana prossima vedremo un modo più compatto.
</details>

## 11. Lanciare i test e leggere il risultato

Salva il file. Nel terminale, dalla cartella `corso-python-filologia` e con
`(.venv)` attivo, lancia i test di oggi:

```bash
pytest moduli/00-ambiente -k g1
```

`-k g1` vuol dire «solo i test il cui nome contiene g1», cioè quelli del giorno 1.

**Se tutto è giusto** vedi qualcosa come:

```
....                                                       [100%]
4 passed, 13 deselected in 0.05s
```

Ogni punto è un test superato. *Deselected* sono i test degli altri giorni,
che oggi non contano.

**Se qualcosa è sbagliato** vedi una `F` al posto di un punto e un rapporto
come questo:

```
_______________________ test_g1_versione_testo ________________________
    def test_g1_versione_testo(es):
>       assert es.versione_testo((3, 12, 1)) == "3.12.1"
E       AssertionError: assert '3121' == '3.12.1'
```

Si legge così:
- la riga con `>` è il controllo che è fallito: il test ha chiamato
  `versione_testo((3, 12, 1))` e si aspettava `"3.12.1"`;
- la riga con `E` dice che cosa è successo davvero: la tua funzione ha
  restituito `'3121'`. Hai dimenticato i punti.

Se invece vedi `NotImplementedError: tocca a te`, quella funzione non l'hai
ancora scritta (o non hai salvato il file).

Se vedi `IndentationError` o `SyntaxError`, Python non riesce nemmeno a leggere
il file: di solito è un rientro sbagliato (tre spazi invece di quattro, o un
tab) oppure mancano i due punti dopo `def ...` o dopo `if ...`. Il messaggio
indica il numero di riga.

Correggi, salva, rilancia: è il ciclo normale di lavoro, anche per chi
programma da anni.

## 12. Verifica e diario

Prima di chiudere, rispondi a mente (le risposte sono in fondo):

1. Che differenza c'è fra `=` e `==`?
2. Che cosa restituisce `(3, 9) >= (3, 11)`?
3. Che cosa restituisce `("T1", "T2", "Tc")[2]`?
4. Che cosa fa la riga `raise NotImplementedError("tocca a te")`?

Poi scrivi una riga in `DIARIO.md` alla voce «Settimana 1 · G1»: che cosa hai
capito, che cosa no.

<details>
<summary>Risposte</summary>

1. `=` dà un nome a un valore; `==` chiede se due valori sono uguali e risponde `True` o `False`.
2. `False`: il primo elemento è uguale, il secondo è 9 contro 11.
3. `"Tc"`: si conta da 0, quindi `[2]` è il terzo elemento.
4. Interrompe la funzione con un errore: è il segnaposto da sostituire con il tuo codice.
</details>
