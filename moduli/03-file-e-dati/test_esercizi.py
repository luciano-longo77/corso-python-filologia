import csv
import io
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl
from openpyxl.worksheet.datavalidation import DataValidation

QUI = Path(__file__).parent
DATI = QUI / "dati"


# ---------------------------------------------------------------- G1

def test_g1_parametri_esempio(es):
    atteso = Path("src/manink/modelli/manink.toml")
    assert es.parametri_esempio("src/manink/cli.py") == atteso
    assert es.parametri_esempio(Path("src/manink/cli.py")) == atteso
    assert isinstance(es.parametri_esempio("cli.py"), Path)


def test_g1_con_estensione(es):
    assert es.con_estensione("uscita/valutazione.txt", ".md") == Path("uscita/valutazione.md")
    assert es.con_estensione("uscita/valutazione", ".json") == Path("uscita/valutazione.json")
    assert es.con_estensione("archivio.tar.gz", ".zip") == Path("archivio.tar.zip")
    assert isinstance(es.con_estensione("a.txt", ".md"), Path)


def _albero(radice):
    """Una piccola cartella di prova, come quella di un repository TEI."""
    for nome in ["testo.xml", "castello.odd", "note.txt", "header.xml",
                 "MC-1/data/testo.xml", "MC-2/data/testo.xml", "MC-2/data/schema.rng"]:
        f = radice / nome
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("<TEI/>\n", encoding="utf-8")


def test_g1_file_tei(es, tmp_path):
    _albero(tmp_path)
    trovati = es.file_tei(tmp_path)
    assert trovati == [tmp_path / "castello.odd", tmp_path / "header.xml",
                       tmp_path / "testo.xml"]
    assert all(isinstance(p, Path) for p in trovati)


def test_g1_file_tei_cartella_vuota(es, tmp_path):
    assert es.file_tei(tmp_path) == []
    assert es.file_tei(str(tmp_path)) == []


def test_g1_xml_nell_albero(es, tmp_path):
    _albero(tmp_path)
    assert es.xml_nell_albero(tmp_path) == [
        "MC-1/data/testo.xml", "MC-2/data/testo.xml", "header.xml", "testo.xml"]


# ---------------------------------------------------------------- G2

def test_g2_conta_file_di_prova(es):
    assert es.conta(DATI / "testo-prova.txt") == (5, 35)


def test_g2_conta_casi_limite(es, tmp_path):
    vuoto = tmp_path / "vuoto.txt"
    vuoto.write_text("", encoding="utf-8")
    assert es.conta(vuoto) == (0, 0)
    # fine riga Windows e ultima riga senza "a capo"
    windows = tmp_path / "windows.txt"
    windows.write_bytes("prima riga\r\nseconda  riga, più lunga\r\nterza".encode("utf-8"))
    assert es.conta(windows) == (3, 7)


def test_g2_tabella_markdown(es):
    assert es.tabella_markdown(["elemento", "n"], [["add", 3], ["del", 1]]) == (
        "| elemento | n |\n|---|---|\n| add | 3 |\n| del | 1 |\n")


def test_g2_tabella_markdown_barre_e_vuota(es):
    assert es.tabella_markdown(["forma"], [["a|b"]]) == "| forma |\n|---|\n| a\\|b |\n"
    assert es.tabella_markdown(["a", "b", "c"], []) == "| a | b | c |\n|---|---|---|\n"


def test_g2_compila_modello(es):
    modello = (DATI / "modello-rapporto.md").read_text(encoding="utf-8")
    testo = es.compila_modello(modello, {"titolo": "Interventi editoriali",
                                         "fonte": "tei/text/castello-anima-teiText.xml",
                                         "tabella": "| a |\n|---|\n"})
    assert testo.startswith("# Interventi editoriali\n")
    assert "`tei/text/castello-anima-teiText.xml`" in testo
    assert "{{" not in testo
    assert testo.endswith("| a |\n|---|\n\n")


def test_g2_compila_modello_segnaposto_senza_valore(es):
    assert es.compila_modello("{{a}} e {{b}}", {"a": 1}) == "1 e {{b}}"


def test_g2_scrivi_testo(es, tmp_path):
    f = tmp_path / "docs" / "rapporti" / "interventi.md"
    assert es.scrivi_testo(f, "# Già fatto\nseconda riga\n") is None
    assert f.read_bytes() == "# Già fatto\nseconda riga\n".encode("utf-8")
    es.scrivi_testo(f, "nuovo\n")
    assert f.read_text(encoding="utf-8") == "nuovo\n"


