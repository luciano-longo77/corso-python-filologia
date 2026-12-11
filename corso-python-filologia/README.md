# Corso Python per la filologia digitale

Corso personale di dieci settimane, costruito sul codice che uso davvero nei miei
repository. Ogni modulo parte da un file reale (una guardia TEI, un generatore,
il pacchetto `manink`) invece che da esempi da manuale.

**Ritmo:** un modulo a settimana, cinque giorni, circa un'ora al giorno.

## Da dove parte il corso

Il Python dei miei repository (circa 6.700 righe, 58 file) si divide in tre famiglie:

| Famiglia | Esempi | Cosa serve per governarla |
|---|---|---|
| Guardie di validazione TEI | `whitespace_guard.py`, `guardia_puntatori.py`, `odd_consistency_guard.py` | lxml, codici d'uscita, GitHub Actions |
| Generatori e migratori | `migrate.py`, `gen_skos.py`, `xlsx_to_csv.py`, `estrattore_interventi.py` | file, csv/json, output riproducibili |
| Un pacchetto vero | `manink` | moduli, dataclass, TOML, pytest, numpy |

Punti deboli emersi dalla lettura, che il corso usa come materiale:

- le funzioni di comodo per i namespace (`TEI`, `XMLID`, `q()`, `ln()`, `T()`) sono riscritte in 22 file;
- i percorsi si gestiscono con `os.path` in 12 file e con `pathlib` in 3;
- le guardie non hanno test;
- i workflow usano versioni di Python diverse (3.11 e 3.12).

L'obiettivo non è soprattutto scrivere codice da zero, ma **leggere, verificare e
modificare con sicurezza** il codice che già c'è, anche quello scritto con l'AI.

## Il piano

| Sett. | Modulo | Stato |
|---|---|---|
| 1 | [00 · Ambiente](moduli/00-ambiente/) | pronto |
| 2 | [01 · Fondamenti](moduli/01-fondamenti/) | pronto |
| 3 | [02 · Testo e Unicode](moduli/02-testo-unicode/) | pronto |
| 4 | [03 · File e dati tabellari](moduli/03-file-e-dati/) | piano giornaliero |
| 5 | [04 · XML/TEI con lxml](moduli/04-xml-tei-lxml/) (il modulo centrale) | piano giornaliero |
| 6 | [05 · Lo script come strumento](moduli/05-script-come-strumento/) | piano giornaliero |
| 7 | [06 · Automazione con GitHub Actions](moduli/06-automazione/) | piano giornaliero |
| 8 | [07 · Dagli script al pacchetto](moduli/07-dagli-script-al-pacchetto/) | piano giornaliero |
| 9 | [08 · Verificare il codice](moduli/08-verificare/) | piano giornaliero |
| 10 | [09 · Calcolo e immagini](moduli/09-calcolo-e-immagini/) (facoltativo) | piano giornaliero |

I moduli «pronti» hanno esercizi e test. Per gli altri c'è il piano giorno per
giorno; esercizi e test si preparano la settimana prima di cominciarli.

## Come funziona una giornata (60 minuti)

1. **15' · Lettura.** Il paragrafo del giorno nel README del modulo, più il file
   reale indicato (su GitHub o nel clone locale).
2. **35' · Esercizi.** Si scrivono in `esercizi.py`, al posto di
   `raise NotImplementedError`. Ogni giorno ha i suoi test.
3. **10' · Diario.** Una riga in [DIARIO.md](DIARIO.md): cosa ho capito, cosa no.

## Preparazione (una volta sola)

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

## Lanciare i test

Tutti i test di un modulo:

```bash
pytest moduli/01-fondamenti
```

Solo quelli di un giorno (g1 … g5):

```bash
pytest moduli/01-fondamenti -k g3
```

All'inizio i test sono rossi: è normale, diventano verdi man mano che si
completano gli esercizi.

## Le soluzioni

Ogni modulo ha un `soluzioni.py`. Regola: lo apro solo quando i miei test sono
verdi (per confrontare) o dopo 20 minuti bloccato su un esercizio.

Per controllare che le soluzioni passino i test (è quello che fa la CI del repo):

```bash
CORSO_SOLUZIONI=1 pytest
```

## I repository di riferimento

- [castello-anima-TEI-IA](https://github.com/luciano-longo77/castello-anima-TEI-IA)
- [castello-dell-anima-edizione](https://github.com/luciano-longo77/castello-dell-anima-edizione)
- [manink-manoscritti](https://github.com/luciano-longo77/manink-manoscritti)
- [bertolucci-scartafacci-TEI-edition](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition)
- [AI-assisted-transcription-protocol](https://github.com/luciano-longo77/AI-assisted-transcription-protocol)

Conviene clonarli una volta accanto a questo repository, per aprirli nell'editor
durante la lettura.
