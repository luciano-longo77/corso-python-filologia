# Settimana 6 · Giorno 5 · Mini-progetto: una guardia che è uno strumento vero

**Tempo:** circa un'ora: 15 minuti di lettura, 35 di progetto, 10 per la
lettura guidata e il ripasso. Se non basta, finisci il progetto nel fine
settimana: è il riassunto di tutta la settimana.

**Alla fine di oggi saprai:**
- mettere insieme in un solo strumento `argparse`, il modello «guardia», le
  eccezioni e i codici d'uscita;
- aggiungere `--version`, `--quiet` e un'opzione numerica con una funzione di
  conversione scritta da te;
- accettare sia file sia cartelle;
- leggere i test che lanciano lo strumento come un processo separato;
- riconoscere, in una guardia vera, che cosa manca per farne uno strumento.

---

## 1. Che cosa costruisci

Oggi la guardia dei `<seg>` diventa uno strumento completo, quello lanciato
dal blocco `if __name__ == "__main__":` in fondo a `esercizi.py`. Quindi, per
la prima volta in questa settimana, si usa come un vero script:

```bash
python3 moduli/05-script-come-strumento/esercizi.py --help
```

Ecco la sua scheda, che è anche l'elenco di quello che i test controllano:

| Uso | Che cosa fa | Codice |
|---|---|---|
| `--help` | stampa l'aiuto, con la descrizione completa e i codici d'uscita | 0 |
| `--version` | stampa `guardia_seg 1.0` | 0 |
| `a.xml b.xml` | controlla i file; per ognuno senza problemi stampa `ok  a.xml (3 seg)`; alla fine le annotazioni e il riepilogo | 0 o 1 |
| `tei/text/` | una cartella vale per tutti i suoi `*.xml` | 0 o 1 |
| `-q` / `--quiet` | stampa **solo** le annotazioni dei problemi; niente `ok`, niente riepilogo | 0 o 1 |
| `--massimo 20` | mostra al più 20 annotazioni, poi `... e altri K problemi.` | 0 o 1 |
| un file mancante, malformato o non TEI | `errore: ...` su stderr, e si continua con gli altri | 1 |
| nessun argomento, opzione sconosciuta, `--massimo 0` o `--massimo tre` | errore d'uso di `argparse` | 2 |
| una cartella senza `*.xml` | `errore: nessun file .xml da controllare` su stderr | 2 |

Ogni riga di questa tabella viene da qualcosa che hai visto questa settimana.
Le novità sono poche, e le vediamo subito.

## 2. I pezzi nuovi

### La descrizione in una costante

Ricordi `description=__doc__` in `xlsx_to_csv.py`? Qui non possiamo usare la
docstring del modulo, perché in `esercizi.py` descrive la settimana, non lo
strumento. La descrizione è quindi nella costante `DESCRIZIONE`, già scritta
nella sezione `G5`, e si usa con lo stesso formattatore che conserva gli a
capo:

```python
parser = argparse.ArgumentParser(
    prog="guardia_seg",
    description=DESCRIZIONE,
    formatter_class=argparse.RawDescriptionHelpFormatter,
)
```

La `DESCRIZIONE` dice anche che cosa vogliono dire i codici d'uscita. È una
buona abitudine: chi mette lo strumento in un workflow sa subito che cosa
aspettarsi.

### `--version`

L'hai visto in `manink` martedì. Un'opzione con `action="version"` stampa il
testo dato e chiude con codice 0:

```python
parser.add_argument("--version", action="version", version=VERSIONE)
```

Anche `VERSIONE` è una costante già scritta: `"guardia_seg 1.0"`. Serve quando
lo strumento viene copiato in più repository: con `--version` sai quale copia
stai usando.

### Una funzione tua come `type`

Il giorno 1 hai visto che `type=int` passa ad `argparse` una funzione che
converte il testo. Può essere **qualsiasi** funzione che riceve una stringa e
restituisce un valore, o solleva `ValueError` se il testo non va bene. La tua
`intero_positivo` di ieri fa esattamente questo:

