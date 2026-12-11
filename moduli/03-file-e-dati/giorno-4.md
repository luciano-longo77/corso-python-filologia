# Settimana 4 · Giorno 4 · JSON e xlsx

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- leggere un file JSON e riconoscere la corrispondenza fra i suoi tipi e quelli
  di Python;
- scrivere JSON leggibile e stabile con `ensure_ascii=False`, `indent=2` e
  `sort_keys=True`, e perché ognuna delle tre opzioni conta per i tuoi diff;
- caricare una configurazione con valori predefiniti senza rovinarli
  (`dict(...)` e `update`);
- aprire un file Excel con `openpyxl`, muoverti fra fogli, righe e celle, e
  capire che cosa fa `data_only=True`;
- controllare da Python i vocabolari chiusi che in Excel sono affidati ai menu
  a tendina.

---

## 1. Che cos'è JSON

**JSON** (*JavaScript Object Notation*) è un formato di testo per dati
strutturati: dizionari dentro liste dentro dizionari, a qualsiasi profondità.
Dove un CSV è una tabella piatta, un JSON può avere una forma ad albero. Lo
usi già: `manink` salva i risultati di un'analisi in `analisi.json`, e la
guardia dell'apparato del Castello legge la sua configurazione da
`guardia.config.json`. Ecco quella di MC-2, che trovi anche in
`moduli/03-file-e-dati/dati/guardia.config.json`:

```json
{
  "cartulazione": { "from": "168r", "to": "183v" },
  "retrace_hands": ["#ink_3-dark"],
  "retrace_resp":  ["#s-teresa"]
}
```

Se lo guardi con gli occhi di Python, lo riconosci: sembra un dizionario con
dentro un altro dizionario e due liste. La corrispondenza è quasi uno a uno:

| JSON | Python |
|---|---|
| oggetto `{ "chiave": valore }` | dizionario `dict` |
| array `[ ... ]` | lista `list` |
| stringa `"..."` | `str` |
| numero `3`, `0.85` | `int`, `float` |
| `true`, `false` | `True`, `False` |
| `null` | `None` |

Le regole di scrittura sono più severe di quelle di Python, e conviene
saperle perché gli errori sono frequenti quando un JSON si scrive a mano:

- le stringhe e le chiavi vanno fra **virgolette doppie**; le semplici non sono
  ammesse;
- le chiavi sono sempre stringhe;
- **niente virgola** dopo l'ultimo elemento di un oggetto o di una lista;
- **niente commenti**: né `#` né `//`.

## 2. Dal testo a Python e ritorno: `loads` e `dumps`

Il modulo `json` della libreria standard ha quattro funzioni. Le prime due
lavorano su stringhe:

```python
>>> import json
>>> testo = '{"cartulazione": {"from": "168r", "to": "183v"}, "verificata": true, "note": null}'
>>> cfg = json.loads(testo)
>>> cfg
{'cartulazione': {'from': '168r', 'to': '183v'}, 'verificata': True, 'note': None}
>>> cfg["cartulazione"]["from"]
'168r'
```

`json.loads` (*load string*) trasforma il testo in oggetti Python: `true` è
diventato `True`, `null` è diventato `None`. E al contrario `json.dumps`
(*dump string*) trasforma oggetti Python in testo JSON:

```python
>>> json.dumps({"nota": "mano di Teresa", "inchiostri": 2, "soglie": [0.5, 0.66]})
'{"nota": "mano di Teresa", "inchiostri": 2, "soglie": [0.5, 0.66]}'
```

Le altre due funzioni, `json.load` e `json.dump` (senza la *s*), fanno la
stessa cosa ma leggono e scrivono direttamente da un file aperto:

```python
>>> from pathlib import Path
>>> with open("moduli/03-file-e-dati/dati/guardia.config.json", encoding="utf-8") as f:
...     cfg = json.load(f)
...
>>> cfg["retrace_resp"]
['#s-teresa']
>>> type(cfg["cartulazione"])
<class 'dict'>
```

Per ricordarle: la *s* finale sta per *string*.

## 3. Scrivere JSON per gli esseri umani (e per `git diff`)

`json.dumps` senza opzioni produce un testo corretto ma pensato per le
macchine. Tre opzioni lo rendono adatto a un file che finisce in un
repository.

