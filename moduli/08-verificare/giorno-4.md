# Settimana 9 · Giorno 4 · Test di regressione

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è una *regressione* e i due modi in cui i tuoi repository la tengono sotto controllo;
- scrivere un test che confronta l'uscita di oggi con un file di riferimento salvato;
- vedere le differenze invisibili (tabulazioni, a capo finale, a capo di Windows) con `repr` e `!r`;
- quando aggiornare un riferimento, e come accorgersi di averlo cambiato per sbaglio;
- leggere `run_regression.py` del Castello: mutazioni, controlli positivi e negativi;
- scrivere una mutazione che non può fallire in silenzio.

---

## 1. Che cos'è una regressione

Una **regressione** è qualcosa che funzionava e ha smesso di funzionare dopo
una modifica. È il rischio tipico del lavoro con l'AI: le chiedi di aggiungere
una colonna al CSV, e intanto (senza dirlo) cambia l'ordine delle righe, o
toglie l'a capo finale, o «semplifica» un controllo di una guardia.

Un **test di regressione** esiste per accorgersene. I tuoi repository ne usano
già due tipi, senza chiamarli così:

1. **il confronto con un riferimento**: l'uscita di oggi deve essere identica a
   un'uscita salvata e controllata in passato. Lo fanno il vocabolario SKOS del
   Castello e `xlsx_to_csv.py --verifica`;
2. **la batteria di mutazioni**: si prendono i dati buoni, li si rompe apposta
   in tanti modi, e si controlla che le guardie respingano ogni versione rotta.
   Lo fa `run_regression.py` dell'edizione del Castello.

Oggi li vediamo entrambi.

## 2. Il confronto con un riferimento

Nel workflow
[vocab-skos.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/vocab-skos.yml)
(righe 45–52) c'è questo passo:

```yaml
      - name: Sync — il .ttl committato == rigenerazione dalla tassonomia (byte-identico)
        run: |
          python3 tools/gen_skos.py "$TAX" "$BASE" "$ALIGN" > /tmp/regen.ttl
          if ! diff -u "$TTL" /tmp/regen.ttl; then
            echo "::error::vocab/castello-anima-vocab.ttl NON allineato alla tassonomia. Rigenera: python3 tools/gen_skos.py $TAX $BASE $ALIGN > $TTL"
            exit 1
          fi
          echo "Sync OK: il vocabolario SKOS e' la rigenerazione esatta della tassonomia."
```

- si rigenera il vocabolario in un file temporaneo;
- `diff -u` lo confronta con quello salvato nel repository: se sono diversi,
  stampa le righe che cambiano ed esce con codice 1;
- in quel caso il passo stampa un `::error::` che dice anche **come rimediare**,
  ed esce con 1: X rossa.

Il file salvato nel repository è il **riferimento** (in inglese si dice spesso
*golden file*, «file d'oro»). Il confronto è **byte per byte**: basta un a capo
diverso perché fallisca. È proprio quello che vuoi: è per questo che il
Castello fissa `lxml==6.1.3`, perché un'altra versione potrebbe produrre un
file con lo stesso significato ma con byte diversi, e il controllo lo
segnalerebbe.

Lo stesso principio è in `xlsx_to_csv.py` (settimana 1): con `--verifica`
non scrive niente, rigenera i CSV in memoria e li confronta con quelli salvati.

## 3. Lo stesso confronto in pytest

In un test pytest il confronto con un riferimento è sorprendentemente semplice.
Nella cartella di prova crea una sottocartella `dati` e dentro il file
`elenco_atteso.txt`, con due righe; fra sigla e descrizione c'è **un carattere
di tabulazione** (il tasto Tab), e il file finisce con un a capo:

```
T1	Palermo, BCP, 2 Qq E 29
T2	copia del 1720
```

> **Attenzione all'editor.** Alcuni editor trasformano il Tab in spazi mentre
> scrivi. In VS Code, in basso a destra, deve esserci «Tab Size», non
> «Spaces». Se hai dubbi, scrivi il file da Python:
> `Path("dati/elenco_atteso.txt").write_text("T1\tPalermo, BCP, 2 Qq E 29\nT2\tcopia del 1720\n", encoding="utf-8")`.

Poi `elenco.py`, con un errore che l'AI fa spesso (due spazi invece della
tabulazione: a schermo si somigliano):

