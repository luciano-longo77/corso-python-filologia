# Settimana 7 · Giorno 5 · Mini-progetto: tutte le guardie, un rapporto

**Tempo:** circa un'ora: 15 minuti di lettura, 40 di progetto, 5 per il diario.
La prova su GitHub del paragrafo 7 è facoltativa: se la fai, tienile da parte
un'altra mezz'ora nel fine settimana.

**Alla fine di oggi saprai:**
- perché un workflow con venti guardie in venti passi ti mostra solo il primo
  errore, e come cambiare le cose;
- scrivere uno script che lancia tutte le guardie, raccoglie gli esiti e
  scrive un rapporto in Markdown;
- completare un workflow che usa quello script, con l'allegato e il
  riepilogo anche in caso di errore;
- (facoltativo) provarlo davvero in un repository di prova, rilanciarlo e
  scaricarne il rapporto;
- leggere da cima a fondo il passo principale di `validate.yml` dell'edizione.

---

## 1. Il problema

Riapri
[validate-text.yml](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/validate-text.yml#L78-L99)
del Castello, righe 78–99. Ogni guardia è un passo:

```yaml
      - name: Guardia E2 (@ana -> tassonomia)
        run: python3 .github/workflows/scripts/e2_guard.py "$TEXT" "$TAX"
      - name: Guardia co-occorrenza (@ana)
        run: python3 .github/workflows/scripts/cooccurrence_guard.py "$TEXT"
      - name: Guardia cit/glossa (indice solo su <seg>)
        run: python3 .github/workflows/scripts/cit_glossa_guard.py "$TEXT"
```

e così via per undici guardie. È chiaro e leggibile: nel log ogni guardia ha la
sua riga, con il suo nome. Ma ha un difetto che conosci dal giorno 1: **al
primo passo rosso il job si ferma**. Se la guardia E2 trova un errore, le altre
dieci non girano. Correggi, fai push, aspetti, e scopri che anche la guardia
dei commenti aveva qualcosa da dire. Altro giro.

Per i controlli che sono **prerequisiti** degli altri, fermarsi è giusto: se
l'XML non è ben formato, non ha senso lanciare le guardie, che fallirebbero
tutte con lo stesso errore di sintassi. Per le guardie fra loro indipendenti,
invece, vorresti vederle **tutte**, e poi avere un esito unico.

Il piano di oggi:

1. i prerequisiti restano passi separati, che fermano tutto (buona formazione);
2. **un solo passo** lancia uno script Python che a sua volta lancia ogni
   guardia, senza fermarsi, raccoglie codici e messaggi e scrive un rapporto;
3. lo script esce con 1 se almeno una guardia è fallita: il passo è rosso, ma
   **dopo** aver provato tutto;
4. due passi con `if: always()` pubblicano il rapporto nella pagina di
   riepilogo e lo allegano.

È esattamente quello che hai preparato nei giorni scorsi: `lancia` (giorno 4)
è il cuore del punto 2.

## 2. Le guardie di prova

In `moduli/06-automazione/dati/` trovi un piccolo «repository» finto:

```text
dati/
├── guardie/
│   ├── guardia_bom.py      nessun file XML deve cominciare con il BOM
│   ├── guardia_nfc.py      tutti i file in forma NFC
│   └── guardia_spazi.py    nessuna riga che finisce con uno spazio
└── testi/
    ├── c001r.xml
    └── c001v.xml           la riga 3 finisce con due spazi
```

Ogni guardia si lancia con la cartella dei testi come unico argomento, e segue
le convenzioni della settimana 6: codice 0 se tutto va bene, 1 se trova
errori (stampati come `::error file=...,line=...::`), 2 se è lanciata male.
Aprile in VS Code: sono brevi e usano solo cose che conosci (la BOM e la NFC
dalla settimana 3, `enumerate` con `start=1` dalla settimana 2).

**Prova tu**, dalla cartella del corso:

```bash
python3 moduli/06-automazione/dati/guardie/guardia_spazi.py moduli/06-automazione/dati/testi
```

```text
::error file=c001v.xml,line=3::spazio a fine riga
Guardia spazi: righe con spazi finali: 1.
```

E subito dopo chiedi il codice d'uscita: `echo $?` su Mac, `echo $LASTEXITCODE`
in PowerShell. Deve essere `1`.

## 3. Lo script: quattro funzioni

Sezione `G5` di `esercizi.py`. Lo script finito si lancia così:

```bash
python3 moduli/06-automazione/esercizi.py moduli/06-automazione/dati/guardie moduli/06-automazione/dati/testi -o rapporto.md
```

stampa

```text
superata  guardia_bom.py
superata  guardia_nfc.py
FALLITA   guardia_spazi.py
```

esce con codice 1, e scrive in `rapporto.md`:

````markdown
# Rapporto delle guardie

| Guardia | Esito | Codice |
|---|---|---|
| guardia_bom.py | superata | 0 |
| guardia_nfc.py | superata | 0 |
| guardia_spazi.py | FALLITA | 1 |

Guardie superate: 2 su 3.

## guardia_spazi.py

```
::error file=c001v.xml,line=3::spazio a fine riga
Guardia spazi: righe con spazi finali: 1.
```
````

Su GitHub, quel Markdown diventa una tabella vera, con sotto i messaggi di
ogni guardia fallita in un riquadro.

### Esercizio 1 · `esegui_guardie`

Riceve una lista di percorsi di guardie e una lista di argomenti; per ogni
guardia chiama `lancia` con `[sys.executable, str(percorso), *argomenti]`, e
aggiunge al dizionario risultato la chiave `"nome"` (il nome del file).
Restituisce la lista dei dizionari, nello stesso ordine.

L'asterisco in `*argomenti` **spacchetta** la lista: i suoi elementi
diventano elementi della lista esterna, invece di entrarci come una lista
dentro la lista:

```python
>>> argomenti = ["testi", "-v"]
>>> ["python3", "guardia.py", *argomenti]
['python3', 'guardia.py', 'testi', '-v']
>>> ["python3", "guardia.py", argomenti]
['python3', 'guardia.py', ['testi', '-v']]
```

`str(percorso)` serve perché i percorsi possono arrivare come `Path`: è più
prudente passare a `subprocess` sempre stringhe.

<details>
<summary>Suggerimento</summary>

```python
    risultati = []
    for percorso in script:
        risultato = lancia([sys.executable, str(percorso), *argomenti])
        risultato["nome"] = Path(percorso).name
        risultati.append(risultato)
    return risultati
```

Nota che **non** c'è nessun `if` sul codice: si va avanti comunque. È tutto il
punto dell'esercizio.
</details>

### Esercizio 2 · `codice_finale`

0 se tutte le guardie hanno codice 0, altrimenti 1. Una lista vuota dà 0
(`all` di niente è vero: non c'è nessun controllo fallito).

<details>
<summary>Suggerimento</summary>

```python
    if all(r["codice"] == 0 for r in risultati):
        return 0
    return 1
```
</details>

### Esercizio 3 · `rapporto`

Costruisce il testo Markdown qui sopra. La docstring descrive ogni riga; i
test confrontano il testo **carattere per carattere**, quindi conta anche ogni
riga vuota. Il metodo più sicuro: accumula le righe in una lista, senza `\n`, e
alla fine uniscile con `"\n".join(righe) + "\n"`.

Le parti sono tre: l'intestazione con la tabella (una riga per guardia, con
`superata` o `FALLITA`); la riga vuota e il conteggio `Guardie superate: N su
M.`; poi, **solo** per le guardie fallite, il blocco con i messaggi.

<details>
<summary>Suggerimento 1 · la tabella e il conteggio</summary>

```python
    righe = ["# Rapporto delle guardie", "", "| Guardia | Esito | Codice |", "|---|---|---|"]
    superate = 0
    for r in risultati:
        if r["codice"] == 0:
            esito = "superata"
            superate += 1
        else:
            esito = "FALLITA"
        righe.append(f"| {r['nome']} | {esito} | {r['codice']} |")
    righe.append("")
    righe.append(f"Guardie superate: {superate} su {len(risultati)}.")
```

Dentro una f-string fra virgolette doppie, le chiavi del dizionario vanno fra
apici semplici: `{r['nome']}`.
</details>

<details>
<summary>Suggerimento 2 · i blocchi delle guardie fallite</summary>

```python
    for r in risultati:
        if r["codice"] == 0:
            continue
        messaggi = (r["stdout"] + r["stderr"]).strip()
        if messaggi == "":
            messaggi = "(nessun messaggio)"
        righe += ["", f"## {r['nome']}", "", "```", messaggi, "```"]
    return "\n".join(righe) + "\n"
```

`righe += [...]` aggiunge in fondo tutti gli elementi della seconda lista
(come sei `append` di fila).
</details>

### Esercizio 4 · `main`

Lo script completo, con `argparse` (settimana 6): due argomenti posizionali,
`guardie` e `testi`, e un'opzione `-o`/`--rapporto` con valore predefinito
`rapporto.md`. Poi:

1. trova le guardie: `sorted(Path(args.guardie).glob("*.py"))`;
2. se non ce n'è nessuna, scrivi `nessuna guardia in ...` su stderr e
   restituisci 2 (uso sbagliato: probabilmente la cartella è quella sbagliata);
3. `esegui_guardie(script, [args.testi])`;
4. stampa una riga per guardia, `superata  nome` o `FALLITA   nome` (dopo
   `superata` due spazi, dopo `FALLITA` tre: così i nomi sono allineati);
5. scrivi il rapporto con `write_text(..., encoding="utf-8")`;
6. restituisci `codice_finale(risultati)`.

In fondo a `esercizi.py` c'è già il blocco
`if __name__ == "__main__": sys.exit(main(sys.argv[1:]))`, come nella
settimana 1.

<details>
<summary>Suggerimento · la prima metà</summary>

```python
    parser = argparse.ArgumentParser(description="Lancia tutte le guardie e scrive un rapporto.")
    parser.add_argument("guardie", help="cartella che contiene le guardie (*.py)")
    parser.add_argument("testi", help="cartella da passare a ogni guardia")
    parser.add_argument("-o", "--rapporto", default="rapporto.md", help="file del rapporto")
    args = parser.parse_args(argv)

    script = sorted(Path(args.guardie).glob("*.py"))
    if not script:
        print(f"nessuna guardia in {args.guardie}", file=sys.stderr)
        return 2
```

`parse_args(argv)` legge la lista ricevuta invece di `sys.argv`: così i test
possono chiamare `main([...])` direttamente.
</details>

```bash
pytest moduli/06-automazione -k "g5 and not workflow"
```

(`-k "g5 and not workflow"` lancia i test del giorno 5 tranne quelli sul
workflow, che vengono adesso.)

## 4. Il workflow da completare

Apri `moduli/06-automazione/dati/guardie.yml`. È il workflow che userebbe lo
script in un repository vero, organizzato così:

```text
.github/workflows/guardie.yml    il workflow
strumenti/lancia_guardie.py      il tuo esercizi.py, copiato e rinominato
guardie/                         le guardie
tei/                             i testi
requirements.txt                 le dipendenze
```

Il file contiene otto spazi `___` da completare. Ecco che cosa va in ciascuno,
nell'ordine in cui li incontri. Rispetta il rientro: **ogni `___` è già al
rientro giusto**, sostituisci solo i tre trattini.

1. **Sotto `on:`, dopo il blocco `push`.** Il pulsante per lanciarlo a mano
   (giorno 2). Una parola e i due punti.
2. **`uses:` del passo «Prepara Python».** L'action che installa Python, alla
   versione `v5` (giorno 3).
3. **`python-version:`.** La versione scelta per tutte le guardie, `3.12`,
   **fra virgolette** (giorno 3: perché?).
4. **`run:` del passo «Lancia tutte le guardie».** Il comando che lancia lo
   script, con la cartella delle guardie, quella dei testi e il rapporto
   `rapporto.md`. Usa i percorsi della struttura qui sopra e `python3`.
5. **La riga mancante del passo «Mostra il rapporto…».** La condizione che fa
   girare il passo anche se le guardie sono fallite (giorno 4).
6. **`uses:` del passo «Allega il rapporto».** L'action che allega, alla
   versione `v4`.
7. **`name:` dell'allegato.** Chiamalo `rapporto-guardie`.
8. **`path:` dell'allegato.** Il file da allegare.

```bash
pytest moduli/06-automazione -k workflow
```

I test controllano che non restino `___`, che non ci siano tabulazioni, che
ogni rientro sia un numero pari di spazi e che le righe chiave ci siano, con il
rientro giusto. Se un test dice «manca una riga come: …», il testo dopo i due
punti è un'espressione regolare: `^` è l'inizio della riga, `$` la fine, e gli
spazi dopo `^` sono il rientro atteso.

<details>
<summary>Suggerimento · i punti 4 e 5</summary>

4. `run: python3 strumenti/lancia_guardie.py guardie tei -o rapporto.md`
5. `if: always()`, allineato a `name:` e a `run:` del passo.
</details>

Quando i test sono verdi, confronta il tuo file con
`dati/guardie-soluzione.yml`. Poi rileggi il workflow intero come una storia:

- parte a ogni push su `main` che tocca testi, guardie, script o il workflow
  stesso, oppure a mano;
- prepara Python 3.12 e le dipendenze;
- controlla la buona formazione dei testi con `xmllint`: se un XML è rotto,
  **qui ci si ferma**, perché le guardie non avrebbero senso;
- lancia **tutte** le guardie in un passo solo; il passo è rosso se almeno una
  fallisce;
- in ogni caso, scrive il rapporto nella pagina di riepilogo e lo allega.

> **Un dettaglio.** Se ci si ferma alla buona formazione, `rapporto.md` non
> esiste: il passo «Mostra il rapporto» fallisce a sua volta (`cat` non trova
> il file), e l'allegato emette solo un avviso, grazie a
> `if-no-files-found: warn`. Il primo passo rosso resta comunque quello vero,
> e nel log è il primo che vedi aperto.

## 5. Che cosa cambia rispetto a venti passi

Vale la pena di essere onesti sui costi.

**Si guadagna:** tutti gli errori in un'esecuzione sola; un rapporto leggibile
nella pagina di riepilogo e scaricabile; un workflow corto, in cui aggiungere
una guardia vuol dire aggiungere un file nella cartella `guardie/`, senza
toccare il YAML; lo stesso script si lancia identico sul tuo computer, prima
del push.

**Si perde:** nel log, le guardie non hanno più un passo ciascuna con il loro
nome; i messaggi sono raccolti nel rapporto invece che in sezioni separate. E
le tue guardie vere ricevono argomenti diversi (`e2_guard.py` vuole il testo
**e** la tassonomia, `note_type_guard.py` tre file): uno script per il
Castello dovrebbe sapere, per ogni guardia, quali argomenti passarle. È un
lavoro da settimana 8, quando organizzeremo il codice in un pacchetto.

Una via di mezzo, se un giorno vuoi provarla su `validate-text.yml` senza
toccare la struttura: aggiungere `if: always()` ai passi delle guardie
indipendenti. Ogni guardia gira anche se la precedente è fallita, il log
resta com'è, e il job è rosso se almeno una è rossa. Non oggi: annotalo.

## 6. Lettura guidata: il passo principale di `validate.yml`

Per chiudere la settimana, un pezzo di workflow vero e denso, letto con tutto
ciò che sai ora. Apri
[validate.yml](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/validate.yml#L34-L67)
di `castello-dell-anima-edizione`, righe 34–67 (o la copia in
`dati/workflows/`).

```yaml
      - name: Valida ogni micro-commit
        run: |
          set -e
          shopt -s nullglob
          found=0
          for TEXT in Micro-commits/*/data/castello-anima-text.xml; do
            found=1
            DIR=$(dirname "$TEXT")
            RNG="$DIR/castello-anima-odd.rng"
            echo "::group::$TEXT"
            test -s "$RNG" || { echo "::error::$RNG mancante o vuoto"; exit 1; }
```

- **Riga 35.** `run: |`: un blocco di comandi della shell (giorno 4).
- **Riga 36.** `set -e`: fermati al primo comando fallito, reso esplicito.
- **Riga 37.** `shopt -s nullglob`: un'opzione della shell. Senza, se lo
  schema `Micro-commits/*/data/...` non trovasse niente, il ciclo girerebbe
  una volta con lo schema stesso come nome di file; con `nullglob` non gira
  affatto. È il caso limite «nessun file», che in Python `glob` gestisce da
  solo restituendo una lista vuota.
- **Righe 38–40.** `found=0`, poi un ciclo `for` della shell: per ogni file
  che corrisponde allo schema, la variabile `TEXT` prende il suo percorso. È
  il `for f in sorted(Path(...).glob(...))` di Python, scritto in un'altra
  lingua. `found=1` registra che almeno un file c'era: una **variabile di
  stato**, come quelle del giorno 2.
- **Riga 41.** `DIR=$(dirname "$TEXT")`: `dirname` dà la cartella del file;
  `$( ... )` mette in `DIR` ciò che il comando stampa. In Python:
  `DIR = Path(TEXT).parent`.
- **Riga 42.** Il percorso dello schema, accanto al testo.
- **Riga 43.** Apre un gruppo nel log, con il nome del file (giorno 4).
- **Riga 44.** Il controllo `test -s ... || { ...; exit 1; }` che conosci:
  lo schema deve esistere e non essere vuoto.

```yaml
            # 1) NFC
            python3 .github/workflows/guardia_nfc.py "$DIR"
            # 2) ben formato + risoluzione XInclude (il <text> include il teiHeader)
            xmllint --noout --xinclude "$TEXT"
            # 3) RelaxNG (jing) sul documento risolto
            xmllint --nofixup-base-uris --xinclude "$TEXT" > /tmp/resolved.xml
            jing "$RNG" /tmp/resolved.xml
            # 4) guardia puntatori (integrità referenziale + term/@ref + change/@ana)
            python3 .github/workflows/guardia_puntatori.py "$TEXT"
            # 5) guardia apparato (retrace @hand/@resp, @varSeq, corr@resp, cartulazione)
            python3 .github/workflows/guardia_apparato.py "$TEXT"
```

- **Righe 45–55.** Cinque controlli in ordine, ciascuno preceduto da un
  commento numerato. L'ordine è quello giusto: prima la forma Unicode, poi la
  buona formazione, poi lo schema, infine le guardie di contenuto. Con
  `set -e`, il primo che fallisce ferma tutto: qui è una scelta sensata,
  perché ogni controllo presuppone il precedente.
- **Riga 50.** `> /tmp/resolved.xml`: il `>` manda ciò che `xmllint` stampa
  in un file, invece che nel log. È il documento con gli XInclude risolti, che
  il passo «Report» delle righe 95–104 poi copia fra gli allegati.

```yaml
            for MASTER in "$DIR"/release/*completed.xml; do
              test -s "$MASTER" || continue
              echo "-- release: $MASTER"
              jing "$RNG" "$MASTER"
              python3 .github/workflows/guardia_puntatori.py "$MASTER"
            done
            echo "::endgroup::"
          done
          test "$found" = 1 || { echo "::error::nessun Micro-commits/*/data/castello-anima-text.xml trovato"; exit 1; }
          echo "Validazione completata."
```

- **Righe 58–63.** Un secondo ciclo, **dentro** il primo, sui file di release:
  `test -s ... || continue` salta i file vuoti, esattamente come `continue` in
  Python. Il commento delle righe 56–57 spiega perché: il file citabile con il
  DOI deve passare gli stessi controlli.
- **Riga 64.** Chiude il gruppo.
- **Riga 66.** Dopo il ciclo: se `found` è ancora 0, nessun micro-commit è
  stato trovato, e questo **è un errore**. Senza questa riga, un errore di
  percorso (una cartella rinominata, per esempio) farebbe girare il ciclo zero
  volte e il passo sarebbe… verde. Un controllo che non controlla niente e
  dice «tutto bene» è il peggior tipo di controllo: questa riga lo impedisce.
  Ricordatene quando scrivi una guardia: «nessun file trovato» va trattato
  come un problema, non come un successo.

Hai appena letto 34 righe di shell sapendo che cosa fa ciascuna. Una settimana
fa sarebbero state un muro.

## 7. Facoltativo: provarlo davvero su GitHub

Se vuoi vedere il tuo workflow girare, crea un repository di prova. Tutto si
fa dal browser.

1. Su GitHub, **New repository**: nome `prova-guardie`, *Public*, spunta
   *Add a README file*, **Create repository**.
2. Crea i file uno alla volta con **Add file → Create new file**: nel campo
   del nome scrivi il percorso completo (per esempio `tei/c001r.xml`; GitHub
   crea la cartella quando scrivi la `/`), incolla il contenuto e premi
   **Commit changes**. Così ogni file finisce nella cartella giusta.
   Ripeti per:
   - `tei/c001r.xml` e `tei/c001v.xml` (attento: i **due spazi** in fondo alla
     riga 3 di `c001v.xml` devono restare, o la guardia non avrà niente da
     trovare);
   - `guardie/guardia_bom.py`, `guardie/guardia_nfc.py`,
     `guardie/guardia_spazi.py`;
   - `strumenti/lancia_guardie.py`: il contenuto del tuo `esercizi.py`
     completo;
   - `requirements.txt`, con una sola riga di commento:
     `# le guardie di prova usano solo la libreria standard`;
   - per ultimo, `.github/workflows/guardie.yml`, con il tuo workflow
     completato.

   (Se preferisci il terminale: clona il repository con `gh repo clone`,
   copia i file nelle cartelle giuste, poi `git add .`, `git commit`,
   `git push`, come nella settimana 1.)
3. L'ultimo commit tocca `.github/workflows/guardie.yml`, che è fra i `paths`:
   il workflow parte. Apri la scheda **Actions**: vedi l'esecuzione con il
   pallino giallo, poi la X rossa.
4. Apri l'esecuzione. Nella pagina di riepilogo trovi: il riquadro
   *Annotations* con `spazio a fine riga`; il tuo **rapporto**, con la tabella;
   in fondo, l'allegato `rapporto-guardie`. Scaricalo e aprilo.
5. Apri il job `guardie`: il passo «Lancia tutte le guardie» è rosso, i due
   passi con `if: always()` sono verdi, gli altri prima sono verdi.
6. Correggi il testo dal browser: apri `tei/c001v.xml`, icona della matita,
   togli i due spazi in fondo alla riga 3, **Commit changes**. Il file è fra i
   `paths` (`tei/**`): parte un'esecuzione nuova, che questa volta è verde.
7. Infine, dalla colonna di sinistra della scheda Actions scegli «Guardie» e
   usa **Run workflow**: un'esecuzione in più, con l'evento
   `workflow_dispatch`. Apri invece quella rossa di prima e premi
   **Re-run all jobs**: torna rossa, perché rifà lo stesso commit, quello con
   gli spazi. È la differenza del giorno 2, vista con i tuoi occhi.

Quando hai finito, puoi cancellare il repository di prova da *Settings*, in
fondo alla pagina (*Delete this repository*).

## 8. Ripasso della settimana

| Giorno | Che cosa | Nei tuoi file |
|---|---|---|
| 1 | dove sta un workflow, YAML e rientro, job e passi, la scheda Actions | `csv-dal-log.yml` |
| 2 | `on`, `branches`, `paths`, `workflow_dispatch`, `if: github.event_name` | `validate-text.yml` (lista ripetuta) |
| 3 | `setup-python`, versioni fra virgolette, dipendenze fissate, cache, matrice | `test.yml`, `requirements-ci.txt` |
| 4 | `env`, `${{ }}`, `run: \|`, `::error::`, `::group::`, allegati, `subprocess.run` | `analizza.yml`, `validate.yml` |
| 5 | tutte le guardie in un passo, rapporto, `if: always()` | `validate.yml`, il tuo `guardie.yml` |

Lancia tutti i test della settimana e `ruff`:

```bash
pytest moduli/06-automazione
```

```bash
ruff check moduli/06-automazione
```

### Verifica

1. Perché la buona formazione resta un passo separato, prima dello script
   delle guardie?
2. Lo script delle guardie trova tre guardie, una fallisce. Con quale codice
   esce? E il passo «Allega il rapporto», con `if: always()`, gira?
3. Nella riga 66 di `validate.yml`, perché «nessun file trovato» è un errore?
4. Hai corretto un file e fatto push, ma l'esecuzione rossa di ieri è ancora
   rossa nella scheda Actions. Devi rilanciarla?

<details>
<summary>Risposte</summary>

1. Perché è un prerequisito: con un XML rotto tutte le guardie fallirebbero
   per lo stesso motivo, e il rapporto sarebbe pieno di rumore. Lì fermarsi al
   primo errore è la scelta giusta.
2. Con 1 (`codice_finale`). Sì: `always()` lo fa girare anche dopo un passo
   rosso.
3. Perché un ciclo su zero file non controlla niente e finirebbe con codice 0:
   un errore di percorso diventerebbe una spunta verde.
4. No. Un'esecuzione è legata al suo commit e resta com'era; il tuo push ne ha
   fatta partire una nuova, che è quella da guardare (in cima all'elenco).
</details>

### Diario della settimana

Oltre alla riga di oggi, scrivi:

- quale versione di Python sceglieresti per tutti i workflow delle guardie
  (giorno 3), e quale delle tre strade per la lista `paths` ripetuta
  (giorno 2);
- se hai fatto la prova su GitHub, che cosa ti ha sorpreso nella scheda
  Actions;
- le cose della settimana che non ti sono ancora chiare.

La settimana prossima si comincia da lì: trasformeremo gli script sparsi in un
pacchetto, e lo script delle guardie è un buon candidato.
