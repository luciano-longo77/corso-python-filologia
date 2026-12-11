# Settimana 4 · Giorno 3 · CSV

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- perché un CSV non si legge con `split(",")`;
- leggere una tabella con `csv.reader` e con `csv.DictReader`, anche con il
  punto e virgola come separatore e con il BOM di Excel;
- perché i CSV si aprono con `newline=""`;
- scrivere un CSV con `csv.writer`, controllando virgolette e fine riga;
- scrivere «in memoria» con `io.StringIO`, e riscrivere da te `rendi_csv` di
  `xlsx_to_csv.py`.

---

## 1. Che cos'è un CSV, e perché `split` non basta

Un **CSV** (*comma-separated values*) è una tabella scritta come testo: una
riga del file per ogni riga della tabella, le celle separate da un carattere
fisso, di solito la virgola. È il formato più semplice per scambiare tabelle
fra programmi diversi, e GitHub lo mostra come tabella direttamente nella
pagina: per questo `xlsx_to_csv.py` ricava dei CSV dal tuo log in Excel.

Apri con VS Code `moduli/03-file-e-dati/dati/log_errori.csv`. Sono le prime
righe del `LOG_ERRORI.csv` del protocollo di trascrizione, più una riga di
prova (`PROVA-01`) aggiunta per gli esercizi. La seconda riga è questa:

```
A-001,A,BCP 2 Qq A 31,"Frontespizio, r.8",confusione_grafica,Scritta di,Scritta da,stabilizzato,Claude
```

La quarta cella, `Frontespizio, r.8`, contiene a sua volta una virgola. Per
non confonderla con un separatore, chi ha scritto il file l'ha messa fra
virgolette. Con gli strumenti della settimana 1 la riga si spezzerebbe male:

```python
>>> riga = 'A-001,A,BCP 2 Qq A 31,"Frontespizio, r.8",confusione_grafica'
>>> riga.split(",")
['A-001', 'A', 'BCP 2 Qq A 31', '"Frontespizio', ' r.8"', 'confusione_grafica']
```

Sei pezzi invece di cinque, con le virgolette rimaste attaccate. E le regole
del formato hanno altri due casi: una virgoletta *dentro* una cella si scrive
raddoppiata (`"dice ""sì"""` vuol dire `dice "sì"`), e una cella fra virgolette
può perfino contenere un «a capo». Scrivere a mano tutte queste regole è
facile da sbagliare. Per questo esiste il modulo `csv` della libreria standard.

## 2. `csv.reader`

```python
>>> import csv
>>> from pathlib import Path
>>> with open("moduli/03-file-e-dati/dati/log_errori.csv", encoding="utf-8-sig", newline="") as f:
...     righe = list(csv.reader(f))
...
>>> len(righe)
12
>>> righe[0][:4]
['ID_ERRORE', 'LIVELLO', 'TESTIMONE', 'SEGMENTO']
>>> righe[1][3]
'Frontespizio, r.8'
```

Riga per riga:

- `csv.reader(f)` riceve un file aperto e restituisce un oggetto da scorrere:
  a ogni giro dà **una riga della tabella come lista di stringhe**. Qui lo
  trasformiamo subito in lista con `list(...)` per poterlo guardare;
- le virgolette sono sparite e la virgola dentro `Frontespizio, r.8` è rimasta
  al suo posto: il modulo `csv` conosce le regole del formato;
- la lista va letta **dentro** il blocco `with`: fuori, il file è chiuso e il
  lettore non ha più niente da leggere.

Due parametri di `open` meritano una spiegazione.

**`encoding="utf-8-sig"`.** Il file comincia con il BOM, la marca di tre byte
che Excel mette all'inizio dei file UTF-8 (settimana 3). `utf-8-sig` la
toglie se c'è, e non fa niente se non c'è: per i CSV che passano per Excel è
la scelta sicura. Con `utf-8` semplice il BOM resterebbe attaccato alla prima
cella, come un carattere invisibile `'﻿'`. Fra poco vedrai che cosa
combina.

**`newline=""`.** Ieri hai visto che, in lettura, Python trasforma ogni `\r\n`
in `\n`. Per un CSV questa traduzione è dannosa: il modulo `csv` deve vedere i
fine riga **così come sono**, per distinguere un «a capo» che chiude una riga
della tabella da un «a capo» che sta dentro una cella fra virgolette.
`newline=""` vuol dire «non tradurre nulla, ci pensa il lettore». È la regola
ufficiale della documentazione di Python: **ogni file CSV, in lettura e in
scrittura, si apre con `newline=""`**.

