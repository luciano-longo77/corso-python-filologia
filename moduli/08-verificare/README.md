# Settimana 9 · Verificare il codice

Questa settimana impari a scrivere i test che ti dicono se una guardia, un
generatore o una modifica fatta con l'AI funzionano davvero, e se continuano a
funzionare. È il modulo che ti permette di accettare con fiducia il codice
scritto da altri, AI compresa.

**Alla fine della settimana saprai:**
- scrivere test con pytest: `assert`, `parametrize`, le opzioni `-k`, `-x`, `-v`;
- preparare i test con le fixture, `tmp_path` e un `conftest.py`, e controllare
  gli errori attesi con `pytest.raises`;
- costruire dati sintetici di cui conosci la risposta giusta, e per ogni regola
  di una guardia TEI un XML minimo buono e uno rotto;
- scrivere un test di regressione contro un file di riferimento, e leggere la
  batteria di mutazioni del Castello;
- rivedere una funzione scritta dall'AI con una lista di controllo in sette punti.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [pytest: il test come affermazione verificabile](giorno-1.md) | `verifica_puntatori`, `casi_banda` |
| 2 | [Fixture, file temporanei ed errori attesi](giorno-2.md) | `scrivi_file`, `verifica_leggi_sigle` |
| 3 | [Dati sintetici e test per le guardie TEI](giorno-3.md) | `tei_minimo`, `verifica_guardia_ws`, `verifica_guardia_nfc` |
| 4 | [Test di regressione](giorno-4.md) | `togli_attributo`, `differenze`, `verifica_elenco` |
| 5 | [Rivedere il codice scritto dall'AI](giorno-5.md) | `verifica_sigle_testimoni`, `normalizza_lemma`, `verifica_normalizza_lemma` |

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi**. Per le prove con pytest
   la lezione del giorno 1 ti fa creare una cartella a parte, `~/prove-pytest`.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 2:

   ```bash
   pytest moduli/08-verificare -k g2
   ```

4. Suggerimenti nascosti nella lezione; soluzioni complete in
   [`soluzioni.py`](soluzioni.py), da guardare dopo aver finito o dopo 20
   minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

## Gli esercizi di questa settimana sono test

Quasi tutti gli esercizi si chiamano `verifica_...`: non scrivi una funzione,
scrivi **il test** di una funzione, che ricevi come argomento `f`. I test del
corso lanciano il tuo test due volte:

- con la **versione giusta** della funzione: il tuo test deve passare;
- con alcune **versioni sbagliate** (errori tipici, molti dei quali sono
  errori dell'AI): il tuo test deve diventare rosso con ciascuna.

Le versioni giusta e sbagliate sono in [`bersagli.py`](bersagli.py). Scrivi i
tuoi test partendo dalla docstring, senza aprirlo: se una versione sbagliata
sopravvive, il messaggio di pytest ti dice quale errore il tuo test non vede.
La spiegazione completa è nel paragrafo 9 della [lezione del giorno 1](giorno-1.md).

Il file [`dati/elenco_atteso.txt`](dati/elenco_atteso.txt) è il riferimento del
test di regressione del giorno 4: non modificarlo.
