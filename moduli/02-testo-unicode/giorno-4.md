# Settimana 3 · Giorno 4 · Espressioni regolari per cercare

**Tempo:** circa un'ora: 30 minuti di lettura e prove, 25 di esercizi, 5 per il diario.
Oggi la lezione è un po' più lunga: le espressioni regolari sono un piccolo
linguaggio nuovo.

**Alla fine di oggi saprai:**
- che cos'è un'espressione regolare e quando serve al posto di `in` e `split`;
- cercare con `re.search`, `re.findall`, `re.finditer`, e leggere un oggetto
  *match* (`group`, `start`, `end`);
- perché le espressioni regolari si scrivono come stringhe «raw» `r"..."`;
- i mattoni del linguaggio: classi `[...]`, `\d`, `\w`, `\s`, il punto,
  le ripetizioni `+ * ? {m,n}`, le alternative `|`, i gruppi `( )`, il
  confine di parola `\b`, il flag `re.I`;
- leggere `SIGLA_RE` di `migrate.py` e i conteggi lessicali di `conteggi_guard.py`.

---

## 1. Perché un altro strumento

Con `in` sai chiedere se una stringa contiene un'altra stringa *precisa*. Ma
molte domande del filologo non riguardano una stringa precisa, bensì una
**forma**:

- tutte le sigle di testimone: `T1`, `T2`, `T12`, `Tb2`, `Tc`...;
- «cioè» in tutte le grafie: `cioè`, `cioé`, `cioe`, con o senza maiuscola;
- «s'intende» con l'apostrofo dritto **e** con quello tipografico, ma non
  «s'intendeva»;
- «non s'intende», anche se fra le due parole c'è più di uno spazio.

Per questo esistono le **espressioni regolari** (in inglese *regular
expressions*, abbreviato *regex*): un piccolo linguaggio per descrivere forme di
testo. Un'espressione regolare si chiama anche **modello** (*pattern*). In
Python le gestisce il modulo `re` della libreria standard.

Sembrano geroglifici, ma si leggono un pezzo alla volta, da sinistra a destra.
Oggi impari a leggerle; domani a costruirne una lunga.

## 2. Il primo passo: `re.search`

`re.search(modello, testo)` cerca la **prima** occorrenza del modello nel testo.
Nel modello più semplice ogni carattere cerca sé stesso. Proviamo su una frase
del Castello:

```python
>>> import re
>>> frase = "È gran miseria per certo lasciar la verità per la buggia, cioè lasciar Dio pel mondo"
>>> re.search("cioè", frase)
<re.Match object; span=(58, 62), match='cioè'>
```

Il risultato è un oggetto **match** («corrispondenza»): Python ti dice che ha
trovato `'cioè'` fra la posizione 58 (inclusa) e la 62 (esclusa). Gli si
possono chiedere tre cose:

```python
>>> m = re.search("cioè", frase)
>>> m.group()
'cioè'
>>> m.start()
58
>>> m.end()
62
>>> frase[m.start():m.end()]
'cioè'
```

`group()` è il testo trovato; `start()` ed `end()` sono le posizioni, pronte da
usare in una fetta.

Se il modello non c'è, `re.search` restituisce `None`:

```python
>>> print(re.search("perché", frase))
None
```

Per questo, prima di usare un match, si controlla sempre che esista:

```python
m = re.search("cioè", frase)
if m is None:
    print("non c'è")
else:
    print("trovato in posizione", m.start())
```

Se dimentichi il controllo e il modello non c'è, `m.group()` dà
`AttributeError: 'NoneType' object has no attribute 'group'`: è l'errore più
comune con le espressioni regolari, e adesso sai che cosa vuol dire.

## 3. Le stringhe «raw»: `r"..."`

