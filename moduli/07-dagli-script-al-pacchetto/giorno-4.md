# Settimana 8 · Giorno 4 · Configurazione da TOML

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- perché i parametri di uno strumento stanno meglio in un file che nel codice;
- leggere e scrivere il formato TOML, e caricarlo con `tomllib`;
- usare `getattr`, `setattr` e `fields` per lavorare sugli attributi per nome;
- che cos'è una funzione *ricorsiva*, e leggere `_applica` di manink, che rifiuta
  i parametri sconosciuti;
- che cosa vogliono dire `str | None` e `from __future__ import annotations`.

---

## 1. Perché un file di configurazione

Le tue guardie hanno i loro parametri scritti nel codice: l'elenco degli assi
ammessi, i valori di `@type` consentiti, il nome del file di default. Funziona,
finché le cose non cambiano. Quando cambiano, devi modificare il Python, e una
modifica al Python è sempre un rischio.

manink fa diversamente. Tutti i suoi parametri (venticinque) hanno un valore
predefinito nelle dataclass che hai letto ieri, e si possono cambiare con un
file di testo, senza toccare il codice:

```bash
manink parametri > manink.toml
```

```bash
manink analizza immagini/ -o risultati/ -p manink.toml
```

Il primo comando scrive un file di parametri commentato; tu lo modifichi; il
secondo lo usa. Tre vantaggi:

- **separazione**: chi usa lo strumento cambia i parametri senza leggere il codice;
- **riproducibilità**: il file si conserva accanto ai risultati, e manink
  registra comunque in `analisi.json` tutti i valori usati;
- **controllo**: un file si può validare. È il punto centrale di oggi.

## 2. Il formato TOML

