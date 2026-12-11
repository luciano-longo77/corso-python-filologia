# Settimana 3 · Giorno 1 · Caratteri e code point: NFC e NFD

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa vede Python quando guarda un carattere: un *code point*, cioè un numero;
- passare da un carattere al suo numero e viceversa con `ord` e `chr`, e scrivere
  quel numero nella notazione `U+00E8` che trovi in ogni tabella Unicode;
- chiedere a Python il nome ufficiale di un carattere con il modulo `unicodedata`;
- perché due «perché» identici a schermo possono essere diversi per Python, e che
  cosa sono le forme **NFC** e **NFD**;
- normalizzare un testo, e leggere riga per riga la guardia NFC del Castello.

---

## 1. Il problema: due parole uguali che non sono uguali

Immagina questa scena. Nel teiText del Castello cerchi la parola «perché» con
uno script, o con un'espressione XPath. Sai che c'è, la vedi nel file. Lo script
risponde: zero occorrenze.

Oppure: la CI del repository `castello-dell-anima-edizione` diventa rossa con il
messaggio `File non in forma Unicode NFC`, e aprendo il file non vedi niente di
strano. Ogni lettera è al suo posto.

In tutti e due i casi il file non ha niente che si veda. Il problema sta sotto,
nel modo in cui le lettere accentate sono registrate. Oggi impari a guardare
sotto: è la competenza che separa chi «usa» un testo digitale da chi lo
governa, ed è la ragione per cui questo modulo è, per un filologo, il più
importante dopo lxml.

## 2. Che cos'è un carattere per Python

Per te una «è» è una lettera. Per il computer è un **numero**. Esiste un grande
catalogo internazionale, **Unicode**, che assegna un numero a ogni carattere di
ogni sistema di scrittura: le lettere latine, greche, ebraiche, gli ideogrammi
cinesi, la *s* lunga, le note musicali, gli emoji. Quel numero si chiama
**code point** (punto di codice).

Una stringa Python è una sequenza di code point. Due funzioni fanno da ponte fra
il carattere e il suo numero:

```python
>>> ord("a")
97
>>> ord("è")
232
>>> chr(232)
'è'
```

- `ord` (da *ordinal*) riceve **un** carattere e restituisce il suo code point;
- `chr` (da *character*) fa il contrario: riceve un numero e restituisce il carattere.

Se a `ord` passi più di un carattere, Python protesta:

```python
>>> ord("è?")
TypeError: ord() expected a character, but string of length 2 found
```

E `len`, che conosci, conta proprio i code point:

```python
>>> len("anima")
5
```

Tienilo a mente: `len` conta i code point, **non** le lettere che vedi. Fra
poco scoprirai perché la differenza conta.

