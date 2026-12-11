import argparse
import os
import subprocess
import sys
from pathlib import Path

import pytest

QUI = Path(__file__).parent
DATI = QUI / "dati"


def _file_esercizi():
    nome = "soluzioni.py" if os.environ.get("CORSO_SOLUZIONI") else "esercizi.py"
    return QUI / nome


def _lancia(*argomenti, cwd=DATI):
    """Lancia il file degli esercizi come script: python3 esercizi.py ARGOMENTI."""
    return subprocess.run([sys.executable, str(_file_esercizi()), *argomenti],
                          capture_output=True, text=True, cwd=cwd)


def _lancia_funzione(funzione, *argomenti, cwd=DATI):
    """Lancia una sola funzione del file come se fosse uno script a sé.

    È come avere un file con dentro soltanto:
        sys.exit(funzione(sys.argv[1:]))
    """
    codice = (
        "import importlib.util, sys\n"
        f"spec = importlib.util.spec_from_file_location('es', {str(_file_esercizi())!r})\n"
        "es = importlib.util.module_from_spec(spec)\n"
        "spec.loader.exec_module(es)\n"
        f"sys.exit(es.{funzione}(sys.argv[1:]))\n"
    )
    return subprocess.run([sys.executable, "-c", codice, *argomenti],
                          capture_output=True, text=True, cwd=cwd)


# ---------------------------------------------------------------- G1

def test_g1_parser_cooccorrenza_predefiniti(es):
    p = es.parser_cooccorrenza()
    assert isinstance(p, argparse.ArgumentParser)
    assert p.prog == "cooccurrence_guard"
    args = p.parse_args([])
    assert args.testo == Path("tei/text/castello-anima-teiText.xml")
    assert args.tassonomia == Path("tei/taxonomy/tassonomia-gh.xml")


def test_g1_parser_cooccorrenza_argomenti(es):
    args = es.parser_cooccorrenza().parse_args(["a.xml"])
    assert args.testo == Path("a.xml")
    assert args.tassonomia == Path("tei/taxonomy/tassonomia-gh.xml")
    args = es.parser_cooccorrenza().parse_args(["a.xml", "t.xml"])
    assert args.tassonomia == Path("t.xml")


def test_g1_costruisci_parser(es):
    p = es.costruisci_parser()
    assert p.prog == "conta_tei"
    args = p.parse_args(["a.xml"])
    assert args.file == [Path("a.xml")]
    assert args.elemento == "seg"
    assert args.totale is False


def test_g1_costruisci_parser_opzioni(es):
    p = es.costruisci_parser()
    args = p.parse_args(["a.xml", "b.xml", "--elemento", "note", "-t"])
    assert args.file == [Path("a.xml"), Path("b.xml")]
    assert args.elemento == "note"
    assert args.totale is True
    assert p.parse_args(["-e", "p", "a.xml"]).elemento == "p"


def test_g1_main_conta(es):
    r = _lancia_funzione("main_conta", "buono.xml", "corpus/cap2.xml")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["3 seg  buono.xml", "1 seg  cap2.xml"]


def test_g1_main_conta_opzioni(es):
    r = _lancia_funzione("main_conta", "-e", "note", "corpus/cap1.xml", "corpus/cap2.xml")
    assert r.stdout.splitlines() == ["0 note  cap1.xml", "1 note  cap2.xml"]
    r = _lancia_funzione("main_conta", "--totale", "buono.xml", "corpus/cap1.xml")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["5 seg in tutto"]


def test_g1_main_conta_help_e_uso_sbagliato(es):
    r = _lancia_funzione("main_conta", "--help")
    assert r.returncode == 0
    assert "Conta gli elementi TEI di uno o più file." in r.stdout
    assert "--elemento" in r.stdout
    r = _lancia_funzione("main_conta")
    assert r.returncode == 2
    assert r.stdout == ""
    assert "usage: conta_tei" in r.stderr
    assert "required: file" in r.stderr


