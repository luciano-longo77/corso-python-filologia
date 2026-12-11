# Settimana 7 · Giorno 2 · Quando parte un workflow

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- quali eventi fanno partire i tuoi workflow: `push`, `pull_request`,
  `workflow_dispatch`;
- come funzionano i filtri `branches` e `paths`, e rispondere alla domanda
  «perché il mio workflow non è partito?»;
- lanciare un workflow a mano dalla scheda Actions, e la differenza con
  «Re-run jobs»;
- che cosa fa `if: github.event_name == ...` in un passo;
- perché in `validate-text.yml` la lista dei percorsi è scritta due volte, e
  controllarlo con un insieme Python;
- trasformare uno schema come `data/*.xlsx` in un'espressione regolare.

---

## 1. Gli eventi

Ieri hai visto che la chiave `on:` elenca gli **eventi** che fanno partire un
workflow. Nei tuoi file ne compaiono tre.

### `push`

Parte quando arrivano commit nuovi su GitHub. Non importa come: `git push` dal
terminale, «Commit changes» dopo un upload dal browser, una modifica fatta con
la matita nella pagina di un file. Per GitHub sono tutti push.

### `pull_request`

Una **pull request** (in breve PR) è una proposta di modifica: qualcuno (anche
tu) lavora su un ramo separato e chiede di unirlo a `main`. La PR è una pagina
di GitHub dove si discute e si guardano le differenze prima di accettare. Con
`pull_request` fra gli eventi, il workflow parte quando la PR viene aperta e
ogni volta che riceve commit nuovi: così vedi se la proposta rompe qualcosa
**prima** di accettarla.

Se lavori da solo e mandi i commit direttamente su `main`, come fai di solito,
`pull_request` non scatta quasi mai. Tienilo a mente: ci torniamo nel
paragrafo 6.

### `workflow_dispatch`

Non è un fatto del repository ma un **clic**: aggiunge nella scheda Actions il
pulsante **Run workflow**. Si scrive senza niente dopo i due punti:

```yaml
  workflow_dispatch:
```

Tutti i tuoi workflow ce l'hanno, ed è un'ottima abitudine: ti permette di
lanciare un controllo quando vuoi, senza dover fare un commit finto.

> **Altri eventi.** Ne esistono molti: `schedule` (a orari fissi, come una
> sveglia), `release` (quando pubblichi una versione), e altri. Nei tuoi
> repository non compaiono, e per le guardie non servono.

## 2. I filtri: `branches` e `paths`

Sotto `push` e `pull_request` si possono mettere dei **filtri**: il workflow
parte solo se l'evento li soddisfa tutti.

```yaml
on:
  push:
    branches: [main]
    paths:
      - 'data/*.xlsx'
      - 'scripts/xlsx_to_csv.py'
```

- `branches: [main]`: solo i commit sul ramo `main` (per `pull_request`: solo
  le PR che chiedono di entrare in `main`);
- `paths`: solo se **almeno uno** dei file cambiati nel push corrisponde ad
  **almeno uno** degli schemi della lista.

Se un push cambia solo `README.md`, questo workflow **non parte**, e nella
scheda Actions non compare niente: non un'esecuzione saltata, proprio niente.
È la risposta alla domanda più frequente, «perché il mio workflow non è
partito?»: quasi sempre il file che hai cambiato non è nella lista `paths`.

### Gli schemi dei percorsi

Gli schemi usano due caratteri speciali:

| Schema | Che cosa vuol dire | Corrisponde | Non corrisponde |
|---|---|---|---|
| `data/*.xlsx` | `*`: qualunque sequenza di caratteri **tranne** `/` | `data/LOG.xlsx` | `data/vecchi/LOG.xlsx` |
| `tei/text/**` | `**`: qualunque sequenza, `/` compresi | `tei/text/a.xml`, `tei/text/cap/b.xml` | `tei/header/h.xml` |
| `schema/tei_all.rng` | nessun carattere speciale: il percorso esatto | `schema/tei_all.rng` | `schema/altro.rng` |

