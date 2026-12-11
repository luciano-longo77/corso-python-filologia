import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).parent
DATI = QUI / "dati"
WORKFLOWS = DATI / "workflows"
GUARDIE = DATI / "guardie"
TESTI = DATI / "testi"


def leggi(nome):
    return (WORKFLOWS / nome).read_text(encoding="utf-8")


# ---------------------------------------------------------------- G1

def test_g1_rientro(es):
    assert es.rientro("      - name: Prepara Python") == 6
    assert es.rientro("jobs:") == 0
    assert es.rientro("") == 0
    assert es.rientro("  push:\n") == 2


def test_g1_rientro_tabulazione(es):
    with pytest.raises(ValueError):
        es.rientro("\tpush:")
    with pytest.raises(ValueError):
        es.rientro("  \t- name: x")
    # una tabulazione DOPO il rientro non è un problema
    assert es.rientro("    run: echo\tciao") == 4


def test_g1_chiavi_principali(es):
    assert es.chiavi_principali(leggi("csv-dal-log.yml")) == ["name", "on", "permissions", "jobs"]
    assert es.chiavi_principali(leggi("validate-text.yml")) == ["name", "on", "env", "jobs"]
    assert es.chiavi_principali("# solo un commento\n\n") == []


def test_g1_nomi_dei_passi(es):
    assert es.nomi_dei_passi(leggi("csv-dal-log.yml")) == [
        "Scarica il repository",
        "Prepara Python",
        "Installa la libreria per leggere l'xlsx",
        "Controlla che i CSV corrispondano al log",
        "Rigenera i CSV (solo se lanciato a mano)",
        "Allega i CSV rigenerati, da scaricare",
    ]


def test_g1_nomi_dei_passi_senza_nome(es):
    # in test.yml i primi due passi sono "- uses:" senza nome
    assert es.nomi_dei_passi(leggi("test.yml")) == ["Installazione", "Stile (ruff)", "Test"]
    # il "name:" di un job (senza trattino) non è il nome di un passo
    passi = es.nomi_dei_passi(leggi("main.yml"))
    assert passi[0] == "Checkout repository"
    assert not any(p.startswith("Validate tassonomia") for p in passi)
    assert es.nomi_dei_passi("      - name: 'Fra apici'\n") == ["Fra apici"]


# ---------------------------------------------------------------- G2

def test_g2_lista_in_linea(es):
    assert es.lista_in_linea('["3.10", "3.11", "3.12", "3.13"]') == ["3.10", "3.11", "3.12", "3.13"]
    assert es.lista_in_linea("[main]") == ["main"]
    assert es.lista_in_linea("[ main ]") == ["main"]
    assert es.lista_in_linea("[]") == []
    assert es.lista_in_linea("  ['a/**', 'b.yml']  ") == ["a/**", "b.yml"]


def test_g2_lista_in_linea_errore(es):
    with pytest.raises(ValueError):
        es.lista_in_linea("main")
    with pytest.raises(ValueError):
        es.lista_in_linea("[main")


def test_g2_eventi(es):
    assert es.eventi(leggi("csv-dal-log.yml")) == ["push", "workflow_dispatch"]
    assert es.eventi(leggi("validate-text.yml")) == ["push", "pull_request", "workflow_dispatch"]
    assert es.eventi(leggi("analizza.yml")) == ["workflow_dispatch", "push"]


def test_g2_eventi_forme_brevi(es):
    assert es.eventi("name: x\non: [push, pull_request]\n") == ["push", "pull_request"]
    assert es.eventi("on: workflow_dispatch\njobs:\n  a:\n") == ["workflow_dispatch"]
    assert es.eventi("name: senza eventi\n") == []


def test_g2_percorsi_a_blocco(es):
    assert es.percorsi(leggi("csv-dal-log.yml"), "push") == [
        "data/*.xlsx",
        "data/csv/*.csv",
        "scripts/xlsx_to_csv.py",
        ".github/workflows/csv-dal-log.yml",
    ]
    assert es.percorsi(leggi("csv-dal-log.yml"), "workflow_dispatch") == []
    assert es.percorsi(leggi("csv-dal-log.yml"), "pull_request") == []


