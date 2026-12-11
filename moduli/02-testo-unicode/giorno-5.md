# Settimana 3 · Giorno 5 · Espressioni regolari per sostituire e leggere strutture

**Tempo:** circa un'ora: 30 minuti di lettura guidata, 25 di esercizi, 5 per il
diario e il ripasso.

**Alla fine di oggi saprai:**
- sostituire con `re.sub`, e usare le classi negate `[^...]`;
- estrarre i pezzi di un testo strutturato con i **gruppi**, numerati e con nome,
  e con `groupdict`;
- raggruppare senza catturare con `(?:...)`, e rendere facoltativo un pezzo intero;
- trasformare un testo qualsiasi in un modello sicuro con `re.escape`;
- leggere da cima a fondo `CLAUSE`, l'espressione regolare più lunga dei tuoi
  repository, e riscriverla.

Oggi si chiude la settimana: la seconda metà della lezione è una lettura guidata
di un file vero, e poi un ripasso.

---

## 1. Sostituire: `re.sub`

`re.sub(modello, sostituzione, testo)` restituisce una copia del testo in cui
**ogni** occorrenza del modello è stata sostituita. Il testo originale non
cambia (le stringhe non cambiano mai, ricordi?).

L'uso più frequente nei tuoi repository è ridurre ogni sequenza di spazi, tab e
ritorni a capo a uno spazio solo, per avere il testo di un elemento XML su una
riga pulita:

```python
>>> import re
>>> re.sub(r"\s+", " ", "vi pativa\n      grandemente,   come")
'vi pativa grandemente, come'
```

«Uno o più spazi di qualsiasi tipo» diventa «uno spazio». La stessa riga la
trovi in `conteggi_guard.py` (riga 95), in `catalogo.py` del repository
Bertolucci (riga 28) e in `gen_skos.py` del Castello (riga 26).