```python
def elenco_testimoni(sigle):
    """Una riga per testimone, in ordine di sigla: sigla, tabulazione, descrizione, a capo."""
    return "".join(f"{s}  {sigle[s]}\n" for s in sorted(sigle))
```

E `test_elenco.py`:

```python
from pathlib import Path

from elenco import elenco_testimoni

DATI = Path(__file__).parent / "dati"
SIGLE = {"T2": "copia del 1720", "T1": "Palermo, BCP, 2 Qq E 29"}


def test_elenco_come_il_riferimento():
    atteso = (DATI / "elenco_atteso.txt").read_text(encoding="utf-8")
    assert elenco_testimoni(SIGLE) == atteso
```

`Path(__file__).parent / "dati"` è il modo sicuro di trovare la cartella dei
dati: parte dal file di test stesso, non dalla cartella da cui lanci pytest
(è lo stesso trucco di `RADICE` in `xlsx_to_csv.py`).

```bash
pytest test_elenco.py
```

```
>       assert elenco_testimoni(SIGLE) == atteso
E       AssertionError: assert 'T1  Palermo,...ia del 1720\n' == 'T1\tPalermo,...ia del 1720\n'
E         
E         - T1	Palermo, BCP, 2 Qq E 29
E         ?   ^
E         + T1  Palermo, BCP, 2 Qq E 29
E         ?   ^^
E         - T2	copia del 1720
E         ?   ^
E         + T2  copia del 1720
E         ?   ^^
```

pytest mostra le righe diverse (`-` attesa, `+` ottenuta) e, nelle righe con
`?`, indica con `^` dove cambiano. Nella prima riga del messaggio usa la forma
con `\t`, che rende visibile la tabulazione.

Correggi la funzione (`\t` al posto dei due spazi) e il test torna verde.

## 4. Le differenze invisibili

Il caso precedente era facile. Ora cambia la funzione così, come farebbe un
programma scritto pensando a Windows:

```python
    return "".join(f"{s}\t{sigle[s]}\r\n" for s in sorted(sigle))
```

```
E       AssertionError: assert 'T1\tPalermo,... del 1720\r\n' == 'T1\tPalermo,...ia del 1720\n'
E         
E         - T1	Palermo, BCP, 2 Qq E 29
E         + T1	Palermo, BCP, 2 Qq E 29
E         ?   	                       +
```

Le due righe sembrano identiche. La differenza è un `\r` alla fine: è l'a capo
di Windows, che è fatto di due caratteri (`\r\n`) invece di uno (`\n`). La
riga con `?` lo segnala con un `+` in fondo, ma è facile non vederlo.

Lo strumento per vedere l'invisibile è `repr`, che hai incontrato nelle
settimane scorse: mostra una stringa come la scriveresti in Python, con le
virgolette e con i caratteri speciali in forma leggibile.

```python
>>> a = "T1\tPalermo"
>>> b = "T1  Palermo"
>>> print(a, "|", b)
T1	Palermo | T1  Palermo
>>> print(repr(a), repr(b))
'T1\tPalermo' 'T1  Palermo'
>>> repr("riga\r\n")
"'riga\\r\\n'"
```

(L'ultima riga mostra il `repr` di un `repr`: nell'interprete i backslash
appaiono raddoppiati. Con `print(repr("riga\r\n"))` vedresti `'riga\r\n'`.)

Nelle f-string c'è una scorciatoia: `!r` dopo il nome chiede il `repr` invece
del valore normale:

```python
>>> print(f"atteso {a!r} | ottenuto {b!r}")
atteso 'T1\tPalermo' | ottenuto 'T1  Palermo'
```

Con `repr` si costruisce un messaggio di errore che non lascia dubbi: è il
secondo esercizio di oggi, la funzione `differenze`, che userai come messaggio
dell'`assert` del terzo:

```python
    assert ottenuto == atteso, differenze(atteso, ottenuto)
```

> **Una trappola nella lettura.** `read_text` (e `open` in modalità testo)
> **trasforma** gli a capo di Windows in `\n` mentre legge. È comodo (un file
> di riferimento salvato su Windows si legge uguale su Mac), ma vuol dire che
> leggendo con `read_text` non vedrai mai un `\r\n` *nel file*. Se ti serve il
> confronto davvero byte per byte, leggi con `read_bytes()` e confronta con
> `ottenuto.encode("utf-8")`. Lo stesso vale in scrittura: su Windows
> `write_text` trasforma `\n` in `\r\n`, a meno di passare `newline=""`.

## 5. Quando aggiornare il riferimento

Un test con riferimento fallisce in due situazioni molto diverse:

1. **hai rotto qualcosa**: l'uscita è cambiata senza che tu lo volessi. Il test
   ha fatto il suo lavoro: correggi il codice, *non* il riferimento;
2. **hai cambiato l'uscita apposta**: hai aggiunto una colonna, una nuova sigla,
   un concetto alla tassonomia. Allora il riferimento è vecchio e va
   rigenerato.

La regola: **il riferimento si aggiorna solo dopo aver letto la differenza, e
solo se ogni riga diversa è una differenza voluta.** In pratica:

1. rigenera il riferimento (nel Castello: il comando che l'`::error::` stesso
   ti suggerisce);
2. `git diff` sul file di riferimento: leggi *tutte* le righe con `-` e `+`.
   Ognuna deve corrispondere a qualcosa che hai deciso;
3. fai il commit del riferimento **insieme** alla modifica del codice, e scrivi
   nel messaggio perché l'uscita cambia («gen_skos: aggiunge skos:altLabel ai
   concetti»).

Molti progetti aggiungono ai test un interruttore per rigenerare i riferimenti
invece di confrontarli, con una variabile d'ambiente come `CORSO_SOLUZIONI`:

```python
import os

def test_elenco_come_il_riferimento():
    riferimento = DATI / "elenco_atteso.txt"
    ottenuto = elenco_testimoni(SIGLE)
    if os.environ.get("AGGIORNA_RIFERIMENTI"):
        riferimento.write_text(ottenuto, encoding="utf-8", newline="")
    assert ottenuto == riferimento.read_text(encoding="utf-8")
```

```bash
AGGIORNA_RIFERIMENTI=1 pytest test_elenco.py
```

(Su Windows, in PowerShell: `$env:AGGIORNA_RIFERIMENTI=1; pytest test_elenco.py`,
e poi `Remove-Item Env:AGGIORNA_RIFERIMENTI` per spegnerlo.)

### Come ci si accorge di un aggiornamento sbagliato

Il pericolo vero è il contrario: aggiornare il riferimento **per sbaglio**, per
esempio lanciando i test con l'interruttore acceso, o lasciando che l'AI
«sistemi i test che falliscono» rigenerando i file attesi. Da quel momento il
test conferma l'errore invece di segnalarlo.

Le difese:

- **`git status` prima di ogni commit.** Un file in `dati/` o un riferimento
  modificato deve saltarti all'occhio. Se non sai perché è cambiato, non fare
  il commit: `git restore dati/elenco_atteso.txt` lo riporta com'era
  all'ultimo commit;
- **un commit, un motivo.** Se un commit cambia il codice *e* il riferimento,
  il messaggio deve spiegare perché l'uscita cambia. Se non lo spiega, chi
  rilegge (anche tu fra sei mesi) ha il diritto di sospettare;
- **quando chiedi all'AI di correggere un test rosso**, dille esplicitamente di
  non toccare i file di riferimento, e controlla con `git status` che non l'abbia
  fatto.

Nei test di questo modulo c'è anche un controllo automatico: `test_g4_elenco_giusta`
verifica, prima di tutto, che `dati/elenco_atteso.txt` sia ancora quello
originale, e se l'hai modificato te lo dice.

