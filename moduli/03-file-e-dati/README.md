# Settimana 4 · File e dati tabellari

Questa settimana impari a leggere e scrivere i file di cui vivono i tuoi
repository: testo, Markdown, CSV, JSON ed Excel. Il filo conduttore è uno
solo: un file generato da uno script deve essere **identico** a ogni
esecuzione, su ogni computer, perché i confronti di GitHub dicano la verità.

**Alla fine della settimana saprai:**
- gestire i percorsi con `pathlib` e tradurre il vecchio stile `os.path` dei
  tuoi script;
- aprire, leggere e scrivere file con `with open(...)`, governando codifica e
  fine riga;
- leggere e scrivere CSV con il modulo `csv`, anche con il punto e virgola e il
  BOM di Excel;
- salvare e rileggere JSON stabili, e leggere un xlsx con `openpyxl`;
- scrivere uno strumento con la modalità `--verifica`, sul modello di
  `xlsx_to_csv.py`.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [`pathlib` al posto di `os.path`](giorno-1.md) | `parametri_esempio`, `con_estensione`, `file_tei`, `xml_nell_albero` |
| 2 | [Leggere e scrivere testo](giorno-2.md) | `conta`, `tabella_markdown`, `compila_modello`, `scrivi_testo` |
| 3 | [CSV](giorno-3.md) | `leggi_bande`, `bande_non_valide`, `conta_per_campo`, `rendi_csv` |
| 4 | [JSON e xlsx](giorno-4.md) | `salva_parametri`, `carica_parametri`, `celle_fuori_vocabolario` |
| 5 | [Output riproducibili e modalità «verifica»](giorno-5.md) | mini-progetto: `csv_conteggi`, `scrivi_se_cambiato`, `riallinea`, `main` |

## I file di prova

Nella cartella [`dati/`](dati/) ci sono i file che usano le lezioni e i test:

- `testo-prova.txt`: poche righe di testo per contare righe e parole;
- `modello-rapporto.md`: un modello di rapporto con i segnaposto `{{...}}`;
- `bande.csv`: una tabella `id;banda_N;banda_A` come quella di
  `impact_index.py --bands`, con il BOM e qualche errore messo apposta;
- `log_errori.csv`: le prime righe di `LOG_ERRORI.csv` del protocollo di
  trascrizione (alcune colonne), più una riga di prova;
- `guardia.config.json`: la configurazione della guardia dell'apparato di MC-2.

Non modificarli: i test contano su di loro. Per le tue prove le lezioni usano
una cartella `prove/` nella radice del corso, che crei il primo giorno e
cancelli l'ultimo.

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete,
   lanciato dalla cartella del corso.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 3:

   ```bash
   pytest moduli/03-file-e-dati -k g3
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

Il mini-progetto del giorno 5 riusa due funzioni del giorno 3
(`conta_per_campo` e `rendi_csv`): finiscile prima di cominciarlo.
