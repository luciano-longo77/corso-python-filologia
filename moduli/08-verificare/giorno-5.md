# Settimana 9 · Giorno 5 · Rivedere il codice scritto dall'AI

**Tempo:** circa un'ora: 30 minuti di lettura guidata, 25 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- usare una lista di controllo in sette punti prima di accettare una funzione scritta dall'AI;
- confrontare quello che il codice fa davvero con quello che la docstring promette;
- trovare i casi limite che contano nel tuo lavoro: vuoto, `None`, NFD, namespace assente, file o cartella mancanti;
- riconoscere un test che conferma il codice invece di controllarlo;
- usare `ruff` sapendo che cosa vede e che cosa non vede;
- applicare tutto a una proposta dell'AI e a una delle tue guardie vere.

Oggi si legge più di quanto si scriva, come il venerdì della settimana 1. Ma
questa volta leggi con uno scopo: decidere se un codice merita fiducia.

---

## 1. Il problema: il codice plausibile

Il codice scritto dall'AI ha una caratteristica pericolosa: **è sempre
plausibile.** I nomi sono sensati, la docstring è ben scritta, lo stile è
pulito. Gli errori non sono quelli di un principiante (una parentesi che
manca, un rientro sbagliato: quelli li trova Python da solo), ma quelli di chi
ha capito *quasi* il problema: una promessa della docstring dimenticata, un
caso limite non previsto, un namespace che manca.

La docstring, in particolare, descrive spesso quello che il codice *dovrebbe*
fare, non quello che fa. L'AI scrive prima l'intenzione e poi il codice, e i
due non sempre coincidono. Da filologo conosci il fenomeno: la rubrica promette
un contenuto che il capitolo non mantiene.

## 2. La lista di controllo

Copiala dove ti è comoda (per esempio in un file `REVISIONE.md` nei tuoi
repository). Sette domande, in quest'ordine:

1. **Che cosa promette la docstring?** Riscrivila come elenco di promesse, una
   per riga. Se la docstring manca, scrivila tu *prima* di leggere il codice,
   partendo da ciò che avevi chiesto.
2. **Il codice mantiene ogni promessa?** Per ogni riga dell'elenco, trova le
   righe di codice che la realizzano. Una promessa senza codice è un errore.
   Anche il contrario è un segnale: codice che fa cose non promesse
   (ordinare, togliere doppioni, «ripulire»).
3. **I casi limite.** Prova la funzione nell'interprete, o meglio in un test,
   con:
   - il **vuoto**: `""`, `[]`, `{}`, un file vuoto, una cartella vuota;
   - il **niente**: `None` (un attributo che manca: `el.get(...)` restituisce `None`);
   - l'**Unicode**: lo stesso testo in **NFD** (e una tabulazione, un a capo, due spazi);
   - il **namespace**: un documento TEI vero, con `xmlns`, e uno senza;
   - il **mancante**: un file o una cartella che non esistono.