Un singolo `*`, quindi, non scende nelle sottocartelle; `**` sì. Il punto `.`
non ha niente di speciale: vale un punto.

> **Esclusioni.** Esistono anche `paths-ignore:` (parti sempre, **tranne** se
> cambiano solo questi file) e gli schemi che cominciano con `!` (togli dalla
> lista). Nei tuoi workflow non ci sono; se li incontri, ora sai dove cercare.

### Perché ogni workflow elenca se stesso

Guarda l'ultima voce della lista in quasi tutti i tuoi workflow:

```yaml
      - '.github/workflows/csv-dal-log.yml'
```

Il workflow elenca **il proprio file**. Il motivo: quando modifichi il
workflow, vuoi vederlo girare subito, per sapere se la modifica funziona. Senza
quella riga, cambiare il workflow non lo farebbe partire, e scopriresti
l'errore solo al prossimo cambiamento dei dati. In `validate-text.yml` c'è
anche `.github/workflows/scripts/**`: se cambia una guardia, il workflow che la
usa riparte.

> **Saltare apposta.** Se un commit contiene `[skip ci]` nel messaggio, GitHub
> non fa partire i workflow di `push` e `pull_request` per quel commit. Utile
> per un commit che corregge solo un refuso nella documentazione.

## 3. Lanciare a mano, e rilanciare

### Run workflow

Nella scheda Actions, clicca il nome del workflow nella colonna di sinistra. Se
il file contiene `workflow_dispatch`, sopra l'elenco delle esecuzioni compare
una striscia con il pulsante **Run workflow**. Cliccandolo si apre un piccolo
modulo:

- *Use workflow from*: il ramo da usare (lascia `main`);
- eventuali **campi** definiti dal workflow (li vediamo fra poco);
- il pulsante verde **Run workflow**, che lo fa partire.

Dopo qualche secondo (a volte serve ricaricare la pagina) la nuova esecuzione
compare in cima all'elenco, con l'evento `workflow_dispatch`.

Due condizioni perché il pulsante compaia: il file deve contenere
`workflow_dispatch`, e deve stare sul ramo principale del repository (`main`).
Se hai appena aggiunto `workflow_dispatch` in un altro ramo, il pulsante non
c'è ancora.

### Re-run jobs: non è la stessa cosa

| | **Run workflow** | **Re-run jobs** |
|---|---|---|
| Dove | pagina del workflow | pagina di un'esecuzione |
| Che commit usa | l'ultimo del ramo scelto | lo stesso dell'esecuzione originale |
| Evento | `workflow_dispatch` | lo stesso dell'originale (per esempio `push`) |
| Quando usarlo | vuoi un controllo ora, o un'azione «a mano» | qualcosa è andato storto per cause esterne |

La differenza conta davvero in `csv-dal-log.yml`, come vedi nel paragrafo
seguente: rilanciare un'esecuzione partita da un push rifà il **controllo**;
solo «Run workflow» **rigenera** i CSV.

Dal terminale, con la GitHub CLI, lo stesso lancio a mano è:

```bash
gh workflow run "CSV dal log"
```

### I campi del modulo: `inputs`