# ---------------------------------------------------------------- G2

def test_g2_parser_tei(es):
    p = es.parser_tei()
    args = p.parse_args(["conta", "a.xml", "b.xml"])
    assert args.comando == "conta"
    assert args.file == [Path("a.xml"), Path("b.xml")]
    assert args.elemento == "seg"
    assert args.funzione is es.comando_conta
    args = p.parse_args(["ids", "a.xml"])
    assert args.comando == "ids"
    assert args.file == Path("a.xml")
    assert args.funzione is es.comando_ids


def test_g2_comandi_diretti(es, capsys):
    args = argparse.Namespace(file=[DATI / "buono.xml"], elemento="seg")
    assert es.comando_conta(args) == 0
    assert capsys.readouterr().out == "3 seg  buono.xml\n"
    args = argparse.Namespace(file=DATI / "corpus" / "cap1.xml")
    assert es.comando_ids(args) == 0
    assert capsys.readouterr().out == "c1-s1\nc1-s2\n"


def test_g2_tei_da_terminale(es):
    r = _lancia_funzione("main_tei", "conta", "-e", "seg", "buono.xml", "rotto.xml")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["3 seg  buono.xml", "3 seg  rotto.xml"]
    r = _lancia_funzione("main_tei", "ids", "rotto.xml")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["s1", "s3"]


def test_g2_tei_senza_sottocomando(es):
    r = _lancia_funzione("main_tei")
    assert r.returncode == 2
    assert "usage: tei" in r.stderr
    r = _lancia_funzione("main_tei", "cancella", "a.xml")
    assert r.returncode == 2
    assert "invalid choice" in r.stderr
    r = _lancia_funzione("main_tei", "--help")
    assert r.returncode == 0
    assert "conta" in r.stdout and "ids" in r.stdout


# ---------------------------------------------------------------- G3

def _radice(nome):
    from lxml import etree
    return etree.parse(DATI / nome).getroot()


def test_g3_problemi_seg(es):
    assert es.problemi_seg(_radice("buono.xml")) == []
    assert es.problemi_seg(_radice("rotto.xml")) == [
        (14, "seg senza xml:id"),
        (15, "s3: token @ana senza '#': impact-alto"),
    ]


def test_g3_problemi_seg_senza_id_e_token(es):
    from lxml import etree
    radice = etree.fromstring(
        '<TEI xmlns="http://www.tei-c.org/ns/1.0"><seg ana="a #b c"/></TEI>')
    assert es.problemi_seg(radice) == [
        (1, "seg senza xml:id"),
        (1, "seg: token @ana senza '#': a"),
        (1, "seg: token @ana senza '#': c"),
    ]


def test_g3_annotazione(es):
    assert (es.annotazione("seg senza xml:id", "rotto.xml", 14)
            == "::error file=rotto.xml,line=14::seg senza xml:id")
    assert (es.annotazione("XML non ben formato", "a.xml")
            == "::error file=a.xml::XML non ben formato")


def test_g3_guardia_superata(es):
    r = _lancia_funzione("guardia", "buono.xml", "corpus/cap1.xml")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["Guardia seg superata: 5 seg in 2 file."]


def test_g3_guardia_raccoglie_tutto(es):
    # il file rotto viene per primo: la guardia non deve fermarsi lì
    r = _lancia_funzione("guardia", "rotto.xml", "buono.xml", "rotto.xml")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "::error file=rotto.xml,line=14::seg senza xml:id",
        "::error file=rotto.xml,line=15::s3: token @ana senza '#': impact-alto",
        "::error file=rotto.xml,line=14::seg senza xml:id",
        "::error file=rotto.xml,line=15::s3: token @ana senza '#': impact-alto",
        "Guardia seg: 4 problemi in 2 file.",
    ]


