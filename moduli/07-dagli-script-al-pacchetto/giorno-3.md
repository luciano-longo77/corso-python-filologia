# Settimana 8 · Giorno 3 · Classi e dataclass

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è una *classe*, un *oggetto* (o *istanza*), un *attributo* e un *metodo*;
- scrivere una classe con `__init__` e capire una volta per tutte che cos'è `self`;
- perché `def f(lista=[])` è una trappola, e come si evita;
- scrivere e leggere una `@dataclass`, con `field(default_factory=...)` e `asdict`;
- leggere le classi dei parametri di manink in `parametri.py`.

---

## 1. Perché servono le classi

Una guardia che trova un problema deve ricordarsi quattro cose: il file, la
riga, il messaggio, il livello (errore o avviso). Con quello che sai finora
potresti metterle in una tupla:

```python
>>> segnalazione = ("prova.xml", 21, "s3: manca l'asse impact", "error")
>>> segnalazione[2]
"s3: manca l'asse impact"
```

Funziona, ma `segnalazione[2]` non dice niente a chi legge: bisogna ricordarsi
che il messaggio è il terzo. Con un dizionario va meglio
(`segnalazione["messaggio"]`), ma nessuno ti avvisa se in un punto scrivi
`"messagio"`, e niente dice quali chiavi un dizionario «segnalazione» deve avere.

Una **classe** risolve il problema: è la descrizione di un tipo di oggetto, con
i suoi dati (gli **attributi**) e le operazioni che sa fare (i **metodi**). Ne
hai usate moltissime senza saperlo: `str`, `list`, `dict` e `Path` sono classi.
`"teresa".upper()` chiama il metodo `upper` di un oggetto della classe `str`;
`Path("a.xml").suffix` legge l'attributo `suffix` di un oggetto della classe
`Path`. Oggi impari a costruirne di tue.

## 2. La prima classe

Scrivi nell'interprete (ricorda: dopo la riga con `class` vedrai `...`; finisci
con una riga vuota):

```python
>>> class Testimone:
...     def __init__(self, sigla, carte):
...         self.sigla = sigla
...         self.carte = carte
...     def descrivi(self):
...         return f"{self.sigla} ({self.carte} cc.)"
...
```

E usala:

```python
>>> t = Testimone("T1", 112)
>>> t.sigla
'T1'
>>> t.carte
112
>>> t.descrivi()
'T1 (112 cc.)'
```

Riga per riga:

- `class Testimone:` definisce la classe. Per convenzione i nomi delle classi
  hanno l'iniziale maiuscola (`Testimone`, `Path`, `Parametri`), quelli delle
  funzioni e delle variabili no;
- dentro la classe ci sono delle funzioni: si chiamano **metodi**;
- `__init__` (con due trattini bassi prima e dopo) è un metodo speciale:
  Python lo chiama **automaticamente** quando crei un oggetto scrivendo
  `Testimone("T1", 112)`. Il suo compito è sistemare i dati iniziali. Il nome
  viene da *initialize*;
- `Testimone("T1", 112)` crea un oggetto nuovo della classe. Si dice anche
  **istanza**: `t` è un'istanza di `Testimone`, come `"teresa"` è un'istanza di `str`;
- `self.sigla = sigla` crea un **attributo** dell'oggetto: d'ora in poi
  `t.sigla` vale `"T1"`.

### Che cos'è `self`

`self` è l'oggetto stesso, quello su cui il metodo sta lavorando. Quando scrivi
`t.descrivi()`, Python lo traduce così:

```python
>>> Testimone.descrivi(t)
'T1 (112 cc.)'
```

cioè: «chiama la funzione `descrivi` della classe `Testimone`, passandole `t`
come primo argomento». Il primo parametro di ogni metodo riceve quindi
l'oggetto, e per convenzione si chiama `self` («se stesso»). Dentro
`descrivi`, `self.sigla` vuol dire «la sigla di **questo** testimone».

Allo stesso modo `Testimone("T1", 112)` crea un oggetto vuoto e poi chiama
`__init__(oggetto, "T1", 112)`: per questo `__init__` ha tre parametri ma tu
gliene passi due. Se ne passi troppo pochi, il messaggio d'errore lo dice:

```python
>>> Testimone("T2")
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
TypeError: Testimone.__init__() missing 1 required positional argument: 'carte'
```

E se chiedi un attributo o un metodo che non esiste:

```python
>>> t.descrizione()
Traceback (most recent call last):
  File "<stdin>", line 1, in <module>
AttributeError: 'Testimone' object has no attribute 'descrizione'
```

> **L'errore più comune** è dimenticare `self.` dentro un metodo: scrivere
> `return f"{sigla} ..."` invece di `return f"{self.sigla} ..."`. Python
> risponde `NameError: name 'sigla' is not defined` (le versioni recenti
> aggiungono anche `Did you mean: 'self.sigla'?`), perché dentro `descrivi`
> esiste solo `self`, non `sigla`. Il secondo errore più comune è dimenticare
> `self` fra i parametri: `def descrivi():` dà
> `TypeError: Testimone.descrivi() takes 0 positional arguments but 1 was given`.
> L'«1 was given» è proprio l'oggetto che Python passa da solo.

### Due istanze sono due oggetti diversi

```python
>>> t
<__main__.Testimone object at 0x10a3f2d50>
>>> u = Testimone("T1", 112)
>>> t == u
False
>>> t == t
True
```

Due cose da notare. Primo, l'interprete mostra l'oggetto in un modo poco utile:
il nome della classe e un indirizzo di memoria (il numero sarà diverso da te).
Secondo, `t` e `u` hanno gli stessi dati ma `==` dice `False`: per una classe
normale, «uguale» vuol dire «lo stesso oggetto», non «gli stessi dati». Si può
cambiare, scrivendo altri metodi speciali; ma fra poco vedremo un modo che lo fa
per noi.

## 3. La trappola del valore predefinito mutabile

Prima delle dataclass, una trappola in cui cadono tutti, AI compresa. Prova
questa funzione, che dovrebbe aggiungere una voce a una lista, creando una
lista nuova se non gliene passi una:

```python
>>> def raccogli(voce, lista=[]):
...     lista.append(voce)
...     return lista
...
>>> raccogli("a")
['a']
>>> raccogli("b")
['a', 'b']
>>> raccogli("c", [])
['c']
>>> raccogli("d")
['a', 'b', 'd']
```

La seconda chiamata doveva restituire `['b']`. Che cosa è successo? Il valore
predefinito `[]` viene creato **una volta sola**, quando Python legge la riga
`def`, e non a ogni chiamata. Tutte le chiamate senza secondo argomento usano
quindi **la stessa lista**, che si allunga a ogni volta. Con un valore
immutabile (un numero, una stringa, `None`, una tupla) il problema non esiste,
perché nessuno lo può modificare; con una lista, un dizionario o un insieme sì.
Questi tipi si dicono **mutabili**: si possono cambiare «sul posto», con
`append`, con `d[k] = v`, con `add`.

La cura classica è usare `None` come segnaposto e creare la lista dentro la
funzione, cioè a ogni chiamata:

```python
def raccogli(voce, lista=None):
    if lista is None:
        lista = []
    lista.append(voce)
    return lista
```

Lo stesso vale per `__init__`, che è una funzione come le altre. Una classe
scritta così:

```python
class Registro:
    def __init__(self, voci=[]):      # SBAGLIATO
        self.voci = voci
```

darebbe a tutti i registri creati senza argomenti **la stessa lista**: una
segnalazione aggiunta al registro di una guardia comparirebbe anche in quello
di un'altra. È un errore che non dà messaggi: produce solo risultati sbagliati.
Nel secondo esercizio di oggi scrivi la versione corretta, e un test controlla
proprio che due registri non condividano la lista.

## 4. `@dataclass`: classi per contenere dati

Molte classi, come `Testimone`, servono soprattutto a **tenere insieme dei
dati**. Per queste, scrivere `__init__` con una riga `self.x = x` per ogni
attributo è noioso, e in più restano i due difetti visti: la rappresentazione
illeggibile e l'uguaglianza che non guarda i dati. Il modulo `dataclasses`
della libreria standard risolve tutto con una riga:

```python
>>> from dataclasses import dataclass, field, asdict, fields
>>> @dataclass
... class Testimone:
...     sigla: str
...     carte: int = 0
...
>>> t = Testimone("T1", 112)
>>> t
Testimone(sigla='T1', carte=112)
>>> t == Testimone("T1", 112)
True
>>> Testimone("T2")
Testimone(sigla='T2', carte=0)
>>> Testimone(sigla="Tc", carte=40)
Testimone(sigla='Tc', carte=40)
```

Che cosa è successo:

- `@dataclass`, scritto sopra la classe, è un **decoratore**: un'istruzione che
  prende la classe appena definita e la modifica. Questo in particolare legge
  le righe `nome: tipo` e scrive per te `__init__`, una rappresentazione
  leggibile (`Testimone(sigla='T1', carte=112)`) e un `==` che confronta i dati;
- ogni riga `nome: tipo` è un **campo**. L'annotazione di tipo (`: str`, `: int`)
  qui non è facoltativa: una riga senza annotazione, come `nota = "..."`, non
  diventa un campo e non entra in `__init__`;
- `carte: int = 0` dà un valore predefinito: se non lo passi, vale 0;
- l'oggetto si crea come prima, passando i valori in ordine o per nome.

I campi senza valore predefinito vanno messi **prima** di quelli che ce l'hanno
(come i parametri di una funzione). Se sbagli l'ordine, Python si ferma subito:

```python
>>> @dataclass
... class Testimone:
...     sigla: str = "T1"
...     carte: int
...
Traceback (most recent call last):
  ...
TypeError: non-default argument 'carte' follows default argument
```