Le espressioni regolari usano molto la barra rovesciata `\`: `\d` vuol dire
«una cifra», `\b` «un confine di parola». Ma la barra rovesciata ha già un
significato nelle stringhe Python: `\n` è il ritorno a capo, e `\b`... è un
carattere di controllo antico, il *backspace*:

```python
>>> len("\b")
1
>>> len(r"\b")
2
```

La `r` davanti alle virgolette crea una stringa **raw** («grezza»): Python
lascia le barre rovesciate come sono, e le passa intatte al modulo `re`. Così
`r"\b"` sono davvero due caratteri, la barra e la `b`, che `re` interpreta come
confine di parola.

**Regola: ogni espressione regolare si scrive con `r` davanti.** Se la
dimentichi, nel caso di `\b` il modello cerca un carattere che non c'è e non
trova niente, senza nessun errore. Nel caso di `\d`, le versioni recenti di
Python ti avvisano con `SyntaxWarning: invalid escape sequence '\d'`. In tutti
e due i casi la cura è la stessa: la `r`.

## 4. I mattoni

Ecco gli elementi che servono per leggere tutte le espressioni regolari dei
tuoi repository. Provali uno per uno: `re.findall(modello, testo)`, che vedremo
meglio al paragrafo 5, restituisce la lista di **tutte** le occorrenze.

### Classi di caratteri: `[...]`

Fra parentesi quadre si elencano i caratteri ammessi **in quella posizione**.
`[èée]` vuol dire «una `è`, oppure una `é`, oppure una `e`»:

```python
>>> re.findall(r"cio[èée]", "cioè, cioé, cioe, cioà")
['cioè', 'cioé', 'cioe']
```

Dentro le quadre si possono indicare intervalli: `[0-9]` è una cifra, `[a-z]`
una lettera minuscola inglese.

### Le scorciatoie: `\d`, `\w`, `\s`

| Scorciatoia | Vuol dire | Nota |
|---|---|---|
| `\d` | una cifra | come `[0-9]` |
| `\w` | un carattere «di parola»: lettera, cifra o `_` | comprese le lettere accentate |
| `\s` | uno spazio di qualsiasi tipo | compresi tab, ritorni a capo, U+00A0 |

```python
>>> re.findall(r"\w+", "l’anima più")
['l', 'anima', 'più']
>>> re.findall(r"\s", "a\u00a0b c")
['\xa0', ' ']
```

Nota due cose: `\w` riconosce `più` come parola intera (le lettere accentate
sono lettere), e l'apostrofo tipografico **non** è un carattere di parola,
quindi spezza `l’anima` in due. E `\s` trova anche lo spazio non separabile.

### Il punto: `.`

Il punto vuol dire «un carattere qualsiasi» (tranne il ritorno a capo). È
comodo, ma è anche la trappola più frequente, perché nelle abbreviazioni il
punto c'è davvero:

```python
>>> re.findall(r"V.S.", "V.S. e VaSo")
['V.S.', 'VaSo']
>>> re.findall(r"V\.S\.", "V.S. e VaSo")
['V.S.']
```

Per cercare un punto vero si scrive `\.`. Lo stesso vale per tutti i caratteri
che hanno un significato speciale nelle espressioni regolari:
`. ^ $ * + ? { } [ ] \ | ( )`. Davanti a ciascuno, se lo vuoi letterale, una
barra rovesciata. (Domani vedrai una funzione che lo fa per te.)

### Le ripetizioni: `+`, `*`, `?`, `{m,n}`

Si scrivono **dopo** l'elemento da ripetere:

| Simbolo | Quante volte |
|---|---|
| `+` | una o più |
| `*` | zero o più |
| `?` | zero o una (cioè: facoltativo) |
| `{4}` | esattamente 4 |
| `{1,2}` | da 1 a 2 |

```python
>>> note = "Lezione di T1, corretta in Tb2; Tc accoglie la correzione. T12a è una carta, non un testimone."
>>> re.findall(r"T\d", note)
['T1', 'T1']
>>> re.findall(r"T\d+", note)
['T1', 'T12']
>>> re.findall(r"Tb?\d+", note)
['T1', 'Tb2', 'T12']
>>> re.findall(r"\d{4}", "10 sett. 1692")
['1692']
```

Leggi il terzo: «una `T`, poi una `b` facoltativa, poi una o più cifre».
E guarda il primo: `T\d` trova due volte `T1`, perché la seconda è l'inizio di
`T12a`. Il modello non sa dove finisce una parola. Ci arriviamo subito.

### Le alternative e i gruppi: `|` e `( )`

La barra verticale `|` vuol dire «oppure», fra modelli interi:

```python
>>> re.findall(r"Tc|Tb\d+|T\d+", note)
['T1', 'Tb2', 'Tc', 'T12']
```

«`Tc`, oppure `Tb` con cifre, oppure `T` con cifre.» Le alternative si provano
da sinistra a destra: per questo `Tb\d+` viene prima di `T\d+`. (Se fosse il
contrario, su `Tb2` il modello `T\d+` fallirebbe sulla `b` e Python proverebbe
comunque l'alternativa successiva: qui l'ordine non cambia il risultato, ma
mettere prima le forme più specifiche è una buona abitudine.)

Le parentesi tonde formano un **gruppo**: servono a dire fin dove arriva
l'alternativa, e a «catturare» un pezzo del testo trovato (domani useremo molto
questa seconda funzione).

### Il confine di parola: `\b`

`\b` non corrisponde a nessun carattere: corrisponde a una **posizione**, il
punto in cui finisce o comincia una parola (fra un carattere `\w` e uno che non
lo è, o l'inizio e la fine del testo). Mettendolo ai due lati, si cercano
parole intere:

```python
>>> re.findall(r"\bT\d+\b", note)
['T1']
>>> re.findall(r"\bcio[èée]\b", "cioè cioèe")
['cioè']
```

Ora `T12a` non conta più: dopo `T12` viene una `a`, che è un carattere di parola,
quindi lì non c'è confine.

### Maiuscole e minuscole: `re.I`

Un terzo valore passato a `re.findall` (o a `re.search`) modifica il modo di
cercare. Il più usato è `re.I` (*ignore case*): non distinguere maiuscole e
minuscole. Funziona anche con le lettere accentate:

```python
>>> re.findall(r"cio[èée]", "Cioè, cioé", re.I)
['Cioè', 'cioé']
>>> re.findall(r"cio[èée]", "CIOÈ", re.I)
['CIOÈ']
```

> **Un banco di prova.** Il sito [regex101.com](https://regex101.com) ti fa
> provare un'espressione regolare su un testo e te la spiega pezzo per pezzo.
> Scegli il «sapore» *Python* nel menu a sinistra. Non incollarci testi
> inediti: è un servizio esterno. Per i tuoi testi, l'interprete basta e avanza.

## 5. Tre modi di cercare

| Funzione | Restituisce |
|---|---|
| `re.search(modello, testo)` | il primo match, oppure `None` |
| `re.findall(modello, testo)` | la lista dei testi trovati |
| `re.finditer(modello, testo)` | tutti i match, uno alla volta, con le loro posizioni |

### `findall` e i gruppi: attenzione

`findall` ha una regola che sorprende tutti la prima volta: **se il modello
contiene un gruppo, restituisce il contenuto del gruppo, non l'intera
occorrenza**.

```python
>>> re.findall(r"\b(Tc|Tb\d+|T\d+)\b", note)
['T1', 'Tb2', 'Tc']
>>> re.findall(r"\b(Tb|T)\d+\b", note)
['T', 'Tb']
```

Nel primo il gruppo racchiude tutta la sigla, e il risultato è quello che
vogliamo. Nel secondo il gruppo racchiude solo `Tb|T`, e `findall` restituisce
solo quel pezzo: le cifre si perdono. Regola pratica: con `findall`, o nessun
gruppo, o un gruppo che racchiude tutto ciò che vuoi ottenere.

(E il `T12` che prima c'era? Il modello vuole `\b` dopo le cifre, e dopo `T12`
viene la `a` di `T12a`: giustamente non è una sigla.)

### `finditer`: le occorrenze con la loro posizione

Quando ti serve sapere **dove** sta ogni occorrenza, usa `finditer` in un ciclo
`for`. A ogni giro ottieni un oggetto match:

```python
>>> for m in re.finditer(r"\bT\d+\b|\bTc\b", note):
...     print(m.start(), m.group())
...
11 T1
32 Tc
```

È la base di uno strumento classico della filologia digitale, la
**concordanza**: ogni occorrenza di una parola con un po' di contesto prima e
dopo. Lo scriverai nel quarto esercizio.

Per il contesto prima serve una cautela. Se la parola sta all'inizio del testo,
`m.start() - 10` è un numero negativo, e una fetta che comincia da un numero
negativo conta dalla fine del testo:

```python
>>> "castello"[-3:5]
''
```

Il risultato è vuoto invece di «cast». La funzione `max`, che restituisce il più
grande dei valori che riceve, risolve il problema: `max(0, m.start() - 10)` non
scende mai sotto zero.

```python
>>> max(0, -5)
0
>>> max(0, 12)
12
```

(Alla fine del testo invece non serve nessuna cautela: una fetta che va oltre
la fine si ferma da sola.)

### `re.compile`: un modello da riusare

Se un modello si usa molte volte, conviene «compilarlo» una volta sola e dargli
un nome. Il risultato ha gli stessi metodi del modulo `re`, senza il primo
argomento:

```python
>>> SIGLA_RE = re.compile(r"\b(Tc|Tb\d+|T\d+)\b")
>>> SIGLA_RE.findall(note)
['T1', 'Tb2', 'Tc']
```

Il nome in maiuscolo, come per tutte le costanti, dice: questo modello è fissato
una volta per tutte. Il suffisso `_RE` è una convenzione diffusa per riconoscere
a colpo d'occhio un'espressione regolare.

## 6. Espressioni regolari e Unicode

Due cose da lunedì e mercoledì tornano qui.

**Gli apostrofi.** Nel teiText del Castello compaiono tutti e due gli
apostrofi: «Ciò non s'intende a cose di male», ma «a che cosa s’intende più
inclinata». Un modello con l'apostrofo dritto ne troverebbe solo una parte. La
soluzione è una classe con i due caratteri:

```python
>>> re.findall(r"s['’]intende", "Ciò non s'intende; a che cosa s’intende")
["s'intende", 's’intende']
```

(Nota la lista: Python racchiude fra virgolette doppie la stringa che contiene
un apostrofo dritto, per non confondersi.)

**NFC prima di tutto.** In un testo in NFD il confine di parola si comporta in
modo inatteso, perché l'accento combinante non è un carattere di parola: fra
la `e` e il suo accento `re` vede un confine.

```python
>>> import unicodedata
>>> re.findall(r"\bcio[èée]\b", "cio" + "e\u0300" + "e")
['cioe']
>>> re.findall(r"\bcio[èée]\b", unicodedata.normalize("NFC", "cio" + "e\u0300" + "e"))
[]
```

Il primo risultato è sbagliato: il testo è «cioèe», che non è la parola
«cioè», eppure il modello trova un `cioe`. Dopo la normalizzazione la risposta
è giusta. Regola: **prima di cercare con un'espressione regolare, porta il
testo in NFC.**

## 7. Nel tuo codice

### `SIGLA_RE` in `migrate.py`

In
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
del repository Bertolucci, riga 41:

```python
SIGLA_RE = re.compile(r"\b(Tc|Tb\d+|T\d+)\b")
```

Adesso la leggi da sola: «una parola intera che sia `Tc`, oppure `Tb` seguito
da cifre, oppure `T` seguito da cifre». Il gruppo racchiude tutta l'alternativa,
quindi `findall` restituisce sigle intere. Ed ecco dove si usa, righe 166-175:

```python
    # G5. sigle usate nelle note ma non dichiarate in <listWit>
    dichiarate = set()
    for w in root.iter(q("witness")):
        dichiarate |= set(SIGLA_RE.findall("".join(w.itertext())))
    usate = set()
    for note in root.iter(q("note")):
        usate |= set(SIGLA_RE.findall("".join(note.itertext())))
    fantasma = usate - dichiarate
    if fantasma:
        flags.append(f"Sigle usate nelle note ma non in <listWit>: {sorted(fantasma)} — riallineare.")
