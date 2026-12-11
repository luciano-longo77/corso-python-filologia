# Settimana 1 · Giorno 5 · Leggere uno script vero: `xlsx_to_csv.py`

**Tempo:** circa un'ora: 30 minuti di lettura guidata, 25 di esercizio, 5 per il diario.

**Alla fine di oggi saprai:**
- riconoscere le parti di uno dei tuoi script, dalla prima all'ultima riga;
- che cosa sono `None`, `isinstance` e i tipi di valore (testo, numero intero,
  decimale, data);
- riscrivere da solo una funzione di quello script, partendo solo dalla sua
  descrizione e dai test.

Oggi si legge più di quanto si scriva. È l'abilità più importante del corso:
il codice che usi ogni giorno l'hai già, e il primo passo per governarlo è
saperlo leggere.

---

## 1. Lo script

Apri
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py)
in un'altra finestra, oppure nel clone locale con VS Code. Serve a rigenerare i
CSV leggibili a partire dal log editoriale in Excel. Lo leggiamo dall'alto in
basso, un blocco alla volta.

## 2. La prima riga

```python
#!/usr/bin/env python3
```

Si chiama *shebang*. Su Mac e Linux permette di lanciare il file direttamente
(`./xlsx_to_csv.py`) invece di scrivere `python3 xlsx_to_csv.py`. Per Python
stesso è solo un commento, perché comincia con `#`.

## 3. La docstring del modulo

```python
"""Rigenera i CSV leggibili a partire dal log editoriale in formato xlsx.

Il file data/LOG_editoriale_AI.xlsx resta l'originale su cui si lavora: ...

Uso:
    python3 scripts/xlsx_to_csv.py              # riscrive i CSV dall'xlsx
    python3 scripts/xlsx_to_csv.py --verifica   # non scrive: segnala se sono disallineati
"""
```

È la stessa docstring delle funzioni, ma in cima al file: descrive lo script
intero. È scritta bene: dice **che cosa fa**, **perché esiste** (GitHub mostra i
CSV come tabelle e i confronti fra versioni diventano leggibili) e **come si
usa**. Quando scriverai i tuoi script, questo è il modello.

## 4. Gli import

```python
import argparse
import csv
import datetime as dt
import io
import sys
from pathlib import Path

import openpyxl
```

Due gruppi separati da una riga vuota:

- **libreria standard** (`argparse`, `csv`, `datetime`, `io`, `sys`, `pathlib`):
  sempre disponibile;
- **librerie esterne** (`openpyxl`): vanno installate.

Ogni import su una riga sua, in ordine alfabetico: è la convenzione che ruff
controlla. Due forme nuove:

- `import datetime as dt` carica `datetime` ma lo chiama `dt`, più corto. Da qui
  in poi nel file si scrive `dt.datetime`, `dt.date`;
- `from pathlib import Path` prende dal modulo solo `Path`, che poi si usa
  direttamente senza scrivere `pathlib.Path`.

## 5. Le costanti

```python
RADICE = Path(__file__).resolve().parent.parent
SORGENTE = RADICE / "data" / "LOG_editoriale_AI.xlsx"
DESTINAZIONE = RADICE / "data" / "csv"
```

Nomi in **MAIUSCOLO**: per convenzione sono valori fissati una volta e mai
cambiati. Si leggono così:

- `__file__` è il percorso del file stesso (`.../scripts/xlsx_to_csv.py`);
- `.resolve()` lo rende completo, da `/` in giù;
- `.parent` è la cartella che lo contiene (`scripts`), e `.parent.parent` la
  cartella sopra ancora, cioè la radice del repository;
- con i `Path`, il segno `/` **unisce** pezzi di percorso.

Risultato: lo script trova i suoi file qualunque sia la cartella da cui lo
lanci. È un'ottima abitudine, e molti dei tuoi altri script non ce l'hanno.

## 6. Le funzioni piccole

Lo script ha tre funzioni brevi, ciascuna con un compito solo:

- `valore(cella)`: trasforma il contenuto di una cella Excel in testo;
- `righe_utili(foglio)`: prende le righe non vuote di un foglio;
- `rendi_csv(righe)`: trasforma le righe in testo CSV.

Spezzare il lavoro così ha due vantaggi: ogni pezzo si capisce da solo, e si può
**provare** da solo. Oggi riscrivi la prima.

## 7. `main` e la chiusura

```python
def main():
    ap = argparse.ArgumentParser(description=__doc__, ...)
    ap.add_argument("--verifica", action="store_true", ...)
    args = ap.parse_args()

    if not SORGENTE.exists():
        sys.exit(f"manca il file sorgente: {SORGENTE.relative_to(RADICE)}")
    ...

if __name__ == "__main__":
    main()
```

Non devi capire ogni dettaglio oggi; riconosci però i pezzi:

- `argparse` legge gli argomenti in modo più ricco di `sys.argv` (lo studiamo
  nella settimana 6). `--verifica` è un'opzione che si accende o no;
- se il file Excel non esiste, `sys.exit("messaggio")` scrive il messaggio su
  stderr ed esce con codice 1: lo stesso schema del tuo `main` di mercoledì;
- in fondo, il blocco `if __name__ == "__main__":` che conosci.

Nel resto di `main` noterai `for foglio in libro.worksheets:` (un ciclo sui
fogli Excel) e `print(...)` con messaggi come `allineato` e `scritto`. Prova a
seguirlo: con quello che sai già, il senso generale si capisce.

## 8. Nuovi elementi per l'esercizio

### `None`: il niente

Una cella Excel vuota, letta da `openpyxl`, vale `None`: il valore speciale di
Python per «non c'è niente». Si controlla con `is`:

```python
>>> cella = None
>>> cella is None
True
```