# ---------------------------------------------------------------- G3

BANDE_ATTESE = {
    "seg-1-01": ("alta", "media"),
    "seg-1-02": ("critica", "alta"),
    "seg-1-03": ("media", "bassa"),
    "seg-1-04": ("altissima", "media"),
    "seg-1-06": ("bassa", "massima"),
}


def test_g3_leggi_bande(es):
    assert es.leggi_bande(DATI / "bande.csv") == BANDE_ATTESE


def test_g3_leggi_bande_senza_bom(es, tmp_path):
    f = tmp_path / "bande.csv"
    f.write_text("seg-9;Media;ALTA\n", encoding="utf-8")
    assert es.leggi_bande(f) == {"seg-9": ("media", "alta")}


def test_g3_bande_non_valide(es):
    assert es.bande_non_valide(BANDE_ATTESE) == [
        "seg-1-04: banda_N 'altissima' fuori vocabolario",
        "seg-1-06: banda_A 'massima' fuori vocabolario",
    ]
    assert es.bande_non_valide({"z": ("x", "y"), "a": ("alta", "alta")}) == [
        "z: banda_N 'x' fuori vocabolario",
        "z: banda_A 'y' fuori vocabolario",
    ]
    assert es.bande_non_valide({}) == []


def test_g3_conta_per_campo(es):
    log = DATI / "log_errori.csv"
    assert es.conta_per_campo(log, "LIVELLO") == {"A": 8, "B": 2, "C": 1}
    # la cella vuota di PROVA-01 non si conta
    assert es.conta_per_campo(log, "ESITO") == {
        "stabilizzato": 4, "ricorrente": 3, "non_delegabile": 3}


def test_g3_conta_per_campo_virgole_fra_virgolette(es):
    segmenti = es.conta_per_campo(DATI / "log_errori.csv", "SEGMENTO")
    assert segmenti["Frontespizio, rr.8,14"] == 2
    assert "Frontespizio" not in segmenti


def test_g3_rendi_csv(es):
    assert es.rendi_csv([["a", "b"], ["x, y", "z"]]) == 'a,b\n"x, y",z\n'
    assert es.rendi_csv([['dice "sì"', ""]]) == '"dice ""sì""",\n'
    assert es.rendi_csv([]) == ""


def test_g3_rendi_csv_punto_e_virgola(es):
    assert es.rendi_csv([["id", "banda_N"], ["x, y", "a;b"]], ";") == (
        'id;banda_N\nx, y;"a;b"\n')


def test_g3_rendi_csv_andata_e_ritorno(es):
    righe = [["A-005", "da ‹corr. su «di»› quello che", "riga 1\nriga 2"], ["", "3", "|"]]
    testo = es.rendi_csv(righe)
    assert list(csv.reader(io.StringIO(testo, newline=""))) == righe


# ---------------------------------------------------------------- G4

def test_g4_salva_parametri(es, tmp_path):
    f = tmp_path / "analisi.json"
    es.salva_parametri(f, {"nota": "mano di Teresa, c. 2r", "inchiostri": {"numero": 2}})
    assert f.read_bytes().decode("utf-8") == (
        '{\n'
        '  "inchiostri": {\n'
        '    "numero": 2\n'
        '  },\n'
        '  "nota": "mano di Teresa, c. 2r"\n'
        '}\n')


def test_g4_salva_parametri_accenti_e_andata_e_ritorno(es, tmp_path):
    f = tmp_path / "p.json"
    parametri = {"binarizzazione": "sauvola", "città": "Palermo", "soglie": [0.5, 0.66, 0.82],
                 "riferimenti": None, "con_html": True}
    es.salva_parametri(f, parametri)
    testo = f.read_text(encoding="utf-8")
    assert '"città": "Palermo"' in testo and "\\u" not in testo
    assert json.loads(testo) == parametri


DEFAULTS = {"retrace_hands": ["#ink_3-dark"], "retrace_resp": ["#s-teresa"],
            "cartulazione": None}


def test_g4_carica_parametri_file_vero(es):
    p = es.carica_parametri(DATI / "guardia.config.json", DEFAULTS)
    assert p["cartulazione"] == {"from": "168r", "to": "183v"}
    assert p["retrace_hands"] == ["#ink_3-dark"]
    assert DEFAULTS["cartulazione"] is None, "i predefiniti non devono cambiare"