```

Le parti con `root.iter` e `itertext` sono lxml (fra due settimane): per ora ti
basta sapere che producono il testo di ogni `<witness>` e di ogni `<note>`. Il
resto è tutto noto:

- su ogni testo si cercano le sigle con `SIGLA_RE.findall`;
- `set(...)` trasforma la lista in un insieme, e `|=` lo aggiunge all'insieme
  già raccolto (l'unione della settimana scorsa);
- `usate - dichiarate` (la differenza) sono le sigle che compaiono nelle note
  ma non nella lista dei testimoni: le sigle «fantasma», da segnalare.

Un'espressione regolare di una riga, due insiemi e una differenza: un controllo
filologico vero.

### I conteggi di `conteggi_guard.py`

In
[conteggi_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/conteggi_guard.py)
del Castello, le righe 98-106 contano i marcatori di serialità nel testo di
lettura:

```python
def count_serial(root):
    t = reading_text(root)
    AP = "['’]"
    return {
        "cioe":             len(re.findall(r"\bcio[èée]\b", t, re.I)),
        "s_intende":        len(re.findall(r"\bs" + AP + r"intende\b", t, re.I)),
        "s_intende_negate": len(re.findall(r"\bnon\s+s" + AP + r"intende\b", t, re.I)),
        "mi_dichiaro":      len(re.findall(r"\bmi\s+dichiaro\b", t, re.I)),
    }
