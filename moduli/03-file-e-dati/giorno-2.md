# Settimana 4 · Giorno 2 · Leggere e scrivere testo

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- aprire un file con `open`, scegliere il modo giusto (`"r"`, `"w"`, `"a"`) e
  perché un file aperto va sempre chiuso;
- usare `with open(...) as f:` e spiegare che cosa ti garantisce;
- leggere un file riga per riga e scriverne uno pezzo per pezzo;
- governare i fine riga (`\n` e `\r\n`) con il parametro `newline`, perché
  un rapporto generato su Windows sia identico a quello generato su GitHub;
- costruire un rapporto Markdown da una lista di righe o da un modello in un
  file a parte, invece che da costanti di testo lunghissime.

---

## 1. Che cosa vuol dire «aprire» un file

Finora hai letto i file in un colpo solo con `Path(...).read_text(encoding="utf-8")`.
È comodo, e continuerai a usarlo. Ma sotto succedono tre cose, che oggi vedi
separate:

1. **aprire** il file: il sistema operativo ti dà un accesso, una specie di
   segnalibro posato all'inizio del file;
2. **leggere** o **scrivere** attraverso quell'accesso;
3. **chiudere** il file: restituisci l'accesso al sistema.

In Python il primo passo si fa con `open`, che restituisce un **oggetto file**
(di solito lo si chiama `f`). Nella cartella del corso, con l'interprete
aperto:

```python
>>> from pathlib import Path
>>> f = open("moduli/03-file-e-dati/dati/testo-prova.txt", encoding="utf-8")
>>> f.readline()
"Il Castello dell'anima è conservato in un solo testimone autografo.\n"
>>> f.readline()
'La trascrizione segue la Nota al testo: normalizzazione grafica silenziosa,\n'
>>> f.close()
```

`readline()` legge **una** riga e sposta il segnalibro avanti: la seconda
chiamata dà la seconda riga. Nota che ogni riga arriva con il suo `\n` finale,
il carattere «a capo». Dopo `close()`, il file non si può più usare:

```python
>>> f.readline()
Traceback (most recent call last):
  ...
ValueError: I/O operation on closed file.
```

### Perché chiudere

Un file lasciato aperto sembra innocuo, ma:

- **in scrittura**, Python non scrive subito ogni carattere sul disco: li
  accumula e li scrive a blocchi. Finché non chiudi, l'ultima parte può non
  essere ancora sul disco. Se lo script si interrompe, il file resta a metà;
- **su Windows**, un file aperto è bloccato: non puoi cancellarlo né
  rinominarlo finché il programma non lo rilascia;
- il sistema concede a ogni programma un numero limitato di file aperti
  contemporaneamente: uno script che apre migliaia di file in un ciclo senza
  chiuderli prima o poi si ferma.

## 2. I modi di apertura

Il secondo argomento di `open` dice che cosa vuoi fare:

| modo | significato | se il file non esiste | se esiste |
|---|---|---|---|
| `"r"` | leggere (è il predefinito) | errore | lo legge |
| `"w"` | scrivere | lo crea | **lo svuota** e riscrive da capo |
| `"a"` | aggiungere in fondo (*append*) | lo crea | scrive dopo il contenuto esistente |

Il modo `"w"` è quello da maneggiare con attenzione: nel momento stesso in cui
apri, il contenuto precedente è perso, anche se poi non scrivi niente. Il modo
`"a"` è quello dei diari e dei file di log: ogni esecuzione aggiunge righe.

Se apri in lettura un file che non c'è, l'errore lo conosci già dalla settimana 1:

```python
>>> open("prove/non-esiste.txt", encoding="utf-8")
Traceback (most recent call last):
  ...
FileNotFoundError: [Errno 2] No such file or directory: 'prove/non-esiste.txt'
```

E l'`encoding`? Vale quello che hai imparato nella settimana 3: **sempre
esplicito**. Senza `encoding`, `open` usa la codifica predefinita del sistema,
che su Mac è UTF-8 ma su molti Windows è ancora `cp1252`: lo stesso script
legge «è» correttamente su un computer e «Ã¨» sull'altro.

## 3. `with`: chiudere senza pensarci

Ricordarsi di chiamare `close()` è facile a parole. In pratica uno script può
interrompersi a metà per un errore, e la riga del `close()` non viene mai
eseguita. Per questo Python offre una forma che chiude il file **in ogni caso**:

