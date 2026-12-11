# Settimana 6 · Lo script come strumento

**Obiettivo:** a fine settimana scrivo script che si usano come strumenti veri:
con un `--help`, opzioni chiare, messaggi utili e codici d'uscita corretti.

> Esercizi e test di questo modulo si preparano la settimana prima di cominciarlo.

## G1 · `argparse`

**Lettura.** Argomenti posizionali, opzioni, `store_true`, `default`, `nargs="*"`,
`type=Path`; la docstring usata come descrizione
([xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py), righe 67–71).
Molte guardie leggono invece `sys.argv` a mano: confronto.

**Esercizi.** Dare un'interfaccia `argparse` alla funzione di una guardia.

## G2 · Sottocomandi

**Lettura.** `add_subparsers` in [cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py) (righe 111–140):
`manink analizza`, `manink valuta`, `manink parametri`. Perché gli import pesanti
stanno dentro le funzioni (`_analizza`).

**Esercizi.** Uno strumento `tei` con due sottocomandi: `conta` e `verifica`.

## G3 · Codici d'uscita, stdout e stderr

**Lettura.** 0 = tutto bene, 1 = problemi trovati, 2 = uso sbagliato; `sys.exit`
con un numero o con un messaggio; i risultati su stdout, i messaggi su stderr;
le annotazioni `::error::` che GitHub mostra in rosso.

**Esercizi.** Il modello «guardia»: raccogliere tutti gli errori, stamparli,
uscire con 1 solo alla fine.

## G4 · Eccezioni

**Lettura.** `try`/`except` su eccezioni precise (`etree.XMLSyntaxError`,
`FileNotFoundError`, `KeyError`), `raise ValueError` con un messaggio chiaro,
perché `except Exception` va usato con cautela. Esempi: `migra` in
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py) e `_applica` in
[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py).

**Esercizi.** Rendere una guardia robusta a un file mancante e a un XML non ben formato.

## G5 · Mini-progetto

Riscrivere la guardia scritta nel modulo 04 come strumento completo: `--help`,
più file in ingresso, `--quiet`, codici d'uscita, test che la lanciano con
`subprocess` come nel modulo 00.
