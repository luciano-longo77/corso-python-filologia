# Settimana 2 · Fondamenti

**Obiettivo:** a fine settimana leggo senza fatica le funzioni brevi dei miei
script: stringhe, liste, dizionari, insiemi, cicli, condizioni, funzioni e
comprehension. Ogni esercizio è una funzione che esiste davvero, in forma
semplificata, in uno dei miei repository.

```bash
pytest moduli/01-fondamenti -k g1
```

Un buon riferimento per tutta la settimana è il
[tutorial ufficiale](https://docs.python.org/3/tutorial/) (capitoli 3, 4 e 5).

---

## G1 · Stringhe

**Lettura (15').** Indici e fette (`s[0]`, `s[-1]`, `s[2:5]`), i metodi `split`,
`strip`, `lstrip`, `startswith`, `join`, `upper`/`lower`; le f-string
(`f"{nome:<20}"`, `f"{quota:.1%}"`). Le stringhe non cambiano mai: ogni metodo ne
restituisce una nuova.

**Nei miei repo.** Il valore di `@ana` (`"#operation-precisatio #impact-high"`)
si spezza in token in
[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py)
(righe 52–62). Il riepilogo di `manink` allinea le colonne con le f-string in
[cli.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/cli.py).

**Esercizi (35').** `ana_tokens`, `valore_con_prefisso`, `riga_riepilogo`.

## G2 · Liste e cicli

**Lettura (15').** Liste, `append`, `len`, `for`, `enumerate`, `range`, `if`/`elif`/`else`,
`break` e `continue`. La differenza fra modificare una lista e costruirne una nuova.

**Nei miei repo.** La correzione F3 di
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
(righe 74–82) ricostruisce `@wit` sigla per sigla.

**Esercizi (35').** `normalizza_wit`, `larghezza_utile`, `prima_riga_con`.

## G3 · Dizionari e insiemi: i vocabolari controllati

**Lettura (15').** Dizionari (`d[k]`, `d.get(k)`, `k in d`, `d.items()`), insiemi
(`set`, `in`, differenza `a - b`, unione `a | b`). Un insieme risponde subito alla
domanda «questo valore è ammesso?»; un dizionario risponde a «con che cosa lo sostituisco?».

**Nei miei repo.** `MEDIUM_VALIDI` (insieme) e `MEDIUM_MAP` (dizionario) in
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
(righe 31–41 e 101–112): è lo schema di ogni vocabolario controllato.

**Esercizi (35').** `mappa_medium`, `fuori_vocabolario`, `conta_valori`.

## G4 · Funzioni

**Lettura (15').** `def`, parametri con valore predefinito, `return` (anche di più
valori insieme, come tupla), `None`, docstring. Una funzione buona fa una cosa sola
e non dipende da variabili esterne che cambiano.

**Nei miei repo.** L'indice d'impatto è fatto di funzioni minuscole:
[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py)
(righe 26–46). Nota la forma `a if cond else b if cond2 else c`: compatta ma
difficile da rileggere. Negli esercizi la riscrivo con `if`/`elif`.

**Esercizi (35').** `banda_n`, `banda_impatto`, `calcola_impatto`.

## G5 · Comprehension e ripasso

**Lettura (15').** `[f(x) for x in xs if cond]`, `{k: v for ...}`, `{x for ...}`, e
quando *non* usarle (se servono più di due righe per capirle, meglio un ciclo).

**Nei miei repo.** `righe_utili` in
[xlsx_to_csv.py](https://github.com/luciano-longo77/AI-assisted-transcription-protocol/blob/main/Archive/scripts/xlsx_to_csv.py)
(righe 45–56) usa una comprehension per filtrare le righe vuote e un'espressione
più contorta per trovare la larghezza.

**Esercizi (35').** `righe_non_vuote`, `id_duplicati`, `indice_per_id`.

**Ripasso (10').** Rileggi `impact_index.py` fino a riga 62: adesso dovresti capire ogni riga.
