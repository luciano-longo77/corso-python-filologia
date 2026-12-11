# Settimana 4 · Giorno 5 · Output riproducibili e modalità «verifica»

**Tempo:** circa un'ora: 20 minuti di lettura, 35 di mini-progetto, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa vuol dire che un file generato è «riproducibile», e perché i tuoi
  repository ci tengono;
- riconoscere le sei fonti più comuni di differenze fantasma (ordine, date,
  numeri, percorsi, fine riga, chiavi JSON) e il rimedio per ciascuna;
- leggere dall'inizio alla fine la logica di `main` in `xlsx_to_csv.py`;
- scrivere da te uno strumento completo con la modalità `--verifica`: genera,
  confronta, scrive solo se serve, ed esce con 1 se qualcosa non è allineato.

Oggi si chiude la settimana mettendo insieme tutto: percorsi (lunedì), testo
(martedì), CSV (mercoledì) e la disciplina dei formati stabili (giovedì).

---

## 1. Che cosa vuol dire «riproducibile»

Molti file dei tuoi repository non li scrivi tu: li **genera** uno script a
partire da un'altra fonte. Il data dictionary nasce dalla tassonomia TEI, il
rendiconto degli interventi nasce dal testo TEI, i CSV del protocollo nascono
dal log in Excel. Sono *derivati*.

Un derivato è **riproducibile** se, rilanciando lo script sulla stessa fonte,
si ottiene un file **identico byte per byte** a quello di prima. Non «uguale
nel contenuto», non «equivalente»: identico.

Perché tanto rigore? Per tre ragioni pratiche.

1. **I diff dicono la verità.** Se modifichi una categoria nella tassonomia e
   rigeneri, `git diff` deve mostrarti **solo** la riga di quella categoria.
   Se invece cambiano anche l'ordine delle righe, la data in testa e tutti i
   fine riga, la modifica vera si perde nel rumore.
2. **Si può controllare in automatico.** Se lo stesso input dà sempre lo stesso
   output, una macchina può verificare che il derivato nel repository
   corrisponde alla fonte: basta rigenerarlo in memoria e confrontare. È quello
   che fa il workflow «CSV dal log».
3. **Ti fidi del risultato.** Un output che cambia da solo, a fonte invariata,
   vuol dire che qualcosa nel processo dipende dal caso o dalla macchina.

La docstring di `estrattore_interventi.py` lo dice in una riga (riga 17):
*«Output deterministico (nessun timestamp): i diff sono puliti.»*

## 2. Sei fonti di differenze fantasma

### 1. L'ordine

Gli insiemi di Python **non hanno un ordine stabile fra un'esecuzione e
l'altra**. Prova a lanciare quattro volte, dal terminale:

```bash
python3 -c "print({'alta', 'media', 'bassa', 'critica'})"
```

Quattro esecuzioni di prova hanno dato:

```
{'alta', 'media', 'critica', 'bassa'}
{'bassa', 'critica', 'alta', 'media'}
{'alta', 'critica', 'bassa', 'media'}
{'critica', 'media', 'alta', 'bassa'}
```

È voluto: per ragioni di sicurezza, Python mescola in modo diverso a ogni
avvio la posizione delle stringhe negli insiemi. Se uno script scrive le voci
di un insieme nell'ordine in cui escono, ogni esecuzione produce un file
diverso. Lo stesso vale, l'hai visto lunedì, per `iterdir`, `glob` e `rglob`,
che dipendono dal disco.

**Rimedio:** `sorted(...)` prima di scrivere, sempre. I dizionari invece
ricordano l'ordine di inserimento: sono stabili se li costruisci sempre nello
stesso ordine, ma se non ne sei sicuro, ordina le chiavi.

### 2. Date e ore di generazione

Una riga come `*Generato il 11/12/2026 alle 10:42*` in testa a un rapporto
rende il file diverso a ogni esecuzione, anche se nient'altro è cambiato.

**Rimedio:** niente data di generazione nei derivati. La data in cui un file è
cambiato la sa già `git log`. Se una data serve davvero (la data di una
versione, per esempio), deve venire dalla **fonte**, non dall'orologio, e va
scritta in formato ISO con `isoformat()` (settimana 1).