Un `workflow_dispatch` può chiedere dei valori a chi lo lancia. Il tuo
[analizza.yml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/.github/workflows/analizza.yml#L6-L30)
di `manink` (righe 6–30) ne definisce sette:

```yaml
on:
  workflow_dispatch:
    inputs:
      immagini:
        description: "Cartella delle immagini (nel repository)"
        default: "immagini"
        required: true
      mani:
        description: "Numero di mani, se noto (0 = stima automatica)"
        default: "0"
```

Ogni campo ha un nome (`immagini`, `mani`), una descrizione che compare nel
modulo, e un valore predefinito. Il giorno 4 vediamo come il workflow legge
quei valori.

## 4. Passi che girano solo per certi eventi: `if`

Un passo può avere una **condizione**: se è falsa, il passo viene saltato
(icona grigia nel log). In `csv-dal-log.yml`:

```yaml
      - name: Controlla che i CSV corrispondano al log
        if: github.event_name == 'push'
        run: python3 scripts/xlsx_to_csv.py --verifica

      - name: Rigenera i CSV (solo se lanciato a mano)
        if: github.event_name == 'workflow_dispatch'
        run: python3 scripts/xlsx_to_csv.py
```

`github.event_name` contiene il nome dell'evento che ha fatto partire
l'esecuzione. `==` confronta, come in Python; le stringhe sono fra apici
**semplici** (in queste condizioni GitHub non accetta le doppie).

Lo stesso file fa quindi due mestieri diversi a seconda di come parte: dopo un
push **controlla**, lanciato a mano **rigenera e allega**. È un uso elegante di
`if`, e si legge con quello che sai già.

**Prova tu.** Nella scheda Actions di un tuo repository, apri un'esecuzione
partita da `push` e una partita da `workflow_dispatch` (il filtro *Event*
sopra l'elenco aiuta). Se il workflow ha passi con `if`, quali hanno l'icona
grigia nell'una e nell'altra?

## 5. Gli strumenti Python di oggi

### Liste scritte su una riga

Ieri hai letto liste a blocco (`- voce`). Le liste in linea, come
`["3.10", "3.11"]` o `[main]`, si leggono con tre operazioni che conosci:
togliere le parentesi con una fetta, dividere alle virgole, ripulire ogni
pezzo.

```python
>>> valore = '["src/**", "tests/**", "pyproject.toml"]'
>>> interno = valore[1:-1]
>>> interno
'"src/**", "tests/**", "pyproject.toml"'
>>> interno.split(",")
['"src/**"', ' "tests/**"', ' "pyproject.toml"']
>>> [p.strip().strip("'\"") for p in interno.split(",")]
['src/**', 'tests/**', 'pyproject.toml']
```

`valore[1:-1]` è la fetta «dal secondo al penultimo carattere»: toglie la
prima e l'ultima parentesi. Attenzione alla lista vuota:

```python
>>> "[]"[1:-1].split(",")
['']
```

`split` su una stringa vuota restituisce una lista con **una** stringa vuota,
non una lista vuota. Nell'esercizio dovrai scartare i pezzi vuoti con un `if`
dentro la comprehension.

### Variabili «di stato»

Per trovare i `paths` di `push` bisogna sapere, a ogni riga, **dove siamo**:
dentro il blocco di `push`? dentro la sua lista `paths`? Un ciclo `for` vede una
riga alla volta e non ricorda le precedenti. Si risolve con delle variabili
booleane che tengono il segno, come un dito che scorre una pagina:

```text
dentro_evento = False
for riga in testo.splitlines():
    if (questa riga apre il blocco di push):
        dentro_evento = True
    elif (questa riga chiude il blocco):
        dentro_evento = False
    elif dentro_evento:
        (questa riga sta dentro push: guardala)
```

Si chiamano **variabili di stato**. Il trucco è decidere, per ogni riga, se
cambia lo stato; e il rientro (giorno 1) ti dice proprio questo: una riga con
rientro 2 o meno chiude qualunque blocco di livello evento.

### Dagli schemi alle espressioni regolari

Per decidere se `data/LOG.xlsx` corrisponde a `data/*.xlsx` userai il modulo
`re` (settimana 3). L'idea: trasformare lo schema in un'espressione regolare.

Primo problema: nello schema il punto vale un punto, ma in un'espressione
regolare `.` vale «qualunque carattere». `re.escape` mette una barra davanti a
tutti i caratteri speciali, così valgono se stessi:

```python
>>> import re
>>> re.escape("data/*.xlsx")
'data/\\*\\.xlsx'
```

(Python mostra le barre raddoppiate; nel testo vero ce n'è una sola: `data/\*\.xlsx`.)

Secondo passo: ora l'asterisco è diventato `\*`; lo sostituiamo con
`[^/]*`, cioè «qualunque sequenza di caratteri diversi da `/`»:

```python
>>> re.escape("data/*.xlsx").replace(r"\*", "[^/]*")
'data/[^/]*\\.xlsx'
```

E il doppio asterisco? Prima di tutto si divide lo schema a ogni `**`,
si trasforma ogni pezzo come sopra, e si riattaccano i pezzi con `.*`
(«qualunque cosa, `/` compreso»):

```python
>>> "tei/text/**".split("**")
['tei/text/', '']
>>> "Micro-commits/**/data/**".split("**")
['Micro-commits/', '/data/', '']
```

Terzo: per confrontare **tutto** il percorso, non un pezzo, si usa
`re.fullmatch` invece di `re.search`. `search` cerca lo schema dovunque;
`fullmatch` pretende che copra il testo dall'inizio alla fine:

```python
>>> re.search("tei", "docs/tei.md") is None
False
>>> re.fullmatch("tei", "docs/tei.md") is None
True
>>> re.fullmatch(r"data/[^/]*\.xlsx", "data/LOG.xlsx") is None
False
>>> re.fullmatch(r"data/[^/]*\.xlsx", "data/vecchi/LOG.xlsx") is None
True
```

> **Una semplificazione.** Per GitHub, `**/` può valere anche «nessuna
> cartella»: `Micro-commits/**/data/**` corrisponde anche a
> `Micro-commits/data/x.xml`. La nostra versione no. Per capire i tuoi
> workflow basta; se un giorno ti servisse la regola esatta, la documentazione
> di GitHub ha una pagina intera sugli schemi (*filter pattern cheat sheet*).

## 6. Nel tuo codice: la lista ripetuta di `validate-text.yml`

Apri
[validate-text.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/validate-text.yml#L3-L24)
(righe 3–24) o la copia in `dati/workflows/`:

```yaml
on:
  push:
    branches: [main]
    paths:
      - "tei/text/**"
      - "tei/taxonomy/tassonomia-gh.xml"
      - "tei/header/**"
      - "schema/tei_all.rng"
      - "schema/impactindex.sch"
      - ".github/workflows/validate-text.yml"
      - ".github/workflows/scripts/**"
  pull_request:
    branches: [main]
    paths:
      - "tei/text/**"
      - "tei/taxonomy/tassonomia-gh.xml"
      - "tei/header/**"
      - "schema/impactindex.sch"
      - "schema/tei_all.rng"
      - ".github/workflows/validate-text.yml"
      - ".github/workflows/scripts/**"
  workflow_dispatch:
```

Riga per riga:

- **righe 4–13**: il push su `main` fa partire il workflow se cambia il testo
  (`tei/text/**`, qualunque file a qualunque profondità), la tassonomia (un
  file preciso), l'header, i due schemi, il workflow stesso o una qualunque
  guardia;
- **righe 14–23**: la stessa cosa per le pull request verso `main`;
- **riga 24**: il pulsante «Run workflow».

Le due liste **sembrano** uguali, ma guarda le righe 10–11 e 20–21: i due
schemi sono in ordine inverso. Non cambia niente (l'ordine nei `paths` non
conta), ma è il segno di un problema: due liste che devono restare uguali,
mantenute a mano. Il giorno in cui aggiungerai uno schema a una e non
all'altra, `push` e `pull_request` si comporteranno in modo diverso, e nessuno
se ne accorgerà. Lo stesso schema si ripete in
[main.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/main.yml#L3-L14)
e in `validate.yml` di `castello-dell-anima-edizione`.

Con Python e gli insiemi della settimana 2 lo controlli in un attimo
(`percorsi` è l'esercizio 3 di oggi: per ora fidati del risultato):

```python
>>> push = ["tei/text/**", "schema/tei_all.rng", "schema/impactindex.sch"]
>>> pr = ["tei/text/**", "schema/impactindex.sch", "schema/tei_all.rng"]
>>> push == pr
False
>>> set(push) == set(pr)
True
>>> set(push) - set(pr)
set()
```

Le liste sono diverse (l'ordine conta per le liste), gli insiemi uguali (per
gli insiemi l'ordine non esiste). La differenza `set(push) - set(pr)` ti dice
quali schemi sono **solo** nella prima: qui nessuno.

**Come evitarlo.** Tre strade, dalla più semplice:

1. **Togliere `pull_request`.** Se lavori da solo direttamente su `main`, le
   PR non le apri mai e la seconda lista non serve. Resta `push`, resta
   `workflow_dispatch`. È la scelta più onesta per un progetto individuale.
2. **Togliere i `paths` da `pull_request`.** Come fa `test.yml` di `manink`
   (righe 4–6): `push` ha i suoi filtri, `pull_request:` non ne ha e parte per
   ogni PR. Le PR sono rare: un controllo in più non costa niente.
3. **Tenere le due liste, ma verificarle.** Un test Python, come quello che
   scrivi oggi, che fallisce se gli insiemi sono diversi. Le versioni recenti
   di GitHub Actions accettano anche le *ancore* YAML (`&nome` per dare un
   nome a un blocco, `*nome` per ripeterlo), che eliminano la copia; se le
   vuoi usare, controlla prima nella documentazione di GitHub che siano
   supportate per il tuo caso.

Non cambiare niente oggi nei tuoi repository: annota nel diario quale strada
preferisci.

## 7. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`. Gli esercizi si appoggiano l'uno all'altro: fai
in ordine.

### Esercizio 1 · `lista_in_linea`

Da `'["3.10", "3.11"]'` a `["3.10", "3.11"]`. Prima togli gli spazi ai lati
del valore; se non comincia con `[` **e** finisce con `]`, solleva
`ValueError`. Poi fai come nel paragrafo 5, scartando i pezzi vuoti.

<details>
<summary>Suggerimento</summary>

```python
    valore = valore.strip()
    if not (valore.startswith("[") and valore.endswith("]")):
        raise ValueError(f"non è una lista in linea: {valore}")
    interno = valore[1:-1]
    return [p.strip().strip("'\"") for p in interno.split(",") if p.strip() != ""]
```
</details>

### Esercizio 2 · `eventi`

Le chiavi sotto `on:`. Tre casi:

- `on:` da solo: raccogli le chiavi con rientro **esattamente** 2 che seguono,
  finché non arriva una riga con rientro 0;
- `on: [push, pull_request]`: usa `lista_in_linea` su ciò che segue `on:`;
- `on: workflow_dispatch`: restituisci una lista con quell'unica parola.

Ti serve una variabile di stato, `dentro`, che diventa vera quando incontri
`on:` e falsa alla riga di rientro 0 successiva. Attenzione: in `analizza.yml`
sotto `workflow_dispatch` ci sono `inputs` e i campi, con rientri 4, 6, 8: non
sono eventi.

<details>
<summary>Suggerimento 1 · lo scheletro</summary>

```python
    trovati = []
    dentro = False
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        r = rientro(riga)
        if r == 0:
            dentro = False
            if pulita.startswith("on:"):
                ___   # qui i tre casi
            continue
        if dentro and r == 2:
            trovati.append(pulita.split(":")[0])
    return trovati
```
</details>

<details>
<summary>Suggerimento 2 · i tre casi</summary>

```python
                resto = pulita[len("on:"):].strip()
                if resto.startswith("["):
                    return lista_in_linea(resto)
                if resto != "":
                    return [resto]
                dentro = True
```

Nei primi due casi la risposta è già completa: `return` esce subito dalla
funzione, senza leggere il resto del file.
</details>

### Esercizio 3 · `percorsi`

La lista `paths` di un evento. È l'esercizio più lungo della giornata: leggi
la docstring con calma, poi usa **due** variabili di stato.

- Ogni riga con rientro **2 o meno** chiude il blocco precedente: in quel
  momento `dentro_evento` diventa vero solo se la riga ha rientro 2 e la sua
  chiave è l'evento cercato; `dentro_paths` diventa falso.
- Dentro l'evento, la riga che comincia con `paths:` ha due forme: se dopo i
  due punti c'è qualcosa (`paths: ["src/**", ...]`, come in `test.yml`),
  restituisci subito `lista_in_linea` di quel resto; altrimenti accendi
  `dentro_paths`.
- Con `dentro_paths` acceso, ogni riga che comincia con `- ` è un elemento; la
  prima riga che non comincia così spegne `dentro_paths` (in `csv-dal-log.yml`
  non succede, ma potrebbe esserci un'altra chiave dopo la lista).

<details>
<summary>Suggerimento 1 · lo scheletro</summary>

```python
    risultato = []
    dentro_evento = False
    dentro_paths = False
    for riga in testo.splitlines():
        pulita = riga.strip()
        if pulita == "" or pulita.startswith("#"):
            continue
        r = rientro(riga)
        if r <= 2:
            dentro_evento = ___
            dentro_paths = False
            continue
        if not dentro_evento:
            continue
        if pulita.startswith("paths:"):
            ___
        if dentro_paths:
            ___
    return risultato
```
</details>

<details>
<summary>Suggerimento 2 · le parti mancanti</summary>

```python
            dentro_evento = r == 2 and pulita.split(":")[0] == evento
```

```python
        if pulita.startswith("paths:"):
            resto = pulita[len("paths:"):].strip()
            if resto != "":
                return lista_in_linea(resto)
            dentro_paths = True
            continue
        if dentro_paths:
            if pulita.startswith("- "):
                risultato.append(pulita[2:].strip().strip("'\""))
            else:
                dentro_paths = False
```

La prima riga è un'assegnazione con un confronto a destra: `dentro_evento`
riceve `True` o `False`, il risultato dell'`and`.
</details>

### Esercizio 4 · `corrisponde`

Vero se il percorso corrisponde ad almeno uno degli schemi. Per ogni schema:
dividi a `**`, trasforma ogni pezzo con `re.escape` e `replace`, riattacca con
`".*"`, prova `re.fullmatch`. Al primo che corrisponde, `return True`; se
nessuno corrisponde, alla fine `return False`.

<details>
<summary>Suggerimento</summary>

```python
    for schema in schemi:
        pezzi = schema.split("**")
        pezzi_regex = [re.escape(p).replace(r"\*", "[^/]*") for p in pezzi]
        regex = ".*".join(pezzi_regex)
        if re.fullmatch(regex, percorso):
            return True
    return False
```

`if re.fullmatch(...)` funziona perché un risultato trovato conta come vero e
`None` come falso.
</details>

```bash
pytest moduli/06-automazione -k g2
```

**Prova tu**, a test verdi: un tuo commit cambia soltanto
`docs/teiText-guida-codifica.md`. Con `percorsi` e `corrisponde`, scopri se
`validate-text.yml` parte. E se cambia
`.github/workflows/scripts/e2_guard.py`?

## 8. Verifica e diario

1. Fai un push che cambia solo `README.md` in un repository il cui unico
   workflow ha `paths: ["src/**"]`. Che cosa vedi nella scheda Actions?
2. `data/*.csv` corrisponde a `data/csv/LOG_ERRORI.csv`? E `data/**`?
3. Un'esecuzione di `csv-dal-log.yml` partita da un push è fallita. Premi
   «Re-run all jobs»: ottieni i CSV rigenerati da scaricare?
4. Perché `["a", "b"] == ["b", "a"]` è falso ma
   `set(["a", "b"]) == set(["b", "a"])` è vero?

<details>
<summary>Risposte</summary>

1. Niente: il workflow non parte e non compare nessuna esecuzione, nemmeno
   «saltata».
2. No: `*` non attraversa la `/` di `csv/`. `data/**` sì.
3. No: il rilancio rifà la stessa esecuzione, con lo stesso evento `push`;
   quindi gira il passo di controllo, non quelli con
   `if: github.event_name == 'workflow_dispatch'`. Per rigenerare serve
   «Run workflow».
4. Per le liste l'ordine fa parte del valore; un insieme non ha ordine, conta
   solo quali elementi contiene.
</details>

Scrivi la riga del diario («Settimana 7 · G2») e, accanto, quale delle tre
strade del paragrafo 6 sceglieresti per `validate-text.yml`, e perché.
