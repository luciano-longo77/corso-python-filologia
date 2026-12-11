# Settimana 6 · Giorno 3 · Codici d'uscita, stdout e stderr, il modello «guardia»

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- tutti i modi in cui uno script Python finisce, e con quale codice d'uscita;
- separare i risultati (stdout) dai messaggi sull'esecuzione (stderr), e
  mandarli in file diversi dal terminale;
- scrivere le annotazioni `::error::` che GitHub Actions mostra in rosso,
  anche attaccate a un file e a una riga;
- costruire una guardia con il modello «raccogli tutto, stampa, esci con 1
  alla fine»;
- ritrovare il numero di riga di un elemento XML con `sourceline`.

---

## 1. Chi legge il codice d'uscita

Lo sai dalla settimana 1: quando un programma finisce, consegna al sistema un
numero. Ripassiamo la convenzione che usiamo in tutto il corso:

| Codice | Significato | Esempio |
|---|---|---|
| 0 | tutto a posto | la guardia non ha trovato niente |
| 1 | lo strumento ha funzionato e ha trovato problemi | tre `<seg>` senza `xml:id` |
| 2 | lo strumento è stato usato male | manca un argomento, opzione sconosciuta |

Ieri e l'altro ieri hai visto che `argparse` rispetta già questa convenzione:
per ogni errore d'uso esce con 2. Il resto tocca a te.

Chi legge questo numero? Nessuno lo vede, ma tre lettori ci contano:

- **GitHub Actions.** Ogni passo `run:` di un workflow è un comando; se il suo
  codice d'uscita non è 0, il passo è rosso, il workflow si ferma e compare la
  X rossa. Nel tuo
  [csv-dal-log.yml](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/.github/workflows/csv-dal-log.yml),
  riga 46, il passo è `run: python3 scripts/xlsx_to_csv.py --verifica`: la X
  rossa compare **solo** perché lo script, trovando CSV disallineati, esce con 1.
- **Il terminale.** `echo $?` (Mac) o `echo $LASTEXITCODE` (Windows) mostra il
  codice dell'ultimo comando. Si possono anche concatenare comandi: in
  `python3 guardia.py a.xml && git commit -m "..."` il secondo comando parte
  solo se il primo esce con 0. (Su Windows `&&` funziona in PowerShell 7; nella
  vecchia Windows PowerShell 5 no.)
- **Gli altri programmi.** Un test che lancia lo script come processo, o un
  altro script Python che lo usa (lo vedrai nella settimana 7 con
  `subprocess`), decide che cosa fare guardando quel numero.

Se uno strumento sbaglia il codice d'uscita, quindi, il danno è silenzioso:
una guardia che trova errori ma esce con 0 dà la spunta verde a un file rotto.

## 2. Tutti i modi di finire

Uno script Python può finire in cinque modi. Vale la pena vederli tutti.

**Arriva in fondo.** Codice 0.

**`sys.exit(numero)`.** Codice uguale al numero: `sys.exit(0)`, `sys.exit(1)`,
`sys.exit(2)`. `sys.exit()` senza niente, o `sys.exit(None)`, vale 0.

**`sys.exit("un messaggio")`.** Con una stringa, Python scrive il messaggio su
**stderr** ed esce con codice **1**. È la forma più compatta per «non posso
andare avanti». Prova con un file `esci.py`:

```python
import sys
sys.exit("manca il file sorgente: data/LOG_editoriale_AI.xlsx")
```

```bash
python3 esci.py
```

```
manca il file sorgente: data/LOG_editoriale_AI.xlsx
```

Codice 1. È esattamente la riga 74 di `xlsx_to_csv.py`.

