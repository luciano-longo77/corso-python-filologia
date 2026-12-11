# Settimana 3 · Testo e Unicode

**Obiettivo:** a fine settimana so perché due stringhe che sembrano uguali possono
essere diverse, so leggere un file con o senza BOM e so scrivere e leggere le
espressioni regolari delle mie guardie. Per un filologo è il modulo più
importante dopo lxml: accenti, apostrofi tipografici e spazi spuri sono
ovunque nei miei testi.

```bash
pytest moduli/02-testo-unicode -k g1
```

---

## G1 · Code point, NFC e NFD

**Lettura (15').**
- Una stringa Python è una sequenza di *code point* Unicode. `ord("è")` → 232,
  `chr(232)` → `"è"`, `f"U+{ord('è'):04X}"` → `"U+00E8"`.
- La stessa «è» si può scrivere in due modi: un code point solo (U+00E8, forma
  **NFC**) oppure «e» + accento combinante (U+0065 U+0300, forma **NFD**).
  A schermo sono identiche, per Python no: `len()` dà 1 e 2, `==` dà `False`.
- `unicodedata.normalize("NFC", s)` porta tutto alla forma composta.
- Prova nel REPL: `import unicodedata; unicodedata.name("̀")`.

**Nei miei repo.** Tutta
[guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py)
(17 righe) esiste per questo. Nota che apre i file con `open(f).read()` senza
`with`: funziona, ma lascia il file aperto. Nell'esercizio lo evitiamo.

**Esercizi (35').** `punti_di_codice`, `e_nfc`, `testi_non_nfc`.

## G2 · Byte, codifiche e BOM

**Lettura (15').**
- Sul disco ci sono byte, non caratteri. `"è".encode("utf-8")` → `b'\xc3\xa8'`
  (2 byte); `b'\xc3\xa8'.decode("utf-8")` → `"è"`.
- Il **BOM** è una marca di tre byte (`EF BB BF`) che Excel e alcuni editor
  mettono all'inizio dei file UTF-8. La codifica `"utf-8-sig"` lo toglie in
  lettura e lo scrive in scrittura.
- Perché `xlsx_to_csv.py` scrive i CSV in `utf-8-sig`: così Excel li apre con gli
  accenti giusti.

**Esercizi (35').** `ha_bom`, `decodifica`, `misure`.

## G3 · Spazi, lettere e diacritici

**Lettura (15').**
- `str.isalpha()` vale anche per le lettere accentate; `str.isspace()` riconosce
  anche lo spazio non separabile (U+00A0) e il tab.
- `strip()` senza argomenti toglie ogni tipo di spazio, compresi i ritorni a capo.
- Per togliere i diacritici: NFD, poi si scartano i caratteri la cui
  `unicodedata.category()` è `"Mn"` (segno combinante).

**Nei miei repo.**
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py)
(righe 47–67): `has_ws` e `intra_word` decidono se uno spazio dentro
`<subst>` spezza una parola.

**Esercizi (35').** `ha_spazio_spurio`, `saldato_a_parola`, `senza_diacritici`.

## G4 · Espressioni regolari: cercare

**Lettura (15').**
- `re.search`, `re.findall`, `re.finditer`; `re.compile` per riusare un'espressione.
- Le stringhe «raw» `r"..."`: senza di esse `\b` diventa un carattere di controllo.
- I mattoni: `\b` (confine di parola), `\d`, `\s`, `[abc]`, `+`, `*`, `?`, `{2,3}`,
  gruppi `( )`, alternative `|`, il flag `re.I`.
- Un buon banco di prova: [regex101.com](https://regex101.com) con il sapore Python.

**Nei miei repo.** `SIGLA_RE` in
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py)
(riga 41) e i conteggi lessicali in
[conteggi_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/conteggi_guard.py)
(righe 95–106), che accettano sia l'apostrofo dritto sia quello tipografico.

**Esercizi (35').** `sigle`, `conta_cioe`, `conta_s_intende`.

## G5 · Espressioni regolari: sostituire e leggere strutture

**Lettura (15').**
- `re.sub(modello, sostituzione, testo)`, anche con una funzione come sostituzione.
- I gruppi con nome `(?P<nome>...)` e `match.groupdict()`.
- Gruppi che non catturano `(?: )`: servono a raggruppare senza memorizzare.

**Nei miei repo.** `norm` in
[verifica_specimen.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/verifica_specimen.py)
(righe 35–38) e la clausola `CLAUSE` in
[commenti_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/commenti_guard.py)
(righe 30–36): un'espressione regolare grande, costruita a pezzi.

**Esercizi (35').** `normalizza_confronto`, `leggi_clausola`, `espandi`.

**Ripasso (10').** Rileggi `CLAUSE` e scrivi a parole, nel diario, che cosa accetta.