Per `None` si usa `is`, non `==`. È una convenzione su cui ruff insiste.

### I tipi di valore

Ogni valore ha un **tipo**. Puoi chiederlo con `type`:

```python
>>> type("Castello")
<class 'str'>
>>> type(112)
<class 'int'>
>>> type(3.5)
<class 'float'>
>>> type(None)
<class 'NoneType'>
```

- `str`: stringa, cioè testo;
- `int`: numero intero;
- `float`: numero con la virgola (in Python si scrive con il **punto**: `3.5`).

Le date hanno tipi loro, nel modulo `datetime`:

```python
>>> import datetime as dt
>>> giorno = dt.date(2026, 3, 1)
>>> momento = dt.datetime(2026, 3, 1, 14, 30)
>>> giorno.isoformat()
'2026-03-01'
>>> momento.isoformat(sep=" ")
'2026-03-01 14:30:00'
```

`date` è solo una data; `datetime` è data **e** ora. `isoformat` le scrive nel
formato internazionale anno-mese-giorno.

Un `datetime` sa dare l'ora e la data separatamente:

```python
>>> momento.time()
datetime.time(14, 30)
>>> momento.date()
datetime.date(2026, 3, 1)
>>> dt.datetime(2026, 3, 1).time() == dt.time(0, 0)
True
```

L'ultima riga è il trucco usato dallo script: se l'ora è mezzanotte in punto,
la cella conteneva in realtà solo una data. Excel salva le date così.

### `isinstance`: di che tipo è?

```python
>>> isinstance(3.5, float)
True
>>> isinstance("3.5", float)
False
>>> isinstance(momento, dt.datetime)
True
```

`isinstance(valore, tipo)` risponde `True` o `False`. Attenzione a un dettaglio
che conta per l'esercizio: un `datetime` **è anche** un `date`:

```python
>>> isinstance(momento, dt.date)
True
```

Quindi l'ordine dei controlli è importante: bisogna chiedere prima «è un
`datetime`?» e solo dopo «è un `date`?». Altrimenti ogni `datetime` cadrebbe
nel caso sbagliato.

### Numeri decimali che sono interi

Excel scrive spesso `3.0` dove intendi `3`. Un `float` sa dire se è intero, e
`int` lo converte:

```python
>>> (3.0).is_integer()
True
>>> (3.5).is_integer()
False
>>> int(3.0)
3
>>> str(int(3.0))
'3'
```

### Uscire presto

Una funzione si ferma al primo `return` che incontra. Si può quindi scrivere una
serie di controlli, ciascuno con il suo `return`, senza annidare `elif`:

```python
def descrivi(x):
    if x is None:
        return "vuoto"
    if isinstance(x, int):
        return "intero"
    return "altro"
```

Se `x` è `None`, la funzione restituisce `"vuoto"` e il resto non viene
nemmeno guardato. È lo stile dello script che stai leggendo.

## 9. L'esercizio di oggi · `valore`

Sezione `G5` di `esercizi.py`. **Non guardare** la funzione originale nello
script: lavora solo dalla docstring e dai test. Poi confronta.

La docstring chiede:

| Se la cella è… | restituisci |
|---|---|
| `None` | `""` |
| un `datetime` a mezzanotte | solo la data: `"2026-03-01"` |
| un `datetime` con un orario | `"2026-03-01 14:30:00"` |
| un `date` | `"2026-03-01"` |
| un `float` intero, come `3.0` | `"3"` |
| qualsiasi altra cosa | `str(cella)` |

Procedi un caso alla volta, lanciando i test dopo ciascuno:

```bash
pytest moduli/00-ambiente -k g5
```

<details>
<summary>Suggerimento 1 · il primo e l'ultimo caso</summary>

```python
    if cella is None:
        return ""
    # ... qui gli altri casi ...
    return str(cella)
```

Con solo queste righe, `test_g5_valore_semplici` passa già.
</details>

<details>
<summary>Suggerimento 2 · le date</summary>

```python
    if isinstance(cella, dt.datetime):
        if cella.time() == dt.time(0, 0):
            return cella.date().isoformat()
        return cella.isoformat(sep=" ")
    if isinstance(cella, dt.date):
        return cella.isoformat()
```

Nota l'`if` dentro un altro `if`: il secondo è rientrato di altri quattro spazi.
</details>

<details>
<summary>Suggerimento 3 · i decimali</summary>

Le due condizioni si uniscono con `and`: devono essere vere entrambe.

```python
    if isinstance(cella, float) and cella.is_integer():
        return str(int(cella))
```
</details>

Quando i test sono verdi, apri lo script originale e confronta: quanto è
diversa la tua versione?

## 10. Fine della settimana

Lancia tutti i test della settimana:

```bash
pytest moduli/00-ambiente
```

Dovrebbero essere tutti verdi. Poi un ultimo commit e un `git push` con il ciclo
di ieri.

### Verifica

1. Perché lo script calcola `RADICE` da `__file__` invece di usare la cartella corrente?
2. Perché nella funzione `valore` il controllo `dt.datetime` va prima di `dt.date`?
3. Qual è la differenza fra `cella is None` e `cella == ""`?
4. Nello script, che cosa succede se il file Excel non esiste?

<details>
<summary>Risposte</summary>

1. Così trova i suoi file da qualunque cartella venga lanciato.
2. Perché un `datetime` è anche un `date`: se il controllo su `date` venisse prima, catturerebbe anche i `datetime` e perderebbe l'orario.
3. `None` è l'assenza di valore (cella vuota); `""` è una stringa che esiste ma non contiene caratteri.
4. `sys.exit` scrive «manca il file sorgente» su stderr e termina con codice 1.
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario le cose della settimana che non ti
sono ancora chiare. Il lunedì della settimana 2 si comincia da lì.