### 3. I numeri con la virgola

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> round(0.1 + 0.2, 3)
0.3
>>> f"{0.1 + 0.2:.3f}"
'0.300'
```

I numeri decimali nel computer sono approssimati, e le ultime cifre possono
dipendere dall'ordine dei calcoli. Un indice d'impatto scritto con 17 cifre
è un invito alle differenze fantasma (e non si legge).

**Rimedio:** decidi quante cifre ti servono e formatta sempre allo stesso modo:
`round(x, 3)` come fa `compute` in `impact_index.py` (riga 45), oppure una
f-string con `:.3f`. Ricordi anche `valore` della settimana 1, che scrive
`3.0` come `"3"`: è lo stesso problema, risolto in `xlsx_to_csv.py`.

### 4. I percorsi

Un rapporto che contiene `/Users/luciano/castello/tei/testo.xml` è diverso da
quello generato su GitHub, dove il percorso comincia con `/home/runner/...`.
E su Windows le barre sono rovesciate.

**Rimedio:** nei file generati scrivi percorsi **relativi** alla radice del
repository e con `as_posix()`, come hai fatto lunedì in `xml_nell_albero`.

### 5. Fine riga e codifica

Lo hai visto martedì e mercoledì: senza `newline="\n"` (o `lineterminator="\n"`
per i CSV), lo stesso script scrive `\r\n` su Windows e `\n` altrove. Senza
`encoding` esplicito, la codifica dipende dal sistema.

**Rimedio:** `encoding` e `newline` sempre espliciti in scrittura.

### 6. Le chiavi dei JSON

Lo hai visto ieri: **`sort_keys=True`**.

> **In una frase:** un derivato deve dipendere solo dalla sua fonte, non dal
> momento, dal computer o dal caso.

## 3. La modalità «verifica»

Ora che l'output è riproducibile, si può fare una cosa molto utile: invece di
scrivere, **controllare**. Lo schema ha tre passi.

1. **Genera in memoria** il testo che il file dovrebbe avere (per i CSV, con
   `rendi_csv` e `io.StringIO`).
2. **Confronta** con il file che c'è già nel repository.
3. A seconda della modalità:
   - normale: se sono diversi, **scrivi**; se sono uguali non toccare niente
     (così anche la data di modifica del file resta quella vecchia);
   - verifica: **non scrivere mai**; se sono diversi, segnalalo ed esci con
     codice 1.

La modalità verifica è quella che gira su GitHub a ogni push. Il workflow
[csv-dal-log.yml](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/.github/workflows/csv-dal-log.yml)
la lancia così:

```yaml
      - name: Controlla che i CSV corrispondano al log
        if: github.event_name == 'push'
        run: python3 scripts/xlsx_to_csv.py --verifica
```

Se hai aggiornato l'xlsx ma dimenticato di rigenerare i CSV, lo script esce
con 1 e compare la X rossa: il repository ti avvisa che fonte e derivato non
sono più allineati. La modalità normale, invece, si lancia a mano (o dal
pulsante «Run workflow») per riallinearli.

### Confrontare testo o byte?

`xlsx_to_csv.py` confronta il **testo** letto con `read_text`, non i byte. È
una scelta sensata, e la conseguenza va capita. Martedì hai visto che
`read_text` trasforma `\r\n` in `\n`; e `utf-8-sig` in lettura toglie il BOM se
c'è. Quindi un CSV con i fine riga di Windows, o senza BOM, risulta
«allineato» se il contenuto è lo stesso. Questo è utile proprio per te: su
Windows git può essere configurato per convertire i fine riga quando scarica
i file (è l'opzione `core.autocrlf`), e un confronto sui byte segnerebbe come
disallineati tutti i CSV del tuo computer anche se nessuno li ha toccati.
Quando invece lo script **scrive**, scrive sempre `\n`: il file nel repository
resta canonico.

## 4. Lettura guidata: `main` di `xlsx_to_csv.py`

Riapri [xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py).
Nella settimana 1 hai letto `main` «riconoscendo i pezzi». Ora lo leggi tutto.

Righe 73–78, l'avvio:

```python
    if not SORGENTE.exists():
        sys.exit(f"manca il file sorgente: {SORGENTE.relative_to(RADICE)}")

    libro = openpyxl.load_workbook(SORGENTE, data_only=True)
    if not args.verifica:
        DESTINAZIONE.mkdir(parents=True, exist_ok=True)
