# Settimana 10 · Calcolo e immagini (facoltativo)

**Obiettivo:** a fine settimana leggo il codice numerico dei miei strumenti
(indice d'impatto, coesione, manink) e so fare piccole modifiche senza
romperlo. Serve solo se voglio intervenire su queste parti.

> Esercizi e test di questo modulo si preparano la settimana prima di cominciarlo.

## G1 · `collections`: Counter e defaultdict

**Lettura.** Contare e raggruppare senza cicli annidati. Usati in 7 file, tra cui
[delta_cohesion.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/delta_cohesion.py).

## G2 · Analisi di sensibilità

**Lettura.** [sensitivity.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/sensitivity.py): ricalcolare una misura
sotto scenari diversi e contare che cosa cambia. Riprende `calcola_impatto` del
modulo 01.

## G3 · Grafi semplici

**Lettura.** La rete delle catene semantiche in
[delta_cohesion.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/delta_cohesion.py): adiacenza con dizionari di
insiemi, componenti connesse.

## G4 · numpy

**Lettura.** Array, forma, tipi, operazioni vettoriali, maschere booleane
(`m[:, :20].any()` nei test di manink), `default_rng(seme)` per risultati ripetibili.

## G5 · Immagini e clustering in manink

**Lettura.** Un'immagine è un array; binarizzazione
([binarizza.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/binarizza.py)); raggruppare i pixel per
inchiostro ([inchiostri.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/inchiostri.py)) e le mani per
somiglianza ([mani.py](https://github.com/luciano-longo77/manink-manoscritti/blob/main/src/manink/mani.py)).