4. **Che cosa succede quando va male?** Un errore chiaro e preciso
   (`ValueError` con un messaggio, codice d'uscita 1 o 2) va bene. Il
   silenzio no: una funzione che restituisce `[]` invece di fermarsi, una
   guardia verde che non ha controllato niente.
5. **Test prima di accettare.** Scrivi (o fai scrivere, ma leggi) un test per
   ogni promessa e per ogni caso limite del punto 3. Poi **rompi** apposta il
   codice (commenta una riga, cambia un `>=` in `>`) e controlla che il test
   diventi rosso. Un test che non hai mai visto rosso non sai se funziona.
6. **`ruff check`.** Trova import inutili, confronti sospetti, nomi non
   definiti. Leggi ogni segnalazione *prima* di usare `--fix`.
7. **`git diff` e tutti i test.** Rileggi la modifica intera: nessun file
   toccato per caso (un riferimento in `dati/`, un file di configurazione).
   Poi lancia **tutti** i test, non solo quelli nuovi: è lì che si vedono le
   regressioni.

Il punto 5 è il centro della settimana: è quello che hai fatto in ogni
esercizio, con le versioni sbagliate di `bersagli.py` al posto delle tue
rotture fatte a mano.

## 3. Primo esempio: una proposta dell'AI

Hai chiesto all'AI: «scrivimi una funzione che prepari un lemma per il
confronto: deve funzionare anche con `None`, con spazi strani, maiuscole e
Unicode». Ecco la risposta. Copiala in `~/prove-pytest/proposta.py`:

```python
import re
import unicodedata


def normalizza_lemma(s):
    """Normalizza un lemma: gestisce None, spazi, maiuscole e Unicode."""
    if s == None:
        return ""
    return s.strip().lower()
```

Sembra a posto. Applichiamo la lista.

**Punti 1 e 2: promesse e codice.**

| Promessa | Codice che la mantiene |
|---|---|
| gestisce `None` | `if s == None: return ""` (sì, anche se scritto male) |
| gestisce gli spazi | `strip()`: solo quelli **ai bordi** |
| gestisce le maiuscole | `lower()` |
| gestisce l'Unicode | **nessuna riga** |

La quarta promessa non ha codice. E «gestisce gli spazi» è vago: la docstring
dell'AI è scritta in modo da non poter essere smentita. Una buona docstring
dice *che cosa* succede agli spazi.

**Punto 3: i casi limite.** Dalla cartella `~/prove-pytest`:

```python
>>> from proposta import normalizza_lemma
>>> normalizza_lemma("  Carità\t del  Prossimo ")
'carità\t del  prossimo'
>>> import unicodedata
>>> nfd = unicodedata.normalize("NFD", "Carità")
>>> normalizza_lemma(nfd) == unicodedata.normalize("NFC", "carità")
False
>>> len(normalizza_lemma(nfd))
7
```

La tabulazione e il doppio spazio interni restano: «carità del prossimo»
scritto in due modi non risulta uguale. E un lemma in NFD resta in NFD: sette
code point invece di sei. Se questi lemmi vengono da due trascrizioni diverse,
il confronto fallisce senza nessun errore. È il genere di errore che in
un'edizione produce un apparato con varianti fantasma.

**Punto 6: ruff.** Con le regole del corso:

```bash
ruff check --select E,F,W,I,B,UP --output-format concise proposta.py
```

```
proposta.py:1:8: F401 [*] `re` imported but unused
proposta.py:2:8: F401 [*] `unicodedata` imported but unused
proposta.py:7:13: E711 Comparison to `None` should be `cond is None`
Found 3 errors.
[*] 2 fixable with the `--fix` option (1 hidden fix can be enabled with the `--unsafe-fixes` option).
```

(`--select` sceglie le famiglie di regole: sono quelle del `pyproject.toml` del
corso. Dentro una cartella con il suo `pyproject.toml` basta `ruff check`.)

Leggi la seconda riga con occhi da filologo: `unicodedata` è importato **e non
usato**. È una traccia dell'intenzione: l'AI «sapeva» che serviva la
normalizzazione Unicode, ha scritto l'import, e poi non ha scritto la riga che
la fa. La segnalazione di ruff è l'indizio dell'errore più grave.

Ed ecco perché il punto 6 dice «prima di usare `--fix`»: `ruff check --fix`
toglierebbe i due import inutili, e con loro l'unico indizio. Il codice
diventerebbe più pulito *e* più difficile da correggere.

`E711` invece è un consiglio di stile: `s == None` funziona quasi sempre, ma
la forma giusta è `s is None` (settimana 1).

**Punto 5: il test.** È l'esercizio di oggi: scrivi `verifica_normalizza_lemma`,
controlla che bocci la proposta dell'AI, poi scrivi tu la versione giusta e
controlla che passi lo stesso test.

## 4. Secondo esempio: il test che conferma

Altra richiesta all'AI: «una funzione che restituisca le sigle dei testimoni
dichiarati nel documento, *con un test*». Risposta, in due file:

```python
# testimoni.py
from lxml import etree


def sigle_testimoni(testo_xml):
    """Restituisce le sigle (xml:id) dei testimoni dichiarati nel documento."""
    radice = etree.fromstring(testo_xml)
    return [w.get("{http://www.w3.org/XML/1998/namespace}id") for w in radice.iter("witness")]
```

```python
# test_testimoni.py
from testimoni import sigle_testimoni


def test_sigle_testimoni():
    xml = '<listWit><witness xml:id="T1"/><witness xml:id="T2"/></listWit>'
    assert sigle_testimoni(xml) == ["T1", "T2"]
```

Il test passa. `ruff check` dice `All checks passed!`. Tutto verde.

Ora prova la funzione su un documento TEI vero, con il suo namespace:

```python
>>> from testimoni import sigle_testimoni
>>> vero = ('<TEI xmlns="http://www.tei-c.org/ns/1.0"><teiHeader><listWit>'
...         '<witness xml:id="T1"/><witness xml:id="T2"/></listWit></teiHeader></TEI>')
>>> sigle_testimoni(vero)
[]
```

Nessun testimone. `radice.iter("witness")` cerca elementi `witness` **senza
namespace**; in un TEI vero si chiamano `{http://www.tei-c.org/ns/1.0}witness`
(settimana 5). E il test non se n'è accorto perché il suo XML è **senza
namespace**: il dato sintetico non somiglia a quello vero nel punto che conta
(è la regola di mercoledì).

Questo è il caso più insidioso: **un test scritto insieme al codice, dallo
stesso autore, con le stesse idee sbagliate.** Il test non controlla il codice,
lo conferma. Succede con l'AI come con le persone: chi ha dimenticato il
namespace nel codice lo dimentica anche nel test.

Le difese:

- i dati dei test devono venire **dal tuo mondo**: un frammento vero del tuo
  TEI, con il namespace, l'`xml:id`, gli accenti, non un XML di fantasia;
- fai il punto 5: rompi il codice e guarda se il test se ne accorge. Qui
  bastava chiedersi «e se il namespace ci fosse?»;
- nota anche che `ruff` non può vedere questo errore: controlla la *forma* del
  codice, non il suo *significato*. Il codice è perfettamente valido; fa
  soltanto la cosa sbagliata.

Nel secondo esercizio di oggi scrivi il test giusto per questa funzione; tra
le versioni sbagliate da bocciare c'è proprio questa.

## 5. Terzo esempio: una tua guardia

La lista non serve solo per il codice nuovo. Applichiamola a
[guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py),
17 righe che conosci dalla settimana 1:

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

**Punti 1 e 2.** Promesse: tutti gli `*.xml` e `*.odd`; della cartella
indicata (quindi non delle sottocartelle: `glob` con `*.xml` non scende); in
NFC; la cartella corrente se non se ne indica una. Il codice le mantiene tutte.

**Punto 3, il mancante.** Che cosa succede con una cartella che non esiste?
`glob` su una cartella inesistente non dà errore: restituisce una lista vuota.
Provato davvero:

```bash
python3 .github/workflows/guardia_nfc.py Micro-commits/MC-9/dati
```

```
Guardia NFC superata in Micro-commits/MC-9/dati/ (0 file XML/ODD)
```

Codice d'uscita 0: **spunta verde**. Un errore di battitura nel percorso, in
un workflow, renderebbe la guardia cieca senza che nessuno se ne accorga.

**Punto 4.** È il silenzio del punto 4. Il messaggio contiene l'indizio
(«0 file»), ma GitHub Actions guarda solo il codice d'uscita.

Per essere giusti: oggi, nel workflow
[validate.yml](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/validate.yml)
(riga 46), la guardia riceve `"$DIR"`, ricavato con `dirname` da un file che
esiste: il caso non si presenta. Ma la sicurezza sta nel workflow, non nella
guardia: chi la riusa altrove (e il workflow stesso la riusa, alle righe 83–85)
deve saperlo. **Una guardia deve essere sicura da sola.**

Altri dettagli che la lista fa emergere, meno gravi:

- `open(f, ...).read()` senza `with`: il file si chiude quando Python ci
  pensa, non subito. Con molti file può contare;
- tutto è al livello del file, senza funzioni: si può provare solo come
  programma separato (il paragrafo 6 di mercoledì);
- `import sys, glob, os, unicodedata` su una riga: ruff, con le regole del
  corso, lo segnala (`E401`).

**Punto 5: il test prima della correzione.** Prima di correggere, scrivi il
test che fallisce. Nella cartella di prova di mercoledì, accanto ai due test di
`guardia_nfc.py`, aggiungi:

```python
def test_cartella_mancante(tmp_path):
    r = lancia(tmp_path / "non-esiste")
    assert r.returncode == 2
```

Con la guardia attuale è rosso (esce con 0). Ora la correzione, nella forma
consigliata mercoledì (la regola in una funzione, il `main` separato):

```python
#!/usr/bin/env python3
"""Guardia NFC: verifica che i file *.xml e *.odd della cartella indicata siano in NFC.
Uso: python3 guardia_nfc.py [DIR]   (default: cartella corrente)"""
import sys
import unicodedata
from pathlib import Path


def file_non_nfc(cartella):
    """I nomi dei file .xml e .odd di `cartella` che non sono in NFC, in ordine."""
    nomi = []
    for p in sorted(Path(cartella).iterdir()):
        if p.is_file() and p.suffix in (".xml", ".odd"):
            s = p.read_text(encoding="utf-8")
            if s != unicodedata.normalize("NFC", s):
                nomi.append(p.name)
    return nomi


def main(argv):
    d = Path(argv[0] if argv else ".")
    if not d.is_dir():
        print(f"::error::Guardia NFC: la cartella {d} non esiste")
        return 2
    bad = file_non_nfc(d)
    if bad:
        print("::error::File non in forma Unicode NFC:")
        for nome in bad:
            print("  -", d / nome)
        return 1
    print(f"Guardia NFC superata in {d}/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

Con questa versione i tre test sono verdi, e `file_non_nfc` è esattamente la
funzione di cui hai scritto il test mercoledì (`verifica_guardia_nfc`). Il
codice d'uscita 2 segue la convenzione della settimana 6: «usata male».

Resta una domanda che la lista non risolve per te: **una cartella che esiste ma
non contiene nessun XML** deve passare? Per una guardia lanciata su una
cartella di dati, probabilmente no. È una decisione da editore, non da
programmatore: la lista serve a fartela vedere.

> **Questa è una proposta, non una modifica.** Non cambiare il file nel
> repository del Castello oggi. Se vuoi adottarla, fallo come una modifica
> vera: un ramo, la guardia nuova *e* i suoi test nello stesso commit, la CI
> verde, e un messaggio che spieghi il perché.

## 6. Come chiedere i test all'AI

Puoi far scrivere i test all'AI: è anzi uno degli usi migliori. Ma con tre
accorgimenti, che vengono dagli esempi di oggi:

1. **Chiedi i test in una richiesta separata**, dandole solo la docstring (non
   il codice): «scrivi i test pytest per una funzione che fa questo...». Così
   i test nascono dalle promesse, non dal codice da controllare;
2. **dalle dati veri**: incolla un frammento del tuo TEI, con il namespace, e
   chiedi di usarlo;
3. **controlla che i test possano fallire**: rompi il codice a mano (una riga
   commentata, un `>=` cambiato) e lancia i test. Se restano verdi, non
   controllano quella riga.

E quando l'AI ti propone di «sistemare» un test rosso, chiediti sempre per
prima cosa: è sbagliato il test, o è sbagliato il codice? Un test rosso è
un'informazione, non un fastidio.

## 7. Ripasso della settimana

| Giorno | Strumento | Domanda a cui risponde |
|---|---|---|
| 1 | `assert`, pytest, `-k`, `-x`, `parametrize` | questa funzione fa ciò che dico, su questi casi? |
| 2 | fixture, `tmp_path`, `conftest.py`, `pytest.raises` | e su un file? e quando deve fallire, fallisce? |
| 3 | dati sintetici, XML minimo buono e rotto | la guardia vede davvero ciò che dice di vedere? |
| 4 | riferimento salvato, mutazioni, controlli positivi | qualcosa che funzionava ha smesso di funzionare? |
| 5 | lista di controllo, ruff, test prima di accettare | posso fidarmi di questo codice? |

E un principio che li lega: **un test vale qualcosa solo se l'hai visto
fallire.** Per questo gli esercizi della settimana non chiedevano solo test
verdi, ma test capaci di diventare rossi.

## 8. Gli esercizi di oggi

Sezione `G5` di `esercizi.py`.

### Esercizio 1 · `verifica_sigle_testimoni`

Il test per la funzione del paragrafo 4, fatto bene. Leggi la docstring: le
promesse sono quattro (namespace TEI, `xml:id`, ordine del documento, il caso
senza testimoni), più una quinta nascosta nella frase sul `<witness>` senza
`xml:id`. Le versioni sbagliate sono quattro, e la prima è la proposta dell'AI.

<details>
<summary>Suggerimento 1</summary>

Un solo documento può mettere alla prova quasi tutto: il namespace TEI vero,
due `<witness>` con `xml:id` **non in ordine alfabetico** (prima `T2`, poi
`T1`) e un terzo senza `xml:id`. Poi un secondo documento senza nessun
`<witness>` (con `tei_minimo` fai presto), per cui il risultato deve essere
`[]`, non `None`.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    doc = (f'<TEI xmlns="{TEI}"><teiHeader><listWit>'
           '<witness xml:id="T2">copia del 1720</witness>'
           '<witness xml:id="T1">Palermo, BCP, 2 Qq E 29</witness>'
           '<witness>senza sigla</witness>'
           '</listWit></teiHeader></TEI>')
    assert f(doc) == ["T2", "T1"]
    assert f(tei_minimo("<p>nessun testimone</p>")) == []
```

Solo la prima delle quattro stringhe è una f-string (contiene `{TEI}`); le
altre sono stringhe normali, unite alla prima perché scritte una dopo l'altra
dentro le parentesi.
</details>

### Esercizio 2 · `normalizza_lemma`

Questa volta scrivi tu la funzione, a partire dalla docstring, che è quella
che l'AI avrebbe dovuto scrivere: precisa su che cosa succede agli spazi e
all'Unicode. Sono tre righe.

<details>
<summary>Suggerimento 1</summary>

`s.split()` senza argomenti spezza su qualsiasi sequenza di spazi, tabulazioni
e a capo, e ignora quelli ai bordi:

```python
>>> "  Carità\t del  Prossimo ".split()
['Carità', 'del', 'Prossimo']
>>> " ".join(["Carità", "del", "Prossimo"])
'Carità del Prossimo'
```

Così `" ".join(s.split())` fa in un colpo solo il lavoro degli spazi. Poi
`lower()`, poi `unicodedata.normalize("NFC", ...)`. Prima di tutto, il caso
`None`.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    if s is None:
        return ""
    return unicodedata.normalize("NFC", " ".join(s.split()).lower())
```
</details>

### Esercizio 3 · `verifica_normalizza_lemma`

Il test per la docstring di `normalizza_lemma`. Le versioni sbagliate sono
quattro, e la prima è la proposta dell'AI del paragrafo 3. C'è anche un test
in più, `test_g5_il_tuo_lemma_passa_il_tuo_test`: lancia il tuo test sulla tua
funzione dell'esercizio 2. Se sono giusti entrambi, è verde.

<details>
<summary>Suggerimento 1</summary>

Una promessa per `assert`: `None` → `""`; la stringa vuota; un lemma con spazi
ai bordi, una tabulazione e un doppio spazio interni, e maiuscole; un lemma in
NFD, che deve uscire in NFC. Costruisci le forme con `unicodedata.normalize`,
come mercoledì, per non dipendere da come l'editor ha salvato gli accenti.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    assert f("  Carità\t del  Prossimo ") == unicodedata.normalize("NFC", "carità del prossimo")
    nfd = unicodedata.normalize("NFD", "Carità")
    assert f(nfd) == unicodedata.normalize("NFC", "carità")
    assert f(None) == ""
    assert f("") == ""
```
</details>

```bash
pytest moduli/08-verificare -k g5
```

## 9. Fine della settimana

Lancia tutti i test del modulo:

```bash
pytest moduli/08-verificare
```

E poi, dalla cartella del corso:

```bash
ruff check moduli/08-verificare
```

Se tutto è verde, il solito ciclo: `git status` (controlla che
`dati/elenco_atteso.txt` **non** compaia fra i file modificati), `git add`,
`git commit`, `git push`.

### Verifica

1. Una docstring dice «gestisce l'Unicode» e nel codice c'è `import unicodedata`. Basta per fidarsi?
2. Perché il test scritto dall'AI per `sigle_testimoni` era verde anche se la funzione era sbagliata?
3. `ruff check` non segnala niente. Che cosa puoi concludere, e che cosa no?
4. Hai scritto un test nuovo ed è verde al primo colpo. Che cosa fai prima di fidarti?

<details>
<summary>Risposte</summary>

1. No: bisogna trovare la riga che usa `unicodedata` per mantenere la promessa. Un import inutilizzato (ruff `F401`) è anzi il segno che la promessa *non* è mantenuta.
2. Perché usava un XML senza namespace, cioè conteneva lo stesso errore del codice: il dato di prova non somigliava a un TEI vero.
3. Che il codice non ha errori di forma (import inutili, nomi non definiti, confronti sospetti). Non puoi concludere niente sul suo significato: un codice che fa la cosa sbagliata in modo pulito passa ruff.
4. Rompo apposta il codice (una riga commentata, una soglia cambiata) e controllo che il test diventi rosso; poi rimetto il codice com'era.
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario: quale dei sette punti della lista
ti sembra più utile per il tuo lavoro, e su quale file dei tuoi repository
vorresti applicarla per primo.