Altri due usi tipici, per costruire **chiavi di confronto** (mai sul testo
dell'edizione):

```python
>>> re.sub(r"['’]", "'", "l’anima e l'amore")
"l'anima e l'amore"
>>> re.sub(r"cio[èée]", "cioè", "cioe, cioé")
'cioè, cioè'
```

Il primo uniforma gli apostrofi; il secondo porta le varianti grafiche di
«cioè» a una forma sola.

## 2. Le classi negate: `[^...]`

Un accento circonflesso **subito dopo** la parentesi quadra aperta rovescia la
classe: `[^a-z]` vuol dire «un carattere qualsiasi che **non** sia una lettera
minuscola inglese».

```python
>>> re.sub(r"[^a-z]+", " ", "l’anima, cioè")
'l anima cio '
```

Ogni sequenza di caratteri che non sono `a-z` diventa uno spazio. La `è` di
«cioè» non è fra `a` e `z`, e sparisce anche lei: con le lettere accentate
bisogna elencarle esplicitamente. È quello che fa la funzione che leggiamo ora.

## 3. Nel tuo codice: `norm` di `verifica_specimen.py`

[verifica_specimen.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/verifica_specimen.py)
del repository Bertolucci controlla che lo specimen pubblico non riproduca per
intero i versi del componimento. Per confrontare i versi con il resto del testo
li porta tutti a una forma semplificata, con questa funzione (righe 35-38):

```python
def norm(s):
    s = (s or "").replace("▒", " ")
    s = re.sub(r"[^0-9a-zàèéìòóùü]+", " ", s.lower())
    return re.sub(r"\s+", " ", s).strip()
```

- **Riga 36**: `(s or "")` è l'idioma di mercoledì: se `s` è `None`, si usa la
  stringa vuota. Poi i caratteri di oscuramento `▒` diventano spazi.
- **Riga 37**: prima `s.lower()`, poi ogni sequenza di caratteri che non siano
  cifre, lettere inglesi o le sette vocali accentate dell'italiano diventa uno
  spazio. Punteggiatura, virgolette basse, trattini, apostrofi: tutto via.
- **Riga 38**: gli spazi multipli diventano uno, e `strip` toglie quelli ai lati.

```python
>>> re.sub(r"[^0-9a-zàèéìòóùü]+", " ", "«sì» — 1692!")
' sì 1692 '
```

Tre osservazioni da revisore, che adesso sei in grado di fare:

1. **La riga 36 è superflua.** Il carattere `▒` non è nella classe della riga 37,
   quindi verrebbe comunque trasformato in spazio. Non fa danni, ma chi legge si
   chiede perché ci sia: un commento lo spiegherebbe (forse è lì per
   chiarezza, per dire «l'oscuramento conta come separatore»).
2. **Le lettere fuori elenco spariscono.** Una `ï`, una `ç`, una `á` non sono
   nella classe, e diventano spazi:

   ```python
   >>> re.sub(r"[^0-9a-zàèéìòóùü]+", " ", "naïve")
   'na ve'
   ```

   Per i versi italiani di Bertolucci va bene; per un testo con parole
   straniere no.
3. **Manca la normalizzazione NFC.** Se un verso arrivasse in NFD, la `é`
   scomposta sarebbe una `e` più un accento combinante, e l'accento, che non è
   nella classe, diventerebbe uno spazio:

   ```python
   >>> re.sub(r"[^0-9a-zàèéìòóùü]+", " ", "perche\u0301")
   'perche '
   ```

   «perché» diventerebbe «perche», e il confronto con lo stesso verso in NFC
   fallirebbe. Nel primo esercizio di oggi scriverai la versione con NFC.

## 4. I gruppi: estrarre i pezzi

Finora i gruppi `( )` ti sono serviti per delimitare le alternative. La loro
seconda funzione è **catturare**: ricordano il pezzo di testo che hanno trovato,
e il match te lo restituisce.

Prendiamo un rinvio a una carta, come «c. 12v»: vogliamo il numero e il lato.

```python
>>> m = re.search(r"c\. (\d+)([rv])", "si legge a c. 12v, in margine")
>>> m.group()
'c. 12v'
>>> m.group(1)
'12'
>>> m.group(2)
'v'
>>> m.groups()
('12', 'v')
```

I gruppi si numerano da 1, contando le parentesi aperte da sinistra.
`group()` senza numero (o `group(0)`) è sempre l'occorrenza intera. `groups()`
li dà tutti insieme, in una tupla.

Con `findall` e più gruppi, ogni occorrenza diventa una tupla:

```python
>>> re.findall(r"c\. (\d+)([rv])", "c. 3r e c. 12v")
[('3', 'r'), ('12', 'v')]
```

### I gruppi con nome: `(?P<nome>...)`

I numeri vanno bene con due gruppi; con otto diventano illeggibili. Si può dare
un **nome** a ogni gruppo, scrivendo `?P<nome>` subito dopo la parentesi aperta:

```python
>>> m = re.search(r"c\. (?P<carta>\d+)(?P<lato>[rv])", "si legge a c. 12v, in margine")
>>> m.group("carta")
'12'
>>> m["lato"]
'v'
>>> m.groupdict()
{'carta': '12', 'lato': 'v'}
```

- `(?P<carta>\d+)` è un gruppo come `(\d+)`, ma si chiama `carta`. La `P` sta
  per *Python*, che ha inventato questa sintassi.
- `m["lato"]` è una scorciatoia per `m.group("lato")`.
- `m.groupdict()` restituisce un **dizionario** `{nome: testo trovato}`. È il
  modo più comodo per passare i risultati al resto del programma.

> **Attenzione: i gruppi catturano sempre testo.** `m["carta"]` è la stringa
> `'12'`, non il numero 12. Per fare conti va convertito con `int()` o
> `float()`, come hai fatto la settimana 1:
>
> ```python
> >>> float("0.700")
> 0.7
> >>> int("2.0")
> ValueError: invalid literal for int() with base 10: '2.0'
> ```
>
> `int` accetta solo testo che sia un intero; per i decimali serve `float`.

### I gruppi che non catturano: `(?:...)`

A volte le parentesi servono solo a raggruppare, non a catturare. Ricordi la
trappola di ieri con `findall`?

```python
>>> re.findall(r"(?:Tb|T)\d+", "Tb2 T3")
['Tb2', 'T3']
```

`(?:...)` è un gruppo che **non cattura**: delimita l'alternativa `Tb|T` ma non
conta come gruppo, quindi `findall` restituisce l'occorrenza intera.

Il suo uso più importante è rendere **facoltativo un pezzo intero**. Il `?` si
applica all'elemento che lo precede: dopo una lettera rende facoltativa la
lettera, dopo un gruppo rende facoltativo il gruppo. Un esempio che ritroverai
fra poco: dopo un'ancora può esserci, oppure no, un motivo fra parentesi.

```python
>>> re.search(r"N=bassa/0\.30(?: \([^)]*\))?;", "N=bassa/0.30 (dipendenza da Dio);").group()
'N=bassa/0.30 (dipendenza da Dio);'
>>> re.search(r"N=bassa/0\.30(?: \([^)]*\))?;", "N=bassa/0.30;").group()
'N=bassa/0.30;'
```

Il pezzo `(?: \([^)]*\))?` si legge dall'interno:

- `\(` e `\)` sono le parentesi tonde **vere**, con la barra perché le
  parentesi hanno un significato speciale;
- `[^)]*` è «zero o più caratteri che non siano una parentesi chiusa»: tutto il
  motivo, fino alla prima `)`;
- `(?: ...)` raggruppa spazio, parentesi aperta, motivo e parentesi chiusa;
- il `?` finale rende facoltativo l'intero gruppo.

## 5. `re.escape`: quando il modello viene dai dati

Ieri hai visto che per cercare un punto vero bisogna scrivere `\.`. Ma se il
testo da cercare non lo scrivi tu, perché viene da una tabella (una lista di
abbreviazioni, un vocabolario), non puoi aggiungere le barre a mano. Lo fa
`re.escape`, che mette una barra davanti a ogni carattere speciale:

```python
>>> re.escape("V.S.")
'V\\.S\\.'
>>> print(re.escape("S.(ta)"))
S\.\(ta\)
>>> re.findall(re.escape("V.S."), "V.S. e VaSo")
['V.S.']
```

(Nell'interprete le barre si vedono doppie, perché Python mostra la stringa nella
forma «da programmatore»; con `print` si vedono come sono.)

Nel tuo codice, `rubriche_bands_guard.py` del Castello cerca nel teiHeader
un elenco con un nome preso da una variabile, riga 95:

```python
    m = re.search(r'"' + re.escape(key) + r'"\s*:\s*\[([^\]]*)\]', text)
```

Il modello è costruito incollando pezzi: le virgolette, il nome **reso sicuro**
con `re.escape`, poi i due punti e una lista fra quadre. Qualunque carattere
contenga `key`, il modello resta corretto.

### Le abbreviazioni e il confine di parola

C'è una sottigliezza, quando si cercano abbreviazioni come parole intere. `\b`
è il confine fra un carattere di parola e uno che non lo è. Dopo il punto finale
di «Sig.» viene di solito uno spazio: punto e spazio non sono caratteri di
parola, quindi fra loro **non** c'è confine.

```python
>>> re.findall(r"\bSig\.\b", "il Sig. Conte")
[]
>>> re.findall(r"\bSig\.", "il Sig. Conte")
['Sig.']
```

Regola: `\b` all'inizio va sempre bene (le abbreviazioni cominciano con una
lettera); alla fine solo se l'abbreviazione finisce con una lettera o una cifra.
Per saperlo c'è `isalnum`, che conosci da mercoledì:

```python
>>> "Sig."[-1].isalnum()
False
>>> "ill.mo"[-1].isalnum()
True
```

### Ordinare per lunghezza: `sorted(..., key=len, reverse=True)`

Ultimo problema, molto filologico. Con la tabella `{"S.": "Santo", "S.ta":
"Santa"}`, se sciogli prima «S.», la «S.» dentro «S.ta» viene presa per
«Santo»:

```python
>>> re.sub(r"\bS\.", "Santo", "S.ta Teresa")
'Santota Teresa'
```

Bisogna sciogliere **prima le abbreviazioni più lunghe**. `sorted` sa ordinare
secondo un criterio diverso dall'ordine alfabetico, se gli dai una funzione con
`key=`: per ogni elemento calcola quella funzione, e ordina secondo il
risultato. Con `key=len` ordina per lunghezza; con `reverse=True` dalla più
lunga alla più corta:

```python
>>> sorted(["S.", "S.ta", "V.S."], key=len, reverse=True)
['S.ta', 'V.S.', 'S.']
```

Nota che `len` si scrive **senza parentesi**: non la stai chiamando tu, la stai
consegnando a `sorted`, che la chiamerà su ogni elemento. E se passi a `sorted`
un dizionario, ordina le sue chiavi. Con questi pezzi scriverai il terzo esercizio.

## 6. Lettura guidata: `CLAUSE` di `commenti_guard.py`

Ogni `<seg>` del Castello è preceduto da un commento XML che, fra le altre
cose, contiene la **clausola numerica** dell'indice d'impatto. Eccone uno vero,
dalla riga 13 del teiText (accorciato):

```xml
<!-- PRO1 DEDICA-OBBEDIENZA. Proemio del Libro: l'Io prende la penna per obbedienza
al padre; ... N=bassa/0.30; A=bassa/0.40; F=1 delimitazione -> I=0.333 low. -->
```

E uno più complesso (righe 2794-2797, accorciato anche questo), con i **motivi**
fra parentesi e la clausola spezzata su più righe:

```xml
<!-- C6 PRECISAZIONE DELL'INVESTITURA. Delimita internamente il senso dell'investitura
 divina: ... N=critica/0.90 (la rimozione esporrebbe a lettura edonistica
 dell'unione); A=alta/0.85 (restringe fortemente);
 F=2 precisatio -> I=0.760 high. ... -->
```

La guardia
[commenti_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/commenti_guard.py)
controlla che ogni clausola sia ben formata e coerente. Il cuore è un'unica
espressione regolare, alle righe 30-36:

```python
# clausola numerica canonica (i motivi tra parentesi sono facoltativi)
CLAUSE = re.compile(
    r"N=(?P<nb>critica|alta|media|bassa)/(?P<na>None|\d\.\d+)\s*(?:\([^)]*\))?\s*;\s*"
    r"A=(?P<ab>alta|media|bassa)/(?P<aa>None|\d\.\d+)\s*(?:\([^)]*\))?\s*;\s*"
    r"F=(?P<f>\d)\s+(?P<op>delimitazione|attenuatio|precisatio|riequilibrio|declaratio)"
    r"\s*(?:\([^)]*\))?\s*->\s*"
    r"I=(?P<I>\d\.\d+)\s+(?P<cl>low|medium|high|critical)")
```

A prima vista è un muro. Ma adesso conosci ogni mattone. Leggiamola in ordine.

**Come è scritta.** Fra le parentesi di `re.compile(...)` ci sono cinque stringhe
raw una dopo l'altra, senza `+`. Python attacca automaticamente le stringhe
scritte una accanto all'altra: è un modo per spezzare una stringa lunga su più
righe. Il modello vero è un'unica lunga riga.

**Riga 32, la banda N.**

| Pezzo | Significato |
|---|---|
| `N=` | il testo letterale `N=` |
| `(?P<nb>critica\|alta\|media\|bassa)` | gruppo `nb` (*N banda*): una delle quattro bande |
| `/` | la barra letterale |
| `(?P<na>None\|\d\.\d+)` | gruppo `na` (*N ancora*): la parola `None` oppure un decimale, «cifra, punto, cifre» |
| `\s*` | spazi facoltativi |
| `(?:\([^)]*\))?` | un motivo fra parentesi, facoltativo (paragrafo 4) |
| `\s*;\s*` | il punto e virgola, con spazi facoltativi intorno |

Perché l'ancora accetta `None`? Non perché sia valida, ma per poterla
**segnalare**. Se il modello non la accettasse, una clausola con `N=alta/None`
risulterebbe semplicemente «assente o malformata»; così invece la guardia la
riconosce e può dire esattamente che cosa non va (riga 89: «ancora N errata»).
È una scelta di progetto intelligente: un modello un po' più largo, per
messaggi d'errore più precisi.

**Riga 33, la banda A.** Stesso schema, con tre bande soltanto (`A` non ha
`critica`) e i gruppi `ab` e `aa`.

**Righe 34-35, F e l'operazione.**

| Pezzo | Significato |
|---|---|
| `F=(?P<f>\d)` | gruppo `f`: una sola cifra |
| `\s+` | almeno uno spazio (qui obbligatorio) |
| `(?P<op>delimitazione\|...\|declaratio)` | gruppo `op`: una delle cinque operazioni |
| `\s*(?:\([^)]*\))?\s*` | un motivo facoltativo |
| `->` | la freccia, letterale |
| `\s*` | spazi facoltativi |

**Riga 36, l'indice.** `I=(?P<I>\d\.\d+)` è il valore di I, sempre decimale
(niente `None` qui); poi `\s+` e `(?P<cl>low|medium|high|critical)`, la classe.

Detta a parole, `CLAUSE` accetta: «`N=` con una banda di N e la sua ancora (o
`None`), un motivo facoltativo, punto e virgola; `A=` con una banda di A e la
sua ancora (o `None`), un motivo facoltativo, punto e virgola; `F=` con una
cifra, almeno uno spazio, un'operazione, un motivo facoltativo, la freccia;
`I=` con un decimale, almeno uno spazio, una classe».

**Come si usa.** Le righe 72-87 della guardia:

```python
for coms, sid in pairs:
    raw = coms[-1]                       # blocco che porta la clausola N/A/F->I
    c = " ".join(raw.split())
    ...
    m = CLAUSE.search(c)
    if not m:
        errors.append("%s: clausola N/A/F->I assente o malformata" % where)
        continue
    nb, na, ab, aa = m["nb"], m["na"], m["ab"], m["aa"]
    Fv, op, I, cl = int(m["f"]), m["op"], float(m["I"]), m["cl"]
```

- **Riga 74**: `" ".join(raw.split())` è un trucco che conosci da mercoledì:
  `split()` senza argomenti spezza a ogni sequenza di spazi, compresi i ritorni
  a capo, e `join` rimette insieme con uno spazio solo. Così la clausola del
  commento C6, spezzata su tre righe, diventa una riga sola. Fa lo stesso lavoro
  di `re.sub(r"\s+", " ", raw)`, senza espressioni regolari.
- **Riga 82**: `search`, non un confronto esatto: la clausola sta in mezzo a
  una descrizione lunga, e basta trovarla.
- **Righe 83-85**: nessun match, nessuna clausola valida: errore, e si passa al
  commento successivo con `continue`.
- **Righe 86-87**: i gruppi con nome, letti con la forma `m["nome"]`. `f` diventa
  intero, `I` decimale; le ancore `na` e `aa` restano testo, perché potrebbero
  essere `None` e `float("None")` darebbe errore. Vengono convertite più sotto,
  alla riga 89, solo dopo aver controllato che non siano `None`.

Il resto della guardia (righe 88-105) usa questi valori per i controlli di
coerenza: ancore giuste per la banda, `F` coerente con l'operazione, classe
coerente con `I`, `I` del commento uguale a quella della `<fs>`. Sono confronti
fra numeri e dizionari: tutto materiale delle settimane scorse.

**Prova tu.** Nell'interprete, copia `CLAUSE` (con `import re` prima) e provala
sulla clausola del commento PRO1:

```python
>>> CLAUSE.search("PRO1 DEDICA-OBBEDIENZA. N=bassa/0.30; A=bassa/0.40; F=1 delimitazione -> I=0.333 low.").groupdict()
{'nb': 'bassa', 'na': '0.30', 'ab': 'bassa', 'aa': '0.40', 'f': '1', 'op': 'delimitazione', 'I': '0.333', 'cl': 'low'}
```

Poi prova a rompere la clausola in modi diversi (togli un punto e virgola,
scrivi `altissima`, scrivi `F=2precisatio` senza spazio) e prevedi ogni volta
se `search` troverà qualcosa.

## 7. Gli esercizi di oggi

Sezione `G5` di `esercizi.py`.

```bash
pytest moduli/02-testo-unicode -k g5
```

### Esercizio 1 · `normalizza_confronto`

È `norm` di `verifica_specimen.py`, con la normalizzazione NFC in più e senza la
riga superflua del `▒` (i test controllano che `▒` diventi comunque uno spazio).

```python
    s = unicodedata.normalize("NFC", ___)
    s = re.sub(r"[^0-9a-zàèéìòóùü]+", " ", ___)
    return re.sub(___, " ", s).strip()
```

<details>
<summary>Suggerimento</summary>

`s or ""` (per `None`), `s.lower()`, `r"\s+"`.
</details>

### Esercizio 2 · `leggi_clausola`

Riscrivi `CLAUSE` e usala. Rispetto all'originale ci sono due differenze: le
ancore non possono essere `None` (una clausola con `None` è semplicemente
assente) e il risultato è un dizionario con i valori già convertiti: `na`,
`aa` e `I` decimali, `f` intero.

Invece di cinque stringhe una dopo l'altra, costruisci il modello **a pezzi con
nome**, incollandoli con `+`: è più facile da leggere e da correggere.

```python
    n = r"N=(?P<nb>critica|alta|media|bassa)/(?P<na>\d\.\d+)"
    a = r"A=(?P<ab>___)/(?P<aa>\d\.\d+)"
    f = r"F=(?P<f>\d)\s+(?P<op>___)"
    i = r"I=(?P<I>___)\s+(?P<cl>___)"
    motivo = r"\s*(?:\([^)]*\))?\s*"
    modello = n + motivo + r";\s*" + a + motivo + r";\s*" + f + motivo + r"->\s*" + i
    m = re.search(modello, testo)
    if m is None:
        return ___
    d = m.___()
    d["na"] = float(d["na"])
    ...
    return d
```

<details>
<summary>Suggerimento 1 · i pezzi</summary>

Le bande di A sono tre: `alta|media|bassa`. Le operazioni cinque:
`delimitazione|attenuatio|precisatio|riequilibrio|declaratio`. `I` è un decimale
`\d\.\d+`, la classe è `low|medium|high|critical`.
</details>

<details>
<summary>Suggerimento 2 · il resto</summary>

`return None`; `d = m.groupdict()`; poi quattro conversioni:

```python
    d["na"] = float(d["na"])
    d["aa"] = float(d["aa"])
    d["f"] = int(d["f"])
    d["I"] = float(d["I"])
    return d
```

Un dizionario restituito da `groupdict` si modifica come ogni altro dizionario.
</details>

### Esercizio 3 · `espandi`

Scioglie le abbreviazioni secondo una tabella `{abbreviazione: scioglimento}`.
Mette insieme tutto il paragrafo 5: per ogni abbreviazione, dalla più lunga alla
più corta, costruisci il modello e sostituisci.

```python
    for abbreviazione in sorted(abbreviazioni, key=___, reverse=___):
        modello = r"\b" + re.___(abbreviazione)
        if abbreviazione[-1].___():
            modello = modello + r"\b"
        testo = re.sub(modello, abbreviazioni[___], testo)
    return testo
```

Nota la riga `testo = re.sub(...)`: a ogni giro il testo viene sostituito dalla
sua versione con un'abbreviazione in meno, e il giro successivo lavora su
quella.

<details>
<summary>Suggerimento · i buchi</summary>

`len`, `True`, `escape`, `isalnum`, `abbreviazione`.
</details>

> **Limiti di questa funzione.** Va bene per un primo spoglio, non per
> un'edizione. Uno scioglimento potrebbe contenere a sua volta un'abbreviazione
> della tabella, che verrebbe sciolta al giro successivo; e in un'edizione TEI lo
> scioglimento non sostituisce l'abbreviazione, ma le affianca in
> `<choice><abbr>...</abbr><expan>...</expan></choice>`. Lo faremo con lxml.

## 8. Ripasso della settimana

Prima del diario, dieci minuti per rimettere in fila la settimana. Rispondi a
mente, poi controlla.

1. Che cos'è un code point, e come si passa da un carattere al suo code point e
   viceversa?
2. Che differenza c'è fra NFC e NFD? Quale forma usano i tuoi progetti?
3. Che cosa fa `encoding="utf-8-sig"` in lettura e in scrittura?
4. Perché `"\u200b".isspace()` è `False`, e come trovi lo spazio a larghezza zero?
5. Che cosa restituisce `re.findall` se il modello ha un gruppo? E se ne ha due?
6. A che cosa servono `(?P<nome>...)` e `(?:...)`?

<details>
<summary>Risposte</summary>

1. Il numero che Unicode assegna a un carattere. `ord("è")` dà 232; `chr(232)`
   dà `"è"`. In notazione esadecimale si scrive `U+00E8`.
2. NFC compone le lettere accentate in un solo code point; NFD le scompone in
   lettera più segno combinante. I tuoi progetti usano NFC, e una guardia lo
   controlla.
3. In lettura toglie il BOM se c'è (e non fa niente se manca); in scrittura lo
   aggiunge. Si usa con i CSV destinati a Excel.
4. Perché per Unicode non è uno spazio ma un carattere di formato (categoria
   `Cf`). Lo trovi con `unicodedata.category(c) == "Cf"`, o cercando
   direttamente `"\u200b"`.
5. Con un gruppo, la lista dei contenuti del gruppo; con due, una lista di tuple.
6. Il primo cattura un pezzo e gli dà un nome, da leggere con `m["nome"]` o
   `groupdict()`; il secondo raggruppa senza catturare, per esempio per rendere
   facoltativo un pezzo intero.
</details>

## 9. Verifica e diario

1. Nella riga 74 di `commenti_guard.py`, a che cosa serve `" ".join(raw.split())`?
2. Perché le ancore `na` e `aa` non vengono convertite in `float` alla riga 87,
   come `I`?
3. Perché `espandi` scioglie prima le abbreviazioni più lunghe?
4. Dove avresti dovuto aggiungere `unicodedata.normalize` in `norm`, e perché?

<details>
<summary>Risposte</summary>

1. A ridurre a uno spazio solo ogni sequenza di spazi e ritorni a capo, così una
   clausola spezzata su più righe diventa una riga sola e `CLAUSE` la trova.
2. Perché possono valere `None`, e `float("None")` darebbe errore: prima si
   controlla, poi si converte (riga 89).
3. Perché un'abbreviazione corta può essere l'inizio di una più lunga («S.» in
   «S.ta»): sciogliendola per prima si rovinerebbe quella lunga.
4. All'inizio, prima di `lower` e di `re.sub`: in NFD gli accenti combinanti non
   sono nella classe e diventerebbero spazi.
</details>

Nel diario, alla voce «Settimana 3 · G5», scrivi a parole tue che cosa accetta
`CLAUSE`, senza guardare il paragrafo 6. Poi aggiungi le cose della settimana
che non ti sono ancora chiare: lunedì prossimo si comincia da lì.