**TOML** (*Tom's Obvious Minimal Language*, dal nome del suo autore) è un
formato di testo pensato per i file di configurazione: facile da leggere per
una persona, senza ambiguità per un programma. Lo conosci già senza saperlo:
`pyproject.toml` è un file TOML, e domani lo leggiamo da vicino.

Ecco l'inizio del file di esempio di manink,
[modelli/manink.toml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/modelli/manink.toml)
(righe 1–15, con i commenti accorciati):

```toml
# Parametri di manink. Copiare, modificare, passare con: manink analizza -p manink.toml ...
# Tutti i valori usati sono registrati in analisi.json (riproducibilità).

seme = 0

[immagine]
lato_max = 3000            # riduzione (px sul lato maggiore); ...
bande_extra = []           # es. ["uv", "ir"]: ...
allinea_bande = true       # registrazione ECC delle bande extra sulla visibile
foglio = "auto"            # auto: nelle fotografie rileva il foglio ...

[binarizzazione]
metodo = "sauvola"         # sauvola | otsu | wolf | nick | su   ...
finestra = 0               # 0 = automatica
k = 0.2
```

Le regole sono poche:

- **`chiave = valore`**, una per riga;
- **`#`** comincia un commento, fino alla fine della riga;
- i valori hanno un tipo, riconoscibile dalla forma: stringhe fra virgolette
  (`"auto"`), interi (`3000`), decimali con il punto (`0.2`), valori di verità
  in **minuscolo** (`true`, `false`: attenzione, in Python sono `True` e `False`),
  liste fra quadre (`["uv", "ir"]`);
- **`[nome]`** apre una **tabella** (una sezione): le chiavi che seguono
  appartengono a lei, fino alla tabella successiva. Le chiavi scritte prima di
  ogni tabella, come `seme`, stanno al livello principale.

Rispetto a JSON, che conosci dalla settimana 4: niente graffe e virgole da
chiudere, e soprattutto i **commenti**, che JSON non ammette. In un file di
configurazione i commenti sono preziosi: spiegano a che cosa serve ogni valore.

## 3. `tomllib`: da TOML a dizionario

Dalla versione 3.11 Python ha nella libreria standard il modulo `tomllib`, che
legge il TOML (scriverlo no: per quello servono librerie esterne). Ti ricordi le
righe 11–14 di `parametri.py`, che hai letto il primo giorno del corso? Servono
proprio a usare `tomllib` se c'è, e la libreria esterna `tomli` con le versioni
precedenti.

Il risultato della lettura è un **dizionario**: ogni tabella diventa un
dizionario annidato.

```python
>>> import tomllib
>>> testo = """
... seme = 0
...
... [inchiostri]
... numero = 3
... fusione_gradi = 4.0
...
... [mani]
... descrittori = ["hinge", "vlad"]
... """
>>> dati = tomllib.loads(testo)
>>> dati
{'seme': 0, 'inchiostri': {'numero': 3, 'fusione_gradi': 4.0}, 'mani': {'descrittori': ['hinge', 'vlad']}}
>>> type(dati["inchiostri"]["fusione_gradi"])
<class 'float'>
>>> dati["mani"]["descrittori"][0]
'hinge'
```

`loads` (con la *s*, da *string*) legge da una stringa. Per un file c'è `load`,
con una particolarità: il file va aperto in **modalità binaria**, `"rb"`. Se lo
apri come al solito, `tomllib` protesta (prova dalla cartella del modulo, dove
c'è `dati/guardia.toml`):

```python
>>> with open("dati/guardia.toml") as f:
...     tomllib.load(f)
...
Traceback (most recent call last):
  ...
TypeError: File must be opened in binary mode, e.g. use `open('foo.toml', 'rb')`
>>> with open("dati/guardia.toml", "rb") as f:
...     config = tomllib.load(f)
...
>>> config["uscita"]
{'livello': 'warning', 'senza_id': '?'}
```

Perché binario? Perché lo standard TOML stabilisce che i file sono **sempre**
in UTF-8: `tomllib` vuole i byte grezzi per decodificarli da sé, invece di
fidarsi della codifica scelta da `open` (che su Windows potrebbe non essere
UTF-8: ricordi la settimana 3?).

Se il file contiene un errore di sintassi, il messaggio indica riga e colonna:

```python
>>> tomllib.loads("numero = tre")
Traceback (most recent call last):
  ...
tomllib.TOMLDecodeError: Invalid value (at line 1, column 10)
```

`tre` non è un valore TOML valido: senza virgolette non è una stringa, e non è
un numero.

## 4. Dal dizionario alla dataclass

Abbiamo da una parte una configurazione completa, con i valori predefiniti
(la dataclass), e dall'altra un dizionario con **alcuni** valori da cambiare
(il TOML). Bisogna copiare i secondi nella prima. Servono tre funzioni
predefinite di Python che lavorano sugli attributi **per nome**, cioè con il
nome scritto in una stringa:

```python
>>> from dataclasses import dataclass, fields, is_dataclass
>>> @dataclass
... class Uscita:
...     livello: str = "error"
...     senza_id: str = "(senza id)"
...
>>> u = Uscita()
>>> getattr(u, "livello")
'error'
>>> setattr(u, "livello", "warning")
>>> u
Uscita(livello='warning', senza_id='(senza id)')
>>> hasattr(u, "colore")
False
```

- `getattr(oggetto, "nome")` è come `oggetto.nome`;
- `setattr(oggetto, "nome", valore)` è come `oggetto.nome = valore`;
- `hasattr(oggetto, "nome")` dice se l'attributo esiste.

A che cosa servono, se esiste già il punto? Servono quando il nome **non lo
conosci mentre scrivi il codice**, perché arriva da un file: la chiave
`"livello"` del TOML diventa l'attributo `livello` della dataclass.

Ma attenzione a che cosa succede con un errore di battitura:

```python
>>> setattr(u, "livelo", "warning")
>>> u
Uscita(livello='warning', senza_id='(senza id)')
>>> u.livelo
'warning'
```

Nessun errore. Python ha creato un attributo **nuovo**, `livelo`, che nessuno
leggerà mai; il campo vero `livello` è rimasto com'era. Se un collaboratore
scrive nel TOML `fusione_grad = 6.0` invece di `fusione_gradi`, una copia
ingenua lo ignora in silenzio, e lui crederà di aver cambiato un parametro che
non ha cambiato. Per uno strumento che produce proposte per un'edizione critica
è un difetto grave.

La difesa è controllare il nome **prima** di copiare, con l'elenco dei campi
che conosci da ieri:

```python
>>> [f.name for f in fields(u)]
['livello', 'senza_id']
```

Se la chiave non è fra questi nomi, si solleva un errore (`raise ValueError(...)`,
settimana 6). Serve un ultimo strumento: sapere se il valore corrente di un campo
è a sua volta una dataclass (una sezione) o un valore semplice.

```python
>>> is_dataclass(u)
True
>>> is_dataclass("warning")
False
```

## 5. La ricorsione

La configurazione ha più livelli: il dizionario principale contiene dizionari,
che potrebbero contenerne altri. Il modo naturale per percorrere una struttura
così è una **funzione ricorsiva**, cioè una funzione che chiama **se stessa**
su un pezzo più piccolo del problema.

Un esempio da provare: stampare tutte le chiavi di un dizionario annidato, con
il percorso completo.

```python
>>> config = {"testo": "a.xml", "ana": {"assi": ["operation"], "salta_senza_ana": True}}
>>> def mostra(d, percorso=""):
...     for chiave, valore in d.items():
...         if isinstance(valore, dict):
...             mostra(valore, percorso + chiave + ".")
...         else:
...             print(percorso + chiave, "=", valore)
...
>>> mostra(config)
testo = a.xml
ana.assi = ['operation']
ana.salta_senza_ana = True
```

Seguiamola:

1. prima chiamata, `mostra(config, "")`: la chiave `testo` ha un valore
   semplice, quindi si stampa `testo = a.xml`;
2. la chiave `ana` ha per valore un dizionario: invece di stamparlo, la funzione
   **chiama se stessa** su quel dizionario, con il percorso `"ana."`;
3. nella seconda chiamata, `mostra({"assi": ..., ...}, "ana.")`, i valori sono
   semplici: si stampano con il prefisso `ana.`;
4. finita la seconda chiamata, si torna alla prima, che non ha altre chiavi, e finisce.

Ogni funzione ricorsiva ha due ingredienti: un **caso semplice**, che si risolve
direttamente (il valore che non è un dizionario: si stampa), e un **caso
composto**, che si riduce a uno più piccolo dello stesso tipo (il dizionario
annidato: si richiama la funzione). Senza il caso semplice la funzione
chiamerebbe se stessa all'infinito; Python se ne accorge dopo circa mille
chiamate e si ferma con `RecursionError`.

Nota anche il **percorso** che si allunga a ogni livello: `""`, poi `"ana."`.
Serve per i messaggi: è molto più utile leggere «parametro sconosciuto:
`ana.asse`» che «parametro sconosciuto: `asse`», perché dice in quale sezione
cercare.

## 6. Nel tuo codice

[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py),
righe 74–93:

```python
def _applica(obj, valori: dict, percorso: str = ""):
    nomi = {f.name: f for f in fields(obj)}
    for k, v in valori.items():
        if k not in nomi:
            raise ValueError(f"Parametro sconosciuto: {percorso}{k}")
        corrente = getattr(obj, k)
        if hasattr(corrente, "__dataclass_fields__"):
            if not isinstance(v, dict):
                raise ValueError(f"La sezione [{percorso}{k}] deve essere una tabella")
            _applica(corrente, v, f"{percorso}{k}.")
        else:
            setattr(obj, k, v)


def carica(percorso: str | None = None) -> Parametri:
    p = Parametri()
    if percorso:
        with open(percorso, "rb") as f:
            _applica(p, tomllib.load(f))
    return p
```

Riga per riga:

- **riga 74**: il trattino basso all'inizio di `_applica` è una convenzione:
  vuol dire «funzione interna, non fa parte di ciò che il modulo offre a chi lo
  importa». Riceve l'oggetto da modificare, il dizionario dei valori e il
  percorso per i messaggi;
- **riga 75**: un dizionario `{nome del campo: campo}` costruito con una dict
  comprehension. Serve solo per chiedere `k not in nomi`: una lista di nomi
  sarebbe bastata;
- **righe 76–78**: per ogni coppia chiave-valore del TOML, se la chiave non è
  un campo, errore. È la difesa del paragrafo 4;
- **riga 79**: il valore attuale del campo;
- **riga 80**: se il valore attuale è una dataclass (cioè una sezione)...
  `hasattr(corrente, "__dataclass_fields__")` è un modo indiretto di chiederlo:
  ogni dataclass ha quell'attributo nascosto. `is_dataclass(corrente)` dice lo
  stesso in modo più leggibile;
- **righe 81–82**: ...il valore del TOML deve essere un dizionario. Se nel TOML
  c'è `mani = 3` invece di una tabella `[mani]`, errore;
- **riga 83**: la ricorsione: si applica il sotto-dizionario alla
  sotto-dataclass, con il percorso allungato. Nota che la sezione **non viene
  sostituita**: si entra dentro e si cambiano solo i campi indicati. Così un
  TOML con la sola riga `numero = 3` sotto `[inchiostri]` lascia intatti gli
  altri sette parametri degli inchiostri;
- **righe 84–85**: il caso semplice: si copia il valore;
- **righe 88–93**: `carica` crea i parametri predefiniti e, se è stato indicato
  un file, lo legge e lo applica. `if percorso:` è falso sia per `None` sia per
  la stringa vuota.

E chi riceve il `ValueError`? Il comando. In
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py)
(righe 141–144):

```python
    try:
        a.fun(a)
    except (FileNotFoundError, ValueError, RuntimeError) as e:
        sys.exit(f"Errore: {e}")
```

L'utente vede `Errore: Parametro sconosciuto: inchiostri.fusione_grad` e il
comando esce con codice 1. Lo schema «la funzione solleva, il `main` intercetta
e trasforma in messaggio e codice d'uscita» è quello della settimana 6.

Infine, la regola è protetta da un test,
[test_uscite.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_uscite.py)
(righe 42–49): scrive un TOML con `non_esiste = 1` e verifica che `carica`
sollevi `ValueError`. Lo leggerai bene nella settimana 9.

## 7. Le annotazioni di tipo, a fondo

Nella settimana 1 hai visto che `def f(x: int) -> str:` contiene
**annotazioni**: indicazioni su che tipo di valore ci si aspetta. Ora che ne
incontri tante, conviene precisare tre cose.

**Python non le controlla.** Sono documentazione:

```python
>>> def f(x: int) -> str:
...     return x * 2
...
>>> f(21)
42
```

La funzione promette una stringa e restituisce un intero, e Python non dice
niente. Le annotazioni servono a chi legge, all'editor (VS Code le usa per
suggerirti i metodi giusti e segnalarti incongruenze) e a programmi di
controllo come *mypy*, che le verificano senza eseguire il codice.