```python
parser.add_argument("--massimo", type=intero_positivo, default=100,
                    help="quanti problemi mostrare al massimo (predefinito: 100)")
```

Se `intero_positivo` solleva `ValueError`, `argparse` la intercetta e la
trasforma in un errore d'uso, con codice 2:

```
usage: guardia_seg [-h] [-q] [--massimo MASSIMO] [--version]
                   percorsi [percorsi ...]
guardia_seg: error: argument --massimo: invalid intero_positivo value: '0'
```

Il messaggio usa il **nome della funzione**, non il messaggio del tuo
`ValueError`. Per questo conviene dare alle funzioni di conversione nomi che si
leggono bene anche lì. (Se un giorno vorrai che compaia il tuo messaggio,
`argparse` ha un'eccezione apposta, `argparse.ArgumentTypeError`: non ci serve
oggi.)

### File e cartelle

Le tue guardie ricevono a volte un file, a volte una cartella. Oggi lo
strumento accetta entrambi, e li trasforma in una sola lista di file prima di
cominciare. Ti servono due cose della settimana 4:

```python
>>> from pathlib import Path
>>> Path("dati/corpus").is_dir()
True
>>> sorted(Path("dati/corpus").glob("*.xml"))
[PosixPath('dati/corpus/cap1.xml'), PosixPath('dati/corpus/cap2.xml')]
```

(La cartella `dati/corpus` contiene anche `leggimi.txt`, che `glob("*.xml")`
ignora.) E un metodo delle liste che non hai ancora usato: `extend`, che
aggiunge **tutti** gli elementi di un'altra lista, mentre `append` ne aggiunge
uno solo:

```python
>>> lista = ["a.xml"]
>>> lista.extend(["b.xml", "c.xml"])
>>> lista
['a.xml', 'b.xml', 'c.xml']
>>> lista.append(["d.xml"])
>>> lista
['a.xml', 'b.xml', 'c.xml', ['d.xml']]
```

Con `append` l'ultima lista è finita dentro come un elemento solo: non è
quello che vuoi.

### `--quiet`

Perché un'opzione per stampare di meno? Pensa al log di GitHub con dieci
guardie su duecento file: duecento righe `ok` per guardia nascondono le tre
righe che contano. Con `--quiet`, se tutto va bene lo strumento non stampa
**niente**, e il codice 0 basta a dire che è andata bene; se qualcosa va male,
stampa solo i problemi. È la convenzione di molti strumenti da terminale:
il silenzio vuol dire «tutto a posto».

> Attenzione: `--quiet` riguarda stdout. I messaggi `errore: ...` su stderr
> restano: un file che non si è potuto leggere va sempre segnalato.

### Tagliare l'elenco

Dal giorno 3: le tue guardie stampano al più 100 errori, e
`attr_values_guard.py` aggiunge quanti ne restano. Con una fetta e una
sottrazione:

```python
for r in righe_errore[:args.massimo]:
    print(r)
resto = len(righe_errore) - args.massimo
if resto > 0:
    print(f"... e altri {resto} problemi.")
```

Se gli errori sono meno di `massimo`, la fetta li prende tutti e `resto` è
negativo o zero: non si stampa niente in più.

## 3. Il progetto, passo per passo

Sezione `G5` di `esercizi.py`: tre funzioni. Lancia i test dopo ognuna.

```bash
pytest moduli/05-script-come-strumento -k g5
```

### Passo 1 · `raccogli_file`

Riceve la lista dei percorsi scritti sulla riga di comando e restituisce la
lista dei file da controllare: le cartelle si espandono nei loro `*.xml` (in
ordine alfabetico), tutto il resto si tiene così com'è, **anche se non
esiste**. Sarà `leggi_tei` a dire che manca, con il suo messaggio: così c'è un
solo posto in cui si decide che cosa dire di un file mancante.

<details>
<summary>Suggerimento</summary>

```python
    risultato = []
    for p in percorsi:
        if p.is_dir():
            risultato.extend(sorted(p.glob("*.xml")))
        else:
            risultato.append(p)
    return risultato
```
</details>

