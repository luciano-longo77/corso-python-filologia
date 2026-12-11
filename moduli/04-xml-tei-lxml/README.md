# Settimana 5 · XML/TEI con lxml

È il modulo centrale del corso. Quasi tutto il Python dei tuoi repository lavora su
file TEI con lxml: le guardie, `migrate.py`, `impact_index.py`. Il TEI lo conosci già;
questa settimana impari come lo vede lxml, partendo da un disegno dell'albero, e alla
fine scrivi da zero una guardia nuova.

**Alla fine della settimana saprai:**
- aprire un file TEI con lxml e muoverti nel suo albero, in giù, in su e fra fratelli;
- gestire i namespace e `xml:id` senza cadere negli errori silenziosi che producono;
- cercare elementi con `iter`, `findall` e XPath, e scegliere lo strumento giusto;
- dire a chi appartiene ogni lettera di un contenuto misto (`.text` e `.tail`) e
  costruire il testo di lettura di un `<seg>`;
- modificare un albero senza perdere testo e scriverlo su file;
- controllare i puntatori, validare con RelaxNG e Schematron, e scrivere una guardia
  con i suoi test;
- leggere riga per riga `whitespace_guard.py`, le correzioni F1–F5 di `migrate.py` e
  `guardia_puntatori.py`.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [L'albero e i namespace](giorno-1.md) | `q`, `ln`, `xml_id`, `ana_dei_seg` |
| 2 | [Cercare: `iter`, `findall`, XPath](giorno-2.md) | `local_iter`, `ana_tokens`, `letture_del_testimone`, `seg_of` |
| 3 | [`.text` e `.tail`: dove sta il testo](giorno-3.md) | `testo_completo`, `testo_lettura`, `saldato_a_parola`, `spazi_spuri` |
| 4 | [Modificare e serializzare](giorno-4.md) | `togli_attributo`, `normalizza_wit`, `rimuovi_conservando_tail`, `serializza` |
| 5 | [Puntatori, validazione e una guardia nuova](giorno-5.md) | `puntatori_pendenti`, `valida_relaxng`, `valida_schematron`; mini-progetto `guardia_testimoni` e `main` |

## I file di prova

Nella cartella [`dati/`](dati/):

| File | Che cos'è |
|---|---|
| [`capitolo.xml`](dati/capitolo.xml) | un TEI piccolo, ricavato dal primo capitolo del *Castello*: `<listWit>`, tre `<seg>` con `xml:id` e `@ana`, un `<app>`, un `<subst>` dentro una parola, due `<pb>`, note con `@target` |
| [`capitolo-rotto.xml`](dati/capitolo-rotto.xml) | lo stesso file rovinato apposta: ogni errore è annunciato da un commento `ERRORE` |
| [`capitolo.rng`](dati/capitolo.rng) | un piccolo schema RelaxNG per questi file |
| [`capitolo.sch`](dati/capitolo.sch) | un piccolo Schematron |

Non modificarli: i test contano su di loro così come sono. Per fare prove, copiali.

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete. Gli esempi
   partono dalla cartella del modulo: prima di lanciare `python3`, fai
   `cd moduli/04-xml-tei-lxml`.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`. Le funzioni dei giorni successivi usano
   quelle dei giorni precedenti: procedi in ordine.
3. Lancia i test del giorno dalla cartella del corso, per esempio per il giorno 3:

   ```bash
   pytest moduli/04-xml-tei-lxml -k g3
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei
   bloccato. Le soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da
   guardare dopo aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

Le funzioni di comodo che scrivi qui (`q`, `ln`, `xml_id`, `local_iter`, `ana_tokens`,
`seg_of`...) nella settimana 8 diventeranno il modulo condiviso `tei_utils`: per questo
hanno nomi brevi e sempre uguali.
