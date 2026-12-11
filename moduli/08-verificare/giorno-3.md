# Settimana 9 · Giorno 3 · Dati sintetici e test per le guardie TEI

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- perché si prova il codice su dati *costruiti apposta*, di cui conosci la risposta giusta;
- leggere `sintetico.py` di `manink` e capire come genera pagine con mani e inchiostri noti;
- costruire un documento TEI minimo in una riga, e le graffe doppie nelle f-string;
- scrivere, per ogni regola di una guardia, un XML minimo buono e uno rotto;
- rendere una guardia controllabile da un test, e provarla anche come programma separato.

---

## 1. Perché non basta il file vero

Hai una guardia, `whitespace_guard.py`, e il tuo testo del Castello. La lanci:
«nessuna violazione». Che cosa hai imparato?

Due cose possibili, e non sai quale sia vera:

1. il testo è pulito;
2. la guardia è cieca, e non vedrebbe una violazione neppure se ci fosse.

Sul file vero **non conosci la risposta giusta**: è proprio quello che vuoi
sapere. Per controllare la guardia serve un ingresso di cui la risposta la
conosci in anticipo, perché l'hai costruito tu. Questi ingressi si chiamano
**dati sintetici**, e la risposta giusta che porti con te si chiama, con un
termine preso dall'apprendimento automatico, **verità di base** (*ground truth*).

Hai già fatto qualcosa di simile ieri: il file `buono.txt` con le sue tre righe
era un dato sintetico, e il dizionario nell'`assert` era la sua verità.

## 2. Come lo fa `manink`

`manink` analizza fotografie di manoscritti: separa le mani e gli inchiostri.
Come si controlla che trovi due mani, se non sai quante ce ne sono in una
fotografia vera? Disegnando una pagina finta in cui le mani le metti tu.

Apri [tests/sintetico.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/sintetico.py).
La riga 1 dichiara lo scopo:

```python
"""Pagine sintetiche con mani e inchiostri noti (verità di base) per i test."""
```

Righe 7–19: gli ingredienti.

```python
TESTI = ["nacque questa venerabil madre nella citta", "di palermo in giorno di vennerdi alli",
         ...]

BRUNO = (78, 52, 30)       # RGB, tipo ferrogallico
NERO = (28, 26, 30)
ROSSO = (170, 40, 30)

MANI = {
    "A": dict(font=cv2.FONT_HERSHEY_SIMPLEX, scala=1.05, spessore=2, taglio=0.0),
    "B": dict(font=cv2.FONT_HERSHEY_SCRIPT_SIMPLEX, scala=1.25, spessore=3, taglio=0.35),
}
```

