# Settimana 7 · Automazione con GitHub Actions

**Obiettivo:** a fine settimana leggo e modifico i miei workflow senza tentativi
alla cieca, e so farli girare in modo riproducibile.

> Esercizi di questo modulo: un repository di prova con un workflow da far diventare verde.

## G1 · Anatomia di un workflow

**Lettura.** `on`, `jobs`, `steps`, `uses` e `run`, `permissions`.
[csv-dal-log.yml](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/.github/workflows/csv-dal-log.yml) riga per riga.

## G2 · Quando parte: filtri e avvio manuale

**Lettura.** `push` con `branches` e `paths`, `pull_request`, `workflow_dispatch`,
condizioni `if: github.event_name == ...`. Il caso di
[validate-text.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/validate-text.yml): perché la lista
dei percorsi è ripetuta due volte e come evitarlo.

## G3 · Python in CI

**Lettura.** `actions/setup-python`, `pip install -r`, la cache di pip, la
matrice di versioni di [test.yml](https://github.com/luciano-longo77/manink-manoscritti/blob/main/.github/workflows/test.yml) (3.10–3.13).
Decidere una versione unica per i workflow delle guardie (oggi 3.11 e 3.12).

## G4 · Variabili, segreti, allegati

**Lettura.** `env`, `${{ }}`, `actions/upload-artifact`, i passi con `|`
su più righe, `test -f` e `::error::` nei passi shell.

## G5 · Mini-progetto

Un workflow che lancia tutte le guardie di un repo di prova, si ferma al primo
errore di sintassi XML ma riporta tutti gli errori delle guardie, e allega un
rapporto Markdown.