```

Riga per riga:

- **Riga 99**: `t` è il testo di lettura, già ridotto a una stringa sola.
- **Riga 100**: `AP` è un pezzo di espressione regolare, la classe con i due
  apostrofi, salvato in una variabile per riusarlo. Nota che non ha la `r`: qui
  non ci sono barre rovesciate, quindi non serve.
- **Riga 102**: «cioè» in tre grafie, parola intera, maiuscole comprese. Il
  numero di occorrenze è la lunghezza della lista di `findall`.
- **Righe 103-104**: un modello si può costruire **incollando pezzi** con `+`:
  `r"\bs"` più la classe degli apostrofi più `r"intende\b"`. Il `\b` finale
  esclude «s'intendeva». La riga 104 aggiunge `non` e `\s+`, «uno o più spazi»:
  così conta anche «non  s'intende» con due spazi, o con un a capo in mezzo.
- **Riga 105**: lo stesso schema per «mi dichiaro».

I numeri attesi sono dichiarati più in alto, righe 63-68 (144 «cioè», 54
«s'intende», di cui 9 negati, 3 «mi dichiaro»), e la guardia diventa rossa se
il testo non li dà più.

Due osservazioni da revisore:

1. Il commento della riga 65 scrive la classe come `[''’]`, con l'apostrofo
   dritto ripetuto. È solo un commento e in una classe un carattere ripetuto non
   cambia niente, ma è il tipo di piccola incoerenza che conviene correggere.
2. La funzione **non** normalizza il testo in NFC prima di cercare. Funziona
   perché un'altra guardia, quella di lunedì, garantisce che il teiText sia già
   in NFC: due guardie che lavorano insieme. Se questa funzione venisse
   riusata su testi non controllati, servirebbe la normalizzazione (paragrafo 6).
   Nei tuoi esercizi la metti.

## 8. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`. In cima al file c'è già `import re`.