**Le forme che incontri nel codice di manink:**

| Annotazione | Si legge |
|---|---|
| `int`, `str`, `bool`, `float` | un valore di quel tipo |
| `list[str]` | una lista di stringhe |
| `dict[str, float]` | un dizionario con chiavi stringa e valori decimali |
| `tuple[int, int, int, int]` | una tupla di quattro interi (il `box` di un segmento) |
| `str \| None` | una stringa **oppure** `None` |

La barra verticale vuol dire «oppure». `str | None` è l'annotazione tipica di un
parametro facoltativo: in `carica(percorso: str | None = None)` si legge
«`percorso` è il nome di un file, oppure `None` se non c'è un file». Ed è anche
l'annotazione giusta per le funzioni di martedì: `seg_of` restituisce
`str | None`.

**`from __future__ import annotations`.** La riga 6 di `parametri.py` e la riga
2 di `analisi.py` cominciano così. `__future__` è un modulo speciale che
permette di attivare comportamenti di versioni future di Python. Questo in
particolare dice: «non valutare le annotazioni mentre leggi il file; conservale
come testo». Serve in due casi: con versioni di Python in cui una scrittura come
`str | None` non era ancora valida (fino alla 3.9), e quando un'annotazione
nomina una classe che viene definita più in basso nel file. Con Python 3.11, che
è il minimo di questo corso, per le annotazioni che usiamo non serve: per questo
in `esercizi.py` non c'è. Se la trovi in un file, sai che non cambia niente di
quello che il codice fa.