```

`relative_to(RADICE)` nel messaggio d'errore: il percorso si stampa relativo,
più leggibile (lunedì). Il libro si apre con `data_only=True` (ieri). La
cartella dei CSV si crea **solo se non si è in verifica**: in verifica lo
script non deve lasciare tracce sul disco.

Righe 80–99, il cuore:

```python
    attesi, disallineati = set(), []
    for foglio in libro.worksheets:
        righe = righe_utili(foglio)
        if not righe:
            continue
        percorso = DESTINAZIONE / f"{foglio.title}.csv"
        attesi.add(percorso.name)
        nuovo = rendi_csv(righe)
        vecchio = percorso.read_text(encoding="utf-8-sig") if percorso.exists() else None
        if nuovo == vecchio:
            print(f"  allineato       data/csv/{percorso.name}")
            continue
        disallineati.append(percorso.name)
        if args.verifica:
            motivo = "manca" if vecchio is None else "non corrisponde al log"
            print(f"  DA RIALLINEARE  data/csv/{percorso.name}  ({motivo})")
        else:
            percorso.write_text(nuovo, encoding="utf-8-sig")
            print(f"  scritto         data/csv/{percorso.name}  "
                  f"({len(righe)} righe × {len(righe[0])} colonne)")
```

- `attesi` è un insieme: i nomi dei CSV che **dovrebbero** esistere, uno per
  foglio non vuoto. Servirà fra poco per gli orfani;
- per ogni foglio: righe utili (settimana 2), nome del CSV dal titolo del
  foglio, testo nuovo in memoria con `rendi_csv` (mercoledì);
- `vecchio = ... if percorso.exists() else None` è un'**espressione
  condizionale**: «il testo del file se esiste, altrimenti `None`». È la forma
  compatta di un `if`/`else` di quattro righe; nel mini-progetto la scrivi
  per esteso;
- se nuovo e vecchio coincidono: «allineato», e `continue` passa al foglio
  dopo senza toccare il file;
- altrimenti il file finisce fra i disallineati, e qui le due modalità si
  separano: in verifica si stampa il motivo, in modalità normale si scrive.

Righe 101–111, gli orfani:

```python
    # un foglio rinominato o rimosso lascerebbe un csv orfano
    if DESTINAZIONE.exists():
        for orfano in sorted(DESTINAZIONE.glob("*.csv")):
            if orfano.name not in attesi:
```

Un **orfano** è un CSV che non corrisponde più a nessun foglio, perché hai
rinominato o cancellato il foglio. Senza questo controllo resterebbe nel
repository per sempre, con dati vecchi. Nota il `sorted` sul `glob`
(paragrafo 2), e ancora una volta la stessa distinzione: in verifica
«DA RIMUOVERE», altrimenti `orfano.unlink()`, che **cancella** il file.

Righe 113–126, la fine: se non c'è niente di disallineato, un messaggio e
fine (codice 0); se c'è e si è in verifica, le istruzioni per riallineare e
`sys.exit(1)`; altrimenti il conto dei file aggiornati.

Rileggi il tutto e conta: percorsi con `pathlib`, `read_text`/`write_text` con
la codifica esplicita, `csv.writer` su `StringIO`, `openpyxl` con `data_only`,
`sorted` sugli elenchi del disco, la modalità verifica con il codice
d'uscita. È la settimana intera in cinquanta righe.

## 5. Il mini-progetto: dal log ai conteggi

Il tuo strumento fa per il log degli errori quello che `xlsx_to_csv.py` fa per
i fogli: deriva dei file da una fonte, e sa controllare che siano allineati.

- **Fonte:** un CSV del log, come `dati/log_errori.csv`.
- **Derivati:** tre piccoli CSV di conteggi, uno per i campi `LIVELLO`,
  `TIPO_ERRORE` ed `ESITO` (la costante `CAMPI_CONTATI`). Per esempio
  `livello.csv`:

  ```
  LIVELLO,n
  A,8
  B,2
  C,1
  ```

- **Uso:**

  ```bash
  python3 esercizi.py LOG_CSV CARTELLA            # scrive i CSV mancanti o cambiati
  python3 esercizi.py LOG_CSV CARTELLA --verifica # non scrive; esce con 1 se disallineati
  ```

Lo costruisci in quattro funzioni, dalla più piccola alla più grande. Riusi
due funzioni di mercoledì, `conta_per_campo` e `rendi_csv`: devono già
funzionare.

```bash
pytest moduli/03-file-e-dati -k g5
```

### Esercizio 1 · `csv_conteggi`

Dal dizionario dei conteggi al testo CSV: intestazione `campo,n`, poi una riga
per valore **in ordine alfabetico** (fonte numero 1 del paragrafo 2). Il test
controlla che due dizionari con le stesse voci in ordine diverso diano lo
stesso testo.

<details>
<summary>Suggerimento</summary>

```python
    righe = [[campo, "n"]]
    for valore in sorted(conteggi):
        righe.append([valore, conteggi[valore]])
    return rendi_csv(righe)