### Passo 2 · `costruisci_parser_guardia`

Tutto quello che c'è nella docstring, che ormai sai scrivere: un posizionale
`percorsi` con `nargs="+"` e `type=Path`; `-q`/`--quiet` come interruttore;
`--massimo` con `type=intero_positivo` e `default=100`; `--version`. Copia gli
`help` dalla docstring: il test di `--help` controlla che compaiano `--quiet` e
`--massimo`, e che ci sia la descrizione con i codici d'uscita.

<details>
<summary>Suggerimento</summary>

```python
    parser = argparse.ArgumentParser(
        prog="guardia_seg",
        description=DESCRIZIONE,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("percorsi", nargs="+", type=Path, help="file .xml o cartelle")
    parser.add_argument("-q", "--quiet", action="store_true", help="stampa solo i problemi")
    parser.add_argument("--massimo", type=intero_positivo, default=100,
                        help="quanti problemi mostrare al massimo (predefinito: 100)")
    parser.add_argument("--version", action="version", version=VERSIONE)
    return parser
```
</details>

### Passo 3 · `main`

È la tua `guardia_robusta` di ieri, con quattro aggiunte:

1. dopo `parse_args`, i percorsi passano per `raccogli_file`; se la lista è
   vuota, messaggio su stderr e `return 2`;
2. nel ciclo, per un file **senza** problemi e senza `--quiet`, la riga
   `ok  NOME (N seg)`: ti serve il numero di `<seg>` **di quel file**, quindi
   salvalo in una variabile `n` prima di sommarlo a `n_seg`;
3. nel finale, la fetta `[:args.massimo]` e la riga `... e altri K problemi.`;
4. i riepiloghi solo se non c'è `--quiet`.

Lavora un'aggiunta alla volta: dopo ciascuna, rilancia i test e guarda quali
diventano verdi.

<details>
<summary>Suggerimento 1 · l'inizio</summary>

```python
    args = costruisci_parser_guardia().parse_args(argv)
    file_da_controllare = raccogli_file(args.percorsi)
    if not file_da_controllare:
        print("errore: nessun file .xml da controllare", file=sys.stderr)
        return 2
```

`not` davanti a una lista è vero quando la lista è vuota.
</details>

<details>
<summary>Suggerimento 2 · il ciclo</summary>

```python
    for percorso in file_da_controllare:
        try:
            radice = leggi_tei(percorso)
        except ValueError as e:
            print(f"errore: {e}", file=sys.stderr)
            non_letti = non_letti + 1
            continue
        file_letti = file_letti + 1
        n = len(list(radice.iter(TEI + "seg")))
        n_seg = n_seg + n
        problemi = problemi_seg(radice)
        if problemi:
            file_con_problemi = file_con_problemi + 1
        elif not args.quiet:
            print(f"ok  {percorso.name} ({n} seg)")
        for riga, messaggio in problemi:
            righe_errore.append(annotazione(messaggio, str(percorso), riga))
```

`elif not args.quiet:` si legge «altrimenti, cioè se non ci sono problemi, e
se non è stato chiesto il silenzio».
</details>

<details>
<summary>Suggerimento 3 · il finale</summary>

```python
    if righe_errore:
        for r in righe_errore[:args.massimo]:
            print(r)
        resto = len(righe_errore) - args.massimo
        if resto > 0:
            print(f"... e altri {resto} problemi.")
        if not args.quiet:
            print(f"Guardia seg: {len(righe_errore)} problemi in {file_con_problemi} file.")
    elif non_letti and not args.quiet:
        print(f"Guardia seg non superata: {non_letti} file non letti.")
    elif not args.quiet:
        print(f"Guardia seg superata: {n_seg} seg in {file_letti} file.")

    if righe_errore or non_letti:
        return 1
    return 0
```

Nota che le annotazioni si stampano **anche** con `--quiet`: sono il
risultato. Il silenzio riguarda solo le righe di contorno.
</details>

### Provalo davvero

Quando i test sono verdi, entra nella cartella del modulo e usa lo strumento
come lo userebbe chiunque, guardando ogni volta il codice d'uscita:

```bash
python3 esercizi.py --help
python3 esercizi.py --version
python3 esercizi.py dati/corpus dati/buono.xml
python3 esercizi.py dati/corpus dati/buono.xml dati/rotto.xml
python3 esercizi.py -q dati/corpus dati/buono.xml
python3 esercizi.py -q --massimo 1 dati/rotto.xml dati/rotto.xml
python3 esercizi.py dati/corpus dati/manca.xml dati/malformato.xml
python3 esercizi.py --massimo tre dati/buono.xml
```

Il quarto deve dare (con codice 1):

```
ok  cap1.xml (2 seg)
ok  cap2.xml (1 seg)
ok  buono.xml (3 seg)
::error file=dati/rotto.xml,line=14::seg senza xml:id
::error file=dati/rotto.xml,line=15::s3: token @ana senza '#': impact-alto
Guardia seg: 2 problemi in 1 file.
```

e il quinto niente del tutto, con codice 0.

## 4. Lettura guidata: i test che lanciano lo strumento

Apri `test_esercizi.py` di questa settimana. In cima ci sono due funzioni di
servizio. La prima:

```python
def _lancia(*argomenti, cwd=DATI):
    """Lancia il file degli esercizi come script: python3 esercizi.py ARGOMENTI."""
    return subprocess.run([sys.executable, str(_file_esercizi()), *argomenti],
                          capture_output=True, text=True, cwd=cwd)
```

Riga per riga:

- `*argomenti`: l'asterisco davanti al parametro vuol dire «accetta un numero
  qualsiasi di argomenti, e mettili in una tupla». Così si scrive
  `_lancia("-q", "buono.xml")` con quanti argomenti si vuole;
- `subprocess.run([...])` lancia un altro programma, come se scrivessi il
  comando nel terminale, e aspetta che finisca. Lo studierai a fondo nella
  settimana 7; qui basta sapere che la lista è il comando, una parola per
  elemento;
- `sys.executable` è il percorso del Python che sta eseguendo i test: così lo
  strumento gira con lo stesso Python e le stesse librerie (il tuo `venv`);
- `*argomenti` dentro la lista, con l'asterisco, la «svuota» lì: gli argomenti
  diventano elementi della lista del comando, uno per uno;
- `capture_output=True` raccoglie stdout e stderr invece di mostrarli;
  `text=True` li restituisce come stringhe;
- `cwd=cwd` sceglie la cartella da cui lanciare (*current working directory*):
  di solito `dati/`, così i test possono scrivere `buono.xml` e non il percorso
  intero.

