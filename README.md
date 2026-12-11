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

| Sett. | Modulo | Argomento |
|---|---|---|
| 1 | [00 · Ambiente](moduli/00-ambiente/) | terminale, interprete, ambiente virtuale, primo script, git |
| 2 | [01 · Fondamenti](moduli/01-fondamenti/) | stringhe, liste, dizionari, insiemi, funzioni, comprehension |
| 3 | [02 · Testo e Unicode](moduli/02-testo-unicode/) | NFC/NFD, codifiche e BOM, spazi speciali, espressioni regolari |
| 4 | [03 · File e dati tabellari](moduli/03-file-e-dati/) | pathlib, file di testo, CSV, JSON, Excel, output riproducibili |
| 5 | [04 · XML/TEI con lxml](moduli/04-xml-tei-lxml/) | l'albero, namespace, text e tail, modifiche, puntatori, validazione |
| 6 | [05 · Lo script come strumento](moduli/05-script-come-strumento/) | argparse, sottocomandi, codici d'uscita, eccezioni, il modello «guardia» |
| 7 | [06 · Automazione](moduli/06-automazione/) | GitHub Actions: workflow, eventi, Python in CI, rapporti |
| 8 | [07 · Dagli script al pacchetto](moduli/07-dagli-script-al-pacchetto/) | moduli e import, `tei_utils`, classi e dataclass, TOML, pyproject |
| 9 | [08 · Verificare il codice](moduli/08-verificare/) | pytest, fixture, dati di prova, regressione, rivedere il codice dell'AI |
| 10 | [09 · Calcolo e immagini](moduli/09-calcolo-e-immagini/) (facoltativo) | Counter, sensibilità, grafi, numpy, immagini in manink |

Ogni giorno ha una lezione completa (`giorno-1.md` … `giorno-5.md`): spiegazioni,
esempi da provare, il collegamento con il tuo codice, esercizi guidati con
suggerimenti e domande di verifica. Ogni settimana usa solo ciò che è stato
spiegato nelle settimane precedenti: vanno fatte in ordine.

## Seguire le lezioni dalla pagina del corso

Tutte le lezioni sono raccolte in una sola pagina, [index.html](index.html), con
l'indice delle settimane, il segno di spunta per le lezioni completate e la
**lettura ad alta voce**: il pulsante «▶ Ascolta» legge la lezione con la voce
italiana del tuo computer o telefono, evidenziando il paragrafo che sta leggendo.
Durante l'ascolto, un clic su un paragrafo riparte da lì. I blocchi di codice non
vengono letti (la voce avvisa di guardarli sullo schermo) e nemmeno i suggerimenti
nascosti degli esercizi.

Due modi per aprirla:

- **dal computer:** doppio clic su `index.html` nella cartella del corso. Funziona
  anche senza internet;
- **da qualsiasi dispositivo, telefono compreso:** attiva GitHub Pages una volta
  sola. Nel repository su GitHub: **Settings → Pages**, alla voce *Build and
  deployment* scegli **Deploy from a branch**, poi **main** e **/ (root)**, e
  **Save**. Dopo un paio di minuti la pagina è a
  `https://luciano-longo77.github.io/corso-python-filologia/`.

La qualità della voce dipende dal dispositivo. Su Mac conviene scaricare una
voce italiana migliore: **Impostazioni di Sistema → Accessibilità → Contenuti
letti ad alta voce → Voce di sistema → Gestisci voci**, e scegliere per esempio
«Federica» o «Alice» in versione *Premium* o *Avanzata*. Su Windows le voci si
aggiungono da **Impostazioni → Ora e lingua → Voce**. Nella pagina, il menu
accanto alla velocità permette di scegliere la voce (dietro il pulsante ⚙ sul
telefono).

Il segno di spunta delle lezioni completate resta salvato nel browser che usi.

Dopo aver modificato una lezione, la pagina si rigenera con
`python3 strumenti/costruisci_pagina.py` (servono `pip install markdown-it-py pygments`).

## Come funziona una giornata (60 minuti)

1. **25' · Lezione.** Si legge la lezione del giorno provando gli esempi.
2. **30' · Esercizi.** Si scrivono in `esercizi.py`, al posto di
   `raise NotImplementedError`. Ogni giorno ha i suoi test.
3. **5' · Diario.** Una riga in [DIARIO.md](DIARIO.md): cosa ho capito, cosa no.

Si comincia da [Settimana 1 · Giorno 1](moduli/00-ambiente/giorno-1.md).

## Preparazione

È spiegata passo per passo nella lezione del primo giorno.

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