### Tutto è testo

Il lettore restituisce **sempre stringhe**, anche quando la cella contiene un
numero:

```python
>>> with open("moduli/03-file-e-dati/dati/log_errori.csv", encoding="utf-8-sig", newline="") as f:
...     for riga in csv.reader(f):
...         print(riga[0], riga[7])
...
ID_ERRORE ESITO
A-001 stabilizzato
A-002 ricorrente
A-003 ricorrente
A-004 stabilizzato
A-005 non_delegabile
A-006 non_delegabile
A-007 non_delegabile
B-001 stabilizzato
B-002 stabilizzato
A-008 ricorrente
PROVA-01 
```

Se un CSV ha una colonna di numeri (`OCCORRENZE`, per esempio) e vuoi farci dei
conti, la conversione la fai tu: `int(riga[12])`. E una cella vuota è la
stringa vuota `""`, non `None`: guarda l'ultima riga, dove `ESITO` è vuoto.

## 3. Il punto e virgola: `delimiter`

In Italia, e in molti paesi europei, la virgola è il separatore dei decimali
(`0,85`). Per questo Excel in italiano salva spesso i CSV con il **punto e
virgola** come separatore. Anche la tabella delle bande di `impact_index.py`
lo usa. Il file di prova è `dati/bande.csv`:

```
# id;banda_N;banda_A  (tabella dell'annotatore per impact_index.py --bands)
seg-1-01;alta;media
seg-1-02; Critica ;Alta
seg-1-03;media;bassa

seg-1-04;altissima;media
seg-1-05;bassa
seg-1-06;bassa;massima
```

L'ho preparato apposta con tutti gli inciampi di un file vero: una riga di
commento, il BOM, spazi e maiuscole, una riga vuota, una riga con una cella
mancante, due bande fuori vocabolario. Il separatore si indica con il
parametro `delimiter`:

```python
>>> with open("moduli/03-file-e-dati/dati/bande.csv", encoding="utf-8-sig", newline="") as f:
...     for riga in csv.reader(f, delimiter=";"):
...         print(len(riga), riga)
...
3 ['# id', 'banda_N', "banda_A  (tabella dell'annotatore per impact_index.py --bands)"]
3 ['seg-1-01', 'alta', 'media']
3 ['seg-1-02', ' Critica ', 'Alta']
3 ['seg-1-03', 'media', 'bassa']
0 []
3 ['seg-1-04', 'altissima', 'media']
2 ['seg-1-05', 'bassa']
3 ['seg-1-06', 'bassa', 'massima']
```

Osserva:

- la riga vuota diventa una **lista vuota**: va saltata, altrimenti `riga[0]`
  darebbe `IndexError: list index out of range`;
- la riga con due celle va saltata anche lei, per lo stesso motivo con `riga[2]`;
- gli spazi intorno a ` Critica ` restano: il modulo `csv` non tocca il
  contenuto delle celle. Pulire (`strip`, `lower`) è compito tuo;
- il commento è una riga come le altre: il formato CSV non conosce commenti.
  Se il tuo file li usa, sei tu a riconoscerli e saltarli.

E ora il BOM. Se apri lo stesso file con `encoding="utf-8"`:

```python
>>> with open("moduli/03-file-e-dati/dati/bande.csv", encoding="utf-8", newline="") as f:
...     prima = next(csv.reader(f, delimiter=";"))
...
>>> prima[0]
'﻿# id'
>>> prima[0].startswith("#")
False
```

(`next(...)` prende un solo elemento da un oggetto da scorrere: qui la prima
riga.) Il BOM è rimasto attaccato alla prima cella, e il controllo «comincia
con `#`?» fallisce: la riga di commento verrebbe trattata come un dato. Se la
prima riga fosse stata un segmento vero, il suo id sarebbe diventato
`'﻿seg-1-01'`, e il confronto con lo `xml:id` del TEI non sarebbe mai
riuscito, senza nessun messaggio d'errore. È esattamente il genere di guasto
silenzioso che `utf-8-sig` evita.

## 4. `csv.DictReader`: le colonne per nome

Quando un CSV ha una riga d'intestazione, come il log, è più comodo e più
sicuro chiamare le colonne per **nome** che per posizione. `riga[7]` funziona
finché nessuno aggiunge una colonna prima di `ESITO`; `riga["ESITO"]` funziona
sempre.