(Python 3.13 aggiunge in fondo anche il nome dell'altro campo, `'sigla'`.)

Le dataclass sono classi a tutti gli effetti: puoi aggiungere metodi, come in
qualsiasi classe, e dentro i metodi usare `self`.

## 5. `field(default_factory=...)`

E se un campo deve essere una lista? La trappola del paragrafo 3 si
ripresenterebbe, ma le dataclass ti proteggono: rifiutano il valore
predefinito mutabile **prima ancora** di creare la classe.

```python
>>> @dataclass
... class Testimone:
...     sigla: str
...     lacune: list = []
...
Traceback (most recent call last):
  ...
ValueError: mutable default <class 'list'> for field lacune is not allowed: use default_factory
```

«Valore predefinito mutabile non ammesso per il campo `lacune`: usa
`default_factory`». Ecco la forma giusta:

```python
>>> @dataclass
... class Testimone:
...     sigla: str
...     lacune: list[str] = field(default_factory=list)
...
>>> a = Testimone("T1")
>>> b = Testimone("T2")
>>> a.lacune.append("c. 12")
>>> a
Testimone(sigla='T1', lacune=['c. 12'])
>>> b
Testimone(sigla='T2', lacune=[])
```

`field(default_factory=list)` vuol dire: «il valore predefinito non è un
oggetto già pronto, ma va **fabbricato** chiamando `list()` ogni volta che si
crea un'istanza». E `list()`, chiamato senza argomenti, produce una lista
vuota nuova:

```python
>>> list()
[]
```

Nota anche l'annotazione `list[str]`: «una lista di stringhe». Le parentesi
quadre dopo il tipo dicono che cosa contiene: `dict[str, int]` è un dizionario
con chiavi stringa e valori interi. Come tutte le annotazioni, è documentazione
per chi legge: Python non controlla che dentro ci siano davvero stringhe.

### E se la lista predefinita non è vuota?

`default_factory` vuole qualcosa che si possa **chiamare** senza argomenti e
che restituisca il valore. Per una lista già piena si usa una `lambda`, cioè
una piccola funzione senza nome scritta su una riga:

```python
>>> assi = lambda: ["operation", "impact"]
>>> assi()
['operation', 'impact']
>>> assi() is assi()
False
```

`lambda: ["operation", "impact"]` equivale a una funzione con `def` che
restituisce quella lista. L'ultima riga lo conferma: ogni chiamata produce una
lista **nuova** (`is` chiede «sono lo stesso oggetto?», e la risposta è no).
Quindi `field(default_factory=lambda: ["operation", "impact"])` dà a ogni
istanza la sua copia della lista.

### Dataclass dentro dataclass

Anche una classe si può chiamare senza argomenti, se tutti i suoi campi hanno
un valore predefinito: `Uscita()` crea un'istanza nuova. Quindi una classe può
fare da `default_factory`:

```python
>>> @dataclass
... class Uscita:
...     livello: str = "error"
...
>>> @dataclass
... class Config:
...     uscita: Uscita = field(default_factory=Uscita)
...     seme: int = 0
...
>>> c = Config()
>>> c
Config(uscita=Uscita(livello='error'), seme=0)
>>> c.uscita.livello
'error'
```

Così si costruiscono configurazioni a più livelli, come le sezioni di un file
TOML (che vediamo domani).

## 6. `asdict` e `fields`

Due strumenti del modulo `dataclasses` completano il quadro.

`asdict` trasforma un'istanza in un dizionario, **anche a più livelli**:

```python
>>> asdict(c)
{'uscita': {'livello': 'error'}, 'seme': 0}
```

A che cosa serve? A salvare la configurazione, per esempio in JSON, che sa
scrivere dizionari ma non oggetti qualsiasi:

```python
>>> import json
>>> print(json.dumps(asdict(c), indent=2))
{
  "uscita": {
    "livello": "error"
  },
  "seme": 0
}
```

`fields` restituisce la descrizione dei campi; il nome di ciascuno è in `.name`:

```python
>>> [f.name for f in fields(c)]
['uscita', 'seme']
```

Domani la userai per sapere quali parametri sono ammessi e rifiutare gli altri.

## 7. Nel tuo codice

[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py)
di manink, righe 17–22:

```python
@dataclass
class ParametriImmagine:
    lato_max: int = 3000            # riduzione (px sul lato maggiore); ...
    bande_extra: list[str] = field(default_factory=list)   # suffissi di bande aggiuntive: ["uv", "ir"]
    allinea_bande: bool = True      # registrazione ECC delle bande extra sulla banda visibile
    foglio: str = "auto"            # auto = rileva il foglio ed esclude cartone/tavolo/carte vicine | no
```

Una dataclass con quattro campi, tutti con valore predefinito. Il commento
accanto a ogni campo fa da documentazione: dice l'unità di misura e i valori
ammessi. `bande_extra` è una lista, quindi usa `default_factory=list`.

Righe 50–58:

```python
@dataclass
class ParametriMani:
    numero: int = 0                 # 0 = stima automatica (silhouette)
    k_max: int = 6
    silhouette_min: float = 0.25    # sotto: si dichiara una sola mano
    descrittori: list[str] = field(default_factory=lambda: ["hinge", "vlad", "scalari"])
    vlad_parole: int = 32           # dimensione del vocabolario visivo (adattata al lotto)
    pixel_min: int = 150
    confidenza_bassa: float = 0.15
```

La riga 55 è il caso della lista già piena: `lambda` che restituisce una lista
nuova a ogni istanza.

Righe 61–71:

```python
@dataclass
class Parametri:
    immagine: ParametriImmagine = field(default_factory=ParametriImmagine)
    binarizzazione: ParametriBinarizzazione = field(default_factory=ParametriBinarizzazione)
    righe: ParametriRighe = field(default_factory=ParametriRighe)
    inchiostri: ParametriInchiostri = field(default_factory=ParametriInchiostri)
    mani: ParametriMani = field(default_factory=ParametriMani)
    seme: int = 0

    def come_dict(self) -> dict:
        return asdict(self)
```

La classe che contiene tutto: cinque sezioni, ciascuna una dataclass creata
con `default_factory`, più il `seme` (il numero che rende ripetibili i calcoli
con una componente casuale). In fondo, un metodo di una riga, `come_dict`, che
restituisce tutti i parametri come dizionario annidato. Dove si usa? In
[analisi.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/analisi.py)
(riga 89): `"parametri": self.parametri.come_dict(),` è una voce del
dizionario che finisce in `analisi.json`. È ciò che rende un risultato di
manink **dichiarabile**: chiunque, aprendo il JSON, sa con quali parametri è
stato ottenuto. È lo stesso principio di un'edizione che dichiara i suoi
criteri.

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`. Oggi costruisci i pezzi della guardia che
completerai venerdì: una guardia che controlla che ogni `<seg>` abbia in `@ana`
un valore per ogni asse richiesto.

```bash
pytest moduli/07-dagli-script-al-pacchetto -k g3
```

### Esercizio 1 · la classe `Segnalazione`

Nel file la trovi con due metodi da completare.

- `__init__` deve conservare i quattro parametri in quattro attributi con lo
  stesso nome: `self.file = file`, e così via.
- `formatta` deve restituire la segnalazione nel formato delle annotazioni di
  GitHub Actions che conosci dalla settimana 6, con anche il file e la riga:
  `::error file=prova.xml,line=21::s3: manca l'asse impact`. Con queste
  informazioni GitHub mostra l'errore accanto alla riga giusta del file.

<details>
<summary>Suggerimento</summary>

```python
        return f"::{self.livello} file={self.file},line={self.riga}::{self.messaggio}"
```
</details>

### Esercizio 2 · la classe `Registro`

Quattro metodi corti.

- `__init__(self, voci=None)`: la ricetta del paragrafo 3. Se `voci` è `None`,
  crea una lista nuova; poi conservala in `self.voci`.
- `aggiungi(self, segnalazione)`: aggiungi in fondo a `self.voci`.
- `righe(self)`: la lista delle segnalazioni formattate. Dentro un metodo di
  `Registro` puoi chiamare i metodi delle segnalazioni: `s.formatta()`.
- `esito(self)`: il codice d'uscita, 1 se c'è almeno un `"error"`, altrimenti 0.

<details>
<summary>Suggerimento 1 · __init__ e aggiungi</summary>

```python
        if voci is None:
            voci = []
        self.voci = voci
```

e in `aggiungi`: `self.voci.append(segnalazione)`.
</details>

<details>
<summary>Suggerimento 2 · righe ed esito</summary>

`righe`: una list comprehension su `self.voci`.
`esito`: `any(s.livello == "error" for s in self.voci)` è vero se almeno una
segnalazione è un errore; restituisci 1 in quel caso, 0 altrimenti.
</details>

### Esercizio 3 · `Configurazione.come_dict`

Le tre dataclass `ParametriAna`, `ParametriUscita` e `Configurazione` sono già
scritte: leggile, sono costruite esattamente come quelle di manink. Tu scrivi
solo il metodo `come_dict`, come alla riga 71 di `parametri.py`.

<details>
<summary>Suggerimento</summary>

`return asdict(self)`. Il test controlla anche che due configurazioni non
condividano la lista `assi`: se hai capito il paragrafo 5, sai già perché passa.
</details>

### Esercizio 4 · `assi_mancanti`

Riceve un elemento e un `ParametriAna`; restituisce gli assi di `par.assi` per
cui `@ana` non contiene nessun valore. L'asse `"impact"` è presente se almeno
un token comincia con `"impact-"` (con il trattino: `"impactful"` non conta).
Usa la tua `ana_tokens` di ieri.

<details>
<summary>Suggerimento</summary>

```python
    tokens = ana_tokens(el)
    mancanti = []
    for asse in par.assi:
        if not any(t.startswith(asse + "-") for t in tokens):
            mancanti.append(asse)
    return mancanti
```
</details>

## 9. Verifica e diario

1. In `t.descrivi()`, che cosa riceve il parametro `self`?
2. Perché `def raccogli(voce, lista=[])` è sbagliata, e come si corregge?
3. Che cosa scrive per te `@dataclass`?
4. Perché in `ParametriMani` c'è `field(default_factory=lambda: [...])` e non semplicemente `= ["hinge", "vlad", "scalari"]`?

<details>
<summary>Risposte</summary>

1. L'oggetto `t` stesso: `t.descrivi()` equivale a `Testimone.descrivi(t)`.
2. La lista predefinita è creata una sola volta, quando Python legge il `def`, ed è condivisa da tutte le chiamate. Si usa `lista=None` e dentro `if lista is None: lista = []`.
3. `__init__`, una rappresentazione leggibile e il confronto `==` sui dati, a partire dai campi `nome: tipo`.
4. Perché una lista è mutabile: le dataclass rifiutano il valore predefinito mutabile (`ValueError: mutable default ...`). La `lambda` fabbrica una lista nuova per ogni istanza.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 8 · G3».
