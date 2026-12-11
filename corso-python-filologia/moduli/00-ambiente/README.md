# Settimana 1 · Ambiente

**Obiettivo:** a fine settimana so installare Python e le dipendenze di un
progetto in modo riproducibile, lanciare uno script dal terminale e leggere un
mio script dall'inizio alla fine riconoscendone le parti.

Esercizi in [`esercizi.py`](esercizi.py), test in [`test_esercizi.py`](test_esercizi.py).

```bash
pytest moduli/00-ambiente -k g1
```

---

## G1 · Python, il terminale, l'interprete

**Lettura (15').**
- Installa Python 3.12 (python.org, oppure Homebrew su Mac). I miei workflow oggi
  usano un po' 3.11 e un po' 3.12: per il corso uso 3.12 ovunque.
- Il terminale: `pwd`, `ls`, `cd`. Poi `python3 --version`.
- L'interprete interattivo (REPL): scrivi `python3` e prova `2 + 3`, `"abc".upper()`,
  `import sys; sys.version_info`. Si esce con `exit()`.
- Che cos'è una tupla come `(3, 12, 1)` e perché `(3, 12) >= (3, 11)` funziona:
  il confronto avviene elemento per elemento.

**Esercizi (35').** `versione_ok`, `versione_testo`.

**Da notare nei miei repo.** `parametri.py` di manink fa esattamente questo
controllo per scegliere fra `tomllib` e `tomli`:
[parametri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/parametri.py)
(righe 11–14).

## G2 · Ambienti virtuali e dipendenze

**Lettura (15').**
- Perché un ambiente virtuale: ogni progetto ha le sue librerie, nelle sue versioni.
- `python3 -m venv .venv`, `source .venv/bin/activate`, `pip install ...`, `pip freeze`.
- Due modi di dichiarare le dipendenze nei miei repo:
  - versioni **fissate** in
    [requirements-ci.txt](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/requirements-ci.txt)
    (`lxml==6.1.3`: serve a ottenere output identici byte per byte);
  - versioni **minime** nel
    [pyproject.toml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/pyproject.toml)
    di manink (`numpy>=1.24`: serve a un pacchetto che altri installano).

**Esercizi (35').** `leggi_requisiti`, `fissati`.

## G3 · Eseguire uno script

**Lettura (15').**
- `python3 nome.py argomenti`: che cosa finisce in `sys.argv`.
- Il blocco `if __name__ == "__main__":`. Un file Python si può *eseguire* (allora
  `__name__` vale `"__main__"`) o *importare* da un altro file (allora no).
  Tutte le mie guardie terminano così.
- `print()` scrive sullo standard output; `sys.exit("messaggio")` stampa
  sull'errore e termina con codice 1.

**Esercizi (35').** `conta_righe` e la funzione `main` dello script. Il test lancia
davvero il file come farebbe GitHub Actions:

```bash
python3 moduli/00-ambiente/esercizi.py README.md
```

## G4 · Git dal terminale e l'editor

**Lettura (15').**
- Git dal terminale: `git status`, `git diff`, `git add`, `git commit -m`, `git log --oneline`,
  `git switch -c nuovo-ramo`. Prova a fare un commit di questo diario.
- VS Code con l'estensione Python e l'estensione Ruff: seleziona l'interprete
  `.venv`, apri un mio script e passa col mouse sulle funzioni.
- `ruff check moduli/` segnala errori e cattive abitudini (import inutili, variabili mai usate).

**Esercizi (35').** `nome_modulo`, `script_python`. Poi lancia `ruff check` su un
mio repo clonato e leggi le prime dieci segnalazioni: quali capisci?

## G5 · Leggere uno script vero: `xlsx_to_csv.py`

**Lettura (25').** Leggi tutto
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py)
e segna su carta le sue parti:

1. riga `#!`: lo rende eseguibile;
2. docstring: spiega che cosa fa e come si usa (argparse la mostra con `--help`);
3. import: prima la libreria standard, poi le esterne (`openpyxl`);
4. costanti in maiuscolo (`RADICE`, `SORGENTE`, `DESTINAZIONE`);
5. funzioni piccole con un compito solo (`valore`, `righe_utili`, `rendi_csv`);
6. `main()`: legge gli argomenti, coordina, decide il codice d'uscita;
7. `if __name__ == "__main__": main()`.

**Esercizi (25').** Riscrivi la funzione `valore` senza guardare l'originale, solo
dalla docstring e dai test.

**Ripasso (10').** Che cosa non mi è chiaro di questa settimana? Annotalo nel diario.