**Prova tu.** Chiedi a Python il code point dell'apostrofo dritto `'` (quello
della tastiera) e dell'apostrofo tipografico `’` (quello che Word mette da
solo). Sono uguali?

```python
>>> ord("'")
39
>>> ord("’")
8217
```

Due caratteri diversi, che a colpo d'occhio si confondono. Nel teiText del
Castello ci sono tutti e due: nella stessa pagina trovi «s'intende» e
«s’intende». Ci torneremo il giorno 4.

## 3. La notazione U+00E8: i numeri in esadecimale

Nelle tabelle Unicode, nei programmi come oXygen e in ogni discussione tecnica,
i code point non si scrivono come `232` ma come `U+00E8`. Sono lo stesso numero,
scritto in **esadecimale**, cioè in base 16.

Contiamo normalmente in base 10, con dieci cifre (0-9). La base 16 ha sedici
cifre: 0-9 e poi A, B, C, D, E, F, che valgono 10, 11, 12, 13, 14, 15. Non devi
saper fare i conti in esadecimale: ti basta sapere che è un altro modo di
scrivere lo stesso numero, più comodo per i computer. In Python un numero
esadecimale si scrive con il prefisso `0x`:

```python
>>> 0xe8
232
>>> hex(232)
'0xe8'
```

Per ottenere la notazione `U+00E8` ci servono due cose che le f-string sanno
già fare. La settimana scorsa hai usato formati come `{nome:<12}`; eccone altri due:

```python
>>> f"{232:X}"
'E8'
>>> f"{232:04X}"
'00E8'
>>> f"U+{ord('è'):04X}"
'U+00E8'
```

- `X` vuol dire «scrivi il numero in esadecimale, con le lettere maiuscole»
  (`x` minuscola darebbe `e8`);
- `04` vuol dire «almeno 4 cifre, riempiendo con zeri a sinistra». Se il numero
  ne ha bisogno di più, le usa: «almeno» non tronca mai.

> **Attenzione alle virgolette.** Nell'ultima riga la f-string è fra virgolette
> doppie, quindi dentro le graffe la «è» va fra virgolette semplici. Se usi le
> doppie anche dentro, le versioni di Python precedenti alla 3.12 danno
> `SyntaxError`.

Si può fare anche il percorso inverso: dentro una stringa, `\u` seguito da
**quattro** cifre esadecimali inserisce il carattere con quel code point.

```python
>>> "\u00e8"
'è'
>>> "l\u2019anima"
'l’anima'
```

È il modo più sicuro per scrivere nel codice un carattere invisibile o
ambiguo: nessuno potrà scambiare `"\u2019"` per un apostrofo dritto. Per i
pochi caratteri oltre `FFFF` (per esempio i simboli musicali) si usa `\U`
maiuscola con **otto** cifre: `"\U0001D11E"` è la chiave di violino.

## 4. Il nome di ogni carattere: `unicodedata`

Unicode non dà solo un numero a ogni carattere, ma anche un **nome** ufficiale,
in inglese e in maiuscolo. Python lo conosce, nel modulo `unicodedata` della
libreria standard:

```python
>>> import unicodedata
>>> unicodedata.name("è")
'LATIN SMALL LETTER E WITH GRAVE'
>>> unicodedata.name("’")
'RIGHT SINGLE QUOTATION MARK'
>>> unicodedata.name("'")
'APOSTROPHE'
```

Leggi l'ultimo esempio con attenzione: per Unicode l'apostrofo tipografico è
una *virgoletta semplice di chiusura*, e l'unico che si chiama davvero
«apostrofo» è quello dritto. È una delle ragioni per cui i progetti di edizione
devono decidere e dichiarare quale usano.

Alcuni caratteri, come il ritorno a capo, non hanno un nome:

```python
>>> unicodedata.name("\n")
ValueError: no such name
```

Per non fermarsi con un errore si può passare un secondo valore, che viene
restituito al posto del nome mancante. È lo stesso meccanismo di `d.get(chiave,
predefinito)` della settimana scorsa:

```python
>>> unicodedata.name("\n", "?")
'?'
```

`unicodedata.name` è lo strumento diagnostico più utile del modulo. Quando un
testo si comporta in modo strano, la prima cosa da fare è chiedere a Python il
nome di ogni suo carattere: lo farai nel secondo esercizio di oggi.

## 5. Una lettera, due scritture

Ecco il cuore della lezione. In Unicode la «è» si può scrivere in **due** modi:

1. con **un** code point, U+00E8, `LATIN SMALL LETTER E WITH GRAVE`: la lettera
   accentata già «composta»;
2. con **due** code point: U+0065, la `e` semplice, seguita da U+0300,
   `COMBINING GRAVE ACCENT`, un accento *combinante*, cioè un segno che non sta
   da solo ma si appoggia sulla lettera che lo precede.

A schermo il risultato è identico. Per Python no. Prova (la `\u0301` è l'accento
acuto combinante):

```python
>>> a = "perch\u00e9"
>>> b = "perche\u0301"
>>> print(a, b)
perché perché
>>> a == b
False
>>> len(a)
6
>>> len(b)
7
```

Le due parole si stampano uguali, ma non sono uguali e non hanno nemmeno la
stessa lunghezza. Guardale dentro, carattere per carattere:

```python
>>> [f"U+{ord(c):04X}" for c in a]
['U+0070', 'U+0065', 'U+0072', 'U+0063', 'U+0068', 'U+00E9']
>>> [f"U+{ord(c):04X}" for c in b]
['U+0070', 'U+0065', 'U+0072', 'U+0063', 'U+0068', 'U+0065', 'U+0301']
```

È una list comprehension come quelle della settimana scorsa: per ogni carattere
`c` della stringa, calcola la sua notazione `U+`. Ora la differenza è evidente:
`a` finisce con U+00E9 (é composta), `b` con U+0065 U+0301 (e più accento acuto).

E la ricerca? Anche lei fallisce:

```python
>>> "é" in b
False
```

Ecco spiegata la scena del paragrafo 1: lo script cercava la «é» composta, e
nel file c'era quella scomposta.

Le due forme hanno un nome:

- **NFC** (*Normalization Form Composed*): le lettere accentate sono composte,
  un code point ciascuna, ogni volta che esiste la forma composta;
- **NFD** (*Normalization Form Decomposed*): tutto è scomposto in lettera base
  più segni combinanti.

Da dove arriva la forma scomposta? Non la scrivi tu: arriva da strumenti.
Sui Mac i nomi dei file vengono spesso registrati scomposti; certi programmi la
producono quando copi testo da un PDF; alcuni strumenti di OCR e di
trascrizione la usano internamente. Basta un copia e incolla perché un file in
NFC si ritrovi con qualche parola in NFD, senza che nessuno se ne accorga.

> **Perché `ascii()` è tuo amico.** Quando vuoi *vedere* che cosa c'è davvero in
> una stringa, `print(ascii(s))` scrive ogni carattere non inglese come codice:
>
> ```python
> >>> print(ascii(a))
> 'perch\xe9'
> >>> print(ascii(b))
> 'perche\u0301'
> ```
>
> (`\xe9` è un altro modo di scrivere `\u00e9`, usato da Python per i code point
> sotto 256.) Adesso la differenza salta all'occhio.

## 6. Normalizzare: `unicodedata.normalize`

Per mettere d'accordo le due forme, si **normalizza**: si porta tutto il testo
nella stessa forma. La funzione è `unicodedata.normalize(forma, testo)`:

```python
>>> unicodedata.normalize("NFC", b) == a
True
>>> unicodedata.normalize("NFD", a) == b
True
```

- `normalize("NFC", ...)` compone tutto quello che si può comporre;
- `normalize("NFD", ...)` scompone tutto.

Se il testo è già nella forma richiesta, `normalize` lo restituisce identico.
Per questo il modo più semplice di chiedere «questo testo è in NFC?» è
confrontarlo con la sua versione normalizzata:

```python
>>> b == unicodedata.normalize("NFC", b)
False
>>> a == unicodedata.normalize("NFC", a)
True
```

Python ha anche una funzione apposita, `unicodedata.is_normalized("NFC", b)`, che
risponde allo stesso modo. Va benissimo; nei tuoi repository però troverai
sempre la prima forma, ed è bene saperla leggere.

**Quale forma scegliere?** Per un'edizione: **NFC**. È la forma raccomandata per
il web e per XML, è quella che producono quasi tutte le tastiere, ed è più
compatta. La regola dei tuoi progetti è già questa: tutti i file TEI in NFC,
garantiti da una guardia.

> **Da non fare mai su un testo d'edizione: NFKC e NFKD.** Esistono altre due
> forme, con la K di *compatibility*. Non si limitano a comporre o scomporre:
> sostituiscono i caratteri «di variante» con quelli «normali». Guarda che cosa
> fanno alla *s* lunga e alla legatura *fi*:
>
> ```python
> >>> unicodedata.normalize("NFC", "ſ")
> 'ſ'
> >>> unicodedata.normalize("NFKC", "ſ")
> 's'
> >>> unicodedata.normalize("NFKC", "ﬁ")
> 'fi'
> ```
>
> NFC lascia la *s* lunga com'è; NFKC la trasforma in *s* tonda. Su una
> trascrizione diplomatica sarebbe una normalizzazione grafica silenziosa,
> cioè un errore editoriale. Se un codice scritto con l'AI ti propone `NFKC`,
> fermati e chiediti se vuoi davvero perdere quelle distinzioni.

**Prova tu.** Quanti code point ha «più però» in NFD? Prima prevedilo, poi
controlla:

```python
>>> len(unicodedata.normalize("NFD", "più però"))
10
```

(Otto caratteri visibili, più due accenti combinanti.)

## 7. Nel tuo codice: la guardia NFC

Tutta la storia di oggi è condensata in uno dei tuoi file più brevi,
[guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py)
del repository `castello-dell-anima-edizione`. Il workflow `validate.yml` lo
lancia su ogni cartella di dati. Eccolo per intero (righe 1-17):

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

Riga per riga:

- **Riga 1**, lo *shebang*, e **righe 2-3**, la docstring: le conosci dalla
  settimana 1.
- **Riga 4**: quattro import sulla stessa riga. Funziona, ma ruff la segnala
  (`E401`): la convenzione è un import per riga. `unicodedata` è il modulo di oggi.
- **Riga 5**: la cartella da controllare, presa dagli argomenti, oppure `"."`
  (la cartella corrente). La forma `x if condizione else y` è un `if`/`else`
  scritto su una riga sola: «`sys.argv[1]` se c'è almeno un argomento, altrimenti `"."`».
- **Riga 6**: costruisce la lista ordinata dei file `.xml` e `.odd` della
  cartella. `glob` e `os.path.join` li vedremo la settimana prossima, insieme ai
  loro equivalenti moderni con `pathlib`.
- **Riga 7**: una lista vuota dove raccogliere i file colpevoli.
- **Riga 9**: legge il file come testo, dichiarando la codifica UTF-8. Nota che
  il file si apre con `open(...)` ma non si chiude esplicitamente; la settimana
  prossima vedremo `with open(...)` e `Path.read_text`, che se ne occupano da
  soli. Qui funziona lo stesso, perché lo script è breve.
- **Riga 10**: ecco il test del paragrafo 6. «Se il testo è diverso dalla sua
  versione NFC», cioè se contiene almeno un carattere non composto...
- **Riga 11**: ...il file va nella lista dei colpevoli.
- **Righe 12-16**: se la lista non è vuota, stampa l'annotazione `::error::` per
  GitHub, l'elenco dei file, ed esce con codice 1: la X rossa.
- **Riga 17**: altrimenti un messaggio di successo, con il numero di file
  controllati.

Nota che cosa la guardia **non** fa: non corregge il file, non ti dice nemmeno
*quale* parola è scomposta. Ti dice solo che il file non è in NFC. Per trovare
la parola servono gli strumenti di oggi: `ascii()`, oppure `scheda` (il tuo
secondo esercizio).

> **La stessa guardia, ricopiata.** Nel repository `castello-anima-TEI-IA` lo
> stesso controllo è scritto direttamente dentro il workflow
> [validate-text.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/validate-text.yml)
> (righe 56-68), e di nuovo in `validate-variants.yml`. Tre copie della stessa
> logica: è il genere di ripetizione che la settimana 8 impareremo a togliere.

> **Come si corregge un file non NFC?** Basta leggere il testo, normalizzarlo
> con `unicodedata.normalize("NFC", testo)` e riscriverlo. È un'operazione
> sicura: NFC non cambia il testo, solo il modo di registrarlo. La scrittura dei
> file è l'argomento della settimana prossima.

## 8. Gli esercizi di oggi

Apri `moduli/02-testo-unicode/esercizi.py`, sezione `G1`. In cima al file trovi
già `import unicodedata`. Lancia i test con:

```bash
pytest moduli/02-testo-unicode -k g1
```

### Esercizio 1 · `punti_di_codice`

Riceve una stringa e restituisce la lista dei suoi code point in notazione
`U+XXXX`, con almeno quattro cifre esadecimali maiuscole. Hai già visto quasi
tutto nel paragrafo 5.

<details>
<summary>Suggerimento</summary>

Una list comprehension: per ogni carattere `c` di `s`, la f-string
`f"U+{ord(c):04X}"`.

```python
    return [f"U+{ord(c):04X}" for c in s]
