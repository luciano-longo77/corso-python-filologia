# Settimana 9 · Verificare il codice

**Obiettivo:** a fine settimana so scrivere i test che mi dicono se una guardia,
un generatore o una modifica fatta con l'AI funzionano ancora. È il modulo che
mi permette di accettare codice scritto da altri (o dall'AI) con fiducia.

> Esercizi e test di questo modulo si preparano la settimana prima di cominciarlo.

## G1 · pytest

**Lettura.** Test come funzioni `test_*`, `assert`, `pytest -k`, `-x`, `-v`;
`@pytest.mark.parametrize` (già usato nel modulo 01). I test di
[manink](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/).

## G2 · Fixture e file temporanei

**Lettura.** `tmp_path`, `conftest.py` (quello di questo corso e
[quello di manink](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/conftest.py)), fixture che restituiscono un albero
TEI pronto.

## G3 · Dati di prova

**Lettura.** [sintetico.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/sintetico.py): generare dati finti di cui
si conosce la risposta giusta. Per le guardie: un XML minimo corretto e un XML
minimo rotto per ogni regola.

**Esercizi.** I test di due guardie vere, `whitespace_guard` e `guardia_nfc`.

## G4 · Test di regressione

**Lettura.** [run_regression.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/Micro-commits/MC-1/tests/run_regression.py):
confrontare l'output di oggi con un output di riferimento salvato. Quando
aggiornare il riferimento, e come accorgersi di averlo aggiornato per sbaglio.

## G5 · Rivedere codice scritto dall'AI

**Lettura e pratica.** Una lista di controllo: che cosa fa davvero rispetto a
quello che dice la docstring; casi limite (file vuoto, `None`, NFD, namespace
assente); test prima di accettare la modifica; `ruff check`. Applicarla a un
diff recente di uno dei miei repo.