## 8. Gli esercizi di oggi

Sezione `G4` di `esercizi.py`. Lavori con le dataclass `Configurazione`,
`ParametriAna` e `ParametriUscita` di ieri, e con due file di prova:
`dati/guardia.toml` (corretto) e `dati/guardia-sbagliata.toml` (con un errore di
battitura). Aprili e leggili prima di cominciare.

```bash
pytest moduli/07-dagli-script-al-pacchetto -k g4
```

### Esercizio 1 · `leggi_toml`

Tre righe: apri il file in modalità binaria con `with open(...)`, passalo a
`tomllib.load`, restituisci il risultato.

<details>
<summary>Suggerimento</summary>

```python
    with open(percorso, "rb") as f:
        return tomllib.load(f)
```

Un `return` dentro un blocco `with` va benissimo: il file viene chiuso lo stesso.
</details>

### Esercizio 2 · `applica`

È la `_applica` di manink, che hai appena letto riga per riga. Prova a
scriverla **senza** guardarla, partendo dalla docstring e da questo scheletro;
usa `is_dataclass` invece di `hasattr(..., "__dataclass_fields__")`.

```python
    nomi = [f.name for f in fields(obj)]
    for chiave, valore in valori.items():
        if chiave not in nomi:
            raise ValueError(___)
        corrente = getattr(obj, chiave)
        if is_dataclass(corrente):
            if not isinstance(valore, dict):
                raise ValueError(___)
            applica(___, ___, ___)
        else:
            setattr(___, ___, ___)
```