def test_g3_guardia_percorso_come_scritto(es):
    # nell'annotazione il file è indicato con il percorso ricevuto, non solo con il nome
    r = _lancia_funzione("guardia", "dati/rotto.xml", cwd=QUI)
    assert r.returncode == 1
    percorso = str(Path("dati/rotto.xml"))
    assert r.stdout.splitlines()[0] == f"::error file={percorso},line=14::seg senza xml:id"


def test_g3_guardia_uso_sbagliato(es):
    r = _lancia_funzione("guardia")
    assert r.returncode == 2
    assert "usage: guardia_seg" in r.stderr


# ---------------------------------------------------------------- G4

def test_g4_leggi_tei_buono(es):
    radice = es.leggi_tei(DATI / "buono.xml")
    assert radice.tag == "{http://www.tei-c.org/ns/1.0}TEI"
    assert es.leggi_tei(str(DATI / "buono.xml")).tag.endswith("TEI")


def test_g4_leggi_tei_errori(es):
    with pytest.raises(ValueError, match="manca.xml: file non trovato o non leggibile"):
        es.leggi_tei(DATI / "manca.xml")
    with pytest.raises(ValueError, match="malformato.xml: XML non ben formato: "):
        es.leggi_tei(DATI / "malformato.xml")
    with pytest.raises(ValueError, match="non_tei.xml: non è un documento TEI"):
        es.leggi_tei(DATI / "non_tei.xml")


def test_g4_leggi_tei_collega_le_eccezioni(es):
    from lxml import etree
    with pytest.raises(ValueError) as info:
        es.leggi_tei(DATI / "malformato.xml")
    assert isinstance(info.value.__cause__, etree.XMLSyntaxError)
    with pytest.raises(ValueError) as info:
        es.leggi_tei(DATI / "manca.xml")
    assert isinstance(info.value.__cause__, OSError)


def test_g4_intero_positivo(es):
    assert es.intero_positivo("25") == 25
    assert es.intero_positivo(" 3 ") == 3
    with pytest.raises(ValueError, match="non è un numero intero: 'abc'"):
        es.intero_positivo("abc")
    with pytest.raises(ValueError, match="deve essere maggiore di zero: 0"):
        es.intero_positivo("0")
    with pytest.raises(ValueError, match="deve essere maggiore di zero: -4"):
        es.intero_positivo("-4")


def test_g4_guardia_robusta_file_illeggibili(es):
    r = _lancia_funzione("guardia_robusta", "manca.xml", "malformato.xml", "non_tei.xml",
                         "buono.xml")
    assert r.returncode == 1
    assert "Traceback" not in r.stderr
    errori = r.stderr.splitlines()
    assert errori[0] == "errore: manca.xml: file non trovato o non leggibile"
    assert errori[1].startswith("errore: malformato.xml: XML non ben formato: ")
    assert errori[2] == "errore: non_tei.xml: non è un documento TEI"
    assert len(errori) == 3
    assert r.stdout.splitlines() == ["Guardia seg non superata: 3 file non letti."]


def test_g4_guardia_robusta_come_prima(es):
    r = _lancia_funzione("guardia_robusta", "buono.xml")
    assert r.returncode == 0, r.stderr
    assert r.stderr == ""
    assert r.stdout.splitlines() == ["Guardia seg superata: 3 seg in 1 file."]
    r = _lancia_funzione("guardia_robusta", "rotto.xml", "manca.xml")
    assert r.returncode == 1
    assert r.stdout.splitlines()[-1] == "Guardia seg: 2 problemi in 1 file."
    assert "manca.xml" in r.stderr


# ---------------------------------------------------------------- G5

def test_g5_raccogli_file(es):
    corpus = DATI / "corpus"
    assert es.raccogli_file([corpus, Path("a.xml")]) == [
        corpus / "cap1.xml", corpus / "cap2.xml", Path("a.xml")]
    assert es.raccogli_file([Path("manca.xml")]) == [Path("manca.xml")]
    assert es.raccogli_file([]) == []


def test_g5_raccogli_file_cartella_vuota(es, tmp_path):
    (tmp_path / "note.txt").write_text("niente xml", encoding="utf-8")
    assert es.raccogli_file([tmp_path]) == []