- un testo di righe (l'incipit di una *Vita*, sciolto e senza accenti);
- tre inchiostri come colori RGB;
- due «mani» finte: la mano A è un carattere diritto e sottile, la mano B un
  corsivo più grande e inclinato (`taglio=0.35`).

Righe 48–55, la funzione che disegna una pagina:

```python
def pagina(schema, seme=0, aggiunte=()):
    """schema: [(mano, colore), ...] per riga; aggiunte: [(riga_indice, testo, colore)] interlineari."""
    img = carta(seme=seme)
    for i, (mano, col) in enumerate(schema):
        stendi(img, tratto(img.shape[:2], TESTI[i % len(TESTI)], X0, Y0 + i * PASSO, mano), col, seme + i)
    for riga, testo, col in aggiunte:
        stendi(img, tratto(img.shape[:2], testo, 650, Y0 + riga * PASSO - PASSO // 2, "A"), col, seme + 99)
    return np.clip(cv2.GaussianBlur(img, (0, 0), 0.6), 0, 255).astype(np.uint8)
```

Non serve capire i dettagli di `numpy` e `cv2` (sono per la settimana 10).
Conta la forma:

- l'ingresso `schema` **è la verità**: una lista che dice, riga per riga, quale
  mano e quale colore;
- `carta(seme=seme)` disegna una carta ingiallita con un po' di rumore casuale.
  Il `seme` rende il caso **riproducibile**: con lo stesso seme, lo stesso
  rumore. Un test che fallisce una volta su dieci per colpa del caso è un test
  inutile;
- l'ultima riga sfuma leggermente l'immagine: una pagina sintetica troppo
  perfetta sarebbe facile da analizzare, e il test promuoverebbe un'analisi che
  sulle fotografie vere non funziona. **I dati sintetici devono somigliare a
  quelli veri** nei punti che contano.

Poi nel `conftest.py` di ieri (righe 11–15) la fixture `lotto` usa `pagina` e
restituisce le immagini **insieme alla verità**:

```python
    p1 = [("A", S.BRUNO)] * 12
    p2 = [("A", S.BRUNO)] * 5 + [("B", S.BRUNO)] * 7
    S.salva(d / "c1.png", S.pagina(p1, seme=1))
    S.salva(d / "c2.png", S.pagina(p2, seme=2, aggiunte=[(2, "et sic", S.ROSSO)]))
    return d, {"c1.png": p1, "c2.png": p2}
```

E i test confrontano ciò che l'analisi trova con ciò che si sa
([test_mani.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_mani.py), righe 13–19):

```python
def test_righe_e_interlineo(risultato, lotto):
    _, verita = lotto
    princ = _principali(risultato)
    assert len(princ) == sum(len(v) for v in verita.values())
    assert all(s.inchiostro == "ink1" for s in princ)
    inter = [(s.immagine, s.riga, s.inchiostro) for s in risultato.segmenti if s.interlineare]
    assert inter == [("c2.png", "2+", "ink2")]
```

«Le righe principali trovate sono tante quante quelle disegnate (24); hanno
tutte lo stesso inchiostro; e c'è esattamente un'aggiunta interlineare, nella
carta c2, fra la riga 2 e la 3, con un secondo inchiostro.» Tutto ciò si può
affermare solo perché la pagina l'ha disegnata il test.

## 3. Per le guardie TEI: un XML minimo

Per le tue guardie il principio è lo stesso, ed è molto più semplice: non serve
disegnare niente, basta **scrivere a mano un piccolo XML**.

La regola d'oro: **per ogni regola della guardia, un documento buono e uno
rotto, che differiscono in una cosa sola.** Se il buono passa e il rotto è
respinto, sai che la guardia vede *quella* cosa. Se il rotto contenesse tre
errori insieme, non sapresti quale dei tre la guardia ha visto.

E il documento deve essere **minimo**: solo gli elementi che servono alla
regola. Su un documento di dieci righe, quando un test fallisce, capisci il
perché in un minuto. Sul Castello intero, no.

`manink` fa lo stesso con i formati di layout: in
[tests/test_layout.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_layout.py)
(righe 6–13) c'è un PAGE XML minimo, scritto come stringa con un buco `{righe}`
che il test riempie:

```python
PAGE = """<?xml version="1.0" encoding="UTF-8"?>
<PcGts xmlns="http://schema.primaresearch.org/PAGE/gts/pagecontent/2019-07-15">
 <Page imageFilename="c1.png" imageWidth="1100" imageHeight="1400">
  <TextRegion id="r1" type="paragraph"><Coords points="0,0 1100,0 1100,1400 0,1400"/>
{righe}
  </TextRegion>
 </Page>
</PcGts>"""
```

Nota che il namespace c'è, ed è quello vero. Un PAGE XML senza namespace sarebbe
più corto, ma la funzione da provare cerca gli elementi nel namespace PAGE: su
un documento senza, non troverebbe niente, e il test proverebbe la cosa
sbagliata. Ci torniamo venerdì.

## 4. Un TEI minimo in una riga, e le graffe doppie

Per i tuoi test ti servirà spesso lo stesso involucro TEI intorno a qualche
riga di testo. Conviene una funzione che lo costruisca: è il primo esercizio di
oggi, `tei_minimo(corpo)`. Il modo naturale di scriverla è una f-string, e qui
c'è una trappola che conviene conoscere.

In una f-string le graffe `{ }` indicano un valore da inserire. Ma la notazione
di lxml per i nomi con namespace (settimana 5) usa anch'essa le graffe:
`{http://www.tei-c.org/ns/1.0}seg`. Come si scrive una graffa *vera* in una
f-string? Raddoppiandola:

```python
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> f"{{{TEI}}}seg"
'{http://www.tei-c.org/ns/1.0}seg'
>>> f"{{TEI}}seg"
'{TEI}seg'
```

Nella prima riga, leggendo da sinistra: `{{` è una graffa vera, `{TEI}` inserisce
il valore della variabile, `}}` è una graffa vera. Nella seconda ci sono solo
graffe raddoppiate: nessun valore inserito, e il risultato è sbagliato senza
nessun errore. È un buon esempio di errore che solo un test trova.

Per `tei_minimo` la trappola non c'è (il namespace sta in un attributo, fra
virgolette, senza graffe):

