# Settimana 7 · Giorno 4 · Variabili, espressioni, annotazioni, allegati

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa sono le **variabili d'ambiente** (`env:`) e come le usano i passi
  di `validate-text.yml`;
- distinguere `$TEXT` da `${{ matrix.python }}`: chi li sostituisce, e quando;
- leggere un passo `run: |` su più righe, con `test -f`, `||` ed `exit 1`;
- produrre annotazioni `::error::` con file e riga, e i gruppi `::group::`;
- allegare file a un'esecuzione con `upload-artifact` e scrivere nella pagina
  di riepilogo;
- lanciare un altro programma da Python con `subprocess.run` e leggerne il
  codice d'uscita, come fa GitHub con ogni passo.

---

## 1. Le variabili d'ambiente

Ogni programma, quando parte, riceve dal sistema un piccolo dizionario di
coppie `NOME=valore`: le **variabili d'ambiente**. Nel `README.md` del corso
ne hai già incontrata una: il comando `CORSO_SOLUZIONI=1 pytest` mette
`CORSO_SOLUZIONI` nell'ambiente di pytest, e il `conftest.py` del corso la
legge per scegliere fra esercizi e soluzioni. (Quella forma vale su Mac e
Linux; in PowerShell su Windows si scrive `$env:CORSO_SOLUZIONI=1; pytest`.)

In un workflow si definiscono con la chiave `env:`, a tre livelli:

- **di workflow** (rientro 0, come `on` e `jobs`): valgono per tutti i passi di
  tutti i job;
- **di job** (dentro un job, accanto a `runs-on`): valgono per i passi di quel
  job;
- **di passo** (dentro un passo, accanto a `run`): valgono solo lì.