### `ensure_ascii=False`: gli accenti come accenti

```python
>>> json.dumps({"città": "Palermo"})
'{"citt\\u00e0": "Palermo"}'
>>> json.dumps({"città": "Palermo"}, ensure_ascii=False)
'{"città": "Palermo"}'
```

Per prudenza, `json` scrive tutto ciò che non è ASCII come codice
esadecimale: `è` al posto di `è` (è il code point U+00E8 della
settimana 3). È JSON corretto e si rilegge benissimo, ma tu non riesci più a
leggerlo, e una nota editoriale piena di `à` è inservibile. Con
`ensure_ascii=False` gli accenti restano accenti. Attenzione: a quel punto il
file va scritto con `encoding="utf-8"`, se no gli accenti non si possono
salvare correttamente.

(Nell'output qui sopra vedi `\\u00e0` con due barre: è l'interprete che, mostrando
la stringa, raddoppia la barra rovesciata. Nel file ce n'è una sola.)

### `indent=2`: un valore per riga

```python
>>> print(json.dumps({"inchiostri": {"numero": 2}, "mani": {"numero": 0}}, indent=2))
{
  "inchiostri": {
    "numero": 2
  },
  "mani": {
    "numero": 0
  }
}
```

Con `indent` ogni valore va su una riga sua, rientrato del numero di spazi
indicato. Il vantaggio non è solo estetico: quando cambi un parametro,
`git diff` ti mostra **una riga** cambiata, invece di un'unica riga
lunghissima in cui devi cercare la differenza a occhio.

### `sort_keys=True`: sempre lo stesso ordine

Un dizionario Python ricorda l'ordine in cui le chiavi sono state inserite.
Se un programma costruisce lo stesso dizionario in un ordine diverso (perché
hai riordinato il codice, o perché i dati arrivano in un altro ordine), il
JSON cambia anche se i dati sono identici:

```python
>>> json.dumps({"b": 1, "a": 2}) == json.dumps({"a": 2, "b": 1})
False
>>> json.dumps({"b": 1, "a": 2}, sort_keys=True) == json.dumps({"a": 2, "b": 1}, sort_keys=True)
True
```

Con `sort_keys=True` le chiavi escono in ordine alfabetico, a ogni livello:
dati uguali, testo uguale, nessuna differenza fantasma nel repository.

> **Ricetta per un JSON da versionare:**
> `json.dump(dati, f, ensure_ascii=False, indent=2, sort_keys=True)`, in un file
> aperto con `encoding="utf-8"` e `newline="\n"`, e un `f.write("\n")` finale
> perché `json.dump` non va a capo dopo l'ultima graffa.

## 4. Quando il JSON è sbagliato

Rileggi la docstring di `guardia_apparato.py`, righe 20–24: per spiegare il
formato del file di configurazione mostra questo esempio.

```
  {
    "cartulazione": { "from": "158r", "to": "168r" },   // oppure una lista esplicita
    "retrace_hands": ["#ink_3-dark"],
    "retrace_resp":  ["#s-teresa"]
  }
```

Il commento `// oppure una lista esplicita` è utilissimo a chi legge, ma se
qualcuno copiasse l'esempio così com'è in un `guardia.config.json`, la guardia
si fermerebbe:

```python
>>> json.loads('{"cartulazione": {"from": "158r", "to": "168r"},  // oppure una lista\n "retrace_resp": ["#s-teresa"]}')
Traceback (most recent call last):
  ...
json.decoder.JSONDecodeError: Expecting property name enclosed in double quotes: line 1 column 51 (char 50)
```

Il messaggio è da leggere con attenzione, perché indica il **punto** in cui il
lettore si è arreso: riga 1, colonna 51, cioè proprio la prima `/` del
commento. Dopo una virgola si aspettava una nuova chiave fra virgolette doppie
(«*expecting property name enclosed in double quotes*») e ha trovato altro.
Lo stesso messaggio, o uno simile, compare per le chiavi fra virgolette
semplici e per una virgola di troppo prima di `}`.

## 5. Una configurazione con i valori predefiniti

Lo schema di `guardia_apparato.py` è molto comune: ci sono dei valori
**predefiniti** scritti nel codice, e un file di configurazione facoltativo
che ne sostituisce alcuni. Per realizzarlo servono due strumenti dei
dizionari.

**`update`** copia dentro un dizionario tutte le coppie di un altro,
sostituendo i valori delle chiavi che esistono già:

```python
>>> cfg = {"retrace_hands": ["#ink_3-dark"], "cartulazione": None}
>>> cfg.update({"cartulazione": {"from": "168r", "to": "183v"}})
>>> cfg
{'retrace_hands': ['#ink_3-dark'], 'cartulazione': {'from': '168r', 'to': '183v'}}
```

**`dict(...)`** fa una copia. Perché serve una copia? Guarda che cosa succede
senza:

```python
>>> DEFAULTS = {"cartulazione": None}
>>> cfg = DEFAULTS
>>> cfg.update({"cartulazione": "168r-183v"})
>>> DEFAULTS
{'cartulazione': '168r-183v'}
>>> cfg is DEFAULTS
True
```

`cfg = DEFAULTS` **non copia** il dizionario: dà un secondo nome allo stesso
dizionario. Modificando `cfg` hai modificato anche i predefiniti, e la
prossima volta che il programma li usa (per esempio in un test, o per un
secondo micro-commit) non sono più quelli scritti nel codice. `is` lo conferma:
i due nomi indicano lo stesso oggetto. Con una copia il problema sparisce:

```python
>>> DEFAULTS = {"cartulazione": None}
>>> cfg = dict(DEFAULTS)
>>> cfg.update({"cartulazione": "168r-183v"})
>>> DEFAULTS
{'cartulazione': None}
>>> cfg is DEFAULTS
False
```

È esattamente quello che fa la guardia alla riga 45: `cfg = dict(DEFAULTS)`.

## 6. Excel con `openpyxl`

Un file `.xlsx` non è testo: è un archivio compresso che contiene dei file XML
(prova a rinominarne una copia in `.zip` e ad aprirla). Leggerlo a mano sarebbe
un'impresa; la libreria `openpyxl`, che hai installato con
`requirements.txt`, lo fa per te.

Il vocabolario di `openpyxl` è quello di Excel:

- un **libro** (*workbook*) è il file intero;
- un libro contiene uno o più **fogli** (*worksheet*), ciascuno con il suo nome;
- un foglio contiene **celle**, indicate da una lettera di colonna e un numero
  di riga: `B4` è la colonna B, riga 4. Le righe si contano **da 1**, non da 0.

Per provare senza toccare il tuo log, costruiamo un piccolo libro in `prove/`:

```python
>>> import openpyxl
>>> libro = openpyxl.Workbook()
>>> foglio = libro.active
>>> foglio.title = "LOG_ERRORI"
>>> foglio.append(["ID_ERRORE", "LIVELLO", "OCCORRENZE"])
>>> foglio.append(["A-001", "A", 1])
>>> foglio.append(["A-002", "B", 2])
>>> foglio["D2"] = "=C2*2"
>>> Path("prove").mkdir(exist_ok=True)
>>> libro.save("prove/log.xlsx")
```

`Workbook()` crea un libro nuovo con un foglio vuoto, `libro.active` è il
foglio attivo, `append` aggiunge una riga in fondo, e `foglio["D2"] = ...`
scrive in una cella. In `D2` abbiamo messo una **formula**, come faresti in
Excel. Ora rileggiamolo come fa `xlsx_to_csv.py`:

```python
>>> libro = openpyxl.load_workbook("prove/log.xlsx", data_only=True)
>>> libro.sheetnames
['LOG_ERRORI']
>>> ws = libro["LOG_ERRORI"]
>>> ws["A2"].value
'A-001'
>>> ws.cell(row=3, column=2).value
'B'
>>> ws.max_row, ws.max_column
(3, 4)
```

- `load_workbook` apre il file; `libro.sheetnames` elenca i nomi dei fogli e
  `libro["LOG_ERRORI"]` ne prende uno per nome (come una chiave di dizionario);
- `ws["A2"]` è la **cella**, `ws["A2"].value` il suo **valore**. Dimenticare
  `.value` è l'errore più comune: ottieni `<Cell 'LOG_ERRORI'.A2>` invece del
  testo;
- `ws.cell(row=3, column=2)` è la stessa cosa con i numeri: riga 3, colonna 2
  cioè B;
- `max_row` e `max_column` dicono fin dove arriva il foglio.

I valori hanno il tipo giusto: `'A-001'` è una stringa, il numero di
`OCCORRENZE` è un `int` vero, una data sarebbe un `datetime` (ricordi la
funzione `valore` della settimana 1? serviva a questo).

### Scorrere le righe: `iter_rows`

```python
>>> for riga in ws.iter_rows(values_only=True):
...     print(riga)
...
('ID_ERRORE', 'LIVELLO', 'OCCORRENZE', None)
('A-001', 'A', 1, None)
('A-002', 'B', 2, None)
```

Con `values_only=True` ogni riga è una tupla di **valori**. Le celle vuote
valgono `None`. Senza `values_only`, ogni riga è una tupla di **celle**, e
ogni cella sa anche dove si trova:

```python
>>> for riga in ws.iter_rows(min_row=2):
...     print(riga[1].coordinate, riga[1].value)
...
B2 A
B3 B
```

`min_row=2` salta l'intestazione; `riga[1]` è la seconda cella della riga
(la tupla si conta da 0, le righe di Excel da 1: attenzione a non confonderle);
`.coordinate` è il suo indirizzo, quello che scriveresti in un messaggio
d'errore per dire all'editore dove guardare.

C'è anche un modo rapido per avere la prima riga: `ws[1]` è la tupla delle
celle della riga 1.

```python
>>> intestazioni = [cella.value for cella in ws[1]]
>>> intestazioni
['ID_ERRORE', 'LIVELLO', 'OCCORRENZE', None]
>>> intestazioni.index("LIVELLO")
1
```

`index` è un metodo delle liste: restituisce la posizione del primo elemento
uguale al valore cercato. Così trovi la colonna per **nome**, come con
`DictReader`, e non per posizione.

### `data_only=True`: valori, non formule

Hai visto che la colonna D, quella con la formula, vale `None`. Proviamo senza
`data_only`:

```python
>>> openpyxl.load_workbook("prove/log.xlsx")["LOG_ERRORI"]["D2"].value
'=C2*2'
```

Un file xlsx conserva, per ogni cella con una formula, **due cose**: la
formula e l'ultimo risultato calcolato da Excel. Senza `data_only`, `openpyxl`
ti dà la formula; con `data_only=True`, il risultato. Ma `openpyxl` non sa
calcolare: il risultato c'è solo se il file è stato salvato da Excel (o da
LibreOffice). Il nostro file l'ha salvato `openpyxl`, che di risultati non ne
ha, e quindi `None`. Con il tuo `LOG_editoriale_AI.xlsx`, salvato da Excel,
`data_only=True` dà i numeri che vedi a schermo. Per questo `xlsx_to_csv.py`
lo usa: nei CSV vuoi i valori, non le formule.