```python
f'<TEI xmlns="{TEI}"><text><body>{corpo}</body></text></TEI>'
```

Nota le virgolette **semplici** esterne: così le doppie dell'attributo `xmlns`
non chiudono la stringa.

## 5. Un dato sintetico per `whitespace_guard`

La docstring di `whitespace_guard.py` (righe 10–12) racconta i guasti veri che
la guardia deve trovare:

```
    'divenne'  -> 'd e i venne'      (D<subst><del>e</del><add>i</add></subst>venne)
    'queste'/'quante' saldati -> 'queste quante'
    'Ditemi'   -> 'Ditem e i'
```

Sono già dei dati sintetici in forma di testo: basta trasformarli in XML.
Prova nell'interprete (definendo prima `tei_minimo`, oppure scrivendo la
stringa per intero):

```python
>>> from lxml import etree
>>> TEI = "http://www.tei-c.org/ns/1.0"
>>> def tei_minimo(corpo):
...     return f'<TEI xmlns="{TEI}"><text><body>{corpo}</body></text></TEI>'
...
>>> rotto = tei_minimo('<p><seg xml:id="s1">d<subst><del>e</del> <add>i</add></subst>venne</seg></p>')
>>> radice = etree.fromstring(rotto)
>>> "".join(radice.itertext())
'de ivenne'
>>> sub = radice.find(f".//{{{TEI}}}subst")
>>> sub.text, sub[0].tail, sub[1].tail
(None, ' ', None)
```

Lo spazio fra `</del>` e `<add>` è il `.tail` del primo figlio (`sub[0]`, il
`<del>`): è lì che una riformattazione dell'editor lo inserisce, ed è lì che
la guardia deve guardare. Il documento buono è lo stesso senza quello spazio.

## 6. Rendere una guardia controllabile

Per controllare una guardia con un test, la guardia deve poter essere
*chiamata*. Le tue guardie sono scritte in tre modi diversi:

1. **Tutto al livello del file**, senza funzioni. È il caso di
   [guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py):
   le righe 5–11 leggono `sys.argv`, cercano i file e li controllano appena il
   file viene eseguito. Non c'è niente da importare e chiamare: l'unico modo di
   provarla è **lanciarla come programma** e guardarne il codice d'uscita.
2. **Una funzione `main(files)` che restituisce il codice d'uscita**, come
   [whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py)
   (riga 69). Meglio: si può chiamare, ma vuole dei file su disco, e la
   risposta è solo 0 o 1, più quello che stampa.
3. **La regola in una funzione che riceve il testo e restituisce le
   violazioni**, e un `main` che si limita a leggere i file, stampare ed
   uscire. È la forma più facile da provare, ed è quella che userai negli
   esercizi:

   ```python
   def violazioni_ws(testo_xml):     # -> ["s1", ...]
   def file_non_nfc(cartella):       # -> ["b.xml", ...]
   ```

Quando chiedi all'AI una guardia nuova, chiedile la forma 3: «la regola in una
funzione pura che riceve il documento e restituisce la lista delle violazioni,
e un `main` separato». È anche più facile da leggere.

### Provare una guardia come programma

Per le guardie della prima forma c'è comunque una strada, che conosci dalla
settimana 1 (la funzione `_lancia` dei test di `00-ambiente`): lanciarla con
`subprocess.run` e controllare codice d'uscita e uscita. Ecco due test per
`guardia_nfc.py` così com'è, da mettere in `~/prove-pytest` insieme a una copia
della guardia:

```python
import subprocess
import sys
import unicodedata
from pathlib import Path

GUARDIA = Path(__file__).parent / "guardia_nfc.py"


def lancia(cartella):
    return subprocess.run([sys.executable, str(GUARDIA), str(cartella)],
                          capture_output=True, text=True)


def test_nfc_passa(tmp_path):
    (tmp_path / "a.xml").write_text(unicodedata.normalize("NFC", "<p>carità</p>"),
                                    encoding="utf-8")
    r = lancia(tmp_path)
    assert r.returncode == 0


def test_nfd_respinto(tmp_path):
    (tmp_path / "a.xml").write_text(unicodedata.normalize("NFD", "<p>carità</p>"),
                                    encoding="utf-8")
    r = lancia(tmp_path)
    assert r.returncode == 1
    assert "a.xml" in r.stdout
```

