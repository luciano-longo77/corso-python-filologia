"""Settimana 8 · Dagli script al pacchetto."""
import sys
import tomllib
from dataclasses import asdict, dataclass, field, fields, is_dataclass
from pathlib import Path

from lxml import etree

# ---------------------------------------------------------------- G1


def nome_da_percorso(percorso: str, radice: str = ".") -> str:
    """Il nome con cui si importa il file .py indicato, a partire da `radice`.

    Le cartelle diventano parti separate da punti; un file __init__.py prende
    il nome della sua cartella (è il pacchetto stesso).

    nome_da_percorso("src/manink/analisi.py", "src")  -> "manink.analisi"
    nome_da_percorso("src/manink/__init__.py", "src") -> "manink"
    nome_da_percorso("tools/gen_skos.py", "tools")    -> "gen_skos"
    nome_da_percorso("migrate.py")                    -> "migrate"
    """
    relativo = Path(percorso).relative_to(radice).with_suffix("")
    parti = list(relativo.parts)
    if parti[-1] == "__init__":
        parti = parti[:-1]
    return ".".join(parti)


def moduli_importati(codice: str) -> list[str]:
    """I moduli importati da un sorgente Python, nell'ordine e senza ripetizioni.

    Si guardano solo le righe NON rientrate che cominciano con "import " o
    con "from " (gli import dentro le funzioni si ignorano).
    - "import sys, csv"           -> "sys", "csv"
    - "import datetime as dt"     -> "datetime"   (l'alias non conta)
    - "from lxml import etree"    -> "lxml"       (conta il modulo dopo from)
    - "from . import inchiostri"  -> "."
    - "from .parametri import P"  -> ".parametri"
    """
    trovati = []
    for riga in codice.splitlines():
        if riga.startswith("import "):
            pezzi = riga.removeprefix("import ").split(",")
            nomi = [pezzo.split(" as ")[0].strip() for pezzo in pezzi]
        elif riga.startswith("from "):
            nomi = [riga.split()[1]]
        else:
            continue
        for nome in nomi:
            if nome not in trovati:
                trovati.append(nome)
    return trovati


def classifica(moduli: list[str]) -> dict[str, list[str]]:
    """Divide i nomi di modulo in tre gruppi, conservando l'ordine.

    - "relativi": cominciano con un punto (".", ".parametri");
    - "standard": la loro prima parte (prima del punto: "os.path" -> "os")
      è in sys.stdlib_module_names, l'elenco dei moduli della libreria standard;
    - "altri": tutto il resto (librerie installate, moduli del progetto).

    Le tre chiavi ci sono sempre, anche con liste vuote.
    """
    gruppi = {"standard": [], "relativi": [], "altri": []}
    for nome in moduli:
        if nome.startswith("."):
            gruppi["relativi"].append(nome)
        elif nome.split(".")[0] in sys.stdlib_module_names:
            gruppi["standard"].append(nome)
        else:
            gruppi["altri"].append(nome)
    return gruppi


# ---------------------------------------------------------------- G2
# Il futuro tei_utils: costanti e funzioni di comodo per i namespace TEI.

TEI = "http://www.tei-c.org/ns/1.0"
XML = "http://www.w3.org/XML/1998/namespace"
XMLID = "{" + XML + "}id"
NS = {"tei": TEI}


def q(nome: str) -> str:
    """Il nome qualificato (notazione di Clark) di un elemento TEI.

    q("seg") -> "{http://www.tei-c.org/ns/1.0}seg"
    """
    return "{" + TEI + "}" + nome


def ln(el) -> str | None:
    """Il nome locale di un elemento, senza namespace: "seg", "choice", ...

    Per commenti e istruzioni di elaborazione (il cui .tag non è una stringa)
    restituisce None invece di andare in errore. Funziona anche con elementi
    senza namespace.
    """
    if not isinstance(el.tag, str):
        return None
    return el.tag.split("}")[-1]


def ana_tokens(el) -> list[str]:
    """I valori di @ana dell'elemento, senza il "#" iniziale.

    ana="#operation-precisatio #impact-high" -> ["operation-precisatio", "impact-high"]
    Senza @ana (o con @ana vuoto) -> [].
    """
    return [t.lstrip("#") for t in (el.get("ana") or "").split()]