```python
>>> with open("moduli/03-file-e-dati/dati/log_errori.csv", encoding="utf-8-sig", newline="") as f:
...     lettore = csv.DictReader(f)
...     righe = list(lettore)
...     intestazione = lettore.fieldnames
...
>>> intestazione[:3]
['ID_ERRORE', 'LIVELLO', 'TESTIMONE']
>>> len(righe)
11
>>> righe[0]["SEGMENTO"]
'Frontespizio, r.8'
>>> righe[-1]["ID_ERRORE"], righe[-1]["ESITO"]
('PROVA-01', '')
```

`DictReader` legge la prima riga come intestazione (la trovi in
`lettore.fieldnames`) e restituisce ogni riga seguente come un **dizionario**
`{nome_colonna: valore}`. Le righe sono 11 e non 12: l'intestazione non è un
dato. Anche `DictReader` accetta `delimiter=";"`.

Che cosa succede con una colonna che non esiste?

```python
>>> righe[0]["esito"]
Traceback (most recent call last):
  ...
KeyError: 'esito'
```

I nomi distinguono maiuscole e minuscole, come tutte le chiavi dei dizionari.
Un `KeyError` con il nome di una colonna quasi sempre vuol dire: errore di
battitura, o un BOM rimasto attaccato al primo nome (`'﻿ID_ERRORE'`).

**Prova tu.** Con un `for` sulle righe del `DictReader`, stampa solo le righe
il cui `MODELLO` è `"Gemini"`, con il loro `ID_ERRORE` e la `FORMA_AI`.

## 5. Scrivere: `csv.writer`

Lo scrittore è il rovescio del lettore: riceve liste e scrive righe di CSV,
mettendo le virgolette dove servono.

```python
>>> with open("prove/prova.csv", "w", encoding="utf-8", newline="") as f:
...     scrittore = csv.writer(f)
...     scrittore.writerow(["ID", "SEGMENTO", "NOTA"])
...     scrittore.writerow(["A-001", "Frontespizio, r.8", 'dice "sì"'])
...
18
41
>>> Path("prove/prova.csv").read_bytes()
b'ID,SEGMENTO,NOTA\r\nA-001,"Frontespizio, r.8","dice ""s\xc3\xac"""\r\n'
```

I numeri `18` e `41` sono i caratteri scritti (virgolette e fine riga compresi), come ieri con `write`. Leggi i
byte:

- `"Frontespizio, r.8"` è fra virgolette perché contiene una virgola;
  `A-001` no, perché non ne ha bisogno. È il comportamento predefinito,
  chiamato `csv.QUOTE_MINIMAL`: virgolette solo dove servono;
- la virgoletta interna è raddoppiata: `""sì""`;
- `\xc3\xac` sono i due byte UTF-8 della `ì` (settimana 3);
- le righe finiscono con **`\r\n`**, anche su Mac.

L'ultimo punto sorprende: lo scrittore CSV usa per tradizione il fine riga di
Windows, su ogni sistema. Per avere `\n` lo si chiede con `lineterminator="\n"`:

```python
>>> with open("prove/prova.csv", "w", encoding="utf-8", newline="") as f:
...     scrittore = csv.writer(f, lineterminator="\n")
...     scrittore.writerows([["ID", "ESITO"], ["A-001", "stabilizzato"]])
...
>>> Path("prove/prova.csv").read_bytes()
b'ID,ESITO\nA-001,stabilizzato\n'
```

`writerows` (al plurale) scrive tutte le righe di una lista in un colpo.

E qui si capisce il `newline=""` anche in scrittura: lo scrittore decide lui
il fine riga, e `open` non deve aggiungerci la sua traduzione. Su Windows,
senza `newline=""`, ogni `\r\n` dello scrittore diventerebbe `\r\r\n`, e il
CSV aperto in Excel mostrerebbe una riga vuota fra una riga e l'altra.

> **Ricetta per scrivere un CSV riproducibile:**
> `open(p, "w", encoding="utf-8", newline="")` (oppure `utf-8-sig` se deve
> aprirlo Excel) e `csv.writer(f, lineterminator="\n")`. Per il punto e
> virgola, aggiungi `delimiter=";"`.

## 6. Scrivere in memoria: `io.StringIO`