- `sys.executable` è il percorso del Python che sta eseguendo i test: così la
  guardia gira con lo stesso Python e le stesse librerie;
- ogni test prepara in `tmp_path` un caso buono o uno rotto, e controlla il
  codice d'uscita, cioè proprio quello che GitHub Actions guarderebbe.

Funziona, ed è l'unica strada per gli script che non hanno funzioni. Ma è più
lenta (ogni test avvia un nuovo Python) e quando fallisce ti dice solo «uscito
con 0 invece di 1». Con la forma 3 ti direbbe quale file e perché.

## 7. Dati sintetici per l'Unicode

Per provare una guardia NFC servono file in NFC e file in NFD. Sullo schermo
sono identici, e qui sta la difficoltà: non puoi «vedere» se il tuo dato di
prova è davvero rotto. Fattelo dire da Python:

```python
>>> import unicodedata
>>> nfc = unicodedata.normalize("NFC", "carità")
>>> nfd = unicodedata.normalize("NFD", "carità")
>>> nfc == nfd
False
>>> len(nfc), len(nfd)
(6, 7)
>>> print(nfc, nfd)
carità carità
```

Nel test non scrivere mai `"carità"` sperando che sia nella forma giusta: il
tuo editor potrebbe averlo salvato in un modo o nell'altro. Costruisci la forma
che ti serve con `unicodedata.normalize`, come sopra: così il dato sintetico
dichiara da solo che cosa è.

## 8. Nel tuo codice

Le regole di `whitespace_guard.py` diventano una tabella di casi. Le righe
47–55:

```python
def has_ws(s):
    """True se il nodo di testo s e' whitespace spurio (soli spazi o con newline)."""
    if not s:
        return False
    if s.strip() == "":      # soli spazi / newline / tab
        return True
    if "\n" in s:            # newline dentro contenuto tight (indentazione iniettata)
        return True
    return False
```

E le righe 57–67:

```python
def intra_word(el):
    """True se il contenitore e' saldato a una parola (carattere-lettera prima o dopo).
    Solo in questo caso il whitespace interno spezza davvero una parola: un <choice>
    abbr/expan isolato in un <fw> (acrostico I.M.I.) NON e' intra-parola e va esente."""
    # carattere immediatamente precedente
    prev = el.getprevious()
    before = (prev.tail if prev is not None else el.getparent().text) or ""
    after = el.tail or ""
    left = before[-1:] if before else ""
    right = after[:1] if after else ""
    return left.isalpha() or right.isalpha()
```

Leggile come un elenco di promesse, ognuna con il suo caso:

| Promessa | Documento rotto (deve dare una violazione) | Documento buono (nessuna) |
|---|---|---|
| soli spazi fra i figli | `d<subst><del>e</del> <add>i</add></subst>venne` | `d<subst><del>e</del><add>i</add></subst>venne` |
| un a capo nel `.text` | `Ditem<choice>\n<sic>e</sic>...` | `Ditem<choice><sic>e</sic>...` |
| vale per `<subst>` **e** per `<choice>` | uno con ciascuno | |
| esenti i contenitori isolati | | `<fw>I.M.I. <choice>\n<abbr>...` (a capo dentro, ma spazi intorno) |

L'ultima riga è la più facile da dimenticare: non è un caso rotto, è un caso
**buono che sembra rotto**. Una guardia che lo segnalasse darebbe falsi
allarmi sull'acrostico, e chi la usa imparerebbe a ignorarla.

Nota anche che `has_ws` ha due rami (`strip() == ""` e `"\n" in s`): servono
casi che esercitino ciascuno dei due. Uno spazio semplice esercita il primo, un
a capo il secondo.

## 9. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`.

### Esercizio 1 · `tei_minimo`

Restituisce l'involucro TEI intorno a `corpo`, esattamente come nella
docstring. Una riga.

<details>
<summary>Suggerimento</summary>

```python
    return f'<TEI xmlns="{TEI}"><text><body>{corpo}</body></text></TEI>'
```

`TEI` è già definita in cima a `esercizi.py`.
</details>

### Esercizio 2 · `verifica_guardia_ws`

Il test per una funzione `f(testo_xml)` che applica la regola di
`whitespace_guard.py` e restituisce la lista dei `<seg>` con violazioni. Usa la
tabella del paragrafo 8: costruisci con `tei_minimo` un documento per ogni
riga, e per ciascuno un `assert` su ciò che `f` deve restituire. Le versioni
sbagliate sono quattro.