def seg_of(el) -> str | None:
    """L'xml:id del <seg> TEI più vicino che contiene `el` (o di `el` stesso).

    Si risale con getparent() a partire dall'elemento stesso; si salta ogni
    <seg> senza xml:id. Se non si trova nessun <seg> con xml:id, None:
    sarà chi chiama a decidere che cosa stampare (seg_of(el) or "-").
    """
    p = el
    while p is not None:
        if p.tag == q("seg") and p.get(XMLID):
            return p.get(XMLID)
        p = p.getparent()
    return None


# ---------------------------------------------------------------- G3


class Segnalazione:
    """Un problema trovato da una guardia, in un punto preciso di un file."""

    def __init__(self, file: str, riga: int, messaggio: str, livello: str = "error"):
        """Conserva i quattro valori negli attributi omonimi:
        self.file, self.riga, self.messaggio, self.livello."""
        self.file = file
        self.riga = riga
        self.messaggio = messaggio
        self.livello = livello

    def formatta(self) -> str:
        """La segnalazione come annotazione di GitHub Actions.

        Segnalazione("prova.xml", 21, "s3: manca l'asse impact").formatta()
        -> "::error file=prova.xml,line=21::s3: manca l'asse impact"
        Con livello="warning" la riga comincia con "::warning".
        """
        return f"::{self.livello} file={self.file},line={self.riga}::{self.messaggio}"


class Registro:
    """L'elenco delle segnalazioni raccolte da una guardia."""

    def __init__(self, voci: list | None = None):
        """self.voci è la lista ricevuta oppure, se non si passa niente,
        una lista NUOVA e vuota: due registri non devono mai condividerla."""
        if voci is None:
            voci = []
        self.voci = voci

    def aggiungi(self, segnalazione: Segnalazione) -> None:
        """Aggiunge una segnalazione in fondo a self.voci."""
        self.voci.append(segnalazione)

    def righe(self) -> list[str]:
        """Le segnalazioni formattate, una stringa per voce, nell'ordine."""
        return [s.formatta() for s in self.voci]

    def esito(self) -> int:
        """Il codice d'uscita della guardia: 1 se c'è almeno una segnalazione
        di livello "error", altrimenti 0 (i "warning" non fanno fallire)."""
        if any(s.livello == "error" for s in self.voci):
            return 1
        return 0


@dataclass
class ParametriAna:
    assi: list[str] = field(default_factory=lambda: ["operation", "impact"])
    salta_senza_ana: bool = False   # se vero, i <seg> senza @ana non si controllano


@dataclass
class ParametriUscita:
    livello: str = "error"          # error | warning
    senza_id: str = "(senza id)"    # che cosa stampare quando seg_of restituisce None


@dataclass
class Configurazione:
    testo: str = "tei/text/castello-anima-teiText.xml"
    ana: ParametriAna = field(default_factory=ParametriAna)
    uscita: ParametriUscita = field(default_factory=ParametriUscita)

    def come_dict(self) -> dict:
        """Tutta la configurazione come dizionario annidato (con asdict)."""
        return asdict(self)


def assi_mancanti(el, par: ParametriAna) -> list[str]:
    """Gli assi di par.assi per cui @ana di `el` non ha nessun valore.

    Un asse "operation" è presente se almeno un token comincia con
    "operation-". L'ordine è quello di par.assi. Usa ana_tokens.

    ana="#operation-attenuatio", assi ["operation", "impact"] -> ["impact"]
    """
    tokens = ana_tokens(el)
    mancanti = []
    for asse in par.assi:
        if not any(t.startswith(asse + "-") for t in tokens):
            mancanti.append(asse)
    return mancanti


# ---------------------------------------------------------------- G4


def leggi_toml(percorso) -> dict:
    """Legge un file TOML e restituisce il dizionario corrispondente.

    Attenzione: tomllib vuole il file aperto in modalità binaria ("rb").
    """
    with open(percorso, "rb") as f:
        return tomllib.load(f)