A volte vuoi il **testo** di un CSV senza scriverlo subito su disco: per
confrontarlo con il file che c'è già (è quello che fa `xlsx_to_csv.py`), o per
restituirlo da una funzione e controllarlo in un test. Lo scrittore però vuole
un file. La soluzione è un file finto, che vive in memoria: `io.StringIO`.

```python
>>> import io
>>> buffer = io.StringIO(newline="")
>>> csv.writer(buffer, lineterminator="\n").writerow(["seg-1-01", "alta", "media"])
20
>>> buffer.getvalue()
'seg-1-01,alta,media\n'
```

- `io.StringIO(newline="")` crea il file in memoria (`newline=""` per lo stesso
  motivo di prima: nessuna traduzione dei fine riga);
- lo scrittore ci scrive dentro come in un file vero;
- `getvalue()` restituisce tutto il testo scritto finora, come stringa.

Non serve chiuderlo con `with`: non c'è un file del sistema da restituire.
E vale anche al contrario: `csv.reader(io.StringIO(testo, newline=""))` legge
un CSV da una stringa. Lo usano i test di oggi per controllare che il tuo CSV
si rilegga identico.

## 7. Nel tuo codice

### `impact_index.py --bands`

In [impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py),
righe 132–137:

```python
    bands = {}
    if a.bands:
        with open(a.bands) as fh:
            for row in csv.reader(fh, delimiter=";"):
                if len(row) >= 3 and not row[0].startswith("#"):
                    bands[row[0].strip()] = (row[1].strip().lower(), row[2].strip().lower())
```

Adesso lo leggi tutto:

- `a.bands` è il nome del file passato con l'opzione `--bands` (lo vedremo con
  `argparse` nella settimana 6). Se c'è, si apre **con `with`**: bene;
- `csv.reader(fh, delimiter=";")`: il punto e virgola;
- la condizione salta le righe corte (comprese quelle vuote, che hanno
  lunghezza 0) e i commenti;
- il dizionario `bands` associa a ogni id la coppia di bande, ripulite da
  spazi e portate in minuscolo.

È scritto bene. Mancano però due parametri di `open`, e adesso sai perché
contano:

1. **nessun `encoding`**: su un Windows con codifica predefinita `cp1252` un
   file UTF-8 con accenti negli id verrebbe letto male; e se la tabella è stata
   salvata da Excel con il BOM, il BOM resta attaccato alla prima cella. Hai
   visto nel paragrafo 3 che allora il commento in prima riga non è più
   riconosciuto, e un id in prima riga non corrisponde più a nessun `<seg>`;
2. **nessun `newline=""`**: qui il danno pratico è minimo, perché nessuna
   cella contiene un «a capo», ma la regola del modulo `csv` lo chiede.

La versione robusta cambia una riga sola:

```python
        with open(a.bands, encoding="utf-8-sig", newline="") as fh:
```

È il primo esercizio di oggi.

### `manink/valuta.py`

In [valuta.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/valuta.py),
righe 18–20, la lettura della «verità» dell'editore è da manuale:

```python
def _leggi(percorso: str) -> list[dict]:
    with open(percorso, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
```

`utf-8-sig`, `newline=""`, `with`, `DictReader`: c'è tutto. Nota il `return`
dentro il `with`: la lista viene costruita mentre il file è aperto, poi la
funzione esce e il `with` chiude il file. E guarda l'annotazione
`-> list[dict]`: «restituisce una lista di dizionari», proprio quello che
produce `DictReader`.

### `xlsx_to_csv.py`: `rendi_csv`

In [xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py),
righe 60–63:

```python
def rendi_csv(righe):
    buffer = io.StringIO(newline="")
    csv.writer(buffer, quoting=csv.QUOTE_MINIMAL, lineterminator="\n").writerows(righe)
    return buffer.getvalue()
```