def test_g2_percorsi_in_linea(es):
    assert es.percorsi(leggi("test.yml"), "push") == [
        "src/**", "tests/**", "web/**", "pyproject.toml", ".github/workflows/test.yml",
    ]
    assert es.percorsi(leggi("test.yml"), "pull_request") == []


def test_g2_percorsi_ripetuti(es):
    testo = leggi("validate-text.yml")
    push = es.percorsi(testo, "push")
    pr = es.percorsi(testo, "pull_request")
    assert len(push) == 7
    assert push != pr            # l'ordine è diverso...
    assert set(push) == set(pr)  # ...ma i percorsi sono gli stessi


def test_g2_corrisponde(es):
    schemi = es.percorsi(leggi("validate-text.yml"), "push")
    assert es.corrisponde("tei/text/castello-anima-teiText.xml", schemi) is True
    assert es.corrisponde("tei/text/capitoli/cap01.xml", schemi) is True
    assert es.corrisponde("schema/tei_all.rng", schemi) is True
    assert es.corrisponde("docs/teiText-guida-codifica.md", schemi) is False
    assert es.corrisponde("tei/taxonomy/altro.xml", schemi) is False


def test_g2_corrisponde_asterisco_e_punto(es):
    assert es.corrisponde("data/LOG_editoriale_AI.xlsx", ["data/*.xlsx"]) is True
    assert es.corrisponde("data/vecchi/LOG.xlsx", ["data/*.xlsx"]) is False
    assert es.corrisponde("schema/tei_allXrng", ["schema/tei_all.rng"]) is False
    assert es.corrisponde("Micro-commits/MC-1/data/testo.xml", ["Micro-commits/**/data/**"]) is True
    assert es.corrisponde("README.md", []) is False


# ---------------------------------------------------------------- G3

def test_g3_versioni_python(es):
    assert es.versioni_python(leggi("csv-dal-log.yml")) == ["3.12"]
    assert es.versioni_python(leggi("main.yml")) == ["3.11", "3.11"]
    assert es.versioni_python(leggi("test.yml")) == ["${{ matrix.python }}"]
    assert es.versioni_python(leggi("ci.yml")) == []


def test_g3_censimento(es):
    assert es.censimento(WORKFLOWS) == {
        "analizza.yml": ["3.12"],
        "ci.yml": [],
        "csv-dal-log.yml": ["3.12"],
        "main.yml": ["3.11", "3.11"],
        "test.yml": ["${{ matrix.python }}"],
        "validate-text.yml": ["3.11"],
        "validate.yml": ["3.11"],
    }


def test_g3_censimento_cartella_vuota(es, tmp_path):
    assert es.censimento(tmp_path) == {}
    (tmp_path / "note.txt").write_text("python-version: 3.9\n", encoding="utf-8")
    assert es.censimento(tmp_path) == {}


def test_g3_da_uniformare(es):
    censito = es.censimento(WORKFLOWS)
    assert es.da_uniformare(censito, "3.12") == ["main.yml", "validate-text.yml", "validate.yml"]
    assert es.da_uniformare(censito, "3.11") == ["analizza.yml", "csv-dal-log.yml"]
    assert es.da_uniformare({"b.yml": ["3.10", "3.12"], "a.yml": ["3.12"]}, "3.12") == ["b.yml"]


def test_g3_uniforma(es):
    riga = "          python-version: '3.11'"
    assert es.uniforma(riga, "3.12") == '          python-version: "3.12"'
    assert es.uniforma("python-version: 3.10\n", "3.12") == 'python-version: "3.12"\n'
    matrice = "          python-version: ${{ matrix.python }}\n"
    assert es.uniforma(matrice, "3.12") == matrice


def test_g3_uniforma_un_file_vero(es):
    prima = leggi("main.yml")
    dopo = es.uniforma(prima, "3.12")
    assert es.versioni_python(dopo) == ["3.12", "3.12"]
    righe_prima = prima.splitlines()
    righe_dopo = dopo.splitlines()
    assert len(righe_prima) == len(righe_dopo)
    cambiate = [i for i in range(len(righe_prima)) if righe_prima[i] != righe_dopo[i]]
    assert len(cambiate) == 2


# ---------------------------------------------------------------- G4