Il risultato ha tre attributi, che sono esattamente le tre cose che lo
strumento consegna al mondo: `returncode` (il codice d'uscita), `stdout` e
`stderr`. Un test tipico:

```python
def test_g5_problemi(es):
    r = _lancia("buono.xml", "rotto.xml")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "ok  buono.xml (3 seg)",
        ...
    ]
```

La seconda funzione, `_lancia_funzione`, serve per i giorni 1–4: costruisce al
volo il comando `python3 -c "..."` che hai usato tu, per lanciare una
funzione diversa da `main`. Non serve capirla nei dettagli.

Perché provare lo strumento **come processo**, invece di chiamare `main([...])`
come fa `manink`? Perché solo così si controlla tutto il percorso: il blocco
`if __name__ == "__main__":`, il `sys.exit`, gli errori d'uso di `argparse`
(che chiamano `sys.exit(2)` e chiuderebbero il test), stdout e stderr separati.
È lo stesso punto di vista di GitHub Actions. I due modi si completano: i test
con `main([...])` sono più veloci, quelli come processo più fedeli.

## 5. Lettura guidata: `guardia_nfc.py`, e che cosa le manca

Chiudiamo con una lettura completa. La guardia NFC del Castello,
[guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py),
è lunga 17 righe:

```python
#!/usr/bin/env python3
"""Guardia NFC — verifica che tutti gli *.xml e *.odd della cartella indicata siano in forma Unicode NFC.
Uso: python3 guardia_nfc.py [DIR]   (default: cartella corrente)"""
import sys, glob, os, unicodedata
d = sys.argv[1] if len(sys.argv) > 1 else "."
files = sorted(glob.glob(os.path.join(d, "*.xml")) + glob.glob(os.path.join(d, "*.odd")))
bad = []
for f in files:
    s = open(f, encoding="utf-8").read()
    if s != unicodedata.normalize("NFC", s):
        bad.append(f)
if bad:
    print("::error::File non in forma Unicode NFC:")
    for f in bad:
        print("  -", f)
    sys.exit(1)
print(f"Guardia NFC superata in {d}/ ({len(files)} file XML/ODD)")
```

Leggila con gli occhi di questa settimana.

**Che cosa fa bene.**
- Righe 7–11: il modello «guardia». Raccoglie tutti i file non NFC in `bad`
  senza fermarsi al primo.
- Righe 12–16: stampa l'annotazione e l'elenco, e **solo dopo** esce con 1.
- Riga 17: il messaggio di successo dice dove ha guardato e quanti file.

**Che cosa le manca.**
- Riga 5: `sys.argv` a mano. `--help` verrebbe preso per il nome di una
  cartella.
- Riga 5, ancora: **una cartella sbagliata non è un errore**. Se scrivi
  `tei/txt` invece di `tei/text`, `glob` non trova niente, `bad` resta vuota, e
  la guardia stampa `Guardia NFC superata in tei/txt/ (0 file XML/ODD)` con
  codice 0. La spunta verde su niente. Il tuo strumento di oggi, invece, non
  dà mai la spunta verde senza aver letto almeno un file: un percorso che non
  esiste è un file illeggibile (codice 1), una cartella senza `*.xml` un errore
  d'uso (codice 2).
- Riga 9: un file che non è UTF-8 valido solleva un'eccezione non gestita:
  traceback invece di un messaggio.
- Riga 13: l'annotazione non è attaccata ai file. GitHub mostra un solo
  riquadro, «File non in forma Unicode NFC:», e i nomi solo nel log.
- Tutto il codice è al livello del modulo, senza funzioni: non si può
  importare per provarlo.
- Righe 4 e 6: `glob` e `os.path` invece di `pathlib` (settimana 4), e più
  `import` su una riga (ruff li separerebbe).

Ecco **una possibile riscrittura** con quello che sai oggi. Non è il codice del
tuo repository: è un esercizio di confronto.

```python
#!/usr/bin/env python3
"""Guardia NFC: verifica che i file *.xml e *.odd di una cartella siano in forma Unicode NFC.

Codici d'uscita: 0 tutto in NFC, 1 file non in NFC o illeggibili, 2 uso sbagliato.
"""
import argparse
import sys
import unicodedata
from pathlib import Path


def non_nfc(cartella: Path) -> list:
    """I file *.xml e *.odd della cartella che non sono in NFC, in ordine alfabetico."""
    file = sorted(list(cartella.glob("*.xml")) + list(cartella.glob("*.odd")))
    cattivi = []
    for f in file:
        testo = f.read_text(encoding="utf-8")
        if testo != unicodedata.normalize("NFC", testo):
            cattivi.append(f)
    return cattivi


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="guardia_nfc", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cartella", nargs="?", type=Path, default=Path("."),
                        help="la cartella da controllare (predefinita: quella corrente)")
    args = parser.parse_args(argv)

    if not args.cartella.is_dir():
        print(f"errore: {args.cartella} non è una cartella", file=sys.stderr)
        return 2
    try:
        cattivi = non_nfc(args.cartella)
    except (OSError, UnicodeDecodeError) as e:
        print(f"errore: {e}", file=sys.stderr)
        return 1
    if cattivi:
        for f in cattivi:
            print(f"::error file={f}::file non in forma Unicode NFC")
        print(f"Guardia NFC: {len(cattivi)} file non in NFC.")
        return 1
    print(f"Guardia NFC superata in {args.cartella}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
```

Confronta le due versioni blocco per blocco. Due osservazioni:

- `UnicodeDecodeError` è l'eccezione che `read_text` solleva quando i byte del
  file non sono UTF-8 valido (settimana 3). Il `try` copre una funzione intera,
  `non_nfc`, ma è una funzione di sei righe che fa solo letture: i tipi sono
  comunque precisi;
- la riscrittura è più lunga: 48 righe contro 17. In cambio ha un `--help`, un
  errore chiaro su una cartella sbagliata, un messaggio invece di un traceback,
  annotazioni per file, e una funzione `non_nfc` che si può provare da sola.
  Per uno script che gira a ogni push su un'edizione, è un buon affare.

**Prova tu** (facoltativo). Copia la riscrittura in un file nella tua cartella
di prova, crea due file `.xml` (uno con una `è` scritta normalmente, uno con la
`e` seguita dall'accento combinante `̀`, come nella settimana 3) e
lanciala, anche su una cartella che non esiste.

## 6. Ripasso della settimana

| Giorno | Idea | La riga da ricordare |
|---|---|---|
| 1 | `argparse` al posto di `sys.argv` a mano | `parser.add_argument("file", nargs="+", type=Path)` |
| 1 | lo script provabile | `def main(argv=None):` … `parse_args(argv)` … `sys.exit(main())` |
| 2 | sottocomandi | `sotto = parser.add_subparsers(dest="comando", required=True)` |
| 2 | la funzione giusta per ogni sottocomando | `conta.set_defaults(funzione=comando_conta)` e `args.funzione(args)` |
| 3 | il codice d'uscita è l'unica cosa che GitHub guarda | 0 tutto bene, 1 problemi, 2 uso sbagliato |
| 3 | i risultati su stdout, i messaggi sull'esecuzione su stderr | `print(..., file=sys.stderr)` |
| 3 | il modello «guardia» | raccogli tutto, stampa tutto, poi `return 1` |
| 3 | annotazioni attaccate al file | `::error file=PERCORSO,line=N::messaggio` |
| 4 | intercettare con precisione | `except (OSError, etree.XMLSyntaxError) as e:` |
| 4 | sollevare con un messaggio chiaro | `raise ValueError(f"{nome}: ...") from e` |
| 4 | in basso si solleva, in alto si intercetta | il `main` trasforma `ValueError` in messaggio e codice |
| 5 | uno strumento completo | `--help`, `--version`, `--quiet`, file e cartelle, testato come processo |

Lancia tutti i test della settimana:

```bash
pytest moduli/05-script-come-strumento
```

Devono essere tutti verdi. Poi commit e push.

### Verifica

1. Perché `--massimo tre` dà codice 2, mentre `dati/manca.xml` dà codice 1?
2. Con `--quiet` e nessun problema, lo strumento non stampa niente. Come fa
   GitHub a sapere che è andato tutto bene?
3. La guardia NFC originale, lanciata su una cartella che non esiste, che cosa
   risponde? Perché è pericoloso?
4. Nei test, che cosa contengono `r.returncode`, `r.stdout` e `r.stderr`?

<details>
<summary>Risposte</summary>

1. `tre` è un errore di **uso**: `argparse` non riesce a convertirlo con
   `intero_positivo` ed esce con 2 prima di cominciare. `manca.xml` è un
   argomento valido che indica un file che non si può leggere: lo strumento
   lavora, lo segnala e alla fine esce con 1.
2. Dal codice d'uscita, 0: è l'unica cosa che GitHub guarda.
3. `Guardia NFC superata in .../ (0 file XML/ODD)`, con codice 0: una spunta verde
   senza aver controllato niente, che nasconde un errore di percorso.
4. Il codice d'uscita del processo, e tutto ciò che ha scritto su stdout e su
   stderr, come stringhe.
</details>

### Diario della settimana

Oltre alla riga di oggi, scegli una delle tue guardie (per esempio una di
quelle con `sys.argv` a mano e `except Exception`) e scrivi nel diario, in tre
o quattro righe, che cosa cambieresti con quello che sai ora. È un buon punto
di partenza per la settimana 7, in cui quelle guardie si guardano dal lato di
GitHub Actions.
