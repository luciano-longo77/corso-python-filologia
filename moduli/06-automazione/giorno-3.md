# Settimana 7 · Giorno 3 · Python in CI

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa fanno, passo per passo, le tre righe che preparano Python in ogni
  tuo workflow: `checkout`, `setup-python`, `pip install`;
- perché `python-version: 3.10` senza virgolette è un errore silenzioso;
- la differenza fra installare `lxml` e installare `lxml==6.1.3`, e perché ai
  tuoi derivati byte-identici importa;
- leggere una **matrice** di versioni, come quella di `test.yml` di `manink`;
- fare il censimento delle versioni di Python nei tuoi workflow e uniformarle
  con un'espressione regolare.

*CI* sta per *continuous integration*, «integrazione continua»: il nome
tecnico dell'abitudine di far controllare ogni modifica da un computer, in
automatico. Nei titoli dei workflow e nella documentazione lo incontrerai
spesso.

---

## 1. Il computer nasce vuoto

Ieri hai imparato quando parte un workflow. Oggi guardiamo che cosa succede
nei primi secondi. Il runner è un Linux appena acceso: ha un Python di
sistema, ma non sai quale versione, e non ha nessuna delle tue librerie. Per
questo quasi tutti i tuoi workflow cominciano con gli stessi tre passi. Da
[csv-dal-log.yml](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/.github/workflows/csv-dal-log.yml#L33-L42)
(righe 33–42):

```yaml
      - name: Scarica il repository
        uses: actions/checkout@v4

      - name: Prepara Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'

      - name: Installa la libreria per leggere l'xlsx
        run: pip install --quiet openpyxl
```

È la stessa sequenza che hai fatto tu nella settimana 1 sul tuo computer:
clonare il repository, avere un Python della versione giusta, installare le
librerie. Ma qui avviene **a ogni esecuzione**, da zero.

> **E il `.venv`?** Sul runner non serve: il computer esiste solo per questa
> esecuzione e nessun altro progetto ci gira. L'ambiente virtuale serve a
> tenere separati i progetti sul *tuo* computer.

## 2. `setup-python` e la versione

`actions/setup-python` installa la versione di Python indicata e la mette al
primo posto: da quel passo in poi, `python3` e `pip` sono quelli. Il parametro
principale è `python-version`.

### Le virgolette non sono decorative

YAML guarda il valore e, se sembra un numero, **lo tratta come un numero**.
`3.12` sembra un numero decimale, e va bene lo stesso: diventa `3.12`. Ma
prova con `3.10`:

```python
>>> float("3.12")
3.12
>>> float("3.10")
3.1
>>> str(float("3.10"))
'3.1'
```

Come numero, `3.10` è uguale a `3.1`: lo zero finale sparisce. Un workflow con
`python-version: 3.10` senza virgolette chiede quindi **Python 3.1**, una
versione del 2009, e fallisce con un messaggio che dice che la versione non è
stata trovata. È un errore classico e difficile da vedere a occhio. Regola:
**le versioni sempre fra virgolette**, `"3.10"` o `'3.10'`. Tutti i tuoi
workflow la rispettano già.

### Quale versione usano i tuoi workflow

Ecco la situazione oggi:

| Repository | Workflow | `python-version` | `checkout` | `setup-python` |
|---|---|---|---|---|
| castello-anima-TEI-IA | `validate-text.yml`, `main.yml` e altri quattro | `"3.11"` | `@v5` | `@v6` |
| castello-dell-anima-edizione | `validate.yml` | `"3.11"` | `@v5` | `@v6` |
| AI-assisted-transcription-protocol | `csv-dal-log.yml` (in `Archive/`) | `'3.12'` | `@v4` | `@v5` |
| manink-manoscritti | `analizza.yml`, `pagina.yml` | `"3.12"` | `@v4` | `@v5` |
| manink-manoscritti | `test.yml` | matrice 3.10–3.13 | `@v4` | `@v5` |
| bertolucci-scartafacci-TEI-edition | `ci.yml` | (nessuna: non usa Python) | `@v4` | — |
| corso-python-filologia | `corso.yml` | `"3.12"` | `@v4` | `@v5` |

Due famiglie: il Castello su 3.11, il resto su 3.12. Funzionano tutte, ma
avere due versioni significa che le guardie del Castello e gli altri script
sono provati in condizioni diverse, e che sul tuo computer (che ha **una**
versione) non riproduci esattamente nessuna delle due. Il paragrafo 6 propone
come uniformare.

> **`@v4`, `@v5`, `@v6`.** Anche le action hanno versioni. Il numero dopo la
> `@` è scelto da te: GitHub non lo aggiorna da solo. Versioni diverse di
> `checkout` fanno la stessa cosa per i tuoi scopi, ma uniformarle insieme a
> Python rende i file confrontabili a colpo d'occhio.

## 3. Installare le librerie

Nei tuoi workflow trovi tre modi diversi di installare.

**Per nome, senza versione.** `pip install --quiet openpyxl` in
`csv-dal-log.yml`, `pip install lxml` in
[validate.yml](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/validate.yml#L30-L31)
(righe 30–31). Si installa l'ultima versione uscita **il giorno
dell'esecuzione**. Comodo, ma un'esecuzione di oggi e una di fra sei mesi
possono usare `lxml` diversi.

**Da un file con le versioni fissate.** `pip install -r requirements-ci.txt` in
`validate-text.yml` (riga 43). Il file
[requirements-ci.txt](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/requirements-ci.txt)
del Castello dice:

```text
# Dipendenze Python della CI — versioni FISSATE per riproducibilità.
# Questa e' la versione con cui i derivati (data-dictionary.md, SKOS .ttl, interventi-editoriali.md)
# risultano byte-identici alla rigenerazione. Aggiornarla solo dopo aver ri-verificato i diff.
lxml==6.1.3
```

Qui la versione è una decisione esplicita, con la sua motivazione. Hai letto
questo formato nella settimana 1 (`leggi_requisiti`). È la scelta giusta per
le guardie e i generatori: se un giorno `lxml` cambia il modo in cui scrive
gli spazi o gli attributi, i tuoi derivati non cambiano di nascosto.

**Installando il progetto stesso.** `pip install -e ".[dev,binarizzazione]"` in
`test.yml` di `manink`. Le dipendenze sono scritte in `pyproject.toml`; le
parole fra parentesi quadre sono gruppi opzionali. Lo vediamo nella
settimana 8.

### La cache di pip

Scaricare le librerie a ogni esecuzione richiede tempo. `setup-python` può
conservarle fra un'esecuzione e l'altra:

```yaml
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
          cache: pip
```

Con `cache: pip`, la prima esecuzione scarica e salva; le successive
ripescano i file salvati, finché il file delle dipendenze
(`requirements.txt` o `pyproject.toml`) non cambia. Non cambia **che cosa**
si installa, solo **quanto ci mette**. Per un workflow che installa solo
`lxml` il guadagno è di pochi secondi; per `manink`, che installa numpy e
altro, è di più.

## 4. La matrice: una prova, tante versioni

Apri
[test.yml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/.github/workflows/test.yml)
di `manink` (o la copia in `dati/workflows/`). Righe 12–30:

```yaml
jobs:
  test:
    runs-on: ubuntu-latest
    strategy:
      fail-fast: false
      matrix:
        python: ["3.10", "3.11", "3.12", "3.13"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python }}
          cache: pip
      - name: Installazione
        run: pip install -e ".[dev,binarizzazione]"
      - name: Stile (ruff)
        run: ruff check src tests
      - name: Test
        run: pytest -q
```

- **Righe 15–18.** `strategy: matrix:` definisce una variabile, `python`, con
  quattro valori (una lista in linea, come quelle di ieri). GitHub crea
  **quattro copie** del job, una per valore, che girano in parallelo su quattro
  computer diversi.
- **Riga 23.** `${{ matrix.python }}` è un'**espressione**: GitHub la
  sostituisce, in ogni copia, con il valore di quella copia. Le espressioni le
  studiamo domani; per ora leggila come «metti qui la versione di questa
  copia».
- **Riga 16.** `fail-fast: false`. Normalmente, se una copia fallisce, GitHub
  annulla le altre (*fail fast*, «fallisci in fretta»). Con `false` le lascia
  finire: vuoi sapere **su quali** versioni il pacchetto funziona, non solo che
  su una non funziona.

Nella scheda Actions, un'esecuzione di `test.yml` ha nella colonna di sinistra
quattro job: `test (3.10)`, `test (3.11)`, `test (3.12)`, `test (3.13)`,
ciascuno con la sua icona.

**Quando serve una matrice?** Quando il tuo codice verrà usato da altri, su
computer che non controlli: è il caso di `manink`, che è un pacchetto. Per le
guardie di un'edizione, che girano solo sul runner e sul tuo computer, la
matrice è uno spreco: basta **una** versione, la stessa che usi tu.

## 5. Gli strumenti Python di oggi

### Una cartella di file, in ordine

Dalla settimana 4 sai usare `glob` per trovare i file. `sorted` li mette in
ordine alfabetico, così il risultato non dipende dal sistema operativo:

```python
>>> from pathlib import Path
>>> cartella = Path("moduli/06-automazione/dati/workflows")
>>> [f.name for f in sorted(cartella.glob("*.yml"))]
['analizza.yml', 'ci.yml', 'csv-dal-log.yml', 'main.yml', 'test.yml', 'validate-text.yml', 'validate.yml']
```

### `any` con una condizione composta

Nella settimana 2 hai visto `any` con un'espressione generatrice. Per sapere
se una lista di versioni ne contiene almeno una diversa da quella scelta, ma
ignorando le espressioni `${{ ... }}`:

```python
>>> versioni = ["${{ matrix.python }}"]
>>> any(v != "3.12" for v in versioni)
True
>>> any(v != "3.12" and not v.startswith("${{") for v in versioni)
False
>>> any(v != "3.12" and not v.startswith("${{") for v in ["3.11", "3.11"])
True
```

La prima risposta è sbagliata per il nostro scopo: `"${{ matrix.python }}"` è
diverso da `"3.12"`, ma non è una versione da correggere.

### Sostituire con un'espressione regolare e un gruppo

Per uniformare le versioni bisogna cambiare il **valore** dopo
`python-version:` lasciando intatto tutto il resto della riga, rientro
compreso. Nella settimana 3 hai usato `re.sub` e i gruppi. Ecco l'espressione,
pezzo per pezzo:

```text
(python-version:\s*)[\"']?\d+\.\d+[\"']?
```

| Pezzo | Che cosa trova |
|---|---|
| `(python-version:\s*)` | il nome della chiave, i due punti e gli spazi dopo; le parentesi ne fanno il **gruppo 1** |
| `[\"']?` | una virgoletta doppia o un apice, **facoltativo** (`?` vuol dire «zero o una volta») |
| `\d+\.\d+` | cifre, un punto vero, cifre: `3.11`, `3.12`, `3.10` |
| `[\"']?` | la virgoletta di chiusura, facoltativa |

Nel testo di sostituzione, `\1` vuol dire «rimetti qui ciò che ha trovato il
gruppo 1». Così il nome della chiave e gli spazi restano quelli di prima, e
cambia solo il valore:

```python
>>> import re
>>> schema = r"(python-version:\s*)[\"']?\d+\.\d+[\"']?"
>>> re.sub(schema, r'\1"3.12"', "          python-version: '3.11'")
'          python-version: "3.12"'
>>> re.sub(schema, r'\1"3.12"', "python-version: 3.10")
'python-version: "3.12"'
>>> re.sub(schema, r'\1"3.12"', "python-version: ${{ matrix.python }}")
'python-version: ${{ matrix.python }}'
```

L'ultimo esempio non cambia: dopo i due punti non ci sono cifre, quindi lo
schema non trova niente da sostituire. È esattamente ciò che vogliamo.

La `r` davanti alle stringhe (settimana 3) evita che Python interpreti a modo
suo le barre: senza, `"\1"` sarebbe un carattere invisibile, non «gruppo 1».

> **Perché non `replace("3.11", "3.12")`?** Perché cambierebbe *ogni* `3.11`
> del file, anche in un commento, in un nome di file o in un numero di
> paragrafo come `§3.11`. L'espressione regolare cambia solo i valori di
> `python-version`.

## 6. Uniformare: una proposta

Per i tuoi repository di edizione (Castello, protocollo, Bertolucci) la
proposta è:

1. **una versione sola**, la stessa per tutte le guardie e i generatori, e
   **la stessa che usi sul tuo computer**. Oggi la scelta naturale è `"3.12"`:
   è quella del corso, di `manink` e del protocollo; quando il tuo computer
   passerà a una versione più nuova, si aggiornano tutti i file insieme;
2. **le librerie fissate** in un `requirements-ci.txt` (o `requirements.txt`),
   come già fa il Castello: anche `validate.yml` dell'edizione e
   `csv-dal-log.yml` ne guadagnerebbero;
3. **le stesse versioni delle action** in tutti i file.

`manink` fa eccezione per una buona ragione: è un pacchetto, e la matrice
3.10–3.13 dichiara su quali versioni funziona. Lì si lascia com'è.

> **Un posto solo per la versione.** `setup-python` accetta, al posto di
> `python-version`, il parametro `python-version-file: .python-version`: legge
> la versione da un file di testo alla radice del repository, che contiene
> solo `3.12`. Tutti i workflow di quel repository puntano allo stesso file, e
> per cambiare versione si cambia una riga sola. È un'alternativa da
> considerare quando un repository ha molti workflow, come il Castello.

Come si fa, in pratica, quando deciderai: puoi modificare ogni file sul sito
di GitHub (apri il file, icona della matita, modifica, «Commit changes»), o
in locale con VS Code e poi `git push`. Dopo il commit, ogni workflow che ha se
stesso fra i `paths` riparte da solo: guarda nella scheda Actions che restino
tutti verdi. Oggi però **non toccare** i tuoi repository: l'esercizio lavora
sulle copie.

## 7. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`.

### Esercizio 1 · `versioni_python`

I valori di tutte le righe `python-version:`, nell'ordine, senza spazi e senza
virgolette. È lo stesso schema di `nomi_dei_passi` di lunedì: cambia solo il
prefisso. `main.yml` ha due job e quindi due righe: la risposta è
`["3.11", "3.11"]`.

<details>
<summary>Suggerimento</summary>

Copia il corpo di `nomi_dei_passi` e sostituisci `"- name:"` con
`"python-version:"` (in tutti e due i punti in cui compare).
</details>

### Esercizio 2 · `censimento`

Un dizionario `{nome del file: versioni}` per ogni `*.yml` di una cartella, in
ordine alfabetico. Leggi ogni file con `read_text(encoding="utf-8")` e passa il
testo a `versioni_python`. Una cartella senza `.yml` dà `{}`.

<details>
<summary>Suggerimento</summary>

```python
    risultato = {}
    for f in sorted(Path(cartella).glob("*.yml")):
        risultato[f.name] = versioni_python(f.read_text(encoding="utf-8"))
    return risultato
```
</details>

### Esercizio 3 · `da_uniformare`

Dato il censimento e una versione scelta, i nomi dei file da correggere, in
ordine alfabetico: quelli con almeno una versione diversa dalla scelta, senza
contare le espressioni `${{`. Ti serve il paragrafo 5 (`any`) e `.items()` del
dizionario (settimana 2).

<details>
<summary>Suggerimento</summary>

```python
    nomi = []
    for nome, versioni in censito.items():
        if any(v != scelta and not v.startswith("${{") for v in versioni):
            nomi.append(nome)
    return sorted(nomi)
```
</details>

### Esercizio 4 · `uniforma`

Restituisce il testo con ogni `python-version` numerico sostituito da `nuova`,
fra virgolette doppie. Una riga sola: il `re.sub` del paragrafo 5, con la
versione che arriva dal parametro invece che scritta a mano. Il test controlla
anche che, in `main.yml`, cambino **esattamente due righe** e nessun'altra.

<details>
<summary>Suggerimento</summary>

Il testo di sostituzione si costruisce attaccando tre pezzi:
`r'\1"' + nuova + '"'`.

```python
    return re.sub(r"(python-version:\s*)[\"']?\d+\.\d+[\"']?", r'\1"' + nuova + '"', testo)
```
</details>

```bash
pytest moduli/06-automazione -k g3
```

**Prova tu**, a test verdi, nell'interprete (con `import esercizi` dalla
cartella del modulo, oppure incollando le funzioni):

```text
censito = censimento("dati/workflows")
da_uniformare(censito, "3.12")
```

Il risultato è l'elenco dei file che toccheresti per uniformare sulla 3.12.
Confrontalo con la tabella del paragrafo 2.

## 8. Verifica e diario

1. Perché `python-version: 3.10` (senza virgolette) non installa Python 3.10?
2. Che cosa cambia, per un workflow, fra `pip install lxml` e
   `pip install -r requirements-ci.txt` con dentro `lxml==6.1.3`?
3. Una matrice con `python: ["3.11", "3.12"]` e `fail-fast: false`: quanti job
   vedi nella scheda Actions? Se il primo fallisce, il secondo finisce?
4. Che cosa fa `\1` nel testo di sostituzione di `re.sub`?

<details>
<summary>Risposte</summary>

1. Perché YAML lo legge come numero, e il numero 3.10 è 3.1: l'action cerca
   Python 3.1.
2. Il primo installa l'ultima versione disponibile il giorno dell'esecuzione,
   che può cambiare nel tempo; il secondo installa sempre la 6.1.3, e i
   derivati restano riproducibili.
3. Due job, `test (3.11)` e `test (3.12)` (o con il nome del tuo job). Sì: con
   `fail-fast: false` gli altri job non vengono annullati.
4. Rimette nel risultato il testo trovato dal primo gruppo fra parentesi
   dell'espressione.
</details>

Nel diario («Settimana 7 · G3»), oltre alla riga di oggi, scrivi quale
versione di Python hai sul tuo computer (`python3 --version`) e quale
sceglieresti per tutti i workflow delle guardie.