Tre righe che contengono tutto il paragrafo 5 e il paragrafo 6: un file in
memoria, uno scrittore con virgolette minime (scritto esplicitamente, anche se
è il valore predefinito: chi legge non deve indovinarlo) e fine riga `\n`, e
il testo restituito con `getvalue()`. Nota anche che lo scrittore non viene
salvato in una variabile: si crea e si usa sulla stessa riga. Il quarto
esercizio te la fa riscrivere, con in più la scelta del separatore.

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`:

```bash
pytest moduli/03-file-e-dati -k g3
```

In cima alla sezione trovi due costanti già pronte, `BANDE_N` e `BANDE_A`:
sono i vocabolari delle bande (gli insiemi della settimana 2).

### Esercizio 1 · `leggi_bande`

Riscrive le righe 132–137 di `impact_index.py` in forma robusta, dentro una
funzione che restituisce il dizionario. Con `dati/bande.csv` deve dare cinque
voci (la riga `seg-1-05` ha solo due celle e si salta).

<details>
<summary>Suggerimento 1</summary>

Parti dalla riga di `open` corretta nel paragrafo 7. Dentro il `for`, usa
`continue` per saltare le righe da scartare (come nella settimana 1 con le
righe di `requirements.txt`), poi registra la riga nel dizionario.
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    bande = {}
    with open(percorso, encoding="utf-8-sig", newline="") as f:
        for riga in csv.reader(f, delimiter=";"):
            if len(riga) < 3 or riga[0].startswith("#"):
                continue
            bande[riga[0].strip()] = (___, ___)
    return bande
```

L'`or` è il contrario dell'`and`: basta che **una** delle due condizioni sia
vera. Nota l'ordine: se la riga è vuota, `len(riga) < 3` è già vero e Python
non valuta nemmeno `riga[0]`, che darebbe errore.
</details>

### Esercizio 2 · `bande_non_valide`

Riceve il dizionario prodotto da `leggi_bande` e restituisce i messaggi per le
bande fuori vocabolario, in ordine di id. Il formato esatto è nella docstring:

```
seg-1-04: banda_N 'altissima' fuori vocabolario
```

<details>
<summary>Suggerimento</summary>

```python
    problemi = []
    for sid in sorted(bande):
        banda_n, banda_a = bande[sid]
        if banda_n not in BANDE_N:
            problemi.append(f"{sid}: banda_N '{banda_n}' fuori vocabolario")
        ___
    return problemi
```

`sorted` su un dizionario ordina le sue chiavi. `not in` è il contrario di `in`.
</details>

### Esercizio 3 · `conta_per_campo`

Conta i valori di una colonna di un CSV con intestazione. Con
`dati/log_errori.csv` e `"LIVELLO"` deve dare `{"A": 8, "B": 2, "C": 1}`. Le
celle vuote non si contano (l'`ESITO` di `PROVA-01`).

<details>
<summary>Suggerimento</summary>

Il conteggio è quello di `conta_valori` della settimana 2:
`conteggi[v] = conteggi.get(v, 0) + 1`. Il resto è un `with open` con
`utf-8-sig` e `newline=""`, e un `for riga in csv.DictReader(f):` in cui
`v = riga[campo]`. Se `v == ""`, `continue`.
</details>

### Esercizio 4 · `rendi_csv`

Riscrivi la funzione di `xlsx_to_csv.py` **senza guardarla**, partendo dalla
docstring e dal paragrafo 6. In più c'è il parametro `delimitatore`, da passare
allo scrittore come `delimiter=delimitatore`.

<details>
<summary>Suggerimento</summary>

```python
    buffer = io.StringIO(newline="")
    scrittore = csv.writer(buffer, delimiter=delimitatore,
                           quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    scrittore.writerows(righe)
    return buffer.getvalue()
```

Una chiamata di funzione si può spezzare su più righe dentro le parentesi: la
seconda riga si allinea all'apertura per leggibilità.
</details>

## 9. Verifica e diario

1. Perché `riga.split(",")` non basta per leggere il log?
2. A che cosa serve `newline=""` quando si apre un CSV?
3. Hai letto un CSV con `encoding="utf-8"` e `DictReader`, e `riga["ID_ERRORE"]`
   dà `KeyError`, anche se la colonna c'è. Qual è il sospetto principale?
4. Perché `rendi_csv` scrive in un `io.StringIO` invece che direttamente nel file?

<details>
<summary>Risposte</summary>

1. Perché una cella fra virgolette può contenere virgole (e virgolette raddoppiate, e perfino «a capo»), e `split` taglia a ogni virgola senza conoscere le regole del formato.
2. A lasciare i fine riga intatti, perché è il modulo `csv` a gestirli: in lettura per riconoscere gli «a capo» dentro le celle, in scrittura per non far diventare `\r\n` un `\r\r\n` su Windows.
3. Il BOM: con `utf-8` resta attaccato al primo nome di colonna, che diventa `'﻿ID_ERRORE'`. Si apre con `utf-8-sig`.
4. Per avere il testo del CSV come stringa: così si può confrontare con il file esistente prima di decidere se scrivere, e si può controllare in un test.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 4 · G3».
