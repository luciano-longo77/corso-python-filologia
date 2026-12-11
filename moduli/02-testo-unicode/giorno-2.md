# Settimana 3 · Giorno 2 · Byte, codifiche e BOM

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- la differenza fra **testo** (code point) e **byte** (quello che sta davvero sul disco);
- trasformare l'uno negli altri con `encode` e `decode`, e perché in UTF-8 una
  «è» occupa due byte;
- riconoscere al primo sguardo il testo letto con la codifica sbagliata
  («perchÃ©», «lâ€™anima») e l'errore `UnicodeDecodeError`;
- che cos'è il **BOM** che Excel mette all'inizio dei file, e come lo tratta la
  codifica `utf-8-sig`;
- perché `xlsx_to_csv.py` legge e scrive i CSV proprio in `utf-8-sig`.

---

## 1. Sul disco non ci sono lettere

Ieri hai visto che per Python un carattere è un numero, il code point. Ma un
file sul disco non contiene nemmeno code point: contiene **byte**. Un byte è un
numero piccolo, da 0 a 255. Un file, qualunque file (un XML, un'immagine, un
xlsx), è una lunga fila di byte.

I code point invece arrivano a più di un milione. Come si mette un numero come
8217 (l'apostrofo tipografico) in caselle che arrivano solo a 255? Serve una
regola che trasformi ogni code point in uno o più byte, e che permetta di fare
il cammino inverso. Questa regola si chiama **codifica** (*encoding*).

Le codifiche sono molte. Quelle che incontrerai:

| Codifica | Che cosa sa scrivere | Dove la trovi |
|---|---|---|
| `utf-8` | tutto Unicode | XML, TEI, GitHub, il web: lo standard di oggi |
| `cp1252` | circa 250 caratteri dell'Europa occidentale | Windows, file vecchi, Excel |
| `latin-1` | i primi 256 code point | file vecchi, alcuni server |
| `ascii` | solo 128 caratteri, niente accenti | protocolli antichi |

Il punto decisivo è questo: **i byte da soli non dicono in quale codifica sono
scritti**. Chi legge deve saperlo, o indovinarlo. Quando indovina male, il testo
esce storpiato. È tutto qui il problema delle codifiche.

## 2. I byte in Python

Python ha un tipo apposta per le sequenze di byte, `bytes`. Si scrive come una
stringa, ma con una `b` davanti:

```python
>>> type(b"abc")
<class 'bytes'>
>>> b"Teresa"
b'Teresa'
```

Dentro `b"..."` si possono scrivere direttamente solo i caratteri inglesi
semplici. Ogni altro byte si scrive con `\x` seguito da due cifre esadecimali:
`b"\xc3\xa8"` sono due byte, che valgono `0xc3` (195) e `0xa8` (168).

Se prendi un elemento di un `bytes` con l'indice, ottieni un numero, non un
carattere:

```python
>>> b"abc"[0]
97
>>> list(b"\xc3\xa8")
[195, 168]
```

E i byte hanno molti dei metodi delle stringhe, a patto di dare loro altri byte:

```python
>>> b"abc".startswith(b"ab")
True
```

## 3. Dal testo ai byte e ritorno: `encode` e `decode`

Due metodi fanno il passaggio:

- `testo.encode("utf-8")`: dal testo ai byte (*codificare*);
- `dati.decode("utf-8")`: dai byte al testo (*decodificare*).

```python
>>> "città".encode("utf-8")
b'citt\xc3\xa0'
>>> b"citt\xc3\xa0".decode("utf-8")
'città'
```

Guarda il risultato del primo: le quattro lettere `citt` restano uguali, un
byte ciascuna; la `à` diventa **due** byte, `\xc3\xa0`. È così che funziona
UTF-8: i caratteri inglesi occupano un byte, le lettere accentate due, altri
caratteri tre o quattro.

```python
>>> len("città")
5
>>> len("città".encode("utf-8"))
6
>>> "’".encode("utf-8")
b'\xe2\x80\x99'
```

L'apostrofo tipografico occupa tre byte. Per vedere i byte in modo più leggibile
c'è il metodo `hex`, che li scrive in esadecimale separati da uno spazio:

```python
>>> "è".encode("utf-8").hex(" ")
'c3 a8'
```

**Prova tu.** Ricordi le due «è» di ieri? Quanti byte occupa quella scomposta?

```python
>>> "e\u0300".encode("utf-8")
b'e\xcc\x80'
```

Tre byte: uno per la `e`, due per l'accento combinante. Lo stesso testo a
schermo, lunghezze diverse sul disco. Nel terzo esercizio di oggi scriverai una
funzione che misura le due cose insieme.

> **Due tipi diversi, che non si mescolano.** Una stringa e un `bytes` non sono
> mai uguali, anche quando sembrano la stessa cosa:
>
> ```python
> >>> "abc" == b"abc"
> False
> ```
>
> Se una funzione si aspetta testo e riceve byte (o viceversa), di solito
> protesta con un `TypeError`. Quando lo vedi, chiediti: ho già decodificato?

## 4. Quando la codifica è sbagliata

Che cosa succede se byte scritti in UTF-8 vengono letti come `cp1252`, la
codifica storica di Windows? Python non può accorgersene, perché per `cp1252`
ogni byte è un carattere valido. Ottiene però caratteri sbagliati:

```python
>>> "perché".encode("utf-8").decode("cp1252")
'perchÃ©'
>>> "l’anima".encode("utf-8").decode("cp1252")
'lâ€™anima'
```

Questo testo storpiato ha un nome, **mojibake** (dal giapponese, «caratteri
trasformati»), e l'hai certamente già visto: è quello che compare quando apri in
Excel un CSV con gli accenti, o in un vecchio programma un file salvato altrove.
Impara a riconoscerlo, perché la diagnosi è immediata: **`Ã` seguita da un
altro segno è quasi sempre una lettera accentata in UTF-8 letta come
`cp1252`**, e `â€™` è un apostrofo tipografico. Il testo non è perso: i byte
sono giusti, è sbagliata la lettura.

Il caso opposto è più rumoroso. Byte scritti in `cp1252` letti come UTF-8:

```python
>>> "perché".encode("cp1252")
b'perch\xe9'
>>> b"perch\xe9".decode("utf-8")
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xe9 in position 5: unexpected end of data
```

Qui Python si ferma con un errore, perché UTF-8 ha regole precise e quei byte
non le rispettano. Il messaggio si legge così: il byte `0xe9`, in posizione 5
(si conta da 0), non può essere decodificato. È quasi sempre il segnale di un
file che **non** è in UTF-8.

> **Perché `encoding="utf-8"` sempre.** Ora capisci la regola della settimana 1.
> Se scrivi `Path(f).read_text()` senza codifica, Python usa quella predefinita
> del sistema: su Mac e Linux è UTF-8, ma su Windows, fino a Python 3.14, è
> spesso `cp1252`. Lo stesso script dà mojibake su un computer e funziona
> sull'altro. Con `encoding="utf-8"` scritto esplicitamente, il risultato è lo
> stesso ovunque, anche su GitHub Actions.

## 5. Il BOM

Ed eccoci a Excel. Quando Excel salva un CSV in UTF-8, mette all'inizio del file
tre byte in più: `EF BB BF`. Si chiamano **BOM** (*Byte Order Mark*, «segno
dell'ordine dei byte»). Il nome viene da altre codifiche, dove serve davvero;
in UTF-8 è solo una firma che dice: «questo file è UTF-8».

Il BOM è il code point U+FEFF codificato in UTF-8:

```python
>>> "\ufeff".encode("utf-8")
b'\xef\xbb\xbf'
```

Per Excel la firma è importante: un CSV **senza** BOM viene aperto con la
codifica di Windows, e gli accenti diventano mojibake. Un CSV **con** BOM si
apre correttamente. Per Python, invece, il BOM è un fastidio: se leggi il file
come semplice `utf-8`, il BOM diventa un carattere invisibile in testa al testo.

```python
>>> b"\xef\xbb\xbfID".decode("utf-8")
'\ufeffID'
>>> "\ufeffID" == "ID"
False
>>> len("\ufeffID")
3
```

A schermo, con `print`, non vedresti niente: il carattere U+FEFF è invisibile.
Ma la prima colonna di un CSV non si chiamerebbe più `ID` e ogni confronto con
`"ID"` fallirebbe.

La soluzione è una codifica apposta: **`utf-8-sig`** (*sig* sta per *signature*,
la firma). È UTF-8 con una regola in più:

- in **lettura** toglie il BOM, se c'è; se non c'è, non fa niente;
- in **scrittura** aggiunge il BOM all'inizio.

```python
>>> b"\xef\xbb\xbfID".decode("utf-8-sig")
'ID'
>>> b"ID".decode("utf-8-sig")
'ID'
>>> "ID".encode("utf-8-sig")
b'\xef\xbb\xbfID'
```

Ne segue una regola pratica che vale per tutta la tua vita con i CSV:
**leggere con `utf-8-sig` non costa niente**, perché funziona con e senza BOM.

## 6. Byte e file con `Path`

`Path` sa leggere un file come testo, come sai già, ma anche come byte grezzi,
con `read_bytes()`. E sa scrivere, con i gemelli `write_bytes()` e
`write_text()` (la scrittura dei file è l'argomento della settimana prossima;
oggi ci serve solo per preparare un file di prova). Proviamo a simulare un CSV
uscito da Excel. Lavora in una cartella dove puoi creare file, per esempio
quella del corso:

```python
>>> from pathlib import Path
>>> Path("prova.csv").write_bytes(b"\xef\xbb\xbfID_ERRORE,LIVELLO\nA-001,A\n")
29
```

(Il numero è quanti byte ha scritto.) Ora leggilo in tre modi:

```python
>>> Path("prova.csv").read_bytes()[:12]
b'\xef\xbb\xbfID_ERRORE'
>>> Path("prova.csv").read_text(encoding="utf-8")
'\ufeffID_ERRORE,LIVELLO\nA-001,A\n'
>>> Path("prova.csv").read_text(encoding="utf-8-sig")
'ID_ERRORE,LIVELLO\nA-001,A\n'
```

E guarda che cosa succede ai nomi delle colonne se sbagli codifica:

```python
>>> testo = Path("prova.csv").read_text(encoding="utf-8")
>>> testo.splitlines()[0].split(",")
['\ufeffID_ERRORE', 'LIVELLO']
>>> testo.splitlines()[0].split(",")[0] == "ID_ERRORE"
False
```

La settimana prossima, con il modulo `csv`, cercherai la colonna
`"ID_ERRORE"`: con la codifica sbagliata non la troveresti, e l'errore
(`KeyError: 'ID_ERRORE'`) sembrerebbe assurdo, perché a schermo il nome è
proprio quello.

Infine, la scrittura con BOM:

```python
>>> Path("nuovo.csv").write_text("TESTIMONE,UNITÀ\n", encoding="utf-8-sig")
16
>>> Path("nuovo.csv").read_bytes()
b'\xef\xbb\xbfTESTIMONE,UNIT\xc3\x80\n'
```

(Qui il numero è quanti *caratteri* ha scritto, non quanti byte.) Quando hai
finito, cancella `prova.csv` e `nuovo.csv`.

**Prova tu**, se hai clonato `AI-assisted-transcription-protocol` accanto al
corso. Dalla cartella del corso:

```python
>>> Path("../AI-assisted-transcription-protocol/Archive/data/csv/LOG_ERRORI.csv").read_bytes()[:12]
b'\xef\xbb\xbfID_ERRORE'
```

I tuoi CSV veri cominciano con il BOM. Ecco perché.

## 7. Nel tuo codice: `xlsx_to_csv.py`

Lo script che hai letto la settimana 1,
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py),
nomina la codifica in due punti soli. Riga 88:

```python
        vecchio = percorso.read_text(encoding="utf-8-sig") if percorso.exists() else None
```

e riga 97:

```python
            percorso.write_text(nuovo, encoding="utf-8-sig")
```

Ora le puoi leggere fino in fondo.

- **Riga 97, la scrittura.** I CSV vengono scritti **con** il BOM. È per Excel:
  chi scarica `LOG_ERRORI.csv` e lo apre con un doppio clic vede gli accenti e
  le virgolette basse («da», non «di») al loro posto. GitHub, dal canto suo,
  ignora il BOM e mostra comunque la tabella.
- **Riga 88, la lettura.** Per decidere se un CSV è allineato al log, lo script
  confronta il testo appena generato (`nuovo`) con quello già sul disco
  (`vecchio`), alla riga 89: `if nuovo == vecchio:`. Il testo `nuovo` non ha il
  BOM: è testo, il BOM si aggiunge solo scrivendo. Il file sul disco invece il
  BOM ce l'ha. Leggendolo con `utf-8-sig`, il BOM sparisce e i due testi si
  possono confrontare alla pari.

**Esperimento mentale.** Se alla riga 88 ci fosse `encoding="utf-8"`, che cosa
succederebbe? `vecchio` comincerebbe con `"\ufeff"`, non sarebbe mai uguale a
`nuovo`, e `--verifica` segnalerebbe **sempre** tutti i CSV come «DA
RIALLINEARE», anche appena rigenerati. Il workflow `csv-dal-log.yml`, che lancia
proprio `xlsx_to_csv.py --verifica`, sarebbe rosso per sempre. Un solo nome di
codifica decide se la tua CI funziona.

È il tipo di dettaglio che il codice scritto con l'AI a volte sbaglia, e che
adesso sai controllare: **chi scrive e chi legge devono usare la stessa
convenzione**, e la lettura con `utf-8-sig` è quella che perdona.

## 8. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`. In cima alla sezione trovi già la costante:

```python
BOM = b"\xef\xbb\xbf"
```

```bash
pytest moduli/02-testo-unicode -k g2
```

### Esercizio 1 · `ha_bom`

Vero se i byte cominciano con il BOM. Una riga: i `bytes` hanno `startswith`
come le stringhe (paragrafo 2).

<details>
<summary>Suggerimento</summary>

```python
    return dati.startswith(BOM)
```
</details>

### Esercizio 2 · `decodifica`

Dai byte al testo, togliendo il BOM se c'è. Una riga, con la codifica giusta.

<details>
<summary>Suggerimento</summary>

`decode` con la codifica che toglie il BOM in lettura e non si lamenta se manca:

```python
    return dati.decode("utf-8-sig")
```
</details>

### Esercizio 3 · `misure`

Restituisce due numeri: quanti code point ha la stringa e quanti byte occupa in
UTF-8. Ricordi come si restituiscono due valori insieme (settimana 1, giorno 2)?

<details>
<summary>Suggerimento</summary>

```python
    return len(s), len(s.encode("utf-8"))
```
</details>

### Esercizio 4 · `intestazioni`

Riceve il percorso di un CSV salvato da Excel e restituisce la lista dei nomi
delle colonne, cioè la prima riga spezzata alle virgole. Il BOM non deve finire
nel primo nome. Se il file è vuoto, la lista è vuota.

Uno scheletro da completare:

```python
    righe = Path(percorso).read_text(encoding=___).splitlines()
    if len(righe) == 0:
        return ___
    return righe[___].split(___)
```

In cima al file c'è già `from pathlib import Path`. I test creano da soli i
file di prova in una cartella temporanea: uno con BOM e righe che finiscono in
`\r\n` (come quelli di Windows), uno senza BOM, uno vuoto.

<details>
<summary>Suggerimento 1</summary>

Perché serve il controllo sul file vuoto? Prova nell'interprete
`"".splitlines()`: dà una lista vuota, e `[][0]` darebbe
`IndexError: list index out of range`.
</details>

<details>
<summary>Suggerimento 2 · i buchi</summary>

`"utf-8-sig"`, `[]`, `0`, `","`. Le righe che finiscono con `\r\n` non sono un
problema: `splitlines` riconosce tutti i tipi di ritorno a capo.
</details>

> Questa funzione è una versione ridotta di ciò che farai con il modulo `csv`
> la settimana prossima. Ha un limite: se il nome di una colonna contenesse una
> virgola fra virgolette, `split(",")` lo spezzerebbe. Per i nomi di colonna va
> bene; per i dati veri (come la colonna `DECISIONE_EDITORIALE`, piena di
> virgole) servirà il modulo `csv`.

## 9. Verifica e diario

1. Quanti byte occupa `"più"` in UTF-8? E quanti code point ha?
2. Apri un file e vedi «virtÃ¹». Che cosa è successo, e il testo è perso?
3. Perché `xlsx_to_csv.py` **scrive** i CSV in `utf-8-sig`?
4. E perché li **legge** in `utf-8-sig`?

<details>
<summary>Risposte</summary>

1. Quattro byte (`p`, `i`, e due per la `ù`) e tre code point.
2. Un testo in UTF-8 è stato letto come `cp1252`: «virtù». Il testo non è perso:
   i byte sono giusti, va solo riletto con la codifica giusta (`utf-8`).
3. Perché Excel, quando trova il BOM, capisce che il file è UTF-8 e mostra
   correttamente accenti e virgolette; senza BOM userebbe la codifica di Windows.
4. Perché così il BOM viene tolto e il testo letto si può confrontare con quello
   appena generato (riga 89). Con `utf-8` il confronto fallirebbe sempre.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 3 · G2».