def test_g4_carica_parametri_file_parziale_o_assente(es, tmp_path):
    f = tmp_path / "guardia.config.json"
    f.write_text('{"retrace_resp": ["#editor"]}', encoding="utf-8")
    assert es.carica_parametri(f, DEFAULTS) == {
        "retrace_hands": ["#ink_3-dark"], "retrace_resp": ["#editor"], "cartulazione": None}
    assenti = es.carica_parametri(tmp_path / "non-esiste.json", DEFAULTS)
    assert assenti == DEFAULTS
    assert assenti is not DEFAULTS, "serve una copia, non lo stesso dizionario"


def _log_xlsx(percorso):
    """Un piccolo log editoriale, con il menu a tendina sulla colonna LIVELLO."""
    libro = openpyxl.Workbook()
    ws = libro.active
    ws.title = "LOG_ERRORI"
    ws.append(["ID_ERRORE", "LIVELLO", "ESITO"])
    ws.append(["A-001", "A", "stabilizzato"])
    ws.append(["A-002", "B", "ricorrente"])
    ws.append(["A-003", "a", "ricorrente"])        # minuscola: fuori vocabolario
    ws.append(["A-004", None, "stabilizzato"])     # vuota: non si segnala
    ws.append(["A-005", "A ", "non_delegabile"])   # spazio finale: fuori vocabolario
    ws.append(["A-006", "C", "stabilizzato"])      # valore incollato, fuori menu
    menu = DataValidation(type="list", formula1='"A,B"', allow_blank=True)
    ws.add_data_validation(menu)
    menu.add("B2:B100")
    altro = libro.create_sheet("LISTE")
    altro.append(["LIVELLO"])
    libro.save(percorso)


def test_g4_celle_fuori_vocabolario(es, tmp_path):
    f = tmp_path / "LOG_editoriale_AI.xlsx"
    _log_xlsx(f)
    assert es.celle_fuori_vocabolario(f, "LOG_ERRORI", "LIVELLO", {"A", "B"}) == [
        "B4", "B6", "B7"]
    assert es.celle_fuori_vocabolario(
        f, "LOG_ERRORI", "ESITO", {"stabilizzato", "ricorrente", "non_delegabile"}) == []


def test_g4_celle_fuori_vocabolario_altra_colonna(es, tmp_path):
    f = tmp_path / "log.xlsx"
    _log_xlsx(f)
    assert es.celle_fuori_vocabolario(f, "LOG_ERRORI", "ESITO", {"ricorrente"}) == [
        "C2", "C5", "C6", "C7"]


# ---------------------------------------------------------------- G5

def test_g5_csv_conteggi(es):
    assert es.csv_conteggi({"B": 2, "A": 8}, "LIVELLO") == "LIVELLO,n\nA,8\nB,2\n"
    # l'ordine in cui sono stati contati i valori non deve contare
    uno = es.csv_conteggi({"ricorrente": 3, "stabilizzato": 4}, "ESITO")
    due = es.csv_conteggi({"stabilizzato": 4, "ricorrente": 3}, "ESITO")
    assert uno == due == "ESITO,n\nricorrente,3\nstabilizzato,4\n"
    assert es.csv_conteggi({}, "ESITO") == "ESITO,n\n"


def test_g5_scrivi_se_cambiato(es, tmp_path):
    f = tmp_path / "csv" / "livello.csv"
    assert es.scrivi_se_cambiato(f, "LIVELLO,n\nA,8\n") == "scritto"
    assert f.read_bytes() == b"LIVELLO,n\nA,8\n"
    assert es.scrivi_se_cambiato(f, "LIVELLO,n\nA,8\n") == "allineato"
    assert es.scrivi_se_cambiato(f, "LIVELLO,n\nA,9\n") == "scritto"
    assert f.read_text(encoding="utf-8") == "LIVELLO,n\nA,9\n"


def test_g5_scrivi_se_cambiato_in_verifica_non_scrive(es, tmp_path):
    f = tmp_path / "livello.csv"
    f.write_text("vecchio\n", encoding="utf-8")
    assert es.scrivi_se_cambiato(f, "nuovo\n", verifica=True) == "da riallineare"
    assert f.read_text(encoding="utf-8") == "vecchio\n"
    manca = tmp_path / "sub" / "manca.csv"
    assert es.scrivi_se_cambiato(manca, "x\n", verifica=True) == "da riallineare"
    assert not manca.exists() and not manca.parent.exists()
    assert es.scrivi_se_cambiato(f, "vecchio\n", verifica=True) == "allineato"


