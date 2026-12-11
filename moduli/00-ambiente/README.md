# Settimana 1 · Ambiente

Questa settimana prepari il tuo posto di lavoro e scrivi le prime funzioni.
Non serve nessuna conoscenza di programmazione: si parte da zero.

**Alla fine della settimana saprai:**
- usare il terminale e l'interprete Python;
- installare le librerie di un progetto in un ambiente virtuale;
- lanciare uno script e capire il suo codice d'uscita, cioè quello che decide
  la spunta verde o la X rossa su GitHub;
- lavorare in VS Code e salvare il tuo lavoro su GitHub con git;
- leggere dall'inizio alla fine uno dei tuoi script, `xlsx_to_csv.py`.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [Python, il terminale e l'interprete](giorno-1.md) | `saluto`, `versione_ok`, `versione_testo` |
| 2 | [Ambienti virtuali e dipendenze](giorno-2.md) | `pulisci_riga`, `separa`, `leggi_requisiti` |
| 3 | [Eseguire uno script](giorno-3.md) | `conta_righe`, `main` |
| 4 | [L'editor e Git dal terminale](giorno-4.md) | `nome_modulo`, `e_script_python` |
| 5 | [Leggere uno script vero: `xlsx_to_csv.py`](giorno-5.md) | `valore` |

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nel terminale o
   nell'interprete. Gli esempi vanno scritti, non solo letti.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 2:

   ```bash
   pytest moduli/00-ambiente -k g2
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).
