# Settimana 1 · Giorno 4 · L'editor e Git dal terminale

**Tempo:** circa un'ora: 30 minuti di installazione e prove, 25 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- lavorare in VS Code con l'ambiente del corso collegato;
- usare ruff per trovare errori prima ancora di lanciare il codice;
- fare il ciclo base di Git dal terminale: vedere che cosa è cambiato, salvare
  una versione, mandarla su GitHub;
- che cos'è un metodo come `endswith` e un attributo come `.stem`.

---

## 1. Perché un editor vero

Un editor di testo semplice va bene per leggere, ma per scrivere codice ne
serve uno che capisca Python: che colori le parole chiave, segnali gli errori
mentre scrivi, completi i nomi e ti faccia saltare alla definizione di una
funzione. Usiamo **Visual Studio Code** (VS Code), gratuito.

### Installazione

1. Scaricalo da [code.visualstudio.com](https://code.visualstudio.com/) e installalo.
2. Aprilo e scegli **File → Open Folder**, poi la cartella `corso-python-filologia`.
3. Nella barra a sinistra clicca l'icona dei quattro quadratini (*Extensions*),
   cerca e installa **Python** (di Microsoft) e **Ruff** (di Astral).
4. Premi `Cmd+Shift+P` (Mac) o `Ctrl+Shift+P` (Windows), scrivi
   **Python: Select Interpreter** e scegli quello che contiene `.venv`.

Il punto 4 è importante: dice a VS Code di usare l'ambiente del corso, con le
sue librerie. Se lo salti, VS Code sottolinea in rosso `import lxml` come se
la libreria non esistesse.

### Il terminale dentro l'editor

Dal menu **Terminal → New Terminal** si apre un terminale in basso, già nella
cartella del progetto e, se hai fatto il punto 4, già con `(.venv)` attivo. Da
oggi puoi lavorare tutto lì.

### Tre cose da provare subito

- Apri `moduli/00-ambiente/esercizi.py`, passa il mouse sopra il nome di una
  funzione: compare la sua docstring.
- Tieni premuto `Cmd` (Mac) o `Ctrl` (Windows) e clicca su `Path` in una riga
  `import`: l'editor ti porta al codice di `Path` nella libreria standard. Per
  tornare indietro: `Ctrl+-` (Mac) o `Alt+←` (Windows).
- Scrivi apposta un errore, per esempio togli i due punti alla fine di una
  riga `def`: l'editor la sottolinea in rosso prima ancora che tu lanci
  qualcosa. Poi rimettili.

## 2. ruff: un correttore per il codice

**ruff** è un programma che legge il codice senza eseguirlo e segnala errori e
cattive abitudini, come un correttore ortografico. L'hai già installato con
`requirements.txt`. Dal terminale:

```bash
ruff check moduli/00-ambiente
```

Se tutto va bene risponde `All checks passed!`. Altrimenti elenca i problemi:

```
moduli/00-ambiente/esercizi.py:12:5: F841 Local variable `x` is assigned to but never used
```

Si legge: file, riga 12, colonna 5, codice dell'errore `F841`, descrizione
(«hai creato la variabile `x` ma non la usi mai»). I codici che vedrai più spesso:

| Codice | Che cosa vuol dire |
|---|---|
| `F401` | hai importato qualcosa che non usi |
| `F841` | hai creato una variabile che non usi |
| `F821` | usi un nome che non esiste (spesso un errore di battitura) |
| `E401` | più import sulla stessa riga |
| `I001` | gli import non sono in ordine |

Con l'estensione Ruff installata, VS Code ti mostra questi avvisi sottolineati
direttamente nel file.

**Prova tu** su un tuo repository (se l'hai clonato accanto al corso):

```bash
ruff check ../castello-anima-TEI-IA/tools
```

Leggi le prime dieci segnalazioni. Troverai molti `E401`: sono le righe come
`import sys, csv, argparse`, che il tuo codice usa in 20 file. Funzionano, ma la
convenzione è un import per riga. Non correggere niente nei tuoi repository per
ora: oggi serve solo a imparare a leggere le segnalazioni.

## 3. Git: le idee che servono

**Git** tiene la storia di una cartella: ogni volta che decidi, salva una
fotografia di tutti i file, con un messaggio che spiega che cosa è cambiato.
Una fotografia si chiama **commit**. **GitHub** è il sito che conserva una
copia di questa storia online.

Il ciclo di lavoro ha tre tempi:

1. **modifichi** i file normalmente;
2. **scegli** quali modifiche entrano nella prossima fotografia (`git add`);
3. **scatti** la fotografia con un messaggio (`git commit`).

E quando vuoi, **mandi** le fotografie nuove su GitHub (`git push`) o **prendi**
quelle che ci sono online (`git pull`).

Quando carichi file dal sito di GitHub con «Upload files» e premi «Commit
changes», stai facendo i punti 2 e 3 in un colpo solo, dal browser.

## 4. I comandi, uno per uno

Se non l'hai ancora fatto, segui la sezione sulla GitHub CLI che ti ho dato
(`gh auth login`) e clona il corso con `gh repo clone`. Poi, dentro la cartella:

```bash
git status
```

Ti dice in quale ramo sei e quali file hai modificato. È il comando più utile:
lancialo spesso, non cambia niente.

Ora scrivi la tua riga di oggi in `DIARIO.md` e salva. Poi:

```bash
git status
```

`DIARIO.md` compare in rosso fra i file modificati.

```bash
git diff
```

Mostra **che cosa** è cambiato, riga per riga: in verde con `+` le righe
aggiunte, in rosso con `-` quelle tolte. Si esce premendo `q`.

```bash
git add DIARIO.md
```

Mette `DIARIO.md` nella prossima fotografia. Un nuovo `git status` lo mostra in
verde.

```bash
git commit -m "Diario: settimana 1, giorni 1-4"
```

Scatta la fotografia. Il testo fra virgolette è il messaggio: scrivilo in modo
che fra sei mesi tu capisca che cosa hai fatto.

```bash
git log --oneline
```

Elenca le fotografie, una per riga, dalla più recente. Si esce con `q`.

```bash
git push
```

Manda i commit nuovi su GitHub. Ricarica la pagina del repository nel browser:
trovi il tuo messaggio accanto a `DIARIO.md`.

> **Se `git push` viene rifiutato** con un messaggio che parla di *fetch first*
> o *rejected*, vuol dire che su GitHub c'è qualcosa che tu non hai in locale
> (per esempio un file caricato dal browser). Lancia prima `git pull`, poi di
> nuovo `git push`.

> **Se git ti chiede nome ed email** al primo commit, rispondi con questi due
> comandi, usando i tuoi dati, poi ripeti il commit:
> `git config --global user.name "Nome Cognome"` e
> `git config --global user.email "indirizzo@esempio.it"`.

## 5. Metodi e attributi

Gli esercizi di oggi usano due cose che hai già incontrato senza nome.

Un **metodo** è un'operazione che si chiede a un valore, con il punto e le
parentesi: `"teresa".upper()`, `riga.strip()`. Oggi ti serve `endswith`:

```python
>>> "migrate.py".endswith(".py")
True
>>> "README.md".endswith(".py")
False
```

Un **attributo** è un'informazione che un valore porta con sé: si scrive con il
punto ma **senza** parentesi, perché non esegue niente, legge soltanto. Gli
oggetti `Path` ne hanno di utilissimi:

```python
>>> from pathlib import Path
>>> p = Path("build/migrate.py")
>>> p.name
'migrate.py'
>>> p.stem
'migrate'
>>> p.suffix
'.py'
>>> p.parent
PosixPath('build')
```

- `name`: il nome del file con l'estensione;
- `stem`: il nome senza estensione;
- `suffix`: l'estensione, con il punto;
- `parent`: la cartella che lo contiene.

## 6. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`, da scrivere in VS Code.

### Esercizio 1 · `nome_modulo`

Da `"build/migrate.py"` deve restituire `"migrate"`: il nome con cui il file si
importerebbe. Una riga, con uno degli attributi del paragrafo 5.

<details>
<summary>Suggerimento</summary>

`return Path(percorso).stem`
</details>

### Esercizio 2 · `e_script_python`

Deve restituire `True` se il percorso finisce in `.py`, altrimenti `False`.

<details>
<summary>Suggerimento</summary>

`return percorso.endswith(".py")`. Non serve un `if`: `endswith` restituisce
già `True` o `False`.
</details>

```bash
pytest moduli/00-ambiente -k g4
```

```bash
ruff check moduli/00-ambiente
```

Quando sono verdi tutti e due, fai un commit del tuo lavoro con il ciclo del
paragrafo 4 (questa volta `git add moduli/00-ambiente/esercizi.py DIARIO.md`) e
un `git push`.

## 7. Verifica e diario

1. Che cosa fa `git status`? Può fare danni?
2. Qual è la differenza fra `git commit` e `git push`?
3. Che cosa ti dice la segnalazione `F401` di ruff?
4. `Path("tei/text/castello.xml").suffix` che cosa restituisce?

<details>
<summary>Risposte</summary>

1. Mostra il ramo corrente e i file modificati. Non modifica niente, quindi non può fare danni.
2. `commit` salva una versione nella storia sul tuo computer; `push` la manda su GitHub.
3. Che hai importato qualcosa che poi non usi.
4. `'.xml'`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 1 · G4», e falla entrare
nel commit.