```python
>>> with open("moduli/03-file-e-dati/dati/testo-prova.txt", encoding="utf-8") as f:
...     prima = f.readline()
...
>>> prima
"Il Castello dell'anima è conservato in un solo testimone autografo.\n"
>>> f.closed
True
```

Si legge: «apri il file, chiamalo `f`, esegui il blocco rientrato; quando il
blocco finisce, **chiudi il file**». *Quando il blocco finisce* vuol dire in
qualunque modo finisca: arrivando in fondo, con un `return` che esce dalla
funzione, o con un errore che interrompe tutto. L'attributo `f.closed`
conferma che, fuori dal blocco, il file è già chiuso.

Struttura, da ricordare:

```python
with open(percorso, modo, encoding="utf-8") as f:
    # qui il file è aperto: si legge o si scrive con f
# qui è già chiuso
```

Le righe dentro il `with` sono rientrate di quattro spazi, come sotto un `if`
o un `for`.

> **E `read_text`?** `Path.read_text` e `Path.write_text` aprono, leggono (o
> scrivono) e chiudono da soli: dentro fanno esattamente un `with open`. Usali
> quando il file è piccolo e lo leggi o scrivi in un colpo solo. Il `with open`
> esplicito serve quando vuoi leggere riga per riga, scrivere a pezzi, o
> passare il file a un'altra libreria (`csv`, `json`), come vedrai nei
> prossimi giorni.

## 4. Leggere riga per riga

Un oggetto file si può scorrere con un `for`: a ogni giro dà la riga seguente.

```python
>>> with open("moduli/03-file-e-dati/dati/testo-prova.txt", encoding="utf-8") as f:
...     for riga in f:
...         print(len(riga), repr(riga[-12:]))
...
68 ' autografo.\n'
76 'silenziosa,\n'
31 'li marcati.\n'
1 '\n'
59 'io c. 168r.\n'
```

Per ogni riga stampiamo la lunghezza e gli ultimi 12 caratteri (`riga[-12:]`,
una fetta con indice negativo, dalla settimana 2). `repr` mostra la stringa come la scriveresti nel codice, con le virgolette e
con `\n` visibile: è il modo migliore per vedere i caratteri invisibili. Due
osservazioni:

- ogni riga contiene il suo `\n` finale, anche quella vuota, che è fatta
  **solo** di `\n` (lunghezza 1). Se ti serve la riga senza «a capo», usa
  `riga.rstrip("\n")`, oppure `riga.strip()` se vuoi togliere anche gli spazi;
- `riga.split()` senza argomenti spezza su qualsiasi spazio e ignora il `\n`:
  per contare le parole non devi togliere niente.

Perché leggere riga per riga invece di `read_text().splitlines()`? Per i file
di qualche decina di kilobyte non cambia nulla. Ma il `for` tiene in memoria
**una riga alla volta**, e funziona allo stesso modo con un TEI di 50 megabyte.
Ed è lo schema di base di molte guardie: scorri, controlla, conta.

Per contare ti serve un operatore nuovo, `+=`:

```python
>>> righe = 0
>>> righe += 1
>>> righe += 1
>>> righe
2
```

`righe += 1` è un'abbreviazione di `righe = righe + 1`. Funziona con ogni
operatore: `parole += len(riga.split())`.

## 5. Scrivere

In scrittura il metodo è `write`, che scrive una stringa **così com'è**:

```python
>>> Path("prove").mkdir(exist_ok=True)
>>> with open("prove/appunti.md", "w", encoding="utf-8") as f:
...     f.write("# Appunti")
...     f.write("seconda riga?")
...
9
13
>>> Path("prove/appunti.md").read_text(encoding="utf-8")
'# Appuntiseconda riga?'
```

Due cose da notare: l'interprete stampa il numero di caratteri scritti (dentro
uno script non lo vedi); e soprattutto `write` **non va a capo da solo**, a
differenza di `print`. Il `\n` lo metti tu.

Per un rapporto di molte righe, lo schema più pulito è quello di
`estrattore_interventi.py`: accumulare le righe in una lista e unirle alla
fine con `"\n".join(...)`.

