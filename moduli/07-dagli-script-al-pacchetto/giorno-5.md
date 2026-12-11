# Settimana 8 · Giorno 5 · `pyproject.toml`, layout `src/` e il pacchetto `tei_utils`

**Tempo:** circa un'ora: 25 minuti di lettura, 30 di esercizi e mini-progetto, 5 per il diario.

**Alla fine di oggi saprai:**
- che cosa vuol dire «installare» un pacchetto, e che cosa fa `pip` quando lo fa;
- leggere riga per riga il `pyproject.toml` di manink: `dependencies`,
  `optional-dependencies`, `project.scripts`;
- perché manink tiene il codice in `src/`;
- la differenza fra `pip install .` e `pip install -e .`, e da dove viene il comando `manink`;
- verificare con un test che una guardia riscritta dia lo stesso output di quella vecchia;
- fare di `tei_utils` un pacchetto installabile, tuo.

Oggi si chiude la settimana: dopo la lettura, gli esercizi mettono insieme
tutto ciò che hai scritto da lunedì, e il mini-progetto lo porta fuori dal corso.

---

## 1. Che cosa vuol dire «installare»

Riprendi il problema di lunedì: un `tei_utils.py` messo accanto alle guardie è
importabile dalle guardie, ma non dagli script di `tools/` né dagli altri
repository. Potresti copiarlo in ogni cartella, ma saresti di nuovo al punto di
partenza: tante copie che divergono.

La soluzione è metterlo in un posto dove Python guarda **sempre**: la cartella
`site-packages` dell'ambiente virtuale, che hai visto in `sys.path`. È quello che
fa `pip install`. Per una libreria come `lxml`, `pip` la scarica da internet
(dal *Python Package Index*, PyPI); per un pacchetto tuo, la prende da una
cartella del tuo computer o da un repository GitHub. In entrambi i casi fa tre
cose:

1. **copia** (o collega) il codice in `site-packages`, così ogni script lanciato
   con quell'ambiente lo può importare;
2. **installa le dipendenze** dichiarate, per esempio `lxml`;
3. **crea i comandi** dichiarati, per esempio `manink`.

Per sapere che cosa fare, pip legge un file: `pyproject.toml`.

## 2. Nel tuo codice: il `pyproject.toml` di manink

[pyproject.toml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/pyproject.toml),
righe 1–40 (qualche riga lunga accorciata). È un file TOML: ormai lo sai leggere.

```toml
[build-system]
requires = ["setuptools>=68", "wheel"]
build-backend = "setuptools.build_meta"
```

**Righe 1–3.** Come si *costruisce* il pacchetto. pip non sa impacchettare da
solo: delega a uno strumento, qui **setuptools**, il più diffuso. `requires`
dice quali strumenti servono per la costruzione (pip li scarica in un ambiente
temporaneo, quindi la prima installazione richiede internet); `build-backend`
indica quale parte di setuptools chiamare. Per un pacchetto semplice queste
righe si copiano così come sono.

```toml
[project]
name = "manink"
version = "1.3.0"
description = "Distinzione di mani (grafie) e inchiostri su riproduzioni digitali di manoscritti: ..."
readme = "README.md"
requires-python = ">=3.10"
license = { text = "MIT" }
authors = [{ name = "Da compilare" }]
```

**Righe 5–12.** La carta d'identità. `name` è il nome con cui pip conosce il
pacchetto (`pip show manink`); `version` la versione, che è bene tenere uguale a
`__version__` in `__init__.py` (oggi lo è: `1.3.0` in tutti e due i posti;
tenerli allineati è un compito da ricordare a ogni rilascio). `requires-python`
fa rifiutare l'installazione con un Python troppo vecchio. `license = { ... }` è
una *tabella in linea*, un dizionario scritto su una riga. E `authors` contiene
ancora un segnaposto: `"Da compilare"`, da sistemare prima di pubblicare.

Le righe 13–19 (`keywords`, `classifiers`) sono etichette per i cataloghi:
servono a farsi trovare, non al funzionamento.

```toml
dependencies = [
  "numpy>=1.24",
  "opencv-python-headless>=4.8",
  "scikit-image>=0.21",
  "scikit-learn>=1.3",
  "scipy>=1.10",
  "tomli>=2.0; python_version < '3.11'",
]
```