## 6. La batteria di mutazioni del Castello

Il secondo tipo di regressione risponde a una domanda diversa. La CI dimostra
che i dati buoni passano le guardie. Ma le guardie respingono davvero i dati
cattivi? Se qualcuno «semplifica» `guardia_apparato.py` e la rende cieca, i
dati buoni continuano a passare, e nessuno se ne accorge.

Apri
[run_regression.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/Micro-commits/MC-1/tests/run_regression.py).
La docstring (righe 5–9) dice tutto:

```
La CI dimostra che i dati BUONI passano. Questa suite dimostra il complemento,
necessario per un'edizione affidabile: che gli input SBAGLIATI vengano RESPINTI
da schema e guardie. Ogni test parte dai dati reali, applica UNA mutazione
errata a runtime (i dati di release non vengono toccati) e verifica che il
validatore competente FALLISCA (exit != 0). Include controlli positivi.
```

È lo stesso principio degli esercizi di questa settimana, rovesciato: lì le
versioni sbagliate erano del *codice* e i tuoi test dovevano bocciarle; qui le
versioni sbagliate sono dei *dati* e le guardie devono bocciarle.

Righe 30–36, il registro dei risultati e il lanciatore:

```python
results = []
def record(name, rejected):
    results.append((name, bool(rejected)))

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode
```

Righe 38–48, la funzione che lancia una guardia su un albero modificato:

```python
def guardia(script, tree):
    """Serializza l'albero <text> in una tmpdir (con l'header per l'XInclude),
    esegue la guardia, ritorna il return code."""
    d = tempfile.mkdtemp()
    try:
        shutil.copy(HEADER, os.path.join(d, "TEI-Header.xml"))
        p = os.path.join(d, "castello-anima-text.xml")
        tree.write(p, encoding="utf-8", xml_declaration=True)
        return run(["python3", os.path.join(GUARD, script), p])
    finally:
        shutil.rmtree(d, ignore_errors=True)
```

- `tempfile.mkdtemp()` crea una cartella temporanea: è il `tmp_path` di chi non
  usa pytest. Il `finally` la cancella comunque vada;
- l'albero modificato viene scritto lì, **mai** sopra i dati veri;
- la guardia è lanciata come programma separato, e conta solo il codice d'uscita
  (la strada del paragrafo 6 di ieri).

Righe 70–72, i **controlli positivi**:

```python
record("[+] guardia_apparato accetta il testo valido",  guardia("guardia_apparato.py",  text_tree()) == 0)
record("[+] guardia_puntatori accetta il testo valido", guardia("guardia_puntatori.py", text_tree()) == 0)
record("[+] jing accetta il documento risolto valido",  jing(resolved_tree()) == 0)
```

E righe 86–89, una **mutazione** con il suo controllo negativo:

```python
# 3) <corr> senza @resp
t = text_tree(); r = t.getroot()
c = r.find(".//" + q("corr") + "[@resp]"); del c.attrib["resp"]
record("[apparato] corr senza @resp viene respinto", guardia("guardia_apparato.py", t) != 0)
```

- si rilegge il testo vero (`text_tree()`), così ogni mutazione parte da dati
  puliti: è l'indipendenza fra test di martedì;
- `find` con `[@resp]` cerca il primo `<corr>` che *ha* l'attributo `resp`;
- `del c.attrib["resp"]` lo toglie. `del` è l'istruzione di Python che cancella
  una voce da un dizionario, e `attrib` si comporta come un dizionario;
- la guardia deve uscire con un codice diverso da 0.

Infine righe 124–128: stampa `OK` o `FAIL` per ogni caso ed esce con 1 se
qualcosa non va. E nel workflow
[validate.yml](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/validate.yml)
(righe 68–76) un passo lancia questa suite per ogni micro-commit.

### Perché servono i controlli positivi