```python
>>> o = ["# Interventi editoriali", ""]
>>> o.append("| elemento | n |")
>>> o.append("|---|---:|")
>>> o.append("| `add` | 3 |")
>>> o.append("")
>>> testo = "\n".join(o)
>>> testo
'# Interventi editoriali\n\n| elemento | n |\n|---|---:|\n| `add` | 3 |\n'
```

Guarda la fine: l'ultima riga vuota della lista (`o.append("")`) fa sì che il
testo **finisca con `\n`**. È una convenzione che conviene rispettare sempre:
ogni riga di un file di testo, anche l'ultima, termina con «a capo». Se manca,
`git diff` lo segnala con un avviso `\ No newline at end of file`, e quando poi
aggiungi una riga in fondo il confronto mostra cambiata anche la riga prima.

Un'alternativa a `write` è `print(..., file=f)`: scrive nel file invece che
sul terminale, e va a capo da solo. Funziona, ma con `write` e una lista hai
il controllo completo su ogni carattere, che è quello che vuoi per un file
generato.

**Prova tu.** Apri `prove/appunti.md` in modo `"a"`, aggiungi una riga con
`f.write("\nterza riga\n")`, poi rileggi il file con `read_text`.

## 6. I fine riga: `\n`, `\r\n` e il parametro `newline`

Qui c'è una delle cause più comuni di differenze fantasma fra il tuo computer e
GitHub.

Su Mac e Linux una riga finisce con un carattere solo, `\n` (*line feed*). Su
Windows, per tradizione, con due: `\r\n` (*carriage return* più *line feed*).
Python cerca di nasconderti la differenza, e ci riesce in lettura ma non sempre
in scrittura.

**In lettura**, se apri un file in modo testo, Python trasforma ogni `\r\n` in
`\n`. Il tuo codice vede sempre `\n`, qualunque sia il sistema che ha scritto il
file:

```python
>>> Path("prove/windows.txt").write_bytes(b"prima\r\nseconda\r\n")
16
>>> Path("prove/windows.txt").read_text(encoding="utf-8")
'prima\nseconda\n'
```

(`write_bytes` scrive byte grezzi, senza nessuna traduzione: l'abbiamo usato
per fabbricare apposta un file «alla Windows».)

**In scrittura**, Python fa la traduzione inversa: ogni `\n` che scrivi
diventa il fine riga **del sistema su cui gira**. Su Mac e su GitHub resta
`\n`; su Windows diventa `\r\n`. Quindi lo stesso script, sugli stessi dati,
produce file diversi byte per byte a seconda del computer. Per un file che
poi controlli con un confronto (come i CSV del log o il data dictionary)
è esattamente quello che non vuoi.

Il rimedio è il parametro `newline`. Con `newline="\n"` dici: «non tradurre
niente, scrivi `\n` così com'è».

```python
>>> with open("prove/rapporto.md", "w", encoding="utf-8", newline="\n") as f:
...     f.write("riga uno\nriga due\n")
...
18
>>> Path("prove/rapporto.md").read_bytes()
b'riga uno\nriga due\n'
```

`read_bytes()` mostra i byte veri del file: solo `\n`. Su un Mac avresti visto
la stessa cosa anche senza `newline="\n"`; su Windows no. Mettendolo, il
risultato è uguale ovunque. Lo stesso parametro esiste per `write_text`:

```python
>>> Path("prove/rapporto.md").write_text("riga uno\nriga due\n", encoding="utf-8", newline="\n")
18
```

> **Regola pratica per i file che generi:** `encoding="utf-8"` e
> `newline="\n"`, sempre. Per i CSV la regola è diversa (`newline=""`): la
> vediamo domani, insieme al motivo.

## 7. Nel tuo codice: due generatori di rapporti

### `estrattore_interventi.py`

Apri [estrattore_interventi.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/estrattore_interventi.py).
È costruito esattamente con lo schema del paragrafo 5. Le righe 100–104:

```python
o = [PREAMBLE, ""]

o.append("## 1. Apparato genetico e integrazioni\n")
o.append("| elemento | n | con `@hand` | con `@cert` |")
o.append("|---|---:|---:|---:|")
```

- `o` è la lista delle righe del rapporto: comincia con il preambolo e una riga
  vuota;
- ogni `append` aggiunge una riga; `|---:|` nell'intestazione allinea la
  colonna a destra (è Markdown, non Python).

Righe 141–142, una riga della tabella per ogni intervento:

```python
    o.append("| %d | `%s` | %s | %s | %s | %s | %s | %s |" %
             (i, r[0], r[1], r[2], r[3], r[4], r[5], r[6].replace("|", "\\|")))
```

Il `%` qui è il vecchio modo di formattare le stringhe, precedente alle
f-string: ogni `%s` (o `%d` per i numeri interi) è sostituito, in ordine, da un
elemento della tupla a destra. Con le f-string sarebbe
`f"| {i} | `{r[0]}` | {r[1]} | ..."`. Il dettaglio importante è l'ultimo:
`r[6].replace("|", "\\|")`. Il testo dell'intervento potrebbe contenere una
barra verticale, che in Markdown chiude la cella e scombina la tabella; `\|`
è la barra «protetta». Nel codice si scrive `"\\|"` perché dentro una stringa
Python la barra rovesciata va raddoppiata.

Riga 145, la scrittura:

```python
open(OUT, "w", encoding="utf-8").write("\n".join(o))
```

Funziona, ma ha due debolezze che adesso sai riconoscere:

1. il file si apre e non si chiude esplicitamente. In questo caso Python lo
   chiude da solo poco dopo, quando l'oggetto file non serve più, ma è una
   garanzia del momento e non una regola: con `with` diventa una certezza;
2. manca `newline="\n"`: lanciato su Windows, il rapporto avrebbe tutti i fine
   riga `\r\n`, e il confronto con la versione su GitHub segnerebbe cambiate
   **tutte** le righe.

La versione robusta:

```python
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("\n".join(o))
```

Lo stesso schema senza `with` è alla riga 9 di `guardia_nfc.py`
(`s = open(f, encoding="utf-8").read()`): ogni file del ciclo resta aperto
finché Python non decide di chiuderlo.

### `gen_data_dictionary.py` e le costanti enormi

Ora apri [gen_data_dictionary.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/gen_data_dictionary.py).
Le righe 6 e 7 definiscono due costanti, `PREAMBLE` e `BANDS`. Sono **due righe
sole** di codice, ma lunghe quasi 1.500 e 2.000 caratteri: tutto il preambolo del data
dictionary e le tabelle delle bande N, A e F, con i `\n` scritti dentro la
stringa. Prova a scorrerle in VS Code: non si leggono.

E alla riga 54 il testo finale si compone così:

```python
out = PREAMBLE + "\n\n" + "\n\n".join(sections) + "\n"
```

I problemi pratici di questa scelta:

- per correggere un refuso nel preambolo devi trovare il punto dentro una riga
  di 1.500 caratteri, senza sbagliare un `\n` o una virgoletta;
- `git diff` mostra cambiata **l'intera riga 6** anche se hai corretto una
  lettera;
- il testo del rapporto (che è prosa, cosa tua) e il codice che lo genera
  (che è meccanica) sono mescolati nello stesso file.

L'alternativa è un **modello**: un file Markdown a parte, scritto e letto come
un file Markdown qualsiasi, con dei segnaposto dove il programma deve inserire
le parti calcolate. Per esempio `modelli/data-dictionary.md`:

```markdown
# Assi e categorie della tassonomia: dizionario dei dati

*Generato da `{{fonte}}`.*

{{sezioni}}
```

E lo script fa solo il lavoro meccanico:

```python
modello = (RADICE / "modelli" / "data-dictionary.md").read_text(encoding="utf-8")
testo = modello.replace("{{fonte}}", TAX).replace("{{sezioni}}", "\n\n".join(sections))
```

Non è un'idea esotica: la usi già. In `manink`,
[rapporto.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/rapporto.py)
(riga 227) legge il modello `modelli/rapporto.html` e alle righe 231–232 ne
sostituisce i segnaposto `/*__DATI__*/null` e `__TITOLO__` con `replace`.
[costruisci.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/web/costruisci.py)
fa lo stesso alle righe 72–75, e alle righe 86 e 93 scrive la pagina con
`newline="\n"`, proprio come raccomanda il paragrafo 6.

I segnaposto possono avere la forma che vuoi, purché non compaia per caso nel
testo. Le doppie graffe `{{nome}}` sono una convenzione diffusa e si leggono
bene. Il terzo esercizio di oggi è la funzione che riempie un modello così.

## 8. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`:

```bash
pytest moduli/03-file-e-dati -k g2
```

### Esercizio 1 · `conta`

