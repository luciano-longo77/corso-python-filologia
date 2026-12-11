# Settimana 7 · Giorno 1 · Anatomia di un workflow

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa succede davvero, su GitHub, fra il tuo `git push` e la spunta verde
  o la X rossa;
- le parole del mestiere: *workflow*, *evento*, *job*, *passo*, *runner*, *action*;
- leggere il YAML, la lingua in cui sono scritti i workflow, e soprattutto il
  suo **rientro**;
- leggere riga per riga il tuo `csv-dal-log.yml`;
- orientarti nella scheda **Actions** del browser: trovare un'esecuzione,
  aprire il passo che ha fallito, scaricare un allegato.

---

## 1. Che cosa succede dopo il push

Nella settimana 1 hai scoperto che le guardie del Castello finiscono con un
*codice d'uscita*: 0 se tutto va bene, un altro numero se qualcosa non va. E
che quel codice decide la spunta verde o la X rossa su GitHub. Oggi guardiamo
il pezzo che mancava: **chi** lancia le guardie, e **quando**.

Il meccanismo si chiama **GitHub Actions**. In parole semplici:

1. tu mandi dei commit su GitHub (con `git push`, o con «Upload files» e
   «Commit changes» dal browser: per GitHub è la stessa cosa);
2. GitHub guarda nella cartella `.github/workflows/` del repository e cerca i
   file che dicono «quando succede questo, fai quest'altro»;
3. per ognuno di quei file che riguarda ciò che è appena successo, GitHub
   accende un computer nuovo in un suo centro di calcolo, ci copia il tuo
   repository, ci installa Python e lancia i comandi scritti nel file;
4. ogni comando finisce con un codice d'uscita. Se tutti danno 0, spunta verde;
   se uno dà un altro numero, X rossa, e GitHub ti manda una mail;
5. il computer viene spento e cancellato. Della prova resta solo il resoconto
   (il *log*) e gli eventuali file allegati.

Il punto 3 è quello che più sorprende all'inizio: il computer è **nuovo ogni
volta** e non ha niente di tuo. Non ha le librerie che hai installato tu, non
ha il tuo `.venv`, non ha i file che non hai mandato su GitHub. Tutto quello che
serve va chiesto esplicitamente nel file. È per questo che i workflow sono
anche ottime *istruzioni di installazione*: dicono, nero su bianco, tutto ciò
che serve per far girare il tuo codice da zero.

## 2. Le parole del mestiere

Ti serviranno tutta la settimana. Leggile ora una volta, poi tornaci quando
servono.

| Parola | Che cos'è | Nel file |
|---|---|---|
| **workflow** | un file `.yml` in `.github/workflows/`: una procedura automatica completa | il file intero |
| **evento** | ciò che fa partire il workflow: un push, una pull request, un clic su un pulsante | sotto `on:` |
| **job** | un gruppo di passi che gira sullo stesso computer, dall'inizio alla fine | sotto `jobs:` |
| **passo** (*step*) | un singolo comando, o una singola action | sotto `steps:`, ogni voce con `-` |
| **runner** | il computer usa-e-getta su cui gira un job | `runs-on: ubuntu-latest` |
| **action** | un passo già pronto, scritto da altri, che si richiama per nome | `uses: actions/checkout@v4` |
| **esecuzione** (*run*) | una singola volta in cui il workflow è partito, con il suo esito | nella scheda Actions |
| **artefatto** (*artifact*) | un file allegato a un'esecuzione, da scaricare | `actions/upload-artifact` |

Un workflow può avere più job; ogni job ha i suoi passi. I passi di un job
girano **in ordine**, uno dopo l'altro, sullo stesso computer: se il passo 3
crea un file, il passo 4 lo trova. Due job diversi, invece, girano su due
computer diversi e non si vedono.