Il controllo negativo è `!= 0`: «la guardia è uscita con un errore». Ma una
guardia esce con un errore anche quando **si rompe**: un file che non trova, un
import che manca, un errore di battitura. Se domani `HEADER` puntasse a un file
inesistente, *tutte* le guardie fallirebbero, e *tutti* i controlli negativi
risulterebbero «OK: respinto». La suite sarebbe verde mentre non controlla
niente.

I tre controlli positivi impediscono proprio questo: se la guardia si rompe,
rifiuta anche il testo valido, il controllo positivo diventa `FAIL` e la suite
è rossa. **Un test negativo da solo non basta: va sempre accoppiato a un
controllo positivo sullo stesso strumento.** È la stessa ragione per cui i test
di questa settimana lanciano il tuo `verifica_...` *prima* contro la versione
giusta.

> **Per i curiosi.** Un controllo negativo ancora più preciso guarderebbe anche
> il *messaggio* della guardia (per esempio che l'uscita contenga «resp»), come
> fa `pytest.raises(..., match=...)`: così si sa che la guardia ha respinto il
> documento per il motivo giusto.

### La mutazione che non muta

C'è un'altra trappola, più sottile. Nella riga 88, se nel testo non ci fosse
nessun `<corr>` con `@resp`, `find` restituirebbe `None`, e `del c.attrib[...]`
si fermerebbe con un errore poco chiaro:

```
AttributeError: 'NoneType' object has no attribute 'attrib'
```

E se la mutazione fosse scritta con `set` su un elemento che ha già quel valore,
non cambierebbe niente: il documento «rotto» sarebbe identico al buono. Per
questo una funzione di mutazione deve **rifiutarsi di lavorare a vuoto**:
se non trova niente da cambiare, deve dirlo con un errore chiaro. È il primo
esercizio di oggi.

### In pytest

Se un giorno vorrai riscrivere la suite in pytest, la forma è questa (schema,
con una guardia immaginaria `guardia_resp` che restituisce la lista delle
violazioni):

```python
@pytest.mark.parametrize("tag, attributo", [("corr", "resp"), ("rdg", "wit")])
def test_la_guardia_respinge(tag, attributo):
    rotto = togli_attributo(DOC_BUONO, tag, attributo)
    assert guardia_resp(rotto) != []


def test_la_guardia_accetta_il_buono():
    assert guardia_resp(DOC_BUONO) == []
```

Un test per mutazione, ciascuno con il suo nome nell'elenco di pytest, più il
controllo positivo.

## 7. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`.

### Esercizio 1 · `togli_attributo`

Una mutazione sicura: toglie l'attributo dal primo elemento TEI che ce l'ha, e
dà `ValueError` se non ne trova nessuno. Ti servono: `etree.fromstring`,
`radice.iter(nome_completo)` (settimana 5), `el.get(...)`, `del el.attrib[...]`
e `etree.tostring(radice, encoding="unicode")`, che restituisce una stringa
invece di bytes.

<details>
<summary>Suggerimento 1</summary>

Il nome completo dell'elemento si scrive con la f-string di ieri:
`f"{{{TEI}}}{tag}"`. Dentro il ciclo, appena trovi un elemento con
l'attributo, toglilo e **restituisci subito**: così si cambia solo il primo. Se
il ciclo finisce senza `return`, vuol dire che non c'era niente da togliere:
lì va il `raise`.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    radice = etree.fromstring(testo_xml)
    for el in radice.iter(f"{{{TEI}}}{tag}"):
        if el.get(attributo) is not None:
            del el.attrib[attributo]
            return etree.tostring(radice, encoding="unicode")
    raise ValueError(f"nessun <{tag}> con @{attributo}: la mutazione non cambierebbe nulla")
```
</details>

### Esercizio 2 · `differenze`

Confronta due testi riga per riga e restituisce una lista di frasi leggibili.
Leggi la docstring con attenzione: il formato di ogni frase è dato con la
f-string esatta, e c'è un caso speciale per le differenze invisibili.

```python
>>> for riga in differenze("T1\tPalermo\nT2\tcopia\n", "T1  Palermo\nT2\tcopia\n"):
...     print(riga)
...
riga 1: atteso 'T1\tPalermo' | ottenuto 'T1  Palermo'
>>> differenze("a\n", "a\nb\n")
["riga 2: atteso None | ottenuto 'b'"]
>>> differenze("T1\tPalermo\n", "T1\tPalermo\r\n")
['differenza invisibile: a capo finale o a capo di Windows']
```

<details>
<summary>Suggerimento 1</summary>

`splitlines()` spezza entrambi i testi in righe (e tratta `\n` e `\r\n` allo
stesso modo: per questo l'a capo di Windows sfugge al confronto riga per riga e
serve il caso speciale). Scorri con `range(max(len(righe_a), len(righe_o)))`;
per ogni indice prendi la riga se c'è, altrimenti `None`:
`righe_a[i] if i < len(righe_a) else None`. Il numero di riga per le persone è
`i + 1`.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    righe_a = atteso.splitlines()
    righe_o = ottenuto.splitlines()
    trovate = []
    for i in range(max(len(righe_a), len(righe_o))):
        a = righe_a[i] if i < len(righe_a) else None
        b = righe_o[i] if i < len(righe_o) else None
        if a != b:
            trovate.append(f"riga {i + 1}: atteso {a!r} | ottenuto {b!r}")
    if not trovate and atteso != ottenuto:
        trovate.append("differenza invisibile: a capo finale o a capo di Windows")
    return trovate
```
</details>

### Esercizio 3 · `verifica_elenco`

Un test di regressione vero. La funzione da controllare genera l'elenco dei
testimoni; il riferimento è già salvato in `moduli/08-verificare/dati/elenco_atteso.txt`
ed è stato generato da `SIGLE_PROVA` (in cima a `esercizi.py`) con la versione
giusta. In `esercizi.py` c'è già la costante `DATI`, che punta a quella cartella.
Le versioni sbagliate sono quattro: tre le vedi a occhio nudo nel messaggio,
una no.

<details>
<summary>Suggerimento 1</summary>

Leggi il riferimento con `read_text(encoding="utf-8")`, chiama `f(SIGLE_PROVA)`
e confronta con un `assert` il cui messaggio è `differenze(atteso, ottenuto)`.
Poi aggiungi il caso del dizionario vuoto, che la docstring promette.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    atteso = (DATI / "elenco_atteso.txt").read_text(encoding="utf-8")
    ottenuto = f(SIGLE_PROVA)
    assert ottenuto == atteso, differenze(atteso, ottenuto)
    assert f({}) == ""
```
</details>

```bash
pytest moduli/08-verificare -k g4
```

**Non modificare `dati/elenco_atteso.txt`**: è il riferimento. Se lo cambi per
sbaglio, `git restore moduli/08-verificare/dati/elenco_atteso.txt` lo
ripristina.

## 8. Verifica e diario

1. Il test di riferimento dell'elenco fallisce dopo che l'AI ha «migliorato» il generatore. Che cosa fai prima di decidere se aggiornare il riferimento?
2. Perché `differenze` usa `!r` invece di inserire le righe così come sono?
3. In `run_regression.py`, a che cosa servono i tre controlli positivi, visto che si vuole controllare che le guardie *respingano*?
4. Perché `togli_attributo` dà `ValueError` invece di restituire il documento invariato?

<details>
<summary>Risposte</summary>

1. Leggi la differenza (`git diff` o il messaggio del test) riga per riga: aggiorni il riferimento solo se ogni differenza è voluta, e lo fai nello stesso commit della modifica, spiegando perché.
2. Perché `repr` rende visibili tabulazioni, `\r` e spazi alla fine: due righe che a schermo sembrano uguali mostrano la differenza.
3. Una guardia rotta (file mancante, errore di import) esce con errore su qualunque documento: senza i controlli positivi, i controlli negativi risulterebbero tutti «respinto» e la suite sarebbe verde senza controllare niente.
4. Perché un documento «rotto» identico a quello buono farebbe passare per buona una guardia cieca, o fallire un test per il motivo sbagliato: meglio un errore chiaro subito.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 9 · G4».