def test_g5_scrivi_se_cambiato_codifica(es, tmp_path):
    f = tmp_path / "per-excel.csv"
    assert es.scrivi_se_cambiato(f, "città\n", encoding="utf-8-sig") == "scritto"
    assert f.read_bytes() == b"\xef\xbb\xbf" + "città\n".encode("utf-8")
    assert es.scrivi_se_cambiato(f, "città\n", encoding="utf-8-sig") == "allineato"


def test_g5_riallinea(es, tmp_path):
    cartella = tmp_path / "csv"
    derivati = {"livello.csv": "LIVELLO,n\nA,8\n", "esito.csv": "ESITO,n\n"}
    assert es.riallinea(cartella, derivati, verifica=True) == {
        "esito.csv": "da riallineare", "livello.csv": "da riallineare"}
    assert not cartella.exists()
    esiti = es.riallinea(cartella, derivati)
    assert esiti == {"esito.csv": "scritto", "livello.csv": "scritto"}
    assert list(esiti) == ["esito.csv", "livello.csv"]
    assert es.riallinea(cartella, derivati) == {"esito.csv": "allineato",
                                                "livello.csv": "allineato"}


def test_g5_riallinea_orfani(es, tmp_path):
    cartella = tmp_path / "csv"
    cartella.mkdir()
    (cartella / "vecchio_foglio.csv").write_text("x\n", encoding="utf-8")
    (cartella / "LEGGIMI.md").write_text("non è un csv\n", encoding="utf-8")
    derivati = {"livello.csv": "LIVELLO,n\n"}
    assert es.riallinea(cartella, derivati, verifica=True) == {
        "livello.csv": "da riallineare", "vecchio_foglio.csv": "da rimuovere"}
    assert (cartella / "vecchio_foglio.csv").exists()
    assert es.riallinea(cartella, derivati) == {
        "livello.csv": "scritto", "vecchio_foglio.csv": "rimosso"}
    assert not (cartella / "vecchio_foglio.csv").exists()
    assert (cartella / "LEGGIMI.md").exists()


def _lancia(*argomenti, cwd):
    nome = "soluzioni.py" if os.environ.get("CORSO_SOLUZIONI") else "esercizi.py"
    return subprocess.run([sys.executable, str(QUI / nome), *argomenti],
                          capture_output=True, text=True, encoding="utf-8", cwd=cwd)


def test_g5_script_uso(es, tmp_path):
    r = _lancia(cwd=tmp_path)
    assert r.returncode == 2 and "uso:" in r.stderr and r.stdout == ""
    r = _lancia("solo-uno.csv", "--verifica", cwd=tmp_path)
    assert r.returncode == 2
    r = _lancia("manca.csv", "uscita", cwd=tmp_path)
    assert r.returncode == 1 and "manca il file sorgente: manca.csv" in r.stderr


def test_g5_script_ciclo_completo(es, tmp_path):
    shutil.copy(DATI / "log_errori.csv", tmp_path / "log_errori.csv")
    r = _lancia("log_errori.csv", "csv", cwd=tmp_path)
    assert r.returncode == 0, r.stderr
    assert r.stdout.splitlines() == ["scritto         esito.csv",
                                     "scritto         livello.csv",
                                     "scritto         tipo_errore.csv"]
    livello = tmp_path / "csv" / "livello.csv"
    assert livello.read_bytes() == b"LIVELLO,n\nA,8\nB,2\nC,1\n"

    r = _lancia("--verifica", "log_errori.csv", "csv", cwd=tmp_path)
    assert r.returncode == 0
    assert r.stdout.count("allineato") == 3

    livello.write_text("LIVELLO,n\nA,8\n", encoding="utf-8")       # modifica a mano
    (tmp_path / "csv" / "orfano.csv").write_text("x\n", encoding="utf-8")
    r = _lancia("log_errori.csv", "csv", "--verifica", cwd=tmp_path)
    assert r.returncode == 1
    assert "da riallineare  livello.csv" in r.stdout
    assert "da rimuovere    orfano.csv" in r.stdout
    assert livello.read_text(encoding="utf-8") == "LIVELLO,n\nA,8\n", "in verifica non si scrive"

    r = _lancia("log_errori.csv", "csv", cwd=tmp_path)
    assert r.returncode == 0
    assert livello.read_bytes() == b"LIVELLO,n\nA,8\nB,2\nC,1\n"
    assert not (tmp_path / "csv" / "orfano.csv").exists()
