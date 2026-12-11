import datetime as dt
import os
import subprocess
import sys
from pathlib import Path

QUI = Path(__file__).parent


# ---------------------------------------------------------------- G1

def test_g1_saluto(es):
    assert es.saluto("Teresa") == "Ciao, Teresa!"
    assert es.saluto("Anna La Longa") == "Ciao, Anna La Longa!"


def test_g1_versione_ok(es):
    assert es.versione_ok((3, 12, 1)) is True
    assert es.versione_ok((3, 11, 0)) is True
    assert es.versione_ok((3, 10, 14)) is False
    assert es.versione_ok((3, 9), minima=(3, 8)) is True


def test_g1_la_mia_versione_basta(es):
    assert es.versione_ok(sys.version_info[:3]), "serve Python 3.11 o successivo"


def test_g1_versione_testo(es):
    assert es.versione_testo((3, 12, 1)) == "3.12.1"
    assert es.versione_testo((3, 9, 18)) == "3.9.18"


# ---------------------------------------------------------------- G2

REQ = """\
# Dipendenze della CI
lxml==6.1.3   # fissata per output byte-identici

numpy>=1.24
Pytest
# rdflib  # opzionale
"""


def test_g2_pulisci_riga(es):
    assert es.pulisci_riga("lxml==6.1.3   # fissata") == "lxml==6.1.3"
    assert es.pulisci_riga("  numpy>=1.24\n") == "numpy>=1.24"
    assert es.pulisci_riga("# solo commento") == ""
    assert es.pulisci_riga("") == ""


def test_g2_separa(es):
    assert es.separa("lxml==6.1.3") == ("lxml", "==6.1.3")
    assert es.separa("numpy>=1.24") == ("numpy", ">=1.24")
    assert es.separa("Pytest") == ("pytest", "")
    assert es.separa("OpenPyXL==3.1.5") == ("openpyxl", "==3.1.5")


def test_g2_leggi_requisiti(es):
    assert es.leggi_requisiti(REQ) == {"lxml": "==6.1.3", "numpy": ">=1.24", "pytest": ""}


def test_g2_leggi_requisiti_vuoto(es):
    assert es.leggi_requisiti("") == {}
    assert es.leggi_requisiti("# solo commenti\n\n") == {}


# ---------------------------------------------------------------- G3

def test_g3_conta_righe(es, tmp_path):
    f = tmp_path / "prova.txt"
    f.write_text("uno\ndue\ntre\n", encoding="utf-8")
    assert es.conta_righe(f) == 3


def _lancia(*argomenti, cwd):
    nome = "soluzioni.py" if os.environ.get("CORSO_SOLUZIONI") else "esercizi.py"
    return subprocess.run([sys.executable, str(QUI / nome), *argomenti],
                          capture_output=True, text=True, cwd=cwd)


def test_g3_script_da_terminale(es, tmp_path):
    (tmp_path / "a.txt").write_text("x\ny\n", encoding="utf-8")
    r = _lancia("a.txt", cwd=tmp_path)
    assert r.returncode == 0
    assert r.stdout.strip() == "2 righe  a.txt"


def test_g3_script_senza_argomenti(es, tmp_path):
    r = _lancia(cwd=tmp_path)
    assert r.returncode == 2
    assert "uso:" in r.stderr and r.stdout == ""


def test_g3_script_file_mancante(es, tmp_path):
    (tmp_path / "a.txt").write_text("x\n", encoding="utf-8")
    r = _lancia("manca.txt", "a.txt", cwd=tmp_path)
    assert r.returncode == 1
    assert "manca: manca.txt" in r.stderr
    assert "1 righe  a.txt" in r.stdout


# ---------------------------------------------------------------- G4

def test_g4_nome_modulo(es):
    assert es.nome_modulo("build/migrate.py") == "migrate"
    assert es.nome_modulo("tools/impact_index.py") == "impact_index"


def test_g4_e_script_python(es):
    assert es.e_script_python("tools/impact_index.py") is True
    assert es.e_script_python("README.md") is False
    assert es.e_script_python("schema/tei_all.rng") is False


# ---------------------------------------------------------------- G5

def test_g5_valore_semplici(es):
    assert es.valore(None) == ""
    assert es.valore("testo") == "testo"
    assert es.valore(7) == "7"


def test_g5_valore_numeri(es):
    assert es.valore(3.0) == "3"
    assert es.valore(3.5) == "3.5"


def test_g5_valore_date(es):
    assert es.valore(dt.datetime(2026, 3, 1)) == "2026-03-01"
    assert es.valore(dt.datetime(2026, 3, 1, 14, 30)) == "2026-03-01 14:30:00"
    assert es.valore(dt.date(2026, 3, 1)) == "2026-03-01"
