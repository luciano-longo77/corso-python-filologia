# Settimana 10 · Calcolo e immagini (facoltativo)

Questa settimana è **facoltativa**: serve se vuoi intervenire sulle parti numeriche dei tuoi
strumenti, cioè l'indice d'impatto e la coesione delle catene del Castello, e il pacchetto
`manink`. Si parte da strumenti della libreria standard e si arriva a numpy e alle immagini.

**Alla fine della settimana saprai:**
- contare e raggruppare con `Counter` e `defaultdict`, e leggerli nel tuo codice;
- fare un'analisi di sensibilità: ricalcolare l'indice d'impatto sotto pesi, ancore e soglie
  diversi e contare quanti seg cambiano banda;
- rappresentare la rete delle catene semantiche come grafo e trovarne le componenti connesse;
- usare gli array di numpy: forma, tipo, operazioni vettoriali, maschere booleane, numeri
  casuali ripetibili;
- leggere nelle grandi linee come `manink` binarizza una carta e raggruppa inchiostri e mani.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [Contare e raggruppare: `Counter` e `defaultdict`](giorno-1.md) | `conta_token_ana`, `catene_per_libro`, `seg_per_banda`, `pixel_per_mano` |
| 2 | [Analisi di sensibilità: quanto reggono le bande d'impatto?](giorno-2.md) | `impatto`, `banda`, `conta_cambi`, `di_frontiera` |
| 3 | [Grafi semplici: la rete delle catene semantiche](giorno-3.md) | `adiacenze`, `effetto_rimozione`, `componenti`, `pezzi_senza` |
| 4 | [numpy: calcolare su tutti i valori insieme](giorno-4.md) | `impatto_vettoriale`, `conta_bande`, `bordi_vuoti`, `campione` |
| 5 | [Immagini e raggruppamenti: leggere `manink`](giorno-5.md) | `in_grigio`, `binarizza`, `assegna`, `quote` + mini-progetto |

## Prima di cominciare: numpy

I giorni 1–3 usano solo la libreria standard. I giorni 4 e 5 usano **numpy**, che non è fra le
dipendenze di base del corso. Con l'ambiente attivo (`(.venv)` all'inizio della riga), su Mac
e su Windows:

```bash
pip install numpy
```

Se numpy manca, i test dei giorni 4 e 5 risultano `skipped` (saltati) invece che falliti, e
quelli dei giorni 1–3 funzionano normalmente.

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`.
3. Lancia i test del giorno, per esempio per il giorno 3:

   ```bash
   pytest moduli/09-calcolo-e-immagini -k g3
   ```

4. Ogni esercizio ha suggerimenti nascosti nella lezione: aprili solo se sei bloccato. Le
   soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da guardare dopo aver finito o
   dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

## I file reali di questa settimana

- [tools/delta_cohesion.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/delta_cohesion.py) (G1, G3)
- [tools/conteggi_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/conteggi_guard.py) (G1)
- [tools/sensitivity.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/sensitivity.py) (G2)
- [src/manink/rapporto.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/rapporto.py) (G1)
- [tests/test_foglio.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/test_foglio.py) e [tests/sintetico.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/tests/sintetico.py) (G4)
- [src/manink/binarizza.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/binarizza.py), [inchiostri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/inchiostri.py), [mani.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/mani.py), [confronto.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/confronto.py) (G4, G5)
