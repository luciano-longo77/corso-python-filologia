# Settimana 7 · Automazione con GitHub Actions

Questa settimana guardi dietro la spunta verde e la X rossa: chi lancia le tue
guardie, quando, su quale Python, e come leggere ciò che succede nella scheda
Actions. Gli esercizi leggono i tuoi workflow veri come testo, riga per riga,
e finiscono con uno script che lancia tutte le guardie e un workflow che lo usa.

**Alla fine della settimana saprai:**
- leggere un workflow riga per riga, rientro YAML compreso, e dire quando parte;
- orientarti nella scheda Actions del browser: trovare il passo fallito, le
  annotazioni, gli allegati; lanciare un workflow a mano e rilanciarne uno;
- preparare Python in un workflow in modo riproducibile, e uniformare le
  versioni fra i tuoi repository (oggi 3.11 nel Castello, 3.12 altrove);
- usare variabili d'ambiente, espressioni `${{ }}`, annotazioni `::error::`,
  allegati e la pagina di riepilogo;
- lanciare altri programmi da Python con `subprocess.run`, come fa GitHub con
  ogni passo.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [Anatomia di un workflow](giorno-1.md) | `rientro`, `chiavi_principali`, `nomi_dei_passi` |
| 2 | [Quando parte un workflow](giorno-2.md) | `lista_in_linea`, `eventi`, `percorsi`, `corrisponde` |
| 3 | [Python in CI](giorno-3.md) | `versioni_python`, `censimento`, `da_uniformare`, `uniforma` |
| 4 | [Variabili, espressioni, annotazioni, allegati](giorno-4.md) | `espressioni`, `variabili_env`, `annotazione`, `lancia` |
| 5 | [Mini-progetto: tutte le guardie, un rapporto](giorno-5.md) | `esegui_guardie`, `codice_finale`, `rapporto`, `main`, il workflow `dati/guardie.yml` |

## I file di prova

- [`dati/workflows/`](dati/workflows/): copie esatte di sette tuoi workflow
  (`csv-dal-log.yml`, `validate-text.yml`, `main.yml`, `validate.yml`,
  `test.yml`, `analizza.yml`, `ci.yml`), con gli stessi numeri di riga degli
  originali. Sono copie: correggere qui non cambia i tuoi repository.
- [`dati/guardie/`](dati/guardie/) e [`dati/testi/`](dati/testi/): tre
  guardie di prova e due piccoli testi TEI, per il mini-progetto.
- [`dati/guardie.yml`](dati/guardie.yml): il workflow da completare il giorno 5.
  La versione completa è in `dati/guardie-soluzione.yml`: guardala solo alla fine.

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete, dalla
   cartella del corso, e tenendo aperta nel browser la scheda Actions di un tuo
   repository.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 2:

   ```bash
   pytest moduli/06-automazione -k g2
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

> Questa settimana **non si modifica** nessun tuo repository: le decisioni
> (quale versione di Python, che cosa fare della lista `paths` ripetuta) si
> annotano nel diario e si applicano quando vuoi, a corso avviato.