<details>
<summary>Suggerimento 1</summary>

Ti bastano quattro documenti: quello buono (`divenne` senza spazi) → `[]`; uno
spazio semplice fra `</del>` e `<add>` dentro un `<seg xml:id="s1">` →
`["s1"]`; un a capo nel `.text` di un `<choice>` dentro un `<seg xml:id="s2">`
→ `["s2"]`; un `<choice>` isolato fra spazi dentro un `<fw>`, con un a capo
dentro → `[]`.
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    buono = tei_minimo('<p><seg xml:id="s1">d<subst><del>e</del><add>i</add></subst>'
                       'venne</seg></p>')
    assert f(buono) == []
    # spazio semplice fra i figli di <subst> (nel .tail di <del>)
    spazio = tei_minimo('<p><seg xml:id="s1">d<subst><del>e</del> <add>i</add></subst>'
                        'venne</seg></p>')
    assert f(spazio) == ["s1"]
    # a capo nel .text di <choice>
    a_capo = tei_minimo('<p><seg xml:id="s2">Ditem<choice>\n<sic>e</sic><corr>i</corr>'
                        '</choice></seg></p>')
    assert f(a_capo) == ["s2"]
    # <choice> isolato fra spazi: esente anche se contiene un a capo
    isolato = tei_minimo('<fw>I.M.I. <choice>\n<abbr>IMI</abbr><expan>Iesus Maria Ioseph</expan>'
                         '</choice> </fw>')
    assert f(isolato) == []
```

Nella stringa Python `\n` è un a capo vero: l'XML che ne risulta ha davvero un
a capo dentro `<choice>`.
</details>

### Esercizio 3 · `verifica_guardia_nfc`

Il test per una funzione `f(cartella)` che applica la regola di
`guardia_nfc.py`. Ricevi una `cartella` vuota: preparaci i file con
`scrivi_file` (l'esercizio di ieri). Le versioni sbagliate sono quattro, e la
docstring contiene **cinque** promesse: rileggila con attenzione, compresa
l'ultima frase.

<details>
<summary>Suggerimento 1 · le promesse</summary>

Solo `.xml` e `.odd` (dunque serve anche un `.odd` in NFD, e un file con un'altra
estensione in NFD che *non* deve comparire); solo i file direttamente nella
cartella (serve un file NFD in una sottocartella, che *non* deve comparire);
i nomi in ordine alfabetico; un file NFC non compare; e la cartella mancante
dà `FileNotFoundError` (serve un `pytest.raises` su `cartella / "non-esiste"`).
</details>

<details>
<summary>Suggerimento 2 · il codice</summary>

```python
    cartella = Path(cartella)
    nfc = unicodedata.normalize("NFC", "<p>carità</p>")
    nfd = unicodedata.normalize("NFD", "<p>carità</p>")
    scrivi_file(cartella, {
        "a.xml": nfc,
        "b.xml": nfd,
        "c.odd": nfd,
        "note.txt": nfd,
        "sotto/d.xml": nfd,
    })
    assert f(cartella) == ["b.xml", "c.odd"]
    with pytest.raises(FileNotFoundError):
        f(cartella / "non-esiste")
```
</details>

```bash
pytest moduli/08-verificare -k g3
```

## 10. Verifica e diario

1. Una guardia lanciata sul Castello intero dice «nessuna violazione». Perché questo non basta a sapere che la guardia funziona?
2. Che cosa restituisce `f"{{{'x'}}}"`? E `f"{{x}}"`?
3. Perché il documento rotto deve differire da quello buono in una cosa sola?
4. Che cosa significa che un dato sintetico deve «somigliare a quello vero»? Fai un esempio TEI.

<details>
<summary>Risposte</summary>

1. Perché sul file vero non conosci la risposta giusta: «nessuna violazione» può voler dire che il testo è pulito oppure che la guardia non vede niente.
2. `'{x}'` (graffa, il valore `'x'`, graffa) e `'{x}'` (solo graffe raddoppiate, nessun valore inserito): stesso risultato per motivi diversi.
3. Perché se il rotto viene respinto devi sapere *che cosa* la guardia ha visto; con più errori insieme non lo sapresti.
4. Che deve avere le caratteristiche che il codice usa: per esempio il namespace TEI vero. Su un XML senza namespace una funzione che cerca `{http://www.tei-c.org/ns/1.0}seg` non trova niente.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 9 · G3».