```

Un test controlla anche un carattere oltre `FFFF`: con `04X` escono cinque
cifre, `U+1D11E`, perché «almeno quattro» non tronca.
</details>

### Esercizio 2 · `scheda`

Come il precedente, ma ogni elemento contiene anche il nome Unicode del
carattere, separato da uno spazio: `"U+0300 COMBINING GRAVE ACCENT"`. Se il
carattere non ha nome, al posto del nome va `"?"`.

È la tua prima funzione diagnostica: quando un testo si comporta in modo strano,
`print(scheda(testo))` ti dice esattamente che cosa contiene.

<details>
<summary>Suggerimento 1</summary>

Il nome si ottiene con `unicodedata.name(c, "?")`: il secondo valore è quello
che si usa quando il nome manca (paragrafo 4).
</details>

<details>
<summary>Suggerimento 2</summary>

Dentro la f-string le virgolette del `"?"` devono essere diverse da quelle
esterne:

```python
    return [f"U+{ord(c):04X} {unicodedata.name(c, '?')}" for c in s]
```
</details>

### Esercizio 3 · `e_nfc`

Vero se la stringa è già in NFC. Una riga: è il test della riga 10 di
`guardia_nfc.py`, rovesciato (lì si chiede se è *diversa*, qui se è *uguale*).

<details>
<summary>Suggerimento</summary>

```python
    return s == unicodedata.normalize("NFC", s)