def applica(obj, valori: dict, percorso: str = "") -> None:
    """Copia i `valori` di un dizionario negli attributi della dataclass `obj`.

    - una chiave che non è un campo di `obj` -> ValueError
      "Parametro sconosciuto: <percorso><chiave>" (es. "Parametro sconosciuto: ana.asse");
    - se il campo contiene a sua volta una dataclass, il valore deve essere
      un dizionario (altrimenti ValueError "La sezione [<percorso><chiave>]
      deve essere una tabella") e si applica ricorsivamente, con percorso
      "<percorso><chiave>.";
    - altrimenti si sostituisce il valore con setattr.
    """
    nomi = [f.name for f in fields(obj)]
    for chiave, valore in valori.items():
        if chiave not in nomi:
            raise ValueError(f"Parametro sconosciuto: {percorso}{chiave}")
        corrente = getattr(obj, chiave)
        if is_dataclass(corrente):
            if not isinstance(valore, dict):
                raise ValueError(f"La sezione [{percorso}{chiave}] deve essere una tabella")
            applica(corrente, valore, f"{percorso}{chiave}.")
        else:
            setattr(obj, chiave, valore)


def carica(percorso: str | None = None) -> Configurazione:
    """Una Configurazione con i valori predefiniti, modificata dal file TOML
    indicato (se `percorso` non è None). Usa leggi_toml e applica."""
    config = Configurazione()
    if percorso is not None:
        applica(config, leggi_toml(percorso))
    return config


# ---------------------------------------------------------------- G5


def pyproject(nome: str, versione: str, dipendenze: list[str],
              comandi: dict[str, str] | None = None) -> str:
    """Il testo di un pyproject.toml minimo per un pacchetto con layout src/.

    Deve contenere, in TOML valido:
    - [build-system]: requires = ["setuptools>=68"],
      build-backend = "setuptools.build_meta";
    - [project]: name, version, requires-python = ">=3.11", dependencies;
    - [project.scripts], solo se `comandi` non è None: una riga
      comando = "modulo:funzione" per ogni voce del dizionario;
    - [tool.setuptools.packages.find]: where = ["src"].
    """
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
            righe.append(f'{comando} = "{destinazione}"')
        righe.append("")
    righe += ["[tool.setuptools.packages.find]", 'where = ["src"]']
    return "\n".join(righe) + "\n"


def crea_pacchetto(cartella, nome: str, codice: str, dipendenze: list[str]) -> Path:
    """Crea in `cartella` lo scheletro di un pacchetto installabile:

        cartella/pyproject.toml          (con pyproject(nome, "0.1.0", dipendenze))
        cartella/src/<nome>/__init__.py  (con dentro `codice`)

    Crea le cartelle che mancano. Restituisce il Path di __init__.py.
    """
    cartella = Path(cartella)
    pacchetto = cartella / "src" / nome
    pacchetto.mkdir(parents=True, exist_ok=True)
    (cartella / "pyproject.toml").write_text(pyproject(nome, "0.1.0", dipendenze),
                                            encoding="utf-8")
    init = pacchetto / "__init__.py"
    init.write_text(codice, encoding="utf-8")
    return init


def controlla_segs(percorso: str | None = None,
                   config: Configurazione | None = None) -> Registro:
    """La guardia @ana riscritta con gli strumenti della settimana.

    - config None -> Configurazione() predefinita; percorso None -> config.testo;
    - per ogni <seg> TEI del file (nell'ordine del documento): se non ha @ana
      e config.ana.salta_senza_ana è vero, si salta; altrimenti, per ogni asse
      restituito da assi_mancanti, si aggiunge al registro una Segnalazione con
      file = nome del file (senza cartelle), riga = seg.sourceline,
      messaggio = "<id>: manca l'asse <asse>", livello = config.uscita.livello,
      dove <id> è seg_of(seg), oppure config.uscita.senza_id se è None.

    Con la configurazione predefinita, registro.righe() deve coincidere riga
    per riga con l'output di dati/guardia_vecchia.py.
    """
    if config is None:
        config = Configurazione()
    if percorso is None:
        percorso = config.testo
    root = etree.parse(str(percorso)).getroot()
    nome = Path(percorso).name
    registro = Registro()
    for seg in root.iter(q("seg")):
        if config.ana.salta_senza_ana and not ana_tokens(seg):
            continue
        ident = seg_of(seg) or config.uscita.senza_id
        for asse in assi_mancanti(seg, config.ana):
            registro.aggiungi(Segnalazione(nome, seg.sourceline,
                                           f"{ident}: manca l'asse {asse}",
                                           config.uscita.livello))
    return registro