## 7. I menu a tendina e i loro limiti

Il tuo log editoriale vincola alcuni campi a un **vocabolario chiuso** con i
menu a tendina di Excel (la «convalida dati»). Ho guardato il file con
`openpyxl`: il foglio `LOG_ERRORI` ha sei menu, fra cui quello sulla colonna
B (`LIVELLO`, lista `liv_list`), sulla E (`TIPO_ERRORE`, lista `tipo_list`) e
sulla J (`ESITO`, lista `esito_list`); le liste stanno nel foglio `LISTE`.
Se hai clonato il repository del protocollo, puoi vederlo da te dalla cartella
`Archive`:

```python
libro = openpyxl.load_workbook("data/LOG_editoriale_AI.xlsx", data_only=True)
libro.sheetnames
# ['LOG_ERRORI', 'COPERTURA', 'PARAMETRI', 'NORME_EMERGENTI', 'LISTE', 'DENSITA', 'LOOP_K']
for menu in libro["LOG_ERRORI"].data_validations.dataValidation:
    print(menu.sqref, menu.formula1)
# B2:B1000 liv_list
# E2:E1000 tipo_list
# H2:H1000 azione_list
# J2:J1000 esito_list
# K2:K1000 modello_list
# N2:N1000 classe_list
```

`openpyxl` **legge** queste regole, ma **non le applica**: quando legge una
cella non controlla che il valore sia nel menu. E anche in Excel il menu è una
protezione parziale: impedisce di *digitare* un valore fuori lista, ma un
valore **incollato** da un'altra cella o da un altro file sostituisce la cella
insieme alla sua convalida, e passa. Un «A » con uno spazio in coda, una «a»
minuscola, un valore di una vecchia versione della lista: sono tutti possibili.