def test_g5_parser(es):
    p = es.costruisci_parser_guardia()
    assert p.prog == "guardia_seg"
    args = p.parse_args(["a.xml", "corpus"])
    assert args.percorsi == [Path("a.xml"), Path("corpus")]
    assert args.quiet is False
    assert args.massimo == 100
    args = p.parse_args(["-q", "--massimo", "5", "a.xml"])
    assert args.quiet is True
    assert args.massimo == 5


def test_g5_help_e_versione(es):
    r = _lancia("--help")
    assert r.returncode == 0
    assert "ogni <seg> deve avere un xml:id" in r.stdout
    assert "--quiet" in r.stdout and "--massimo" in r.stdout
    assert "Codici d'uscita" in r.stdout
    r = _lancia("--version")
    assert r.returncode == 0
    assert r.stdout.strip() == "guardia_seg 1.0"


def test_g5_uso_sbagliato(es):
    r = _lancia()
    assert r.returncode == 2 and r.stdout == ""
    r = _lancia("--massimo", "zero", "buono.xml")
    assert r.returncode == 2
    assert "--massimo" in r.stderr
    r = _lancia("--massimo", "0", "buono.xml")
    assert r.returncode == 2


def test_g5_cartella_senza_xml(es, tmp_path):
    r = _lancia(str(tmp_path))
    assert r.returncode == 2
    assert r.stderr.strip() == "errore: nessun file .xml da controllare"


def test_g5_tutto_bene(es):
    r = _lancia("corpus", "buono.xml")
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == [
        "ok  cap1.xml (2 seg)",
        "ok  cap2.xml (1 seg)",
        "ok  buono.xml (3 seg)",
        "Guardia seg superata: 6 seg in 3 file.",
    ]
    r = _lancia("-q", "corpus", "buono.xml")
    assert r.returncode == 0
    assert r.stdout == ""


def test_g5_problemi(es):
    r = _lancia("buono.xml", "rotto.xml")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "ok  buono.xml (3 seg)",
        "::error file=rotto.xml,line=14::seg senza xml:id",
        "::error file=rotto.xml,line=15::s3: token @ana senza '#': impact-alto",
        "Guardia seg: 2 problemi in 1 file.",
    ]
    r = _lancia("--quiet", "buono.xml", "rotto.xml")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "::error file=rotto.xml,line=14::seg senza xml:id",
        "::error file=rotto.xml,line=15::s3: token @ana senza '#': impact-alto",
    ]


def test_g5_percorso_come_scritto(es):
    r = _lancia("-q", "dati/rotto.xml", cwd=QUI)
    percorso = str(Path("dati/rotto.xml"))
    assert r.stdout.splitlines()[1] == (
        f"::error file={percorso},line=15::s3: token @ana senza '#': impact-alto")


def test_g5_massimo(es):
    r = _lancia("-q", "--massimo", "1", "rotto.xml", "rotto.xml")
    assert r.returncode == 1
    assert r.stdout.splitlines() == [
        "::error file=rotto.xml,line=14::seg senza xml:id",
        "... e altri 3 problemi.",
    ]


def test_g5_file_illeggibili(es):
    r = _lancia("malformato.xml", "corpus", "manca.xml")
    assert r.returncode == 1
    assert "Traceback" not in r.stderr
    assert r.stderr.splitlines()[0].startswith("errore: malformato.xml: XML non ben formato")
    assert r.stderr.splitlines()[1] == "errore: manca.xml: file non trovato o non leggibile"
    assert r.stdout.splitlines() == [
        "ok  cap1.xml (2 seg)",
        "ok  cap2.xml (1 seg)",
        "Guardia seg non superata: 2 file non letti.",
    ]
    r = _lancia("-q", "manca.xml", "buono.xml")
    assert r.returncode == 1
    assert r.stdout == ""
    assert r.stderr == "errore: manca.xml: file non trovato o non leggibile\n"
