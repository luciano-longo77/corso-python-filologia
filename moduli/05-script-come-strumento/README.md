# Settimana 6 · Lo script come strumento

Questa settimana gli script diventano strumenti veri: con un `--help`, opzioni
chiare, messaggi utili e codici d'uscita corretti. Il materiale di lavoro è una
guardia TEI che controlla i `<seg>`, costruita un pezzo al giorno, e accanto le
tue guardie, `xlsx_to_csv.py` e la riga di comando di `manink`.

**Alla fine della settimana saprai:**
- dare a uno script un'interfaccia con `argparse`: argomenti posizionali,
  opzioni, interruttori, tipi, `--help` e `--version`;
- costruire uno strumento con sottocomandi, come `git` e `manink`;
- usare i codici d'uscita 0/1/2, separare stdout e stderr, e scrivere
  annotazioni `::error file=...,line=...::` per GitHub Actions;
- scrivere una guardia che raccoglie tutti i problemi prima di uscire;
- gestire le eccezioni con precisione (`try`/`except`, `raise ValueError`,
  `from e`), senza traceback per i problemi previsti;
- provare uno strumento lanciandolo come processo separato.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [`argparse`: dare un'interfaccia a uno script](giorno-1.md) | `parser_cooccorrenza`, `costruisci_parser`, `main_conta` |
| 2 | [Sottocomandi: uno strumento, più azioni](giorno-2.md) | `comando_conta`, `comando_ids`, `parser_tei`, `main_tei` |
| 3 | [Codici d'uscita, stdout e stderr, il modello «guardia»](giorno-3.md) | `problemi_seg`, `annotazione`, `guardia` |
| 4 | [Eccezioni: quando qualcosa va storto](giorno-4.md) | `leggi_tei`, `intero_positivo`, `guardia_robusta` |
| 5 | [Mini-progetto: una guardia che è uno strumento vero](giorno-5.md) | `raccogli_file`, `costruisci_parser_guardia`, `main` |

## I file di prova

Nella cartella [`dati/`](dati/) ci sono piccoli file TEI ricavati dal Castello:

| File | Che cosa contiene |
|---|---|
| `buono.xml` | tre `<seg>` corretti |
| `rotto.xml` | un `<seg>` senza `xml:id` (riga 14) e un token `@ana` senza `#` (riga 15) |
| `malformato.xml` | un XML non ben formato |
| `non_tei.xml` | un XML ben formato che non è TEI |
| `corpus/` | due capitoli corretti e un file di testo da ignorare |

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nel terminale o
   nell'interprete. Per gli esempi che leggono `dati/`, lavora dalla cartella
   del modulo: `cd moduli/05-script-come-strumento`.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 3:

   ```bash
   pytest moduli/05-script-come-strumento -k g3
   ```

   Molti test di questa settimana lanciano il tuo codice come un programma
   separato e controllano il codice d'uscita, stdout e stderr, come farebbe
   GitHub Actions.

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).