def test_g4_espressioni(es):
    assert es.espressioni(leggi("test.yml")) == ["matrix.python"]
    trovate = es.espressioni(leggi("analizza.yml"))
    assert len(trovate) == 7
    assert trovate[0] == "github.event.inputs.immagini || 'immagini'"
    assert es.espressioni(leggi("csv-dal-log.yml")) == []


def test_g4_espressioni_sulla_stessa_riga(es):
    assert es.espressioni("name: ${{ a }}-${{b}}") == ["a", "b"]


def test_g4_variabili_env(es):
    assert es.variabili_env(leggi("validate-text.yml")) == {
        "TEXT": "tei/text/castello-anima-teiText.xml",
        "TAX": "tei/taxonomy/tassonomia-gh.xml",
        "RNG": "schema/tei_all.rng",
        "SCH": "schema/impactindex.sch",
    }


def test_g4_variabili_env_casi_limite(es):
    # in analizza.yml env: sta dentro un passo, non al primo livello
    assert es.variabili_env(leggi("analizza.yml")) == {}
    testo = 'env:\n  SITO: "https://example.org"\njobs:\n'
    assert es.variabili_env(testo) == {"SITO": "https://example.org"}


def test_g4_annotazione(es):
    assert es.annotazione("error", "manca il file") == "::error::manca il file"
    assert es.annotazione("warning", "vuoto", file="a.xml") == "::warning file=a.xml::vuoto"
    attesa = "::error file=a.xml,line=3::spazio"
    assert es.annotazione("error", "spazio", file="a.xml", riga=3) == attesa
    assert es.annotazione("notice", "passo saltato") == "::notice::passo saltato"
    with pytest.raises(ValueError):
        es.annotazione("errore", "livello sbagliato")


def test_g4_lancia(es):
    r = es.lancia([sys.executable, "-c", "print('ciao')"])
    assert r == {"codice": 0, "stdout": "ciao\n", "stderr": ""}


def test_g4_lancia_fallimento(es):
    codice = "import sys; print('::error::guasto', file=sys.stderr); sys.exit(3)"
    r = es.lancia([sys.executable, "-c", codice])
    assert r["codice"] == 3
    assert r["stdout"] == ""
    assert r["stderr"] == "::error::guasto\n"


def test_g4_lancia_cartella_e_comando_mancante(es, tmp_path):
    r = es.lancia([sys.executable, "-c", "from pathlib import Path; print(Path.cwd().name)"],
                  cartella=tmp_path)
    assert r["stdout"].strip() == tmp_path.name
    r = es.lancia(["comando-che-non-esiste-davvero"])
    assert r == {"codice": 127, "stdout": "",
                 "stderr": "comando non trovato: comando-che-non-esiste-davvero"}


# ---------------------------------------------------------------- G5

FINTI = [
    {"nome": "guardia_nfc.py", "codice": 0, "stdout": "Guardia NFC superata.\n", "stderr": ""},
    {"nome": "guardia_spazi.py", "codice": 1,
     "stdout": "::error file=a.xml,line=3::spazio a fine riga\n", "stderr": "1 errore\n"},
    {"nome": "guardia_muta.py", "codice": 2, "stdout": "", "stderr": ""},
]


def test_g5_esegui_guardie(es):
    script = sorted(GUARDIE.glob("*.py"))
    risultati = es.esegui_guardie(script, [str(TESTI)])
    nomi = [r["nome"] for r in risultati]
    assert nomi == ["guardia_bom.py", "guardia_nfc.py", "guardia_spazi.py"]
    assert [r["codice"] for r in risultati] == [0, 0, 1]
    assert "::error file=c001v.xml,line=3::" in risultati[2]["stdout"]


def test_g5_esegui_guardie_senza_argomenti(es):
    # senza la cartella dei testi le guardie rispondono con il codice 2 (uso sbagliato)
    risultati = es.esegui_guardie([GUARDIE / "guardia_nfc.py"], [])
    assert risultati[0]["codice"] == 2
    assert "uso:" in risultati[0]["stderr"]


def test_g5_codice_finale(es):
    assert es.codice_finale(FINTI[:1]) == 0
    assert es.codice_finale(FINTI) == 1
    assert es.codice_finale([]) == 0