```

Non serve trasformare i numeri in stringhe: `csv.writer` lo fa da sé.
</details>

### Esercizio 2 · `scrivi_se_cambiato`

Il cuore del progetto, e il pezzo che riuserai di più: le righe 88–97 di
`xlsx_to_csv.py`, in una funzione. Restituisce `"allineato"`,
`"da riallineare"` o `"scritto"`. Rileggi la docstring con attenzione e
procedi per passi, lanciando i test dopo ciascuno.

<details>
<summary>Suggerimento 1 · leggere il vecchio</summary>

Scrivi per esteso l'espressione condizionale dello script:

```python
    p = Path(percorso)
    vecchio = None
    if p.exists():
        vecchio = p.read_text(encoding=encoding)
```

Se il file non esiste, `vecchio` resta `None`, che è diverso da qualsiasi
testo: il confronto dopo funziona da solo anche in quel caso.
</details>

<details>
<summary>Suggerimento 2 · le tre uscite</summary>

```python
    if vecchio == testo:
        return "allineato"
    if verifica:
        return "da riallineare"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(___, encoding=___, newline=___)
    return "scritto"
```

È lo stile «uscire presto» della settimana 1: ogni `return` chiude un caso, e
quello che resta in fondo è il caso normale. Nota che la cartella si crea
**dopo** il controllo della verifica: in verifica non si crea niente.
</details>

### Esercizio 3 · `riallinea`

Applica `scrivi_se_cambiato` a un dizionario di derivati `{nome: testo}` e
gestisce gli orfani, come le righe 80–111 dello script. Restituisce il
dizionario degli esiti, nell'ordine: prima i derivati in ordine alfabetico,
poi gli orfani in ordine alfabetico.

<details>
<summary>Suggerimento 1 · i derivati</summary>

```python
    c = Path(cartella)
    esiti = {}
    for nome in sorted(derivati):
        esiti[nome] = scrivi_se_cambiato(c / nome, derivati[nome], verifica)
```
</details>

<details>
<summary>Suggerimento 2 · gli orfani</summary>

Solo se la cartella esiste (in verifica potrebbe non esserci): per ogni
`orfano` in `sorted(c.glob("*.csv"))`, se `orfano.name` è fra i derivati
salta; altrimenti, in verifica, `esiti[orfano.name] = "da rimuovere"`; fuori
verifica, `orfano.unlink()` e `"rimosso"`.

Il test mette nella cartella anche un `LEGGIMI.md`: non è un `.csv`, il
`glob` non lo vede e deve restare dov'è.
</details>

### Esercizio 4 · `main`

Lo script. Gli argomenti arrivano come in settimana 1, una lista di stringhe;
per l'opzione `--verifica` basta un `in`, senza ancora `argparse` (settimana 6).
Scheletro da completare:

```python
    verifica = "--verifica" in argv
    posizionali = [a for a in argv if a != "--verifica"]
    if len(posizionali) != 2:
        print(___, file=sys.stderr)
        return 2
    sorgente, cartella = posizionali
    if not Path(sorgente).exists():
        print(f"manca il file sorgente: {sorgente}", file=sys.stderr)
        return 1
    derivati = {}
    for campo in CAMPI_CONTATI:
        derivati[___] = csv_conteggi(conta_per_campo(sorgente, campo), campo)
    esiti = riallinea(cartella, derivati, verifica)
    da_sistemare = 0
    for nome, esito in esiti.items():
        print(f"{esito:<16}{nome}")
        if esito != "allineato":
            da_sistemare += 1
    if ___:
        return 1
    return 0