```
</details>

### Esercizio 4 · `testi_non_nfc`

Riceve un dizionario `{nome_file: contenuto}` e restituisce i nomi dei file non
in NFC, in ordine alfabetico. È la guardia NFC, senza la parte che legge i file
dal disco: quella la aggiungeremo la settimana prossima.

Puoi scriverla con un ciclo, come nella guardia:

```python
    cattivi = []
    for nome, contenuto in testi.___():
        if not ___(contenuto):
            cattivi.append(___)
    return ___(cattivi)
```

<details>
<summary>Suggerimento 1 · i buchi</summary>

`items`, `e_nfc` (la funzione che hai appena scritto), `nome`, `sorted`.
</details>

<details>
<summary>Suggerimento 2 · in una riga</summary>

Quando i test sono verdi, prova a riscriverla con un'espressione generatrice
dentro `sorted`, come hai fatto la settimana scorsa con `any` e `join`:

```python
    return sorted(nome for nome, contenuto in testi.items() if not e_nfc(contenuto))
```

Le due versioni sono equivalenti: scegli quella che ti è più facile rileggere.
</details>

## 9. Verifica e diario

1. Che cosa restituisce `ord("’") == ord("'")`?
2. Due stringhe si stampano identiche ma `==` dà `False`. Quali sono le due
   prime cose da guardare?
3. Hai un file in NFD. Normalizzarlo in NFC cambia il testo dell'edizione?
4. Perché non si usa mai NFKC su una trascrizione?

<details>
<summary>Risposte</summary>

1. `False`: l'apostrofo dritto è U+0027 (39), quello tipografico U+2019 (8217).
2. La lunghezza (`len`) e i code point, per esempio con `print(ascii(s))` o con
   la tua funzione `scheda`. Quasi sempre si trova una forma scomposta o un
   carattere sosia (apostrofi, spazi).
3. No: cambia solo il modo in cui le lettere accentate sono registrate. A
   schermo, in stampa e per il lettore il testo resta identico.
4. Perché sostituisce i caratteri di variante con quelli comuni (la *s* lunga
   diventa *s*, le legature si sciolgono): è una normalizzazione grafica
   nascosta, che cancella distinzioni che il filologo vuole conservare.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 3 · G1».