> **`ubuntu-latest`.** *Ubuntu* è una versione di Linux. Anche se tu lavori su
> Mac o Windows, i tuoi workflow girano su Linux. Per gli script Python cambia
> pochissimo; cambiano i comandi del terminale (per esempio `apt-get` per
> installare programmi come `xmllint` e `jing`, che vedi in `validate-text.yml`).

## 3. Dove deve stare un workflow

GitHub cerca i workflow **soltanto** in una cartella: `.github/workflows/`, alla
**radice** del repository. Un file `.yml` messo in qualunque altro posto è, per
GitHub, un file di testo come un altro.

Il punto all'inizio di `.github` fa sì che, su Mac e Linux, la cartella sia
*nascosta*: il Finder e `ls` non la mostrano. Per vederla:

- nel terminale, `ls -a` (l'opzione `-a` vuol dire «anche i nascosti»);
- nel Finder del Mac, `Cmd+Shift+.` (il tasto punto);
- in Esplora file di Windows, scheda *Visualizza* → *Elementi nascosti*;
- in VS Code e sul sito di GitHub la cartella si vede sempre.

Questo spiega un fatto del tuo repository `AI-assisted-transcription-protocol`.
Il workflow `csv-dal-log.yml` oggi sta in `Archive/.github/workflows/`, cioè
**dentro** `Archive/`, non alla radice. Il tuo stesso
[CHANGELOG.md](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/CHANGELOG.md?plain=1#L193)
(riga 193) lo dice con precisione: «Spostare il workflow in `Archive/` lo
disattiva». Lo leggiamo lo stesso, perché è il più chiaro dei tuoi workflow:
se un giorno volessi riattivarlo, basterebbe rimetterlo in `.github/workflows/`
alla radice e correggere i percorsi (che oggi direbbero `data/...` invece di
`Archive/data/...`).

> **Upload dal browser.** Se carichi un workflow con «Add file → Upload files»,
> la cartella `.github` va creata nel percorso: nel campo del nome scrivi
> `.github/workflows/nome.yml` (GitHub crea le cartelle quando scrivi la `/`).
> Trascinare un file nella pagina principale lo mette alla radice, dove non
> funziona.

## 4. YAML, la lingua dei workflow

I workflow sono scritti in **YAML** (si pronuncia «iàmel»), un formato di testo
per descrivere dati annidati. Non è Python, ma gli assomiglia in una cosa
fondamentale: **il rientro conta**.

### Chiave e valore

La forma di base è `chiave: valore`, con uno spazio dopo i due punti:

```yaml
name: CSV dal log
```

È esattamente l'idea del dizionario Python: la chiave `"name"` ha il valore
`"CSV dal log"`.

### Il rientro dice «dentro»

Se dopo i due punti non c'è niente, il valore è **il blocco rientrato sotto**:

```yaml
permissions:
  contents: read
```

Si legge: la chiave `permissions` contiene un'altra coppia, `contents: read`.
In Python sarebbe un dizionario dentro un dizionario:

```python
{"permissions": {"contents": "read"}}
```

Le regole del rientro, da imparare a memoria:

1. **Solo spazi, mai tabulazioni.** Il tasto Tab, in un file YAML, è vietato.
   VS Code di solito lo trasforma in spazi da solo; un editor qualunque no.
2. Tutte le chiavi dello **stesso livello** hanno **lo stesso rientro**, al
   carattere. Una chiave rientrata di 3 spazi in mezzo ad altre di 2 non è una
   sorella: per YAML è un errore.
3. Quanto rientrare è libero, ma la convenzione dei tuoi workflow (e di quasi
   tutti) è **2 spazi per livello**. In Python erano 4: non confonderti.
4. Il blocco finisce alla prima riga che ha un rientro **uguale o minore** di
   quello della chiave che lo ha aperto.

La regola 4 è quella che userai negli esercizi. Guarda:

```yaml
on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
```

- `on:` ha rientro 0 e apre un blocco;
- `push:` (rientro 2) e `workflow_dispatch:` (rientro 2) sono le sue chiavi;
- `branches:` (rientro 4) sta dentro `push`;
- `permissions:` ha di nuovo rientro 0: il blocco di `on` è finito.

### Le liste

Una **lista** si scrive in due modi. A blocco, un elemento per riga, ciascuno
preceduto da un trattino e uno spazio:

```yaml
paths:
  - 'data/*.xlsx'
  - 'data/csv/*.csv'
```

oppure **in linea**, fra parentesi quadre, come in Python:

```yaml
branches: [main]
python: ["3.10", "3.11", "3.12", "3.13"]
```

Le due forme sono equivalenti. In Python, entrambe diventano una lista:
`["data/*.xlsx", "data/csv/*.csv"]`.

### Liste di dizionari: i passi

La forma più importante dei workflow combina le due cose: una **lista** i cui
elementi sono **dizionari**. Sono i passi:

```yaml
steps:
  - name: Scarica il repository
    uses: actions/checkout@v4

  - name: Prepara Python
    uses: actions/setup-python@v5
    with:
      python-version: '3.12'
```

Il trattino apre un nuovo elemento della lista; le chiavi dello stesso elemento
(`name`, `uses`, `with`) stanno **allineate al primo carattere dopo il
trattino**, non al trattino. Nel primo passo, `name` comincia alla colonna 4 e
`uses` anche. In Python:

```python
{"steps": [
    {"name": "Scarica il repository", "uses": "actions/checkout@v4"},
    {"name": "Prepara Python", "uses": "actions/setup-python@v5",
     "with": {"python-version": "3.12"}},
]}
```

> **L'errore più comune.** Se `uses` del secondo passo fosse allineato al
> trattino invece che a `name`, YAML lo leggerebbe come un elemento nuovo e
> sbagliato della lista. GitHub segna allora il file come non valido: nella
> scheda Actions l'esecuzione compare subito in rosso, con un messaggio che
> indica il numero di riga. Quando vedi un errore di questo tipo, **conta gli
> spazi** di quella riga e di quella sopra.

### Testi, virgolette, commenti

- I testi si possono scrivere senza virgolette (`name: CSV dal log`), oppure
  fra virgolette semplici o doppie (`'3.12'`, `"3.12"`). Le virgolette servono
  quando il testo potrebbe essere scambiato per altro: un numero, un `true`,
  qualcosa che contiene `: ` o comincia con `*`. Nei percorsi con l'asterisco
  sono obbligatorie: `'data/*.xlsx'`.
- `#` comincia un **commento**, fino alla fine della riga, come in Python.
- `|` dopo i due punti apre un **blocco di testo** su più righe, che si
  conserva così com'è. Lo vedrai nei passi `run: |` che contengono più comandi:
  ne parliamo il giorno 4.

> **Curiosità che ti risparmia un pomeriggio.** Se un giorno leggessi un
> workflow con la libreria Python `pyyaml`, scopriresti che la chiave `on`
> diventa `True`. È un'eredità di una vecchia versione di YAML, in cui `on`,
> `off`, `yes`, `no` volevano dire vero e falso. GitHub non ha questo problema,
> ma è uno dei motivi per cui in questo corso leggiamo i workflow come semplice
> testo, riga per riga.

## 5. Leggere il rientro con Python

Gli esercizi di questa settimana leggono i workflow come testo: così vedi la
struttura con i tuoi occhi invece di affidarti a una libreria. Lo strumento
principale è contare gli spazi iniziali di una riga.

`lstrip()` toglie i caratteri bianchi **solo a sinistra** (il cugino di
`strip()`, che li toglie da entrambi i lati). La differenza di lunghezza fra la
riga e la riga «lstrippata» è il rientro:

```python
>>> riga = "      - name: Prepara Python"
>>> riga.lstrip()
'- name: Prepara Python'
>>> len(riga) - len(riga.lstrip())
6
>>> len("jobs:") - len("jobs:".lstrip())
0
```

E la tabulazione? Nel testo di un programma si scrive `"\t"`. È un solo
carattere, quindi conta come uno spazio, e il conto sarebbe sbagliato. Prova:

```python
>>> riga = "\tpush:"
>>> len(riga) - len(riga.lstrip())
1
>>> "\t" in riga[:1]
True
```

Nell'esercizio `rientro`, invece di dare un numero sbagliato, la funzione
**rifiuterà** la riga sollevando `ValueError`, come hai imparato nella
settimana 6: è il modo onesto di dire «questo input non è valido».

**Prova tu.** Dalla cartella del corso, apri l'interprete e scrivi:

```python
>>> from pathlib import Path
>>> testo = Path("moduli/06-automazione/dati/workflows/csv-dal-log.yml").read_text(encoding="utf-8")
>>> righe = testo.splitlines()
>>> len(righe)
58
>>> righe[13]
'name: CSV dal log'
>>> righe[36]
'        uses: actions/setup-python@v5'
```

La cartella `dati/workflows/` contiene **copie esatte** di sette tuoi workflow,
così i numeri di riga sono gli stessi che vedi su GitHub. Attenzione solo al
solito sfasamento di uno: la riga 14 del file è `righe[13]`, perché Python
conta da 0.

Ora stampa ogni riga preceduta dal suo rientro, saltando commenti e righe
vuote. La riga `continue` salta alla riga successiva (settimana 1):

```python
>>> for riga in righe[13:35]:
...     if riga.strip() == "" or riga.strip().startswith("#"):
...         continue
...     print(len(riga) - len(riga.lstrip()), riga.strip())
...
0 name: CSV dal log
0 on:
2 push:
4 branches: [main]
4 paths:
6 - 'data/*.xlsx'
6 - 'data/csv/*.csv'
6 - 'scripts/xlsx_to_csv.py'
6 - '.github/workflows/csv-dal-log.yml'
2 workflow_dispatch:
0 permissions:
2 contents: read
0 jobs:
2 controlla:
4 runs-on: ubuntu-latest
4 steps:
6 - name: Scarica il repository
8 uses: actions/checkout@v4
```

I numeri a sinistra **sono** la struttura del file: ogni volta che il numero
torna a 0, comincia una sezione nuova. Guarda anche l'ultima coppia: il
trattino di `- name:` è alla colonna 6, ma `uses:` è a 8, allineato a `name`.

## 6. Nel tuo codice: `csv-dal-log.yml` riga per riga

Apri
[csv-dal-log.yml](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/.github/workflows/csv-dal-log.yml)
nel browser o nella copia `moduli/06-automazione/dati/workflows/csv-dal-log.yml`.

**Righe 1–12.** Commenti. Sono la parte migliore del file: spiegano a chi
legge **che cosa** fa il workflow (controlla, non scrive), **quando** e **come
ottenere** i CSV aggiornati senza installare niente. Un workflow senza questo
commento iniziale costringe a ricostruire le intenzioni leggendo i comandi.

**Riga 14.** `name: CSV dal log`: il nome che compare nella scheda Actions.
Senza `name`, GitHub mostrerebbe il percorso del file.

**Righe 16–24.** `on:` elenca gli eventi. Qui due: `push` (con filtri che
vedremo domani: solo sul ramo `main` e solo se cambia uno dei quattro percorsi
elencati) e `workflow_dispatch`, che aggiunge nella scheda Actions il pulsante
«Run workflow» per lanciarlo a mano. `workflow_dispatch:` non ha niente dopo i
due punti e niente sotto: basta la sua presenza.

**Righe 26–27.** `permissions: contents: read`. Ogni esecuzione riceve una
chiave d'accesso al repository; qui si dichiara che basta **leggere**. È una
precauzione: se un passo fosse difettoso, non potrebbe modificare il
repository. Confronta con
[gen-interventi-editoriali.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/gen-interventi-editoriali.yml#L17-L18)
del Castello (righe 17–18), che dichiara `contents: write` perché alla fine fa
davvero un commit.

**Riga 29.** `jobs:` apre l'elenco dei job.

**Riga 30.** `controlla:` è il **nome interno** del job, scelto da te. Deve
essere una parola sola (lettere, cifre, `-` e `_`).

**Riga 31.** `runs-on: ubuntu-latest`: il tipo di computer.

**Riga 32.** `steps:` apre la lista dei passi.

**Righe 33–34.** Primo passo: `actions/checkout@v4`. Copia il repository sul
computer. Senza questo passo il computer è vuoto: `scripts/xlsx_to_csv.py` non
esisterebbe. Lo trovi all'inizio di **ogni** tuo workflow. `@v4` è la
versione dell'action.

**Righe 36–39.** Secondo passo: `actions/setup-python@v5` installa Python. Le
action ricevono parametri con `with:`; qui uno solo, `python-version: '3.12'`.
Le virgolette non sono decorative: ne riparliamo il giorno 3.

**Righe 41–42.** Terzo passo: `run:` invece di `uses:`. Un passo `run` esegue
un comando del terminale, come lo scriveresti tu. Qui installa `openpyxl`;
`--quiet` riduce i messaggi.

**Righe 44–46.** Il controllo vero: lancia lo script che hai letto nella
settimana 1, con `--verifica`. Se i CSV non corrispondono, lo script esce con
codice 1 e il passo diventa rosso. La riga 45, `if: github.event_name == 'push'`,
dice che questo passo gira **solo** quando l'evento è un push: domani.

**Righe 48–50.** Lo stesso script senza `--verifica`, solo se il workflow è
stato lanciato a mano: riscrive i CSV sul computer di GitHub.

**Righe 52–58.** Ultimo passo: allega i CSV rigenerati all'esecuzione, da
scaricare. `name` è il nome dell'archivio, `path` i file da metterci,
`if-no-files-found: error` fa fallire il passo se non trova niente da allegare
(meglio un errore chiaro che un allegato vuoto). Giorno 4.

Nota la distanza fra i commenti in alto e il codice: le righe 7–9 promettono
che lanciando a mano si ottiene un archivio scaricabile, e le righe 48–58
mantengono la promessa. Quando leggi un workflow, controlla sempre che il
commento e i passi dicano la stessa cosa.

## 7. La scheda Actions, nel browser

Ora che sai che cosa c'è nel file, vediamo dove guardare i risultati. Apri un
tuo repository che ha workflow attivi, per esempio `castello-anima-TEI-IA`.

### Prima ancora della scheda: le icone accanto ai commit

Nella pagina principale del repository, accanto al messaggio dell'ultimo
commit, c'è una piccola icona:

- **spunta verde**: tutti i workflow partiti per quel commit sono passati;
- **X rossa**: almeno uno ha fallito;
- **pallino giallo**: almeno uno sta ancora girando.

Cliccando l'icona vedi l'elenco dei controlli, con un link «Details» per
ciascuno. La stessa icona compare accanto a ogni commit nella pagina
*Commits*.

### La pagina della scheda Actions

In alto, fra *Code*, *Issues*, *Pull requests*, c'è **Actions**. La pagina ha
due colonne:

- **a sinistra**, l'elenco dei workflow del repository, con il loro `name:`
  (`Validate Text`, `Validate Taxonomy`, …). In cima, *All workflows* li mostra
  tutti insieme. Cliccando un nome vedi solo le sue esecuzioni;
- **a destra**, l'elenco delle esecuzioni, dalla più recente. Ogni riga ha
  l'icona dell'esito, un titolo (di solito il messaggio del commit), il nome
  del workflow, l'evento e il ramo, quando è partita e quanto è durata. Sopra
  l'elenco ci sono dei filtri: per evento, per stato, per ramo.

Un'esecuzione con l'icona grigia barrata è stata *saltata* o *annullata*.

### La pagina di un'esecuzione

Clicca un'esecuzione. Si apre il **riepilogo** (*Summary*):

- a sinistra, l'elenco dei **job** (per `csv-dal-log.yml`, uno solo:
  `controlla`), ciascuno con la sua icona;
- al centro, uno schema dei job e, sotto, il riquadro **Annotations**: qui
  compaiono gli errori e gli avvisi che i tuoi script stampano con
  `::error::` e `::warning::`, già raccolti e leggibili senza aprire il log;
- in fondo alla pagina, se l'esecuzione ha allegato dei file, la sezione
  **Artifacts** con i nomi degli archivi: si scaricano cliccandoli (arriva uno
  `.zip`).

### Il log di un job

Clicca il nome del job. Ora vedi la lista dei **passi**, con il `name` che hai
dato a ciascuno (ecco perché conviene darlo sempre: i passi senza nome
compaiono con il comando o con il nome dell'action). Ogni passo ha la sua
icona e si apre con un clic, mostrando tutto ciò che ha stampato, con le righe
numerate.

- Il passo che ha fallito è già aperto, e in fondo ha una riga come
  `Process completed with exit code 1.`: è il codice d'uscita del tuo script.
- I passi **dopo** quello fallito hanno un'icona grigia: non sono stati
  eseguiti. È la regola normale: al primo errore il job si ferma. Il giorno 5
  vediamo come lanciare comunque tutte le guardie.
- In alto a destra c'è un riquadro di ricerca nel log, e un'icona a forma di
  ingranaggio con «Download log archive» (tutto il log in un file) e altre
  opzioni.

### Rilanciare

In alto a destra nella pagina di un'esecuzione c'è il pulsante **Re-run jobs**,
con due scelte: *Re-run failed jobs* (solo i job falliti) e *Re-run all jobs*.
Il rilancio rifà **la stessa esecuzione**: stesso commit, stesso evento. Serve
quando il problema era esterno (un sito irraggiungibile durante
`apt-get install`, per esempio). Se invece hai corretto un file, il rilancio
non serve: il tuo nuovo commit fa partire un'esecuzione nuova da solo.
GitHub permette di rilanciare un'esecuzione per un periodo limitato
(30 giorni).

Il pulsante **Run workflow**, invece, compare nella pagina di un workflow
(colonna di sinistra) solo se il file contiene `workflow_dispatch`. Domani
vediamo la differenza fra i due.

**Prova tu.** Nella scheda Actions di `castello-anima-TEI-IA`, scegli
*Validate Text* a sinistra, apri l'esecuzione più recente, apri il job
`validate` e trova il passo «Guardia NFC (normalizzazione Unicode)». Che cosa
ha stampato l'ultima riga?

### Dal terminale, se preferisci

Se hai installato la GitHub CLI (`gh`, settimana 1), le stesse informazioni
sono a portata di terminale, dalla cartella del repository:

```bash
gh run list --limit 5
```

elenca le ultime cinque esecuzioni, e

```bash
gh run view --log-failed
```

ti chiede quale esecuzione aprire e mostra solo il log dei passi falliti. Non è
obbligatorio: il browser va benissimo.

## 8. Gli esercizi di oggi

Sezione `G1` di `esercizi.py`. Tutti gli esercizi della settimana ricevono il
**testo** di un workflow (una stringa) e lavorano riga per riga, con
`splitlines()` e i metodi delle stringhe che conosci.

### Esercizio 1 · `rientro`

Restituisce il numero di spazi all'inizio di una riga; se fra i caratteri
bianchi iniziali c'è una tabulazione, solleva `ValueError`. Hai già visto
tutto nel paragrafo 5: calcola quanti caratteri iniziali sono bianchi, poi
guarda se fra quelli c'è un `"\t"`.

<details>
<summary>Suggerimento</summary>

```python
    inizio = len(riga) - len(riga.lstrip())
    if "\t" in riga[:inizio]:
        raise ValueError("tabulazione nel rientro: YAML accetta solo spazi")
    return inizio
```

`riga[:inizio]` è la fetta dei primi `inizio` caratteri: proprio il rientro.
Una tabulazione **dopo** il rientro (dentro un comando, per esempio) non è un
problema, e il test lo controlla.
</details>

### Esercizio 2 · `chiavi_principali`

Restituisce, in ordine, le chiavi di primo livello: per `csv-dal-log.yml`,
`["name", "on", "permissions", "jobs"]`. Una chiave di primo livello è una riga
con rientro 0 che contiene `:`; la chiave è ciò che sta prima dei due punti.
Salta righe vuote e commenti, come nel paragrafo 5.

<details>
<summary>Suggerimento 1</summary>

Lo scheletro è il ciclo del paragrafo 5:

```python
    chiavi = []
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        if ___:
            chiavi.append(___)
    return chiavi
```
</details>

<details>
<summary>Suggerimento 2</summary>

La condizione è `rientro(riga) == 0 and ":" in riga` (usa la funzione
dell'esercizio 1). La chiave è `riga.split(":")[0]`.
</details>

### Esercizio 3 · `nomi_dei_passi`

Restituisce i nomi dei passi, cioè ciò che segue `- name:`, senza spazi e senza
virgolette ai lati. Due trappole, entrambe controllate dai test:

- i passi senza nome (`- uses: actions/checkout@v4` in `test.yml`) non devono
  comparire: guarda solo le righe che, dopo `strip()`, **cominciano** con
  `- name:`;
- in `main.yml` i job hanno a loro volta un `name:` (riga 18:
  `name: Validate tassonomia-gh.xml ...`), ma **senza trattino**: non è un
  passo.

Per togliere un prefisso, usa una fetta: `pulita[len("- name:"):]` è tutto ciò
che viene dopo. Per le virgolette, `strip` accetta i caratteri da togliere:

```python
>>> "'Fra apici'".strip("'\"")
'Fra apici'
```

(`"'\""` è una stringa di due caratteri: l'apice e la virgoletta doppia,
quest'ultima preceduta da `\` perché la stringa stessa è fra virgolette doppie.)

<details>
<summary>Suggerimento</summary>

```python
    nomi = []
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita.startswith("- name:"):
            valore = pulita[len("- name:"):].strip()
            nomi.append(valore.strip("'\""))
    return nomi
```
</details>

Lancia i test:

```bash
pytest moduli/06-automazione -k g1
```

**Prova tu**, a test verdi: quanti passi con nome ha `validate-text.yml`? E
quanti senza? (Contali a occhio nel file: i passi senza nome sono le righe
`- uses:` e `- run:`.)

## 9. Verifica e diario

1. Un repository ha un workflow in `strumenti/.github/workflows/prova.yml`.
   Partirà al prossimo push?
2. Che differenza c'è fra un **job** e un **passo**?
3. In questo frammento, a quale chiave appartiene `python-version`?
   ```yaml
         - name: Prepara Python
           uses: actions/setup-python@v5
           with:
             python-version: '3.12'
   ```
4. Un workflow ha fallito al terzo passo di cinque. Che cosa vedi nel log del
   quarto e del quinto?

<details>
<summary>Risposte</summary>

1. No: GitHub cerca i workflow solo in `.github/workflows/` alla radice del
   repository. È la stessa ragione per cui `csv-dal-log.yml` dentro `Archive/`
   non parte più.
2. Un job è un gruppo di passi che gira su un computer suo; i passi sono i
   singoli comandi (o action) di quel job, eseguiti in ordine.
3. A `with`, che a sua volta appartiene al passo «Prepara Python». Lo dice il
   rientro: `python-version` è rientrato più di `with`.
4. Niente: sono saltati, con l'icona grigia. Al primo passo fallito il job si
   ferma (a meno che un passo non abbia una condizione come `if: always()`,
   giorno 4).
</details>

Scrivi una riga in `DIARIO.md` alla voce «Settimana 7 · G1». Se hai aperto la
scheda Actions di un tuo repository, annota anche una cosa che non sapevi che
ci fosse.