**Righe 20–27.** Le **dipendenze**: le librerie che pip installa insieme a
manink. Sono versioni minime (`>=`), come hai imparato nella settimana 1: un
pacchetto che altri installano accanto ad altro non deve fissare versioni
esatte. L'ultima riga ha una **condizione** dopo il punto e virgola: `tomli` si
installa solo se Python è più vecchio della 3.11. È l'altra metà delle righe
11–14 di `parametri.py`: con Python 3.11 o successivo si usa `tomllib`, prima
serve `tomli`, e pip lo installa solo quando serve.

```toml
[project.optional-dependencies]
binarizzazione = ["doxapy>=0.9.4; python_version >= '3.12'"]   # doxapy recente richiede Python 3.12+
dev = ["pytest>=7", "ruff>=0.4"]
```

**Righe 29–31.** Le dipendenze **facoltative** (in gergo *extras*), divise in
gruppi con un nome. Non si installano con `pip install .`, ma solo se le chiedi
fra quadre: `pip install ".[binarizzazione]"` aggiunge doxapy (che serve solo
per tre metodi di binarizzazione), `pip install -e ".[dev]"` aggiunge gli
strumenti per chi sviluppa manink (test e ruff), che a chi lo usa non servono.
Le virgolette intorno a `".[dev]"` evitano che il terminale (soprattutto zsh,
su Mac) interpreti le quadre a modo suo.

```toml
[project.scripts]
manink = "manink.cli:main"
```

**Righe 33–34.** Da qui viene il comando `manink`. Si legge: «crea un comando
chiamato `manink` che, quando viene lanciato, importa il modulo `manink.cli` e
chiama la sua funzione `main`». A sinistra il nome del comando, a destra
`modulo:funzione`. Lo vediamo in azione al paragrafo 5.

```toml
[tool.setuptools.packages.find]
where = ["src"]

[tool.setuptools.package-data]
manink = ["modelli/*.html", "modelli/*.toml"]
```

**Righe 36–40.** Istruzioni per setuptools. Le prime due righe dicono «i
pacchetti da installare si trovano dentro `src/`» (paragrafo 3). Le altre
aggiungono al pacchetto dei file **che non sono Python**: per default si
installano solo i `.py`, e senza questa riga mancherebbero `manink.toml` e il
modello del rapporto HTML. `cli.py` li cerca proprio accanto a sé (riga 16:
`os.path.join(os.path.dirname(__file__), "modelli", "manink.toml")`).

Le righe successive, `[tool.pytest.ini_options]` e `[tool.ruff]`, sono la
configurazione di pytest e ruff. Ogni strumento ha la sua sezione `[tool.nome]`:
è la stessa cosa che trovi nel `pyproject.toml` alla radice di questo corso.

## 3. Il layout `src/`

Ecco come è organizzato il repository di manink (semplificato):

```
manink-manoscritti/
    pyproject.toml
    README.md
    src/
        manink/
            __init__.py
            cli.py
            parametri.py
            ...
    tests/
        conftest.py
        test_mani.py
        ...
    docs/
    esempi/
```

Il codice del pacchetto non sta nella radice del repository, ma un livello più
giù, in `src/manink/`. Si chiama **layout `src/`**. L'alternativa (il layout
«piatto», con `manink/` direttamente nella radice) funziona, ma ha un difetto
sottile, legato a `sys.path`. Quando lanci i test dalla radice, la cartella
corrente è fra i posti dove Python guarda; con il layout piatto, `import manink`
troverebbe **la cartella locale**, non il pacchetto installato. I test
passerebbero anche se l'installazione fosse rotta (per esempio, se mancasse il
`package-data` del paragrafo precedente). Con `src/`, la cartella locale non
contiene nessun `manink`: i test sono costretti a usare il pacchetto
installato, cioè quello che riceverà chi lo installa.

Il secondo vantaggio è l'ordine: in `src/` c'è solo ciò che va installato;
test, documentazione ed esempi stanno fuori, e non finiscono nel pacchetto.

## 4. `pip install .` e `pip install -e .`

Dalla cartella che contiene `pyproject.toml`, con l'ambiente virtuale attivo:

```bash
pip install .
```

costruisce il pacchetto e ne **copia** il codice in `site-packages`. Se poi
modifichi un file in `src/`, la copia installata non cambia: devi reinstallare.
È il modo giusto per chi **usa** il pacchetto (il README di manink dice di fare
così).

```bash
pip install -e .
```