```bash
pytest moduli/02-testo-unicode -k g4
```

### Esercizio 1 · `sigle`

Restituisce la lista delle sigle di testimone, nell'ordine del testo: è
`SIGLA_RE` usato con `findall`. Scrivi il modello senza ricopiarlo: rileggi la
docstring e costruiscilo pezzo per pezzo.

<details>
<summary>Suggerimento</summary>

```python
    return re.findall(r"\b(Tc|Tb\d+|T\d+)\b", testo)
```
</details>

### Esercizio 2 · `conta_cioe`

Conta «cioè» in tutte le grafie, come la riga 102 di `conteggi_guard.py`, ma
con la normalizzazione NFC prima. Un test ti verifica proprio la trappola del
paragrafo 6.

<details>
<summary>Suggerimento</summary>

```python
    testo = unicodedata.normalize("NFC", testo)
    return len(re.findall(r"\bcio[èée]\b", testo, re.I))
```
</details>

### Esercizio 3 · `conta_s_intende`

Restituisce due numeri: le occorrenze di «s'intende» (con tutti e due gli
apostrofi) e quante di queste sono precedute da «non». Costruisci i modelli
incollando i pezzi, come alle righe 103-104.

```python
    apostrofo = "['’]"
    tutte = re.findall(r"\bs" + ___ + r"intende\b", testo, re.I)
    negate = re.findall(___, testo, re.I)
    return len(tutte), len(negate)
```

