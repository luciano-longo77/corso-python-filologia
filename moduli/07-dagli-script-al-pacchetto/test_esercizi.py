import os
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest
from lxml import etree

QUI = Path(__file__).parent
DATI = QUI / "dati"
PROVA = DATI / "prova.xml"
T = "{http://www.tei-c.org/ns/1.0}"
XMLID = "{http://www.w3.org/XML/1998/namespace}id"


def _radice():
    return etree.parse(str(PROVA)).getroot()


def _per_id(root, ident):
    for e in root.iter():
        if e.get(XMLID) == ident:
            return e
    raise KeyError(ident)


# ---------------------------------------------------------------- G1

ANALISI = '''\
"""Pipeline."""
from __future__ import annotations

import datetime as dt
import os
from dataclasses import asdict, dataclass, field

import numpy as np

from . import binarizza as B
from . import inchiostri as INK
from .parametri import Parametri


def analizza():
    import scipy
    return scipy
'''


def test_g1_nome_da_percorso(es):
    assert es.nome_da_percorso("src/manink/analisi.py", "src") == "manink.analisi"
    assert es.nome_da_percorso("src/manink/__init__.py", "src") == "manink"
    assert es.nome_da_percorso("tools/gen_skos.py", "tools") == "gen_skos"
    assert es.nome_da_percorso("migrate.py") == "migrate"
    assert es.nome_da_percorso("a/b/c/d.py", "a") == "b.c.d"


def test_g1_moduli_importati_semplici(es):
    assert es.moduli_importati("import sys") == ["sys"]
    assert es.moduli_importati("import argparse, re, sys, datetime") == [
        "argparse", "re", "sys", "datetime"]
    assert es.moduli_importati("import datetime as dt") == ["datetime"]
    assert es.moduli_importati("from lxml import etree") == ["lxml"]
    assert es.moduli_importati("x = 1\nprint(x)\n") == []


def test_g1_moduli_importati_analisi(es):
    assert es.moduli_importati(ANALISI) == [
        "__future__", "datetime", "os", "dataclasses", "numpy", ".", ".parametri"]


def test_g1_moduli_importati_senza_ripetizioni(es):
    codice = "import sys\nfrom lxml import etree\nimport sys\nfrom lxml import isoschematron\n"
    assert es.moduli_importati(codice) == ["sys", "lxml"]


def test_g1_classifica(es):
    gruppi = es.classifica(["__future__", "os.path", "numpy", ".", ".parametri",
                            "lxml", "tomllib", "manink"])
    assert gruppi == {
        "standard": ["__future__", "os.path", "tomllib"],
        "relativi": [".", ".parametri"],
        "altri": ["numpy", "lxml", "manink"],
    }
    assert es.classifica([]) == {"standard": [], "relativi": [], "altri": []}


# ---------------------------------------------------------------- G2


def test_g2_costanti_e_q(es):
    assert es.TEI == "http://www.tei-c.org/ns/1.0"
    assert es.XMLID == XMLID
    assert es.q("seg") == T + "seg"
    assert es.q("choice") == "{http://www.tei-c.org/ns/1.0}choice"


def test_g2_q_trova_gli_elementi(es):
    root = _radice()
    assert len(list(root.iter(es.q("seg")))) == 4
    assert len(list(root.iter(es.q("pb")))) == 1


def test_g2_ln(es):
    root = _radice()
    assert es.ln(root) == "TEI"
    assert es.ln(_per_id(root, "s1")) == "seg"
    assert es.ln(etree.Element("senza_namespace")) == "senza_namespace"
    commento = etree.Comment(" una nota ")
    assert es.ln(commento) is None
    assert es.ln(etree.ProcessingInstruction("xml-model", 'href="x.rng"')) is None


def test_g2_ln_su_tutto_il_file(es):
    nomi = [es.ln(e) for e in _radice().iter()]
    assert None in nomi                      # il commento dentro <p>
    assert nomi.count("seg") == 4


def test_g2_ana_tokens(es):
    root = _radice()
    assert es.ana_tokens(_per_id(root, "s1")) == ["operation-precisatio", "impact-high"]
    assert es.ana_tokens(_per_id(root, "s2")) == ["operation-attenuatio"]
    assert es.ana_tokens(_per_id(root, "s3")) == []
    el = etree.Element("seg", ana="  #a   b ")
    assert es.ana_tokens(el) == ["a", "b"]
    assert es.ana_tokens(etree.Element("seg", ana="")) == []