```

`f"{esito:<16}"` allinea l'esito a sinistra su 16 caratteri (settimana 2):
così i nomi dei file stanno tutti in colonna.

<details>
<summary>Suggerimento</summary>

I buchi sono: il messaggio d'uso `"uso: esercizi.py LOG_CSV CARTELLA [--verifica]"`;
il nome del file `campo.lower() + ".csv"`; la condizione `verifica and da_sistemare > 0`.
</details>

### Provalo come lo proverebbe GitHub

Quando i test sono verdi, lancia lo script a mano, dalla cartella del corso.

```bash
python3 moduli/03-file-e-dati/esercizi.py moduli/03-file-e-dati/dati/log_errori.csv prove/conteggi
```

```
scritto         esito.csv
scritto         livello.csv
scritto         tipo_errore.csv
```

Rilancialo identico: ora tutti e tre sono `allineato`. Poi prova la verifica:

```bash
python3 moduli/03-file-e-dati/esercizi.py moduli/03-file-e-dati/dati/log_errori.csv prove/conteggi --verifica
```

Il codice d'uscita (`echo $?` su Mac, `echo $LASTEXITCODE` su Windows) è 0.
Adesso apri `prove/conteggi/livello.csv` con VS Code, cambia un numero, salva,
e rilancia la verifica: compare `da riallineare  livello.csv`, il codice
d'uscita è 1, e il file **non** è stato toccato. Infine crea a mano un file
`prove/conteggi/vecchio.csv` e guarda che cosa dicono la verifica e poi la
modalità normale.

Hai appena riprodotto, in piccolo, il ciclo del workflow «CSV dal log».

## 6. Ripasso della settimana

| Giorno | Strumento | Ricetta da ricordare |
|---|---|---|
| 1 | percorsi | `Path(__file__).resolve().parent`, `/`, `with_suffix`, `sorted(p.glob(...))`, `mkdir(parents=True, exist_ok=True)`, `as_posix()` |
| 2 | testo | `with open(p, "w", encoding="utf-8", newline="\n") as f:`, righe in una lista e `"\n".join`, modelli con segnaposto |
| 3 | CSV | `open(p, encoding="utf-8-sig", newline="")`, `csv.reader`/`DictReader` con `delimiter`, `csv.writer(..., lineterminator="\n")`, `io.StringIO` |
| 4 | JSON e xlsx | `json.dump(d, f, ensure_ascii=False, indent=2, sort_keys=True)`, `dict(...)` + `update`, `load_workbook(p, data_only=True)`, `iter_rows` |
| 5 | riproducibilità | ordina, niente orologio, numeri formattati, percorsi relativi, `encoding`/`newline` espliciti; verifica = genera, confronta, non scrivere |

Lancia tutti i test della settimana:

```bash
pytest moduli/03-file-e-dati
```

E cancella la cartella di prova, che non va su GitHub:
`rm -r prove` (Mac) oppure `Remove-Item -Recurse prove` (Windows).

### Un esercizio di lettura, senza test

Riapri `gen_data_dictionary.py` e chiediti, punto per punto: i percorsi
dipendono dalla cartella da cui lo lanci? Il file si scrive con `with`,
`encoding` e `newline`? Le righe escono in un ordine stabile (guarda come
`rows_for` scorre le categorie)? Che cosa servirebbe per aggiungere una
modalità `--verifica`? Scrivi le risposte nel diario: sono la lista dei
lavori per quando, nella settimana 6, trasformeremo i tuoi script in
strumenti.

## 7. Verifica e diario

1. Uno script scrive le voci di un insieme nel rapporto senza ordinarle. Che
   cosa vedi in `git diff` dopo averlo rilanciato due volte sulla stessa fonte?
2. Perché la modalità verifica non deve creare la cartella di destinazione?
3. Un CSV derivato ha i fine riga `\r\n` perché git l'ha convertito su
   Windows. Per `scrivi_se_cambiato` è «allineato» o «da riallineare»? Perché?
4. Che cos'è un CSV orfano, e perché `xlsx_to_csv.py` lo cerca?

<details>
<summary>Risposte</summary>

1. Righe che cambiano posto anche se i dati sono gli stessi: l'ordine degli insiemi cambia da un'esecuzione all'altra. Serve `sorted`.
2. Perché in verifica lo script deve solo guardare: non deve lasciare nessuna traccia sul disco, né file né cartelle.
3. «Allineato»: il confronto si fa sul testo letto con `read_text`, che trasforma `\r\n` in `\n`. Se il contenuto è lo stesso, i fine riga non contano.
4. Un CSV che non corrisponde più a nessun foglio del log, perché il foglio è stato rinominato o cancellato. Se nessuno lo cerca, resta nel repository con dati vecchi che sembrano validi.
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario le cose della settimana che non ti
sono ancora chiare, e le risposte all'esercizio di lettura su
`gen_data_dictionary.py`. Lunedì si comincia con il modulo centrale del corso:
XML e TEI con `lxml`.