<details>
<summary>Suggerimento</summary>

Il primo buco è `apostrofo`. Il secondo modello è uguale al primo con davanti
`non` e uno o più spazi: `r"\bnon\s+s" + apostrofo + r"intende\b"`.

L'apostrofo tipografico è già scritto nella riga `apostrofo = "['’]"`, che
trovi nello scheletro: copiala così com'è. Se preferisci non fidarti
dell'occhio, scrivi `"['\u2019]"`: è la stessa stringa, e non lascia dubbi.
</details>

### Esercizio 4 · `concordanza`

Per ogni occorrenza del modello (maiuscole indifferenti), una riga con fino a
`ampiezza` caratteri prima, l'occorrenza fra parentesi quadre, fino a
`ampiezza` caratteri dopo:

```
concordanza("e cioè l'anima", r"cio[èe]", 2)   ->   ['e [cioè] l']
```

Uno scheletro:

```python
    righe = []
    for m in re.___(modello, testo, re.I):
        inizio = ___(0, m.start() - ampiezza)
        prima = testo[inizio:m.start()]
        dopo = testo[m.end():___]
        righe.append(prima + "[" + ___ + "]" + dopo)
    return righe
```

<details>
<summary>Suggerimento 1</summary>

Serve la funzione che dà le occorrenze una alla volta, con le posizioni:
`finditer`. E per non scendere sotto zero, `max` (paragrafo 5).
</details>

<details>
<summary>Suggerimento 2 · i buchi</summary>

`finditer`, `max`, `m.end() + ampiezza`, `m.group()`.
</details>

**Prova sul vero.** Con la funzione pronta, fai una concordanza di «cioè» sul
teiText del Castello (se l'hai clonato accanto al corso):

```python
from pathlib import Path
import sys
sys.path.insert(0, "moduli/02-testo-unicode")
from esercizi import concordanza
testo = Path("../castello-anima-TEI-IA/tei/text/castello-anima-teiText.xml").read_text(encoding="utf-8")
for riga in concordanza(testo, r"\bcio[èée]\b", 30)[:10]:
    print(riga)
```

Il file contiene anche i commenti e il markup, quindi qualche riga avrà dei
tag: per il solo testo di lettura servirà lxml. Ma intanto hai costruito il tuo
primo strumento di consultazione.

## 9. Verifica e diario

1. Che cosa trova `r"V.S."` che `r"V\.S\."` non trova?
2. Perché `re.findall(r"\b(Tb|T)\d+\b", "Tb2 T3")` restituisce `['Tb', 'T']`?
3. Perché si scrive `r"\bcioè\b"` e non `"\bcioè\b"`?
4. Il modello `r"\bs['’]intende\b"` conta «s'intendeva»? Perché?

<details>
<summary>Risposte</summary>

1. Qualsiasi carattere al posto dei punti: per esempio «VaSo». Il punto senza
   barra vuol dire «un carattere qualsiasi».
2. Perché il modello ha un gruppo, e `findall` restituisce il contenuto del
   gruppo, che qui è solo `Tb|T`.
3. Senza `r`, Python trasforma `\b` nel carattere di controllo *backspace*, e
   il modello cerca un carattere che non c'è: nessun errore, nessun risultato.
4. No: dopo `intende` viene `v`, che è un carattere di parola, quindi lì non c'è
   un confine `\b`.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 3 · G4».