def test_g5_rapporto_tutto_bene(es):
    assert es.rapporto(FINTI[:1]) == (
        "# Rapporto delle guardie\n"
        "\n"
        "| Guardia | Esito | Codice |\n"
        "|---|---|---|\n"
        "| guardia_nfc.py | superata | 0 |\n"
        "\n"
        "Guardie superate: 1 su 1.\n"
    )


def test_g5_rapporto_con_errori(es):
    testo = es.rapporto(FINTI)
    assert testo.startswith("# Rapporto delle guardie\n\n| Guardia | Esito | Codice |\n")
    assert "| guardia_spazi.py | FALLITA | 1 |\n" in testo
    assert "Guardie superate: 1 su 3.\n" in testo
    assert ("\n## guardia_spazi.py\n\n```\n"
            "::error file=a.xml,line=3::spazio a fine riga\n1 errore\n```\n") in testo
    assert testo.endswith("\n## guardia_muta.py\n\n```\n(nessun messaggio)\n```\n")
    assert "## guardia_nfc.py" not in testo


def _lancia(*argomenti, cwd):
    nome = "soluzioni.py" if os.environ.get("CORSO_SOLUZIONI") else "esercizi.py"
    return subprocess.run([sys.executable, str(QUI / nome), *argomenti],
                          capture_output=True, text=True, cwd=cwd)


def test_g5_main_come_funzione(es, tmp_path, capsys):
    uscita = tmp_path / "rapporto.md"
    assert es.main([str(GUARDIE), str(TESTI), "-o", str(uscita)]) == 1
    stampato = capsys.readouterr().out
    assert "superata  guardia_nfc.py" in stampato
    assert "FALLITA   guardia_spazi.py" in stampato
    assert "Guardie superate: 2 su 3." in uscita.read_text(encoding="utf-8")


def test_g5_main_da_terminale(es, tmp_path):
    r = _lancia(str(GUARDIE), str(TESTI), cwd=tmp_path)
    assert r.returncode == 1
    testo = (tmp_path / "rapporto.md").read_text(encoding="utf-8")
    assert "| guardia_spazi.py | FALLITA | 1 |" in testo


def test_g5_main_senza_guardie(es, tmp_path):
    vuota = tmp_path / "vuota"
    vuota.mkdir()
    r = _lancia(str(vuota), str(TESTI), cwd=tmp_path)
    assert r.returncode == 2
    assert "nessuna guardia" in r.stderr
    assert not (tmp_path / "rapporto.md").exists()


# Il workflow da completare: dati/guardie.yml (con CORSO_SOLUZIONI=1 si
# controlla invece dati/guardie-soluzione.yml).

def _workflow():
    nome = "guardie-soluzione.yml" if os.environ.get("CORSO_SOLUZIONI") else "guardie.yml"
    return (DATI / nome).read_text(encoding="utf-8")


def test_g5_workflow_completo_e_ben_rientrato():
    testo = _workflow()
    for numero, riga in enumerate(testo.splitlines(), start=1):
        if riga.strip().startswith("#"):
            continue
        assert "___" not in riga, f"riga {numero}: c'è ancora uno spazio da completare"
        assert "\t" not in riga, f"riga {numero}: tabulazione (YAML vuole spazi)"
        rientro = len(riga) - len(riga.lstrip(" "))
        assert rientro % 2 == 0, f"riga {numero}: rientro di {rientro} spazi, non pari"


RIGHE_CHIAVE = [
    r"^  workflow_dispatch:$",
    r"^        uses: actions/setup-python@v5$",
    r"^          python-version: [\"']3\.12[\"']$",
    r"^        run: python3? strumenti/lancia_guardie\.py guardie tei -o rapporto\.md$",
    r"^        uses: actions/upload-artifact@v4$",
    r"^          name: rapporto-guardie$",
    r"^          path: rapporto\.md$",
]


@pytest.mark.parametrize("schema", RIGHE_CHIAVE)
def test_g5_workflow_righe_chiave(schema):
    assert re.search(schema, _workflow(), re.M), f"manca una riga come: {schema}"


def test_g5_workflow_always_due_volte():
    assert len(re.findall(r"^        if: always\(\)$", _workflow(), re.M)) == 2