def test_g2_seg_of(es):
    root = _radice()
    s1 = _per_id(root, "s1")
    assert es.seg_of(s1) == "s1"                          # il seg stesso
    assert es.seg_of(s1.find(T + "choice/" + T + "reg")) == "s1"
    hi = next(root.iter(T + "hi"))
    assert es.seg_of(hi) == "s2"


def test_g2_seg_of_fuori(es):
    root = _radice()
    assert es.seg_of(next(root.iter(T + "head"))) is None
    assert es.seg_of(next(root.iter(T + "pb"))) is None
    senza_id = [s for s in root.iter(T + "seg") if s.get(XMLID) is None][0]
    assert es.seg_of(senza_id) is None
    # un seg senza id dentro un seg con id: vale il più vicino CON id
    fuori = etree.Element(T + "seg", {XMLID: "esterno"})
    dentro = etree.SubElement(fuori, T + "seg")
    parola = etree.SubElement(dentro, T + "w")
    assert es.seg_of(parola) == "esterno"


# ---------------------------------------------------------------- G3


def test_g3_segnalazione(es):
    s = es.Segnalazione("prova.xml", 21, "s3: manca l'asse impact")
    assert (s.file, s.riga, s.messaggio, s.livello) == (
        "prova.xml", 21, "s3: manca l'asse impact", "error")
    assert s.formatta() == "::error file=prova.xml,line=21::s3: manca l'asse impact"
    w = es.Segnalazione("a.xml", 3, "attenzione", livello="warning")
    assert w.formatta() == "::warning file=a.xml,line=3::attenzione"


def test_g3_registro(es):
    r = es.Registro()
    assert r.voci == [] and r.righe() == [] and r.esito() == 0
    r.aggiungi(es.Segnalazione("a.xml", 1, "uno", "warning"))
    assert r.esito() == 0                    # i warning non fanno fallire
    r.aggiungi(es.Segnalazione("a.xml", 2, "due"))
    assert r.esito() == 1
    assert r.righe() == ["::warning file=a.xml,line=1::uno", "::error file=a.xml,line=2::due"]


def test_g3_registri_indipendenti(es):
    primo = es.Registro()
    secondo = es.Registro()
    primo.aggiungi(es.Segnalazione("a.xml", 1, "uno"))
    assert len(primo.voci) == 1
    assert secondo.voci == [], "i due registri condividono la stessa lista!"
    gia_pieno = es.Registro([es.Segnalazione("b.xml", 5, "cinque")])
    assert gia_pieno.righe() == ["::error file=b.xml,line=5::cinque"]


def test_g3_come_dict(es):
    c = es.Configurazione()
    assert c.come_dict() == {
        "testo": "tei/text/castello-anima-teiText.xml",
        "ana": {"assi": ["operation", "impact"], "salta_senza_ana": False},
        "uscita": {"livello": "error", "senza_id": "(senza id)"},
    }
    c.ana.assi.append("fonte")
    assert es.Configurazione().come_dict()["ana"]["assi"] == ["operation", "impact"]


def test_g3_assi_mancanti(es):
    root = _radice()
    par = es.ParametriAna()
    assert es.assi_mancanti(_per_id(root, "s1"), par) == []
    assert es.assi_mancanti(_per_id(root, "s2"), par) == ["impact"]
    assert es.assi_mancanti(_per_id(root, "s3"), par) == ["operation", "impact"]
    assert es.assi_mancanti(_per_id(root, "s2"), es.ParametriAna(assi=["operation"])) == []
    # "impactful" non è l'asse "impact": serve il trattino
    el = etree.Element("seg", ana="#impactful")
    assert es.assi_mancanti(el, es.ParametriAna(assi=["impact"])) == ["impact"]


# ---------------------------------------------------------------- G4


def test_g4_leggi_toml(es):
    assert es.leggi_toml(DATI / "guardia.toml") == {
        "testo": "tei/text/castello-anima-teiText.xml",
        "ana": {"assi": ["operation"], "salta_senza_ana": True},
        "uscita": {"livello": "warning", "senza_id": "?"},
    }


def test_g4_applica(es):
    c = es.Configurazione()
    es.applica(c, {"testo": "altro.xml", "ana": {"assi": ["impact"]}})
    assert c.testo == "altro.xml"
    assert c.ana.assi == ["impact"]
    assert c.ana.salta_senza_ana is False          # non toccato
    assert c.uscita.livello == "error"             # non toccato
    es.applica(c, {})
    assert c.testo == "altro.xml"


def test_g4_applica_rifiuta_gli_sconosciuti(es):
    with pytest.raises(ValueError, match="Parametro sconosciuto: colore"):
        es.applica(es.Configurazione(), {"colore": "rosso"})
    with pytest.raises(ValueError, match=r"Parametro sconosciuto: ana\.asse"):
        es.applica(es.Configurazione(), {"ana": {"asse": ["impact"]}})