Il tuo
[validate-text.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/validate-text.yml#L26-L33)
usa il primo livello (righe 26–33):

```yaml
env:
  TEXT: tei/text/castello-anima-teiText.xml
  TAX:  tei/taxonomy/tassonomia-gh.xml
  # Schema TEI P5 VENDORIZZATO nel repo (copia di oXygen): validazione riproducibile e
  # identica a quella locale. Per aggiornare la versione TEI, sostituire questo file.
  RNG:  schema/tei_all.rng
  # Schematron dell'indice d'impatto: R1 vocabolario bande, R2 ancore + formula, R3 classe<->I.
  SCH:  schema/impactindex.sch
```

Quattro nomi in maiuscolo (è la convenzione per le variabili d'ambiente), con
i commenti che spiegano le scelte. Gli spazi in più dopo `TAX:` servono solo
ad allineare i valori: YAML li ignora.

Il vantaggio è lo stesso delle costanti in cima a uno script Python
(`RADICE`, `SORGENTE` in `xlsx_to_csv.py`): il percorso del testo è scritto
**una volta**, e i quindici passi che lo usano lo leggono da lì. Se un giorno
il file cambia nome, si corregge una riga.

### Come le legge un comando del terminale

Nei passi `run`, che sono comandi del terminale Linux (la *shell* `bash`), una
variabile si legge con il dollaro davanti: `$TEXT`. Alla riga 79:

```yaml
      - name: Guardia E2 (@ana -> tassonomia)
        run: python3 .github/workflows/scripts/e2_guard.py "$TEXT" "$TAX"
```

La shell sostituisce `$TEXT` e `$TAX` con i loro valori **prima** di lanciare
Python, che quindi riceve in `sys.argv` i due percorsi veri. Le virgolette
doppie intorno a `"$TEXT"` proteggono il valore se contiene spazi: senza, un
percorso come `tei/il mio testo.xml` diventerebbe due argomenti.

### Come le legge Python

Dentro Python, le variabili d'ambiente sono nel dizionario `os.environ`. La
guardia Schematron scritta direttamente nel workflow (riga 105) fa così:

```python
doc = etree.parse(os.environ["TEXT"])
```

Lo stesso dizionario lo puoi guardare sul tuo computer:

```python
>>> import os
>>> "PATH" in os.environ
True
>>> os.environ.get("VARIABILE_CHE_NON_ESISTE", "valore di riserva")
'valore di riserva'
```

`PATH` esiste sempre (è l'elenco delle cartelle dove il sistema cerca i
programmi). Con `.get` e un valore di riserva non rischi un `KeyError` se la
variabile manca.

## 2. Le espressioni `${{ }}`

Ieri hai visto `${{ matrix.python }}`. È un'altra cosa rispetto a `$TEXT`, e
la differenza è importante:

| | `$TEXT` | `${{ matrix.python }}` |
|---|---|---|
| Chi lo sostituisce | la shell, sul runner | GitHub, **prima** di mandare il passo al runner |
| Dove funziona | solo nei comandi `run` | dovunque nel file (`with:`, `if:`, `env:`, `run:`, `name:`) |
| Che cosa può leggere | le variabili d'ambiente | i *contesti* di GitHub: `github`, `matrix`, `env`, `inputs`, `secrets`, … |

I contesti più utili:

- `github.event_name`: l'evento (`push`, `workflow_dispatch`, …);
- `github.event.inputs.NOME` o `inputs.NOME`: i campi compilati con
  «Run workflow»;
- `matrix.NOME`: il valore della matrice per questa copia del job;
- `env.NOME`: una variabile definita con `env:`;
- `secrets.NOME`: un **segreto** (vedi sotto).

Nelle condizioni `if:` le doppie graffe si possono omettere: GitHub le
sottintende. Per questo `csv-dal-log.yml` scrive semplicemente
`if: github.event_name == 'push'`.

### Il tuo esempio: `analizza.yml`

Apri
[analizza.yml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/.github/workflows/analizza.yml#L51-L59)
(righe 51–59):

```yaml
      - name: Analisi
        env:
          IMMAGINI: ${{ github.event.inputs.immagini || 'immagini' }}
          MANI: ${{ github.event.inputs.mani || '0' }}
          INCHIOSTRI: ${{ github.event.inputs.inchiostri || '0' }}
          RIFERIMENTI: ${{ github.event.inputs.riferimenti }}
          LAYOUT: ${{ github.event.inputs.layout }}
          BANDE: ${{ github.event.inputs.bande }}
          PARAMETRI: ${{ github.event.inputs.parametri }}
```

Qui le due cose lavorano insieme. Un `env:` **di passo** definisce sette
variabili; il valore di ciascuna è un'espressione che GitHub calcola leggendo i
campi del modulo «Run workflow» (giorno 2). `||` vuol dire «se il primo è
vuoto, usa il secondo»: quando il workflow parte da un `push` non ci sono
campi, e `IMMAGINI` vale `'immagini'`, `MANI` vale `'0'`.

Poi il comando usa `"$IMMAGINI"`, `"$MANI"`, … come variabili della shell.
Perché questo giro, invece di scrivere `${{ github.event.inputs.immagini }}`
direttamente nel comando? Perché un'espressione dentro `run:` viene incollata
nel comando **così com'è**, prima che la shell lo legga: se qualcuno scrivesse
nel campo un testo con caratteri speciali della shell, quei caratteri
diventerebbero parte del comando. Passando per `env:`, il valore arriva alla
shell come dato e non come comando. È la pratica che la documentazione di
GitHub raccomanda, e il tuo file la segue.

### I segreti

Se un workflow avesse bisogno di una password o di una chiave (per pubblicare
su un sito, per esempio), non va **mai** scritta nel file, che è pubblico. Si
salva nelle impostazioni del repository (*Settings → Secrets and variables →
Actions*) e si legge con `${{ secrets.NOME }}`. GitHub la nasconde anche nei
log, sostituendola con `***`. Le tue guardie non ne hanno bisogno: leggono
solo file del repository.

## 3. I passi `run: |` su più righe

Il `|` (giorno 1) apre un blocco di testo che si conserva riga per riga. In un
passo `run` ogni riga è un comando. Righe 46–51 di `validate-text.yml`:

```yaml
      - name: File richiesti presenti
        run: |
          test -f "$TEXT" || { echo "::error::$TEXT non trovato"; exit 1; }
          test -f "$TAX"  || { echo "::error::$TAX non trovato"; exit 1; }
          test -s "$RNG"  || { echo "::error::$RNG non trovato o vuoto (vendorizza tei_all.rng)"; exit 1; }
          test -s "$SCH"  || { echo "::error::$SCH non trovato o vuoto"; exit 1; }
```

Leggiamo la prima riga, un pezzo alla volta:

- `test -f "$TEXT"` è un comando che **non stampa niente**: finisce con codice
  0 se il file esiste, 1 se non esiste. È una guardia in miniatura. `test -s`
  è più severo: il file deve esistere **e non essere vuoto**;
- `||` vuol dire «se il comando a sinistra è fallito (codice diverso da 0),
  esegui quello a destra». È l'«altrimenti» della shell;
- `{ ...; ...; }` raggruppa più comandi, separati da `;`. Le graffe vogliono
  uno spazio dopo `{` e un `;` prima di `}`;
- `echo "::error::..."` stampa l'annotazione;
- `exit 1` termina il passo con codice 1: il passo è rosso, il job si ferma.

In italiano: «controlla che il testo esista; altrimenti segnala l'errore e
fermati». Sono quattro controlli che **prima** di lanciare le guardie
verificano che i file ci siano: se manca lo schema, è meglio un messaggio
chiaro alla riga 50 che un errore incomprensibile di `jing` venti passi dopo.

> **Il passo si ferma al primo errore.** Su Linux GitHub lancia i comandi di
> `run` con `bash` in modalità «fermati al primo comando che fallisce» (è
> l'opzione `-e`). Per questo `validate.yml` dell'edizione comincia i suoi
> blocchi con `set -e`: non cambia niente, lo rende solo esplicito.

## 4. Le annotazioni e i gruppi

Nella settimana 6 hai visto `::error::`: una riga stampata così diventa
un'**annotazione**, cioè un messaggio evidenziato nel riquadro *Annotations*
della pagina di riepilogo. I livelli sono tre:

```text
::error::messaggio      errore (rosso)
::warning::messaggio    avviso (giallo)
::notice::messaggio     nota informativa (grigio-blu)
```

Un'annotazione può dire **dove** sta il problema, con i parametri `file` e
`line` fra il livello e i due punti finali, separati da una virgola:

```text
::error file=tei/text/castello-anima-teiText.xml,line=1234::spazio perso in <subst>
```

Con `file` e `line`, se il file fa parte di una pull request GitHub mostra
l'annotazione proprio accanto a quella riga, nella pagina delle differenze.
Il tuo
[ci.yml](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/.github/workflows/ci.yml#L91)
di Bertolucci (riga 91) usa `file=`; alla riga 46 usa `::notice::` per dire
che un passo è stato saltato di proposito.

Attenzione: l'annotazione **non** fa fallire niente da sola. È il codice
d'uscita a decidere il colore; l'annotazione spiega il perché.

### I gruppi

Un log di molte righe si legge male. `::group::titolo` e `::endgroup::`
racchiudono un pezzo di log in una sezione **richiudibile**, con il titolo
visibile. In
[validate.yml](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/validate.yml#L43)
dell'edizione (righe 43 e 64), ogni micro-commit validato ha il suo gruppo:
nel log vedi una riga per micro-commit, e apri solo quella che ti interessa.

## 5. Allegare file e scrivere nel riepilogo

### `upload-artifact`

Il runner viene cancellato alla fine: tutto ciò che vuoi conservare va
**allegato** all'esecuzione. Da `csv-dal-log.yml`, righe 52–58:

```yaml
      - name: Allega i CSV rigenerati, da scaricare
        if: github.event_name == 'workflow_dispatch'
        uses: actions/upload-artifact@v4
        with:
          name: csv-dal-log
          path: data/csv/*.csv
          if-no-files-found: error
```

- `name`: il nome dell'allegato, quello che vedi nella sezione *Artifacts* in
  fondo alla pagina di riepilogo;
- `path`: un file, una cartella (`risultati/`) o uno schema con `*`;
- `if-no-files-found`: che cosa fare se non c'è niente da allegare: `error`
  (fallisci), `warn` (avvisa), `ignore` (taci);
- in `analizza.yml` (riga 80) c'è anche `retention-days: 14`: l'allegato viene
  cancellato dopo 14 giorni invece dei 90 normali.

Lo scarichi dalla pagina dell'esecuzione (clic sul nome, arriva uno `.zip`),
oppure con `gh run download` dal terminale.

### `if: always()`: anche quando qualcosa è fallito

Il problema: l'allegato più utile è il rapporto di un'esecuzione **fallita**,
ma dopo un passo rosso i passi seguenti vengono saltati. La soluzione è la
condizione `always()`, «sempre». Da `validate.yml` dell'edizione, righe
95–110: il passo «Report ambiente + artifact di validazione» e l'allegato
hanno entrambi `if: always()`, così il rapporto con le versioni di Python,
`lxml` e `libxml2` arriva anche quando la validazione è fallita, cioè proprio
quando serve. (Esiste anche `failure()`: solo se qualcosa è fallito.)

### Il riepilogo: `$GITHUB_STEP_SUMMARY`

Ogni passo trova nell'ambiente una variabile `GITHUB_STEP_SUMMARY`, che
contiene il percorso di un file: ciò che ci scrivi, in Markdown, compare nella
pagina di riepilogo dell'esecuzione, sopra le annotazioni. Da `analizza.yml`,
righe 69–75:

```yaml
          {
            echo '## manink'
            echo '```'
            cat risultati/riepilogo.txt
            echo '```'
            echo 'Scarica l’artefatto **risultati-manink** e apri `rapporto.html`.'
          } >> "$GITHUB_STEP_SUMMARY"
```

Le graffe raggruppano cinque comandi; `>>` **aggiunge** tutto ciò che stampano
in fondo al file. Il risultato è un titolo, il riepilogo in un riquadro di
codice e un'istruzione per chi legge. Domani faremo lo stesso con il rapporto
delle guardie.

## 6. Lanciare un programma da Python: `subprocess.run`

Tutto ciò che GitHub fa con un passo si riduce a questo: lanciare un
programma, aspettare che finisca, guardare il codice d'uscita, conservare ciò
che ha stampato. Lo puoi fare anche tu, da Python, con il modulo `subprocess`
della libreria standard. Domani ti servirà per lanciare tutte le guardie in
una volta.

```python
>>> import subprocess
>>> import sys
>>> esito = subprocess.run([sys.executable, "-c", "print('ciao')"], capture_output=True, text=True)
>>> esito.returncode
0
>>> esito.stdout
'ciao\n'
>>> esito.stderr
''
```

Pezzo per pezzo:

- il primo argomento è una **lista**: il programma e i suoi argomenti, uno per
  elemento, come apparirebbero in `sys.argv`. Non una stringa unica: così non
  ci sono problemi di spazi e virgolette;
- `sys.executable` è il percorso completo del Python che sta girando adesso
  (quello del tuo `.venv`). È meglio di `"python3"`, che su Windows spesso si
  chiama `python`, e che potrebbe essere un altro Python senza le tue
  librerie;
- `"-c", "print('ciao')"`: l'opzione `-c` di Python esegue il codice scritto
  nell'argomento seguente, senza bisogno di un file;
- `capture_output=True`: raccogli stdout e stderr invece di stamparli;
- `text=True`: dammeli come stringhe (`str`), non come `bytes`;
- il risultato ha tre attributi: `returncode` (il codice d'uscita), `stdout`,
  `stderr`.

Un programma che fallisce **non** fa fallire `subprocess.run`: semplicemente
il codice è diverso da 0. Prova con una delle guardie di prova del modulo:

```python
>>> guardia = "moduli/06-automazione/dati/guardie/guardia_spazi.py"
>>> esito = subprocess.run([sys.executable, guardia, "moduli/06-automazione/dati/testi"], capture_output=True, text=True)
>>> esito.returncode
1
>>> print(esito.stdout)
::error file=c001v.xml,line=3::spazio a fine riga
<BLANKLINE>
>>> print(esito.stderr)
Guardia spazi: righe con spazi finali: 1.
<BLANKLINE>
```

(`<BLANKLINE>` indica la riga vuota che `print` aggiunge dopo il `\n` finale
del testo: nel tuo terminale vedrai solo una riga vuota.)

È la stessa scena che vedi nella scheda Actions: un passo rosso con codice 1 e
un'annotazione. La guardia è in `dati/guardie/guardia_spazi.py`: aprila, è
corta e usa solo cose che conosci.

C'è però un caso in cui `subprocess.run` solleva un'eccezione: quando il
programma **non esiste**.

```python
>>> subprocess.run(["programma-inesistente"])
Traceback (most recent call last):
  ...
FileNotFoundError: [Errno 2] No such file or directory: 'programma-inesistente'
```

Lo intercetti con `try`/`except FileNotFoundError` (settimana 6). Per
convenzione, le shell rispondono a un comando inesistente con il codice
**127**: useremo lo stesso numero.

> **`check=True`.** Se aggiungi `check=True`, un codice diverso da 0 diventa
> un'eccezione (`CalledProcessError`). È comodo quando un fallimento deve
> fermare tutto; per noi, che vogliamo raccogliere gli esiti di tutte le
> guardie, è il contrario di ciò che serve.

> **`cwd`.** Il parametro `cwd=` (*current working directory*) fa partire il
> programma in un'altra cartella, come se ci avessi fatto `cd` prima. Utile
> per le guardie che cercano i file con percorsi relativi.

## 7. Gli strumenti per gli esercizi

### Il punto interrogativo che ferma l'asterisco

Per estrarre il contenuto di `${{ ... }}` con `re.findall`, l'idea ovvia è
`\$\{\{(.*)\}\}` (dollaro e graffe hanno la barra davanti perché in
un'espressione regolare sono caratteri speciali). Ma guarda che cosa succede
con due espressioni sulla stessa riga:

```python
>>> import re
>>> riga = "name: ${{ a }}-${{ b }}"
>>> re.findall(r"\$\{\{(.*)\}\}", riga)
[' a }}-${{ b ']
>>> re.findall(r"\$\{\{(.*?)\}\}", riga)
[' a ', ' b ']
```

`.*` è **ingordo**: prende più caratteri che può, e arriva fino alle **ultime**
`}}` della riga. `.*?`, con il punto interrogativo, è **parsimonioso**: si
ferma alle **prime** `}}` possibili. Quando estrai cose racchiuse fra
delimitatori, quasi sempre vuoi la versione con `?`.

### Dividere solo al primo separatore

Per leggere una riga `NOME: valore` hai sempre usato `split(":")`. Ma un valore
può contenere a sua volta dei due punti, per esempio un indirizzo web:

```python
>>> "SITO: https://example.org".split(":")
['SITO', ' https', '//example.org']
>>> "SITO: https://example.org".split(":", 1)
['SITO', ' https://example.org']
```

Il secondo argomento di `split` è il **numero massimo di tagli**: con `1`, la
stringa si divide solo al primo `:` e il resto resta intero. Così
`nome, valore = riga.split(":", 1)` funziona sempre (purché ci sia almeno un
`:`).

## 8. Nel tuo codice: il passo «Analisi» di `analizza.yml`

Rileggi per intero il passo, righe 51–75, con quello che sai ora:

```yaml
      - name: Analisi
        env:
          IMMAGINI: ${{ github.event.inputs.immagini || 'immagini' }}
          ...
        run: |
          set -euo pipefail
          mkdir -p risultati
          args=(analizza "$IMMAGINI" -o risultati --mani "$MANI" --inchiostri "$INCHIOSTRI")
          [ -n "$RIFERIMENTI" ] && args+=(--riferimenti "$RIFERIMENTI")
          ...
          manink "${args[@]}" | tee risultati/riepilogo.txt
          {
            echo '## manink'
            ...
          } >> "$GITHUB_STEP_SUMMARY"
```

- **righe 52–59**: GitHub calcola i valori dei campi (o i predefiniti) e li mette
  nell'ambiente del passo;
- **riga 61**: `set -euo pipefail` è la versione severa di `set -e`: fermati
  al primo errore (`e`), considera errore una variabile non definita (`u`), e
  in una catena con `|` considera fallita la catena se fallisce un pezzo
  qualunque (`pipefail`);
- **riga 62**: crea la cartella dei risultati (`-p`: senza errori se c'è già,
  come `mkdir(exist_ok=True)` di `pathlib`);
- **righe 63–67**: costruisce la lista degli argomenti di `manink`, aggiungendo
  le opzioni facoltative solo se il campo non è vuoto (`[ -n "$X" ]`: «la
  variabile non è vuota»). È lo stesso lavoro che in Python faresti con una
  lista e `append`;
- **riga 68**: lancia `manink`; `tee` stampa nel log **e** salva in un file;
- **righe 69–75**: scrive il riepilogo nella pagina dell'esecuzione;
- **righe 76–80**: allega l'intera cartella `risultati/`.

Non devi saper scrivere questa shell: devi saperla **leggere** abbastanza da
capire che cosa riceve `manink` e dove finiscono i risultati.

## 9. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`.

### Esercizio 1 · `espressioni`

Il contenuto di ogni `${{ ... }}`, senza spazi ai lati. Una riga con
`re.findall` e l'espressione parsimoniosa del paragrafo 7, più una list
comprehension per lo `strip`.

<details>
<summary>Suggerimento</summary>

```python
    return [e.strip() for e in re.findall(r"\$\{\{(.*?)\}\}", testo)]
```
</details>

### Esercizio 2 · `variabili_env`

Le variabili del blocco `env:` **di primo livello**: per `validate-text.yml`,
`{"TEXT": "tei/text/castello-anima-teiText.xml", "TAX": ..., "RNG": ..., "SCH": ...}`.
I blocchi `env:` dentro un passo (come in `analizza.yml`) non contano: il test
controlla che per quel file il risultato sia `{}`.

Ti serve una variabile di stato, come ieri: `dentro` diventa vera alla riga
`env:` con rientro 0 e torna falsa alla riga successiva con rientro 0.
Attenzione ai commenti **dentro** il blocco (righe 29–30 e 32 di
`validate-text.yml`): vanno saltati.

<details>
<summary>Suggerimento 1</summary>

```python
    variabili = {}
    dentro = False
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        if rientro(riga) == 0:
            dentro = ___
            continue
        if dentro:
            ___
    return variabili
```
</details>

<details>
<summary>Suggerimento 2</summary>

`dentro = pulita == "env:"`. Dentro il blocco:

```python
            nome, valore = pulita.split(":", 1)
            variabili[nome.strip()] = valore.strip().strip("'\"")
```
</details>

### Esercizio 3 · `annotazione`

Costruisce una riga di annotazione. Il livello deve essere uno dei tre del
paragrafo 4, altrimenti `ValueError`. Se ci sono `file` e/o `riga`, diventano
`file=...` e `line=...`, separati da virgola, dopo il livello e uno spazio.

<details>
<summary>Suggerimento 1</summary>

Raccogli i parametri in una lista, poi decidi la forma:

```python
    if livello not in ("error", "warning", "notice"):
        raise ValueError(f"livello sconosciuto: {livello}")
    parametri = []
    if file is not None:
        parametri.append(f"file={file}")
    if riga is not None:
        parametri.append(f"line={riga}")
    ___
```
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    if parametri:
        return f"::{livello} {','.join(parametri)}::{messaggio}"
    return f"::{livello}::{messaggio}"
```

`if parametri:` è vero se la lista non è vuota.
</details>

### Esercizio 4 · `lancia`

Lancia un programma con `subprocess.run` e restituisce un dizionario con
`"codice"`, `"stdout"` e `"stderr"`. Se il programma non esiste, invece di
lasciar uscire l'eccezione, restituisci codice 127, stdout vuoto e stderr
`"comando non trovato: "` seguito dal nome del programma (`argomenti[0]`). Il
parametro `cartella` va passato a `subprocess.run` come `cwd=cartella`
(`None` vuol dire «la cartella corrente»).

<details>
<summary>Suggerimento</summary>

```python
    try:
        esito = subprocess.run(argomenti, capture_output=True, text=True, cwd=cartella)
    except FileNotFoundError:
        return {"codice": 127, "stdout": "", "stderr": f"comando non trovato: {argomenti[0]}"}
    return {"codice": esito.returncode, "stdout": esito.stdout, "stderr": esito.stderr}
```
</details>

```bash
pytest moduli/06-automazione -k g4
```

## 10. Verifica e diario

1. In un passo `run`, qual è la differenza fra `$TEXT` e `${{ env.TEXT }}`?
2. Che cosa fa la riga `test -s "$RNG" || { echo "::error::..."; exit 1; }`?
3. Una guardia stampa `::error::puntatore non risolto` ma termina con codice 0.
   Di che colore è il passo?
4. Perché per lanciare un altro script Python conviene `sys.executable`
   invece di `"python3"`?

<details>
<summary>Risposte</summary>

1. `$TEXT` lo sostituisce la shell sul runner, leggendo l'ambiente;
   `${{ env.TEXT }}` lo sostituisce GitHub prima di mandare il comando al
   runner, e funziona anche fuori dai `run` (per esempio in un `with:`).
   In un `run` il risultato è lo stesso.
2. Controlla che il file dello schema esista e non sia vuoto; se il controllo
   fallisce, stampa un'annotazione di errore ed esce con codice 1, fermando
   il job.
3. Verde: l'annotazione compare nel riquadro, ma a decidere l'esito è il codice
   d'uscita. È un difetto della guardia, da correggere.
4. Perché è esattamente il Python in uso, con le sue librerie, su qualunque
   sistema; `python3` potrebbe non esistere (Windows) o essere un altro Python.
</details>

Nel diario («Settimana 7 · G4»): quale dei tuoi workflow allega qualcosa? Hai
mai scaricato un artefatto dalla scheda Actions?