installa in modalità **modificabile** (*editable*, da cui `-e`): invece di
copiare il codice, mette in `site-packages` un collegamento alla tua cartella
`src/`. Ogni modifica ai `.py` è visibile subito, al prossimo avvio di Python,
senza reinstallare. È il modo giusto per chi **sviluppa** il pacchetto, cioè
per te con `tei_utils`. Due avvertenze:

- se cambi `pyproject.toml` (una dipendenza nuova, un comando nuovo) devi
  rilanciare `pip install -e .`, perché quelle informazioni si leggono solo
  durante l'installazione;
- setuptools crea in `src/` una cartella `nome.egg-info` con i dati
  dell'installazione: non va su GitHub (aggiungila a `.gitignore` con la riga
  `*.egg-info/`).

Per controllare che cosa è installato e dove:

```bash
pip show tei_utils
```

```
Name: tei_utils
Version: 0.1.0
...
Location: /Users/.../corso-python-filologia/.venv/lib/python3.12/site-packages
Editable project location: /Users/.../tei-utils
Requires: lxml
```

`Editable project location` c'è solo nelle installazioni con `-e`, e dice dove
sta il codice vero. Per togliere il pacchetto: `pip uninstall tei_utils`.

> **Nome del pacchetto e nome dell'import.** Nel nome di un modulo Python non
> può esserci un trattino (`import tei-utils` sarebbe letto come una
> sottrazione). Per questo spesso il nome per pip ha il trattino e quello per
> l'import il trattino basso: `pip install opencv-python-headless` ma `import cv2`,
> `pip install scikit-learn` ma `import sklearn`. Per pip, `tei-utils` e
> `tei_utils` sono lo stesso nome; per l'import vale solo `tei_utils`.

## 5. Da dove viene il comando `manink`

Quando pip installa un pacchetto con `[project.scripts]`, crea nella cartella
dei comandi dell'ambiente (`.venv/bin/` su Mac, `.venv\Scripts\` su Windows) un
piccolo file per ogni comando. Su Mac quello di `manink` è uno script Python di
poche righe, più o meno così:

```python
#!/Users/.../.venv/bin/python3
import sys
from manink.cli import main
if __name__ == '__main__':
    sys.argv[0] = sys.argv[0].removesuffix('.exe')
    sys.exit(main())
```

