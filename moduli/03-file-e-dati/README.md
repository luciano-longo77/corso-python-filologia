# Settimana 4 · File e dati tabellari

**Obiettivo:** a fine settimana leggo e scrivo file di testo, CSV, JSON e xlsx
con `pathlib`, senza lasciare file aperti e con output identici a ogni esecuzione.

> Esercizi e test di questo modulo si preparano la settimana prima di cominciarlo.

## G1 · `pathlib` al posto di `os.path`

**Lettura.** `Path`, `/` per unire percorsi, `.name`, `.stem`, `.suffix`,
`.parent`, `.exists()`, `.glob()` e `.rglob()`, `Path(__file__).resolve().parent`.
Oggi i miei script usano `os.path` in 12 file e `pathlib` in 3: confronta
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py) (os.path) con
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py) (pathlib).

**Esercizi.** Riscrivere con `pathlib` tre funzioni prese da `cli.py` e
`guardia_nfc.py`; trovare tutti gli `.xml` di una cartella di prova.

## G2 · Leggere e scrivere testo

**Lettura.** `read_text`/`write_text` con `encoding="utf-8"` sempre esplicito;
`with open(...) as f` e perché chiude il file anche in caso di errore; `newline`
e i fine riga Windows.

**Esercizi.** Contare righe e parole di un file; scrivere un rapporto Markdown
come fanno [gen_data_dictionary.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/gen_data_dictionary.py) e
[estrattore_interventi.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/estrattore_interventi.py).
Nota: `gen_data_dictionary.py` tiene il testo del rapporto in costanti
lunghissime. Discutere l'alternativa di un modello in un file a parte.

## G3 · CSV

**Lettura.** `csv.reader`, `csv.DictReader`, `csv.writer`, `QUOTE_MINIMAL`,
`lineterminator="\n"`, il punto e virgola come separatore (`delimiter=";"`).

**Esercizi.** Leggere una tabella `id;banda_N;banda_A` come quella di
`impact_index.py --bands`; validarne i valori contro il vocabolario; riscrivere
`rendi_csv` di `xlsx_to_csv.py`.

## G4 · JSON e xlsx

**Lettura.** `json.load`/`json.dump` con `ensure_ascii=False`, `indent=2`,
`sort_keys=True` (per diff leggibili). `openpyxl.load_workbook(..., data_only=True)`,
fogli, righe, menu a tendina (validazioni) che `openpyxl` legge ma non applica.

**Esercizi.** Salvare e rileggere i parametri di un'analisi come fa
`analisi.json` di manink; leggere un xlsx di prova e trovare le celle fuori
vocabolario.

## G5 · Output riproducibili

**Lettura.** Perché i miei derivati devono essere «byte-identici»: ordinare
sempre (`sorted`), date in ISO, numeri formattati, nessun dato dipendente
dalla macchina. La modalità `--verifica` di `xlsx_to_csv.py`: confrontare il
nuovo con il vecchio prima di scrivere.

**Mini-progetto.** Una funzione `scrivi_se_cambiato(percorso, testo)` che
restituisce `"scritto"`, `"allineato"` o `"da riallineare"` (in modalità
verifica), con i test.