**Un'eccezione che nessuno gestisce.** Se qualcosa va storto e il programma
non lo prevede, Python scrive su stderr un *traceback* (il resoconto
dell'errore) ed esce con codice 1. Prova con `crolla.py`:

```python
from lxml import etree
radice = etree.parse("manca.xml").getroot()
print("fine")
```

```
Traceback (most recent call last):
  File ".../crolla.py", line 2, in <module>
    radice = etree.parse("manca.xml").getroot()
  ...
OSError: Error reading file 'manca.xml': failed to load "manca.xml": No such file or directory
```

Codice 1: per GitHub è una X rossa come le altre. Ma per chi legge è molto
peggio: un muro di righe al posto di una frase. Domani imparerai a
trasformarlo in un messaggio pulito.

**`return` dal `main`, e `sys.exit(main())` in fondo.** È la forma che usi da
due giorni:

```python
def main(argv=None):
    ...
    if problemi:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Il `main` **restituisce** il codice, e solo l'ultima riga del file lo
trasforma in codice d'uscita. Perché non chiamare `sys.exit(1)` direttamente
dentro il `main`? Perché `sys.exit` non è un semplice «fermati»: solleva
un'eccezione speciale, `SystemExit`, che risale fino in cima e chiude il
programma. Dentro un test (o nell'interprete, come hai visto il giorno 1)
questo è scomodo: il test deve intercettarla. Una funzione che restituisce un
numero, invece, si prova con un semplice `assert main([...]) == 1`.

> **Regola pratica.** Nelle funzioni, `return` di un codice. Un solo
> `sys.exit`, in fondo al file. Le eccezioni sono `argparse`, che chiama
> `sys.exit(2)` da solo, e i casi in cui non si può proprio continuare, dove
> `sys.exit("messaggio")` resta comodo.

## 3. Due canali: che cosa va dove

Lo sai dalla settimana 1: `print` scrive su **stdout**, e
`print(..., file=sys.stderr)` su **stderr**. A schermo sono uguali. La
differenza si vede quando li separi. Scrivi `canali.py`:

```python
import sys
print("risultato: 3 seg")
print("avviso: il file è lungo", file=sys.stderr)
```

Ora lancialo mandando stdout in un file, con `>`:

```bash
python3 canali.py > risultati.txt
```

```
avviso: il file è lungo
```

Sullo schermo resta solo l'avviso; il risultato è finito nel file
`risultati.txt`. E al contrario, con `2>` (il canale numero 2 è stderr):

```bash
python3 canali.py 2> errori.txt
```

```
risultato: 3 seg
```

`>` e `2>` funzionano allo stesso modo su Mac e in PowerShell. (In Windows
PowerShell 5 il file viene scritto in UTF-16, una codifica diversa da UTF-8:
se lo apri in un editor e vedi caratteri strani, è per questo.)

Questo è il motivo per tenere i canali separati: chi usa lo strumento deve
poter salvare **i risultati** senza che ci finiscano dentro gli avvisi.
`manink parametri > manink.toml` funziona solo perché `manink` scrive su
stdout il file di parametri e nient'altro.

La regola che seguiamo:

| stdout | stderr |
|---|---|
| quello che lo strumento **produce**: il conteggio, l'elenco degli `xml:id`, il rapporto della guardia con i problemi trovati | i messaggi **sull'esecuzione**: uso sbagliato, file che non si può aprire, avanzamento («analizzo 3 di 40…») |

Per una guardia, l'elenco dei problemi trovati nel TEI **è il risultato**:
va su stdout, come fanno tutte le tue guardie. Un file che non si riesce
nemmeno ad aprire, invece, è un problema dell'esecuzione: va su stderr.

## 4. Le annotazioni di GitHub: `::error::`

Quasi tutte le tue guardie stampano righe come questa:

```python
print(f"::error::Guardia co-occorrenza: {len(errors)} violazioni su {n} seg.")
```

Per Python è una stringa come un'altra. Ma quando gira dentro GitHub Actions,
il programma che esegue i passi legge ogni riga stampata, e se una riga
**comincia** con `::error::` non la mostra come testo: la trasforma in
un'**annotazione**, un riquadro rosso che compare in cima alla pagina
dell'esecuzione, senza dover cercare nel log. È un *comando del flusso di
lavoro* (*workflow command*).

Ne esistono tre livelli:

```
::error::messaggio      riquadro rosso
::warning::messaggio    riquadro giallo
::notice::messaggio     riquadro grigio, informativo
```

E soprattutto si può **attaccare l'annotazione a un file e a una riga**,
scrivendo i parametri fra la parola e i due punti finali:

```
::error file=tei/text/cap1.xml,line=14::seg senza xml:id
```

Con questa forma GitHub mostra l'errore anche nella scheda *Files changed*
di una pull request, accanto alla riga 14 del file. Le regole:

- la riga deve **cominciare** con `::` (niente spazi prima);
- i parametri si separano con una virgola, **senza spazi**: `file=...,line=...`;
- il percorso del file va scritto rispetto alla radice del repository, cioè
  così come lo scrivi quando lanci la guardia dalla radice;
- dopo il secondo `::` viene il messaggio.

Due avvertenze. Sul tuo computer queste righe restano testo, con i loro `::`:
è normale. E GitHub trasforma in riquadri solo un numero limitato di
annotazioni per passo (oggi una decina per tipo): le altre restano visibili
solo nel log. Per questo è comunque importante stampare **tutto** l'elenco.

## 5. Il numero di riga di un elemento: `sourceline`

Per attaccare l'annotazione a una riga serve sapere dove si trova l'elemento
nel file. lxml lo ricorda: ogni elemento letto da un file ha l'attributo
`sourceline`, il numero della riga in cui comincia il suo tag di apertura.

```python
>>> from lxml import etree
>>> radice = etree.parse("dati/rotto.xml").getroot()
>>> TEI = "{http://www.tei-c.org/ns/1.0}"
>>> [seg.sourceline for seg in radice.iter(TEI + "seg")]
[13, 14, 15]
```

Apri `dati/rotto.xml` nell'editor e controlla: i tre `<seg>` sono alle righe
13, 14 e 15. (Un elemento costruito a mano con `etree.SubElement`, che non
viene da nessun file, ha `sourceline` uguale a `None`.)

E un'ultima cosa che ti servirà negli esercizi: il `.get` degli elementi
accetta, come quello dei dizionari, un valore da restituire se l'attributo
manca.

```python
>>> seg = radice.find(TEI + "text").find(".//" + TEI + "seg")
>>> seg.get("ana")
'#func-esortazione'
>>> seg.get("type", "")
''
```

È comodo con `.split()`: `seg.get("ana", "").split()` dà la lista dei token,
vuota se `@ana` non c'è, senza bisogno di un `if`.

## 6. Il modello «guardia»

Ecco la domanda centrale di oggi. Una guardia trova un errore nel primo
`<seg>`. Che cosa deve fare?

**Strada sbagliata: fermarsi subito.**

```python
for seg in radice.iter(TEI + "seg"):
    if seg.get(XMLID) is None:
        print("::error::seg senza xml:id")
        sys.exit(1)
```

Sembra ragionevole, ma pensa a come la userai. Hai 40 `<seg>` senza
`xml:id`. Lanci la guardia: ne segnala uno. Lo correggi, fai commit e push,
aspetti GitHub: ne segnala un altro. Quaranta giri. E non sai nemmeno quanti
sono, finché non hai finito.

**Strada giusta: raccogli, stampa, esci.**

```python
problemi = []
for seg in radice.iter(TEI + "seg"):
    if seg.get(XMLID) is None:
        problemi.append("seg senza xml:id")       # 1. raccogli, non fermarti

if problemi:                                      # 2. alla fine, stampa tutto
    for p in problemi:
        print(f"::error::{p}")
    print(f"Guardia seg: {len(problemi)} problemi.")
    return 1                                      # 3. e solo ora: codice 1
print("Guardia seg superata.")
return 0
```

Tre tempi, sempre gli stessi:

1. **raccogli**: ogni controllo aggiunge i problemi a una lista, e il ciclo
   continua fino all'ultimo elemento dell'ultimo file;
2. **stampa**: alla fine, tutti i problemi, e una riga di riepilogo con il
   conteggio;
3. **esci**: 1 se la lista non è vuota, 0 altrimenti. Una riga di successo
   che dice che cosa è stato controllato («5 seg in 2 file») è preziosa: ti
   assicura che la guardia ha guardato davvero qualcosa.

È lo stesso principio del `main` che hai scritto nella settimana 1: un file
mancante non fermava il conteggio degli altri.

Conviene anche separare **chi trova** i problemi da **chi li stampa**: una
funzione che riceve la radice e restituisce la lista dei problemi, senza
stampare niente, e un `main` che legge i file, chiama quella funzione, stampa
ed esce. La prima si prova con un semplice `assert` su una lista; il secondo
si prova lanciandolo. È la struttura degli esercizi di oggi.

## 7. Nel tuo codice

### `cooccurrence_guard.py`: il modello completo

In
[cooccurrence_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/cooccurrence_guard.py),
la riga 56 crea la lista, `errors = []`. Poi, per ogni `<seg>`, i controlli
la riempiono senza mai fermarsi, per esempio alle righe 88–90:

```python
    for ax in ("impact", "operation", "risk", "exposition"):
        if per[ax] != 1:
            errors.append(f"{sid}: {per[ax]} token dell'asse {ax} (atteso 1)")
```

E alla fine, righe 106–113:

```python
if errors:
    print(f"::error::Guardia co-occorrenza: {len(errors)} violazioni su {n} seg.")
    for e in errors[:100]:
        print("  -", e)
    sys.exit(1)
print(f"Guardia co-occorrenza superata: {n} seg, cardinalita' rispettate "
      "(impact/operation/risk/exposition=1, func>=1, mystic_state<=1, 1 fase base, "
      "phase-critical<=1 con base; relation 0..n).")
```

Riga per riga:

- `if errors:` una lista non vuota vale come vero;
- un'unica annotazione `::error::` con il riepilogo: il conteggio delle
  violazioni **e** dei `<seg>` controllati;
- `errors[:100]`: la fetta dei primi cento. Se un errore sistematico produce
  migliaia di righe, il log resta leggibile;
- `sys.exit(1)` solo dopo aver stampato tutto;
- il messaggio di successo dice che cosa è stato verificato.

Un dettaglio che puoi migliorare: ogni errore ha il suo `sid` (l'`xml:id`
del `<seg>`, oppure `(riga N)` se manca, riga 63), ma non diventa
un'annotazione attaccata al file. Con il formato `::error file=...,line=...::`
ogni violazione comparirebbe accanto alla sua riga nella pull request. È
quello che fai oggi negli esercizi.

### `attr_values_guard.py`: dire quanti ne mancano

In
[attr_values_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/attr_values_guard.py),
righe 94–97, la stessa fetta ha un complemento gentile:

```python
    for e in uniq[:100]:
        print(f"  - {e}")
    if len(uniq) > 100:
        print(f"  ... e altri {len(uniq) - 100}.")
```

Chi legge sa che l'elenco è tagliato, e di quanto. Lo rifarai il giorno 5.

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`. La guardia controlla due regole sui `<seg>`:
ognuno deve avere un `xml:id`, e ogni token di `@ana` deve cominciare con `#`
(è la regola E2 delle tue guardie). Il file `dati/rotto.xml` viola entrambe.

### Esercizio 1 · `problemi_seg`

Riceve la radice di un documento e restituisce i problemi come lista di
**coppie** `(riga, messaggio)`, senza stampare niente. Per `dati/rotto.xml`:

```python
[(14, "seg senza xml:id"), (15, "s3: token @ana senza '#': impact-alto")]
```

```python
    problemi = []
    for seg in radice.iter(TEI + "seg"):
        riga = seg.sourceline
        ident = seg.get(XMLID)
        if ident is None:
            problemi.append(___)
            ident = "seg"
        for token in ___:
            if not token.startswith("#"):
                problemi.append((riga, f"{ident}: token @ana senza '#': {token}"))
    return problemi
```

La riga `ident = "seg"` serve per il secondo controllo: se il `<seg>` non ha
`xml:id`, nei messaggi sui token si scrive `seg:` al posto dell'identificativo.

<details>
<summary>Suggerimento</summary>

Il primo buco è una coppia: `(riga, "seg senza xml:id")`. Il secondo è la
lista dei token: `seg.get("ana", "").split()` (paragrafo 5).
</details>

### Esercizio 2 · `annotazione`

Compone la riga per GitHub. Due forme, secondo che la riga sia nota o no:

```
::error file=rotto.xml,line=14::seg senza xml:id
::error file=a.xml::XML non ben formato
```

<details>
<summary>Suggerimento</summary>

Un `if riga is None:` con due f-string. Attenzione alle graffe: nelle f-string
servono per i valori, e qui il testo fisso non ne contiene, quindi nessun
problema: `f"::error file={file},line={riga}::{messaggio}"`.
</details>

### Esercizio 3 · `guardia`

Il modello completo. Il parser è minimo (un posizionale `file`, `nargs="+"`,
`type=Path`, `prog="guardia_seg"`). Poi i tre tempi:

```python
    righe_errore = []
    file_con_problemi = 0
    n_seg = 0
    for percorso in args.file:
        radice = etree.parse(percorso).getroot()
        n_seg = n_seg + len(list(radice.iter(TEI + "seg")))
        problemi = problemi_seg(radice)
        if problemi:
            file_con_problemi = file_con_problemi + 1
        for riga, messaggio in problemi:
            righe_errore.append(___)

    if righe_errore:
        ___
        return 1
    print(f"Guardia seg superata: {n_seg} seg in {len(args.file)} file.")
    return 0
```

`for riga, messaggio in problemi:` scompone ogni coppia in due variabili,
come `a, b = ...`.

Nell'annotazione il file si indica con `str(percorso)`, il percorso **così
come è stato scritto** sulla riga di comando (per esempio
`tei/text/cap1.xml`), non solo con il nome: è quello che serve a GitHub per
ritrovare il file nel repository (paragrafo 4).

<details>
<summary>Suggerimento 1</summary>

Il primo buco: `annotazione(messaggio, str(percorso), riga)`.
</details>

<details>
<summary>Suggerimento 2</summary>

Il blocco finale:

```python
    if righe_errore:
        for r in righe_errore:
            print(r)
        print(f"Guardia seg: {len(righe_errore)} problemi in {file_con_problemi} file.")
        return 1
```
</details>

Prova la guardia (dalla cartella del modulo), e guarda ogni volta il codice
d'uscita:

```bash
python3 -c "import esercizi, sys; sys.exit(esercizi.guardia(sys.argv[1:]))" dati/buono.xml dati/corpus/cap1.xml
python3 -c "import esercizi, sys; sys.exit(esercizi.guardia(sys.argv[1:]))" dati/rotto.xml dati/buono.xml
python3 -c "import esercizi, sys; sys.exit(esercizi.guardia(sys.argv[1:]))" dati/rotto.xml > rapporto.txt
```

Il secondo deve dare:

```
::error file=dati/rotto.xml,line=14::seg senza xml:id
::error file=dati/rotto.xml,line=15::s3: token @ana senza '#': impact-alto
Guardia seg: 2 problemi in 1 file.
```

(su Windows il percorso apparirà con la barra rovescia, `dati\rotto.xml`). Il
terzo non stampa niente sullo schermo: il rapporto è finito in `rapporto.txt`.
Aprilo, poi cancellalo.

Ora prova a romperla: `dati/malformato.xml` e un file che non esiste. Vedrai
due traceback. È il lavoro di domani.

```bash
pytest moduli/05-script-come-strumento -k g3
```

## 9. Verifica e diario

1. Una guardia trova 12 problemi ma esce con 0. Che cosa vede chi apre la
   scheda Actions?
2. Che differenza c'è fra `sys.exit(1)` e `sys.exit("file mancante")`?
3. Perché la guardia non si ferma al primo problema?
4. Scrivi l'annotazione che attacca il messaggio `@wit non risolto` alla riga
   88 del file `tei/text/cap3.xml`.

<details>
<summary>Risposte</summary>

1. La spunta verde: GitHub guarda solo il codice d'uscita. Gli errori sono nel
   log, ma nessuno li leggerà.
2. Escono entrambe con codice 1; la seconda scrive anche il messaggio su stderr.
3. Perché così un solo giro mostra tutti i problemi, e sai subito quanti sono;
   fermandosi al primo servirebbe un giro di commit e verifica per ciascuno.
4. `::error file=tei/text/cap3.xml,line=88::@wit non risolto`
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 6 · G3».