I test controllano il testo dei messaggi: devono essere esattamente
`Parametro sconosciuto: ana.asse` e `La sezione [uscita] deve essere una tabella`
(con i nomi che cambiano a seconda del caso).

<details>
<summary>Suggerimento 1 · i messaggi</summary>

Due f-string che usano `percorso` e `chiave` attaccati:
`f"Parametro sconosciuto: {percorso}{chiave}"` e
`f"La sezione [{percorso}{chiave}] deve essere una tabella"`.
</details>

<details>
<summary>Suggerimento 2 · la ricorsione e la copia</summary>

`applica(corrente, valore, f"{percorso}{chiave}.")` e
`setattr(obj, chiave, valore)`.
</details>

### Esercizio 3 · `carica`

Crea una `Configurazione()`; se `percorso` non è `None`, leggi il TOML e
applicalo; restituisci la configurazione. Il test controlla anche che `carica()`
senza argomenti dia la configurazione predefinita, e che un file inesistente
produca `FileNotFoundError` (non devi fare niente di speciale: lo solleva già
`open`).

<details>
<summary>Suggerimento</summary>

```python
    config = Configurazione()
    if percorso is not None:
        applica(config, leggi_toml(percorso))
    return config
```
</details>

Quando i test sono verdi, prova a mano l'errore di battitura:

```python
>>> import esercizi
>>> esercizi.carica("dati/guardia-sbagliata.toml")
Traceback (most recent call last):
  ...
ValueError: Parametro sconosciuto: ana.assi_obbligatori
```

### Per andare oltre (facoltativo, senza test)

`applica` rifiuta i nomi sbagliati, ma non i **tipi** sbagliati: con
`salta_senza_ana = "no"` nel TOML, la stringa `"no"` finisce nel campo, e
siccome una stringa non vuota è «vera», la guardia salterebbe i `<seg>` senza
`@ana`. Prova ad aggiungere, prima del `setattr`, un controllo: se `corrente`
è un `bool` e `valore` no, `ValueError`. (Perché solo i `bool` e non tutti i
tipi? Pensa a `k = 1` scritto per un campo `float`.)

## 9. Verifica e diario

1. In un file TOML scrivi `allinea_bande = True`. Che cosa succede, e perché?
2. Perché `tomllib.load` vuole il file aperto con `"rb"`?
3. Che cosa succederebbe se `_applica` non controllasse `if k not in nomi`?
4. In una funzione ricorsiva, a che cosa serve il «caso semplice»?

<details>
<summary>Risposte</summary>

1. Un `TOMLDecodeError`: in TOML i valori di verità si scrivono in minuscolo, `true` e `false`.
2. Perché i file TOML sono sempre UTF-8 e `tomllib` vuole decodificare da sé i byte, senza dipendere dalla codifica predefinita del sistema.
3. Una chiave sbagliata creerebbe un attributo nuovo che nessuno usa, e il parametro vero resterebbe al valore predefinito, senza alcun avviso.
4. A fermare la ricorsione: è il caso che si risolve direttamente, senza richiamare la funzione. Senza, la funzione chiamerebbe se stessa all'infinito (fino a `RecursionError`).
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 8 · G4».