Restituisce `(righe, parole)` di un file. Usa `with open` e un `for` sulle
righe, come nel paragrafo 4. Il file di prova `dati/testo-prova.txt` ha 5 righe
(una vuota) e 35 parole. Il test controlla anche un file con i fine riga di
Windows e senza «a capo» finale: se usi il `for` sul file, non devi fare nulla
di speciale.

```python
    righe = 0
    parole = 0
    with open(percorso, encoding="utf-8") as f:
        for riga in f:
            ___
            ___
    return righe, parole
```

<details>
<summary>Suggerimento</summary>

`righe += 1` e `parole += len(riga.split())`.
</details>

### Esercizio 2 · `tabella_markdown`

Costruisce una tabella Markdown completa. Per esempio:

```python
tabella_markdown(["elemento", "n"], [["add", 3], ["del", 1]])
```

deve restituire

```
| elemento | n |
|---|---|
| add | 3 |
| del | 1 |
```

con un `\n` alla fine di ogni riga, anche dell'ultima. Le celle possono essere
numeri (passale per `str`) e possono contenere `|`, da proteggere come alla
riga 142 dell'estrattore.

<details>
<summary>Suggerimento 1 · la forma di una riga</summary>

Una riga è `"| "` + le celle unite da `" | "` + `" |"`:

```python
>>> "| " + " | ".join(["add", "3"]) + " |"
'| add | 3 |'
```

La riga di separazione ha un `"---|"` per ogni colonna: `"|" + "---|" * len(intestazioni)`.
Moltiplicare una stringa per un numero la ripete.
</details>

<details>
<summary>Suggerimento 2 · lo scheletro</summary>

```python
    linee = ["| " + " | ".join(intestazioni) + " |"]
    linee.append("|" + "---|" * len(intestazioni))
    for riga in righe:
        celle = [str(c).replace("|", "\\|") for c in riga]
        linee.append(___)
    return "\n".join(linee) + ___
```
</details>

### Esercizio 3 · `compila_modello`

Riceve il testo di un modello e un dizionario, e sostituisce ogni `{{chiave}}`
con il valore corrispondente. Il test usa il modello `dati/modello-rapporto.md`.

<details>
<summary>Suggerimento</summary>

Un ciclo su `valori.items()`. A ogni giro il testo diventa
`testo.replace("{{" + chiave + "}}", str(valore))`. Ricorda che `replace` non
modifica la stringa: ne restituisce una nuova, che devi riassegnare a `testo`.

Perché non una f-string come `f"{{{{{chiave}}}}}"`? Dentro una f-string le
graffe hanno un significato speciale e vanno raddoppiate: funziona, ma è
illeggibile. Il `+` qui è più chiaro.
</details>

### Esercizio 4 · `scrivi_testo`

Scrive un testo in un file con `encoding="utf-8"` e `newline="\n"`, creando
prima le cartelle che mancano. Il test scrive in `docs/rapporti/interventi.md`
dentro una cartella vuota: `docs` e `rapporti` non esistono.

<details>
<summary>Suggerimento</summary>

```python
    p = Path(percorso)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(testo)
```

Avresti potuto usare anche `p.write_text(testo, encoding="utf-8", newline="\n")`.
</details>

## 9. Verifica e diario

1. Apri un file esistente con `open(p, "w", encoding="utf-8")` e poi chiudi
   lo script senza scrivere nulla. Che cosa resta nel file?
2. Che cosa garantisce `with` rispetto a `f = open(...)` seguito da `f.close()`?
3. Leggendo con un `for` un file scritto su Windows, le righe finiscono con
   `\r\n` o con `\n`?
4. Perché per un file generato conviene `newline="\n"`?

<details>
<summary>Risposte</summary>

1. Niente: il modo `"w"` svuota il file nel momento in cui lo apre.
2. Che il file viene chiuso comunque, anche se il blocco si interrompe per un errore o esce con un `return`.
3. Con `\n`: in modo testo Python traduce `\r\n` in `\n` durante la lettura.
4. Perché senza, su Windows ogni `\n` diventa `\r\n`, e lo stesso script sugli stessi dati produce un file diverso da quello prodotto su Mac o su GitHub.
</details>

Prima di chiudere, se vuoi, cancella i file di oggi dentro `prove/`. Poi
scrivi la tua riga nel diario, alla voce «Settimana 4 · G2».