(su Windows è un `manink.exe` che fa la stessa cosa). Riconosci tutto: la prima
riga sceglie il Python dell'ambiente virtuale; poi si importa `main` da
`manink.cli` (è l'import assoluto, il pacchetto è installato) e il suo valore
di ritorno diventa il codice d'uscita. Ecco perché, nelle tue guardie, avere
una funzione `main` che **restituisce** il codice d'uscita è la forma più
comoda: è esattamente ciò che si aspetta un comando installato.

Ed ecco perché quando attivi la `.venv` il comando `manink` funziona e quando
non è attiva no: il terminale cerca i comandi anche in `.venv/bin/` solo se
l'ambiente è attivo.

## 6. E nei repository TEI?

Una volta che `tei_utils` è un pacchetto, come lo usano le guardie dei tre
repository, anche su GitHub Actions? Due strade.

**Un repository a parte.** Pubblichi `tei-utils` come repository GitHub, e nei
file delle dipendenze dei progetti TEI aggiungi una riga che lo installa
direttamente da lì:

```
tei_utils @ git+https://github.com/<il-tuo-utente>/tei-utils@v0.1.0
```

`@v0.1.0` alla fine indica una versione precisa (un *tag* git): è l'equivalente
di `lxml==6.1.3`, e garantisce che la CI del Castello usi sempre lo stesso
codice anche se nel frattempo modifichi `tei-utils`. Il workflow resta com'è:
`pip install -r requirements-ci.txt` installa anche `tei_utils`. Con un
repository privato servono in più delle credenziali, quindi se scegli questa
strada conviene che `tei-utils` sia pubblico (non contiene dati, solo funzioni).

**Una cartella dentro ogni repository.** Più semplice ma meno pulito: copi la
cartella `tei-utils/` nel repository e nel workflow aggiungi
`pip install ./tei-utils`. Torni ad avere tre copie, ma almeno ognuna è una
sola per repository invece di venti.

In entrambi i casi la sostituzione delle definizioni nelle guardie si fa con
calma, **un file alla volta**, con il metodo «prima, dopo, confronto» del
giorno 2 e un commit per file. Non oggi: oggi si costruisce il pacchetto.

## 7. Gli esercizi di oggi

Sezione `G5` di `esercizi.py`. I primi due costruiscono un pacchetto; il terzo
è la guardia completa, verificata contro la sua versione vecchia.

```bash
pytest moduli/07-dagli-script-al-pacchetto -k g5
```

### Esercizio 1 · `pyproject`

Restituisce il **testo** di un `pyproject.toml` minimo. Il test lo rilegge con
`tomllib.loads` e controlla i valori, quindi non conta la disposizione esatta
delle righe, ma deve essere TOML valido. Il modo più semplice: costruisci una
lista di righe e uniscile con `"\n".join(...)`. Ecco il risultato atteso per
`pyproject("tei_utils", "0.1.0", ["lxml>=5.0"])`:

```toml
[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[project]
name = "tei_utils"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["lxml>=5.0"]

[tool.setuptools.packages.find]
where = ["src"]
```

e se `comandi` è `{"tei-segs": "tei_utils.cli:main"}`, in più, prima
dell'ultima tabella:

```toml
[project.scripts]
tei-segs = "tei_utils.cli:main"
```

<details>
<summary>Suggerimento 1 · le virgolette</summary>

In TOML le stringhe vogliono le virgolette doppie, che devono finire **dentro**
il testo che produci. Con una f-string racchiusa fra apici singoli è facile:
`f'name = "{nome}"'`. Per la lista delle dipendenze:
`", ".join(f'"{d}"' for d in dipendenze)`, da mettere fra quadre.
</details>

<details>
<summary>Suggerimento 2 · lo scheletro</summary>

```python
    elenco = ", ".join(f'"{d}"' for d in dipendenze)
    righe = [
        "[build-system]",
        'requires = ["setuptools>=68"]',
        'build-backend = "setuptools.build_meta"',
        "",
        "[project]",
        f'name = "{nome}"',
        f'version = "{versione}"',
        'requires-python = ">=3.11"',
        f"dependencies = [{elenco}]",
        "",
    ]
    if comandi is not None:
        righe.append("[project.scripts]")
        for comando, destinazione in comandi.items():
            righe.append(___)
        righe.append("")
    righe += ["[tool.setuptools.packages.find]", 'where = ["src"]']
    return "\n".join(righe) + "\n"
```

Il buco è una riga come `tei-segs = "tei_utils.cli:main"`, da costruire con una
f-string come quella di `name`: `f'{comando} = "{destinazione}"'`. Il
`"\n"` finale fa terminare il file con un ritorno a capo, come vuole la buona
abitudine.
</details>

### Esercizio 2 · `crea_pacchetto`

Crea sul disco lo scheletro del pacchetto: `pyproject.toml` nella cartella
indicata, e `src/<nome>/__init__.py` con dentro il codice ricevuto. Ti servono
`mkdir(parents=True, exist_ok=True)` (crea anche le cartelle intermedie, e non
protesta se esistono già) e `write_text` con `encoding="utf-8"`, che conosci
dalla settimana 4.

Il test poi fa una cosa interessante: lancia un Python separato con la
variabile d'ambiente `PYTHONPATH` che punta alla cartella `src/` appena creata,
e lì dentro esegue `import tei_utils`. `PYTHONPATH` è un modo per aggiungere
cartelle a `sys.path` senza installare niente: se l'import riesce, la struttura
che hai creato è un pacchetto vero.

<details>
<summary>Suggerimento</summary>

```python
    cartella = Path(cartella)
    pacchetto = cartella / "src" / nome
    pacchetto.mkdir(parents=True, exist_ok=True)
    (cartella / "pyproject.toml").write_text(pyproject(nome, "0.1.0", dipendenze),
                                            encoding="utf-8")
    init = pacchetto / "__init__.py"
    init.write_text(codice, encoding="utf-8")
    return init
```
</details>

### Esercizio 3 · `controlla_segs`, e il test di regressione

È la guardia `@ana` completa, riscritta con tutto ciò che hai costruito: `q` e
`seg_of` (martedì), `Segnalazione`, `Registro` e `assi_mancanti` (mercoledì),
`Configurazione` (giovedì). La docstring descrive ogni passo. Prima di
cominciare, lancia la guardia **vecchia**, quella scritta nello stile dei tuoi
repository, con le sue copie di `T` e `seg_of`:

```bash
python3 moduli/07-dagli-script-al-pacchetto/dati/guardia_vecchia.py moduli/07-dagli-script-al-pacchetto/dati/prova.xml
```

```
::error file=prova.xml,line=19::s2: manca l'asse impact
::error file=prova.xml,line=20::s3: manca l'asse operation
::error file=prova.xml,line=20::s3: manca l'asse impact
::error file=prova.xml,line=21::(senza id): manca l'asse operation
```

Aprila e leggila: ormai la capisci tutta. Il test
`test_g5_stesso_output_della_guardia_vecchia` fa in automatico il confronto del
giorno 2: lancia la guardia vecchia con `subprocess.run` (settimana 7), ne
raccoglie le righe, e controlla che `controlla_segs(...).righe()` dia
**esattamente** le stesse righe, nello stesso ordine, e che `esito()` coincida
con il codice d'uscita. Si chiama **test di regressione**: protegge da un
«ritorno indietro» (*regressione*) del comportamento. È il tema della settimana
prossima, e qui ne vedi già il senso: il refactoring è riuscito se e solo se
questo test è verde.

Gli altri due test usano la configurazione di `dati/guardia.toml`, che chiede
un solo asse, salta i `<seg>` senza `@ana` e segnala con `warning`: il risultato
è una sola riga, e un esito 0.

<details>
<summary>Suggerimento 1 · i valori predefiniti</summary>

```python
    if config is None:
        config = Configurazione()
    if percorso is None:
        percorso = config.testo
```

`config: Configurazione | None = None` nella firma è la ricetta del giorno 3
(niente oggetti mutabili come valori predefiniti) unita all'annotazione del
giorno 4.
</details>

<details>
<summary>Suggerimento 2 · il ciclo</summary>

```python
    root = etree.parse(str(percorso)).getroot()
    nome = Path(percorso).name
    registro = Registro()
    for seg in root.iter(q("seg")):
        if config.ana.salta_senza_ana and not ana_tokens(seg):
            continue
        ident = seg_of(seg) or config.uscita.senza_id
        for asse in assi_mancanti(seg, config.ana):
            registro.aggiungi(Segnalazione(___, ___, ___, ___))
    return registro
```

I quattro valori della segnalazione: `nome`, `seg.sourceline` (il numero di
riga in cui lxml ha trovato l'elemento), `f"{ident}: manca l'asse {asse}"`,
`config.uscita.livello`.
</details>

Confronta, alla fine, la tua funzione con `guardia_vecchia.py`: fanno la stessa
cosa, ma nella tua nessuna riga ridefinisce un namespace, i parametri si
cambiano da un file, e ogni pezzo ha un test.

## 8. Il mini-progetto: `tei_utils` installabile

Ora porti il lavoro fuori dal corso. Ti servono i test di oggi verdi e il file
`tei_utils.py` che hai creato martedì in `prova-import`.

**1. Crea il pacchetto con la tua funzione.** Apri l'interprete nella cartella
del modulo (`moduli/07-dagli-script-al-pacchetto`), con la `.venv` attiva:

```python
>>> from pathlib import Path
>>> import esercizi
>>> codice = Path("PERCORSO/prova-import/tei_utils.py").read_text(encoding="utf-8")
>>> esercizi.crea_pacchetto(Path.home() / "tei-utils", "tei_utils", codice, ["lxml>=5.0"])
```

Al posto di `PERCORSO` metti la cartella in cui hai creato `prova-import`.
`Path.home()` è la tua cartella personale (`/Users/nome` su Mac,
`C:\Users\nome` su Windows): il pacchetto nasce lì, fuori dal corso.

**2. Installalo in modalità modificabile.** Esci dall'interprete e, sempre con
la `.venv` del corso attiva:

```bash
cd ~/tei-utils
pip install -e .
```

(Su Windows: `cd $HOME\tei-utils`.) pip scarica setuptools, costruisce,
installa: l'ultima riga dice `Successfully installed tei_utils-0.1.0`.

**3. Provalo da un'altra cartella qualsiasi.**

```bash
cd ~
python3 -c "from tei_utils import q, XMLID; print(q('seg')); print(XMLID)"
```

```
{http://www.tei-c.org/ns/1.0}seg
{http://www.w3.org/XML/1998/namespace}id
```

Il modulo si importa da ovunque, purché l'ambiente sia attivo. Prova anche a
modificare la docstring di `q` in `~/tei-utils/src/tei_utils/__init__.py` e a
leggerla con `python3 -c "import tei_utils; help(tei_utils.q)"` (si esce con
`q`): la modifica si vede senza reinstallare. È l'effetto di `-e`.

**4. (Se hai tempo) Un comando.** Crea `~/tei-utils/src/tei_utils/cli.py`:

```python
"""Il comando tei-segs: conta i <seg> TEI dei file indicati."""
import sys

from lxml import etree

from . import q


def main():
    for nome in sys.argv[1:]:
        n = len(list(etree.parse(nome).getroot().iter(q("seg"))))
        print(f"{n:5d}  {nome}")
    return 0
```

Nota l'import relativo `from . import q`: `cli.py` prende `q` dal suo stesso
pacchetto. Poi aggiungi a `~/tei-utils/pyproject.toml`, prima di
`[tool.setuptools.packages.find]`:

```toml
[project.scripts]
tei-segs = "tei_utils.cli:main"
```

Hai cambiato `pyproject.toml`, quindi rilancia `pip install -e .`. Adesso hai un
comando nuovo; dalla cartella del corso:

```bash
tei-segs moduli/07-dagli-script-al-pacchetto/dati/prova.xml
```

```
    4  moduli/07-dagli-script-al-pacchetto/dati/prova.xml
```

**5. (Facoltativo) Mettilo sotto git.** Dentro `~/tei-utils`: un `.gitignore`
con le righe `*.egg-info/` e `__pycache__/`, poi `git init`, `git add .`,
`git commit -m "tei_utils 0.1.0"`. Pubblicarlo su GitHub e usarlo nei
repository TEI (paragrafo 6) è un buon lavoro per la settimana dopo il corso,
quando avrai anche i test per verificare ogni sostituzione.

## 9. Ripasso della settimana

| Giorno | Che cosa hai imparato | Dove lo trovi nel tuo codice |
|---|---|---|
| 1 | `import` esegue un file una volta; `sys.path`; pacchetti; import relativi | gli import di `analisi.py` |
| 2 | refactoring: inventario, confronto delle varianti, scelta, verifica dell'output | `T`, `q`, `ln`, `seg_of` in 20 e più file |
| 3 | classi, `self`, `@dataclass`, `default_factory`, `asdict` | `parametri.py` |
| 4 | TOML, `tomllib`, `getattr`/`setattr`, ricorsione, `str \| None` | `_applica` e `carica` |
| 5 | `pyproject.toml`, layout `src/`, `pip install -e .`, comandi | il `pyproject.toml` di manink |

Lancia tutti i test della settimana:

```bash
pytest moduli/07-dagli-script-al-pacchetto
```

e controlla lo stile:

```bash
ruff check moduli/07-dagli-script-al-pacchetto
```

Poi commit e `git push` del tuo lavoro, come ogni venerdì.

### Verifica

1. Che differenza c'è fra `pip install .` e `pip install -e .`, e quale usi per `tei_utils`?
2. Nel `pyproject.toml` di manink, che cosa fa la riga `manink = "manink.cli:main"`?
3. Perché `tomli` compare fra le dipendenze con `; python_version < '3.11'`?
4. Che cosa garantisce il test `test_g5_stesso_output_della_guardia_vecchia`?

<details>
<summary>Risposte</summary>

1. `pip install .` copia il codice in `site-packages`: le modifiche successive richiedono una nuova installazione. `-e` collega la cartella `src/`, e le modifiche ai `.py` si vedono subito: è la scelta per un pacchetto che stai sviluppando, come `tei_utils`.
2. Fa creare a pip un comando `manink` che importa `manink.cli` e chiama `main()`, usando il suo valore di ritorno come codice d'uscita.
3. Perché da Python 3.11 la lettura del TOML è nella libreria standard (`tomllib`); prima serve la libreria esterna `tomli`, e pip la installa solo in quel caso.
4. Che la guardia riscritta produca, sul file di prova, esattamente le stesse righe e lo stesso codice d'uscita della guardia vecchia: cioè che il refactoring non ha cambiato il comportamento.
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi nel diario quali dei tuoi script vorresti far
passare per primi a `tei_utils`, e che cosa ti manca ancora per farlo con
sicurezza. La settimana 9, sui test, comincia da lì.
