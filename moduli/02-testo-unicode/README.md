# Settimana 3 · Testo e Unicode

Questa settimana impari a guardare **sotto** il testo: perché due parole
identiche a schermo possono essere diverse per Python, che cosa c'è davvero in
un file, come si cercano e si estraggono forme di testo con le espressioni
regolari. Per un filologo è il modulo più importante dopo lxml: accenti composti
e scomposti, apostrofi dritti e tipografici, spazi non separabili e il BOM dei
file di Excel sono ovunque nei tuoi testi.

**Alla fine della settimana saprai:**
- che cos'è un *code point*, e la differenza fra le forme NFC e NFD;
- la differenza fra testo e byte, che cosa sono le codifiche e il BOM, e perché
  `xlsx_to_csv.py` usa `utf-8-sig`;
- riconoscere spazi speciali, caratteri invisibili e diacritici, e
  trattarli con `unicodedata`;
- cercare, contare, sostituire ed estrarre con il modulo `re`;
- leggere dall'inizio alla fine `CLAUSE`, l'espressione regolare della guardia
  dei commenti del Castello.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [Caratteri e code point: NFC e NFD](giorno-1.md) | `punti_di_codice`, `scheda`, `e_nfc`, `testi_non_nfc` |
| 2 | [Byte, codifiche e BOM](giorno-2.md) | `ha_bom`, `decodifica`, `misure`, `intestazioni` |
| 3 | [Spazi, lettere e diacritici](giorno-3.md) | `ha_spazio_spurio`, `saldato_a_parola`, `senza_diacritici`, `caratteri_sospetti` |
| 4 | [Espressioni regolari per cercare](giorno-4.md) | `sigle`, `conta_cioe`, `conta_s_intende`, `concordanza` |
| 5 | [Espressioni regolari per sostituire e leggere strutture](giorno-5.md) | `normalizza_confronto`, `leggi_clausola`, `espandi` |

## Il codice che leggerai

| Giorno | File | Righe |
|---|---|---|
| 1 | [guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py) | 1-17 |
| 2 | [xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py) | 88-97 |
| 3 | [whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py) | 47-67 |
| 4 | [migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py), [conteggi_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/conteggi_guard.py) | 41 e 166-175; 98-106 |
| 5 | [verifica_specimen.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/verifica_specimen.py), [commenti_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/commenti_guard.py) | 35-38; 30-36 e 72-87 |

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete. Gli
   esempi di questa settimana contengono caratteri che a occhio non si
   distinguono: scrivili come sono scritti (per esempio `"e\u0300"`), non
   ricopiarli «a vista».
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 2:

   ```bash
   pytest moduli/02-testo-unicode -k g2
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).