Se il vocabolario chiuso conta (e per un log che misura gli errori dell'AI
conta), va controllato da un programma. È il terzo esercizio di oggi: dato un
foglio, una colonna e un vocabolario, trovare le celle fuori vocabolario e
restituirne le coordinate.

## 8. Nel tuo codice

### `manink/cli.py`: salvare una valutazione

In [cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py),
righe 94–99:

```python
    if a.uscita:
        base = os.path.splitext(a.uscita)[0]
        with open(base + ".md", "w", encoding="utf-8") as f:
            f.write(md)
        with open(base + ".json", "w", encoding="utf-8") as f:
            json.dump(ris, f, ensure_ascii=False, indent=2)
```

Riconosci tutto: la riga 95 l'hai tradotta lunedì in `with_suffix`; due
`with open` in scrittura con `encoding` esplicito; `json.dump` sul file aperto,
con gli accenti leggibili e il rientro. Che cosa manca rispetto alla ricetta
del paragrafo 3? `sort_keys=True` (se `ris` viene costruito sempre nello
stesso ordine non è un problema, ma è una garanzia in meno), il `newline="\n"`
e il `"\n"` finale. Lo stesso schema è in `rapporto.py`, righe 42–44, per
`analisi.json`.

Nello stesso pacchetto,
[costruisci.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/web/costruisci.py)
alla riga 74 usa invece la ricetta completa:

```python
    carico = json.dumps(sorgenti(), ensure_ascii=False, sort_keys=True).replace("</", "<\\/")
```

Qui il JSON finisce dentro una pagina HTML (e il `replace` impedisce che una
sequenza `</` chiuda per errore il blocco `<script>`): con `sort_keys=True`
la pagina generata è identica a ogni costruzione.

### `guardia_apparato.py`: la configurazione

In [guardia_apparato.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_apparato.py),
righe 44–53:

```python
DEFAULTS = {"retrace_hands": ["#ink_3-dark"], "retrace_resp": ["#s-teresa"], "cartulazione": None}
cfg = dict(DEFAULTS)
cfg_path = os.path.join(os.path.dirname(os.path.abspath(TEXT)), "guardia.config.json")
if os.path.exists(cfg_path):
    try:
        loaded = json.load(open(cfg_path, encoding="utf-8"))
        cfg.update({k: loaded[k] for k in loaded})
    except Exception as e:
        print(f"::error::config illeggibile {cfg_path}: {e}")
        sys.exit(1)
```

- riga 44: i predefiniti; riga 45: la **copia** (paragrafo 5);
- riga 46: il file di configurazione sta nella stessa cartella del testo TEI
  (l'hai tradotta in `pathlib` nella verifica di lunedì);
- riga 49: il file si apre e si legge in un colpo, senza `with`, come in
  `guardia_nfc.py`;
- riga 50: `{k: loaded[k] for k in loaded}` è una dict comprehension che
  ricostruisce `loaded` identico: `cfg.update(loaded)` farebbe lo stesso;
- righe 48 e 51–53: `try`/`except` intercetta gli errori (per esempio il
  `JSONDecodeError` del paragrafo 4) e li trasforma in un messaggio
  `::error::` per GitHub e un codice d'uscita 1. Le eccezioni le studiamo
  nella settimana 6: per ora ti basta sapere che è questo il punto in cui un
  JSON con un commento diventerebbe una X rossa.

### `xlsx_to_csv.py`: aprire il log

Riga 76:

```python
    libro = openpyxl.load_workbook(SORGENTE, data_only=True)
```

E più sotto, riga 81, `for foglio in libro.worksheets:` scorre **tutti** i
fogli del libro (`libro.worksheets` è la lista dei fogli, come `sheetnames` è
la lista dei loro nomi). Dentro, `righe_utili(foglio)` usa
`foglio.iter_rows(values_only=True)`: la riga 49 che a inizio settimana ti
sembrava oscura ora è il paragrafo 6.

## 9. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`:

```bash
pytest moduli/03-file-e-dati -k g4
```

### Esercizio 1 · `salva_parametri`

Salva un dizionario in JSON con la ricetta del paragrafo 3. Il test confronta
il file **carattere per carattere** con il risultato atteso, quindi ogni
dettaglio conta: rientro di 2, chiavi in ordine, accenti, `\n` finale.

<details>
<summary>Suggerimento</summary>

```python
    with open(percorso, "w", encoding="utf-8", newline="\n") as f:
        json.dump(parametri, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write(___)
```
</details>

### Esercizio 2 · `carica_parametri`

Le righe 44–50 della guardia, in una funzione e con `pathlib`. Il test
controlla anche che il dizionario dei predefiniti **non cambi** e che, se il
file non c'è, tu restituisca una copia e non i predefiniti stessi.

<details>
<summary>Suggerimento 1</summary>

Tre passi: copia i predefiniti con `dict(...)`; se `Path(percorso).exists()`,
apri il file con `with` e aggiorna la copia con `update(json.load(f))`;
restituisci la copia.
</details>

<details>
<summary>Suggerimento 2</summary>

```python
    parametri = dict(predefiniti)
    p = Path(percorso)
    if p.exists():
        with open(p, encoding="utf-8") as f:
            parametri.___(json.load(f))
    return parametri
```
</details>

### Esercizio 3 · `celle_fuori_vocabolario`

Il controllo del paragrafo 7. Il test costruisce da sé un piccolo
`LOG_editoriale_AI.xlsx` in una cartella temporanea, con un menu a tendina
sulla colonna `LIVELLO` (vocabolario `{"A", "B"}`) e dentro, apposta, una «a»
minuscola, un «A » con lo spazio, un «C» incollato e una cella vuota. Il
risultato atteso è `["B4", "B6", "B7"]`: la cella vuota non si segnala.

<details>
<summary>Suggerimento 1 · i passi</summary>

1. apri il libro con `data_only=True` e prendi il foglio per nome;
2. leggi le intestazioni della riga 1 e trova con `index` la posizione della
   colonna cercata;
3. scorri le righe dalla 2 con `iter_rows(min_row=2)` (senza `values_only`:
   ti servono le celle, per la coordinata);
4. per ogni riga prendi la cella in quella posizione: se il valore è `None`
   salta, se non è nel vocabolario aggiungi `cella.coordinate` alla lista.
</details>

<details>
<summary>Suggerimento 2 · lo scheletro</summary>

```python
    libro = openpyxl.load_workbook(percorso, data_only=True)
    ws = libro[foglio]
    intestazioni = [cella.value for cella in ws[1]]
    colonna = intestazioni.index(intestazione)
    fuori = []
    for riga in ws.iter_rows(min_row=2):
        cella = riga[colonna]
        ___
    return fuori
```
</details>

## 10. Verifica e diario

1. Che cosa diventa in Python il JSON `{"verificata": false, "note": null}`?
2. Perché `sort_keys=True` rende più puliti i diff di un JSON generato?
3. Dopo `cfg = DEFAULTS` e `cfg["cartulazione"] = "168r"`, quanto vale
   `DEFAULTS["cartulazione"]`? E con `cfg = dict(DEFAULTS)`?
4. Leggi con `data_only=True` un xlsx salvato da `openpyxl` e una cella con
   formula vale `None`. Perché?

<details>
<summary>Risposte</summary>

1. `{'verificata': False, 'note': None}`.
2. Perché le chiavi escono sempre nello stesso ordine: se i dati non cambiano, il testo non cambia, qualunque sia l'ordine in cui il programma ha costruito il dizionario.
3. Nel primo caso `"168r"`: i due nomi indicano lo stesso dizionario. Nel secondo resta il valore originale, perché `cfg` è una copia.
4. Perché `data_only=True` restituisce l'ultimo risultato calcolato e salvato nel file, e solo Excel (o LibreOffice) calcola le formule: `openpyxl` le scrive senza risultato.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 4 · G4».
