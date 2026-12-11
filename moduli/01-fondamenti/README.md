# Settimana 2 · Fondamenti

Questa settimana impari il Python «di tutti i giorni», quello che compone quasi
tutte le righe dei tuoi script: testo, liste, dizionari, insiemi, cicli,
funzioni. Ogni esercizio è una funzione che esiste davvero, in forma
semplificata, in uno dei tuoi repository.

**Alla fine della settimana saprai:**
- ritagliare e ricomporre stringhe con indici, fette e metodi, e scrivere
  tabelle allineate con le f-string;
- costruire e scorrere liste con `for`, `enumerate`, `range` e `while`, e
  fermarti al momento giusto con `break` o `return`;
- usare dizionari e insiemi come vocabolari controllati: che cosa è ammesso,
  con che cosa si sostituisce, che cosa è fuori lista o duplicato;
- scrivere funzioni piccole che si compongono, e riscrivere in chiaro le
  espressioni condizionali troppo compatte;
- leggere e scrivere le comprehension, e leggere dall'inizio le prime 62 righe
  di `impact_index.py`.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [Le stringhe a fondo](giorno-1.md) | `ana_tokens`, `togli_prefisso`, `nome_locale`, `riga_riepilogo` |
| 2 | [Liste e cicli](giorno-2.md) | `normalizza_wit`, `prima_riga_con`, `larghezza_utile`, `valore_con_prefisso` |
| 3 | [Dizionari e insiemi: i vocabolari controllati](giorno-3.md) | `mappa_medium`, `fuori_vocabolario`, `conta_valori`, `id_duplicati` |
| 4 | [Le funzioni a fondo](giorno-4.md) | `banda_n`, `banda_impatto`, `media_pesata`, `calcola_impatto` |
| 5 | [Comprehension, e una lettura di `impact_index.py`](giorno-5.md) | `righe_non_vuote`, `indice_per_id`, `mani_presenti`, `esito_segmento` |

## Il codice vero di questa settimana

| File | Righe | Giorno |
|---|---|---|
| [whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py) | 85, 93 | 1 |
| [cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py) di manink | 58–61 | 1, 5 |
| [rubriche_bands_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/rubriche_bands_guard.py) | 57–74, 105–108, 128–131 | 2, 3, 5 |
| [migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py) | 30–38, 74–82, 101–112 | 2, 3 |
| [attr_values_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/attr_values_guard.py) | 37–60, 87–92 | 3 |
| [impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py) | 1–62, 142–158 | 1, 4, 5 |
| [xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py) | 47–57 | 5 |

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete
   (`python3`). Gli esempi vanno scritti, non solo letti.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`. Alcuni esercizi usano le funzioni
   dei giorni precedenti: falli in ordine.
3. Lancia i test del giorno, per esempio per il giorno 3:

   ```bash
   pytest moduli/01-fondamenti -k g3
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

Un buon riferimento per tutta la settimana è il
[tutorial ufficiale di Python](https://docs.python.org/3/tutorial/), capitoli 3, 4 e 5.