def test_g4_applica_sezione_non_tabella(es):
    with pytest.raises(ValueError, match=r"La sezione \[uscita\] deve essere una tabella"):
        es.applica(es.Configurazione(), {"uscita": "warning"})


def test_g4_carica(es):
    assert es.carica() == es.Configurazione()
    c = es.carica(str(DATI / "guardia.toml"))
    assert c.ana.assi == ["operation"]
    assert c.ana.salta_senza_ana is True
    assert c.uscita == es.ParametriUscita(livello="warning", senza_id="?")


def test_g4_carica_errori(es, tmp_path):
    with pytest.raises(ValueError, match="assi_obbligatori"):
        es.carica(str(DATI / "guardia-sbagliata.toml"))
    with pytest.raises(FileNotFoundError):
        es.carica(str(tmp_path / "non-esiste.toml"))
    rotto = tmp_path / "rotto.toml"
    rotto.write_text("[ana]\nassi = [operation]\n", encoding="utf-8")
    with pytest.raises(tomllib.TOMLDecodeError):
        es.carica(str(rotto))


# ---------------------------------------------------------------- G5


def test_g5_pyproject(es):
    testo = es.pyproject("tei-utils", "0.1.0", ["lxml>=5.0"])
    dati = tomllib.loads(testo)
    assert dati["build-system"] == {"requires": ["setuptools>=68"],
                                    "build-backend": "setuptools.build_meta"}
    assert dati["project"] == {"name": "tei-utils", "version": "0.1.0",
                               "requires-python": ">=3.11", "dependencies": ["lxml>=5.0"]}
    assert dati["tool"]["setuptools"]["packages"]["find"] == {"where": ["src"]}


def test_g5_pyproject_con_comandi(es):
    testo = es.pyproject("tei-utils", "0.2.0", ["lxml>=5.0", "openpyxl>=3.1"],
                         comandi={"tei-segs": "tei_utils.cli:main"})
    dati = tomllib.loads(testo)
    assert dati["project"]["dependencies"] == ["lxml>=5.0", "openpyxl>=3.1"]
    assert dati["project"]["scripts"] == {"tei-segs": "tei_utils.cli:main"}
    assert "scripts" not in tomllib.loads(es.pyproject("x", "1.0", []))["project"]


def test_g5_crea_pacchetto(es, tmp_path):
    codice = ('TEI = "http://www.tei-c.org/ns/1.0"\n\n'
              'def q(nome):\n    return "{" + TEI + "}" + nome\n')
    init = es.crea_pacchetto(tmp_path / "tei-utils", "tei_utils", codice, ["lxml>=5.0"])
    assert init == tmp_path / "tei-utils" / "src" / "tei_utils" / "__init__.py"
    assert init.read_text(encoding="utf-8") == codice
    dati = tomllib.loads((tmp_path / "tei-utils" / "pyproject.toml").read_text(encoding="utf-8"))
    assert dati["project"]["name"] == "tei_utils"
    # il pacchetto si importa se src/ è fra i posti dove Python cerca
    ambiente = dict(os.environ, PYTHONPATH=str(tmp_path / "tei-utils" / "src"))
    r = subprocess.run([sys.executable, "-c", "import tei_utils; print(tei_utils.q('seg'))"],
                       capture_output=True, text=True, env=ambiente, cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert r.stdout.strip() == "{http://www.tei-c.org/ns/1.0}seg"


def test_g5_stesso_output_della_guardia_vecchia(es):
    vecchia = subprocess.run([sys.executable, str(DATI / "guardia_vecchia.py"), str(PROVA)],
                             capture_output=True, text=True)
    assert vecchia.returncode == 1
    righe_vecchie = vecchia.stdout.splitlines()
    assert len(righe_vecchie) == 4
    registro = es.controlla_segs(str(PROVA))
    assert registro.righe() == righe_vecchie
    assert registro.esito() == vecchia.returncode


def test_g5_guardia_con_configurazione(es):
    config = es.carica(str(DATI / "guardia.toml"))
    registro = es.controlla_segs(str(PROVA), config)
    assert len(registro.voci) == 1
    assert registro.righe()[0].startswith("::warning file=prova.xml,line=")
    assert registro.righe()[0].endswith("::?: manca l'asse operation")
    assert registro.esito() == 0


def test_g5_guardia_file_da_configurazione(es):
    config = es.Configurazione(testo=str(PROVA))
    assert len(es.controlla_segs(config=config).voci) == 4
