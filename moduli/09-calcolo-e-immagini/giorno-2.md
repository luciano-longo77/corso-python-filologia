# Settimana 10 · Giorno 2 · Analisi di sensibilità: quanto reggono le bande d'impatto?

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è un'analisi di sensibilità e perché è la difesa migliore di una misura «scelta a tavolino»;
- trasformare le costanti di una formula in **parametri** con valori predefiniti, così da ricalcolarla sotto scenari diversi;
- percorrere due liste in parallelo con `zip`, e usare `min`, `max` e `abs`;
- perché arrotondare *prima* di assegnare una banda può cambiare il risultato;
- leggere per intero `tools/sensitivity.py` del Castello.

---

## 1. Il problema: numeri scelti da te

Nella settimana 2 hai scritto `calcola_impatto`, la funzione che dà a ogni `<seg>` del Castello
il suo indice d'impatto:

I = (4 · F/3 + 2 · N + 1 · A) / 7

e poi la banda: sotto 0.50 `impact-low`, sotto 0.66 `impact-medium`, sotto 0.82
`impact-high`, altrimenti `impact-critical`.

Ogni numero di questa formula l'hai **scelto tu**: i pesi 4:2:1 (F conta il doppio di N, che
conta il doppio di A), i valori-ancora (N «alta» vale 0.75, A «media» vale 0.675…), le tre
soglie. Sono scelte ragionate, ma un revisore può sempre chiedere: «E se i pesi fossero 3:2:1?
Le sue conclusioni cambiano?».

L'**analisi di sensibilità** risponde a questa domanda in modo sistematico:

1. si calcolano le bande con i parametri scelti: è lo scenario **di base** (*baseline*);
2. si cambia un parametro alla volta, di poco, in modi diversi: sono gli **scenari**;
3. per ogni scenario si ricalcolano le bande e si **conta quanti seg cambiano banda**.

Se cambiando i pesi da 4:2:1 a 3:2:1 cambia banda il 2% dei seg, la classificazione è
robusta. Se cambia il 40%, le bande dipendono più dalle tue scelte che dal testo, e va detto.
È lo stesso ragionamento che fai quando verifichi se uno stemma regge anche togliendo un errore
congiuntivo dubbio: non si dimostra che la scelta è giusta, si mostra **quanto conta**.

Il programma che lo fa esiste già nel tuo repository: è
[sensitivity.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/sensitivity.py).
Oggi lo ricostruisci pezzo per pezzo, poi lo leggi.

## 2. Dalle costanti ai parametri

La `calcola_impatto` della settimana 2 usava costanti fisse: `PESO_F, PESO_N, PESO_A = 4, 2, 1`.
Per ricalcolare sotto altri pesi bisogna poterli **passare** alla funzione. Il trucco è usare
le costanti come **valori predefiniti** dei parametri:

```python
>>> N_ANCORA = {"critica": 0.90, "alta": 0.75, "media": 0.55, "bassa": 0.30}
>>> A_ANCORA = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
>>> PESI = (4, 2, 1)
>>> def impatto(f, nb, ab, pesi=PESI, n_ancora=N_ANCORA, a_ancora=A_ANCORA):
...     pf, pn, pa = pesi
...     return (pf * f / 3 + pn * n_ancora[nb] + pa * a_ancora[ab]) / (pf + pn + pa)
...
```

Riga per riga:

- `pesi=PESI`: se chi chiama non dice niente, i pesi sono quelli di base. Quindi
  `impatto(3, "alta", "alta")` dà il valore di sempre, e `impatto(3, "alta", "alta", pesi=(3, 2, 1))`
  quello dello scenario;
- `pf, pn, pa = pesi`: spacchetta la tupla in tre nomi (settimana 1);
- il denominatore è `pf + pn + pa` e non più 7: con pesi 3:2:1 la somma è 6. Dividere per la
  somma dei pesi fa sì che I resti fra 0 e 1 qualunque siano i pesi (si chiama *media pesata*).

```python
>>> impatto(3, "alta", "alta")
0.9071428571428571
>>> impatto(3, "alta", "alta", pesi=(1, 1, 1))
0.8666666666666667
```

Con pesi uguali, F conta meno, e questo seg con F=3 scende un po'.

> **Perché nessun arrotondamento?** La `calcola_impatto` della settimana 2 restituiva anche I
> arrotondato a tre decimali, ma solo per mostrarlo: la classe la calcolava sul valore pieno.
> Qui ci serve soltanto il valore pieno: il perché lo vediamo al paragrafo 4.

Allo stesso modo la banda riceve le soglie come parametro:

```python
>>> SOGLIE = (0.50, 0.66, 0.82)
>>> def banda(i, soglie=SOGLIE):
...     s0, s1, s2 = soglie
...     if i < s0:
...         return "low"
...     if i < s1:
...         return "medium"
...     if i < s2:
...         return "high"
...     return "critical"
...
>>> banda(0.907)
'critical'
>>> banda(0.65)
'medium'
>>> banda(0.65, soglie=(0.47, 0.63, 0.79))
'high'
```

Stessi controlli della settimana 2, scritti con l'«uscita presto» della settimana 1: al primo
`return` la funzione si ferma, quindi non servono `elif`.

**Prova tu.** Calcola `impatto(2, "media", "media")` e la sua banda. Poi prova con
`pesi=(4, 3, 1)`: la banda cambia?

## 3. Tre funzioni nuove: `min`, `max`, `abs`

Ti serviranno fra poco:

```python
>>> max(3, 7, 5)
7
>>> min([0.42, 0.18, 0.33])
0.18
>>> abs(-0.03)
0.03
>>> abs(0.03)
0.03
```

`max` e `min` danno il più grande e il più piccolo, fra più argomenti o fra gli elementi di una
lista. `abs` dà il **valore assoluto**: il numero senza segno. Serve per le distanze: la
distanza fra 0.64 e la soglia 0.66 è `abs(0.64 - 0.66)`, cioè circa 0.02, che si guardi da
sotto o da sopra.

`min` accetta anche un'espressione generatrice (settimana 2), come `any` e `all`:

```python
>>> i = 0.6345
>>> min(abs(i - s) for s in SOGLIE)
0.025500000000000078
```

«La distanza di I dalla soglia più vicina.» Il risultato ha una coda di cifre strane: lo
spieghiamo subito.

### Tenere un valore fra due limiti

Un uso classico di `min` e `max` insieme: tenere un numero dentro un intervallo, per esempio
fra 0 e 1. Se alzi tutti i valori-ancora di 0.10, «critica» passerebbe da 0.90 a 1.00, ma un
eventuale 0.95 diventerebbe 1.05, che non ha senso. Allora:

```python
>>> max(0.0, min(1.0, 1.05))
1.0
>>> max(0.0, min(1.0, -0.02))
0.0
>>> max(0.0, min(1.0, 0.65))
0.65
```

Si legge dall'interno: `min(1.0, x)` taglia sopra 1; `max(0.0, ...)` taglia sotto 0. Con una
comprehension di dizionario (settimana 2) si sposta un intero vocabolario di ancore:

```python
>>> {k: max(0.0, min(1.0, v + 0.10)) for k, v in A_ANCORA.items()}
{'alta': 0.95, 'media': 0.775, 'bassa': 0.5}
```

È, parola per parola, la riga 58 di `sensitivity.py`.

## 4. I decimali non sono esatti, e l'arrotondamento sposta le soglie

Prova questo:

```python
>>> 0.1 + 0.2
0.30000000000000004
>>> 0.1 + 0.2 == 0.3
False
```

Non è un errore di Python: il computer rappresenta i decimali in base 2, e 0.1 in base 2 è un
numero periodico, come 1/3 in base 10. Si porta dietro un errore piccolissimo. Due conseguenze
pratiche:

1. **non confrontare decimali con `==`**. Nei test si usa `pytest.approx`, che accetta una
   differenza minima: `assert impatto(...) == pytest.approx(0.907142857)` vuol dire «uguale,
   a meno di un errore trascurabile». Lo trovi nei test di oggi;
2. per **mostrare** un decimale si arrotonda con `round(x, 3)` o con un f-string `f"{x:.3f}"`.

Il punto delicato è *quando* arrotondare. Prendi un seg ipotetico con F=2, N «media», A «alta»:

```python
>>> i = impatto(2, "media", "alta")
>>> i
0.6595238095238095
>>> banda(i)
'medium'
>>> round(i, 3)
0.66
>>> banda(round(i, 3))
'high'
```

Lo stesso seg è `medium` o `high` a seconda che la banda si calcoli prima o dopo
l'arrotondamento. Nella settimana 2 hai visto che `impact_index.py` (righe 42–45) sceglie la
prima strada: calcola la classe sul valore pieno e arrotonda I solo per mostrarlo. Per questo
seg scriverebbe quindi `I = 0.660` ma `impact-medium`, e chi legge il file, vedendo 0.660,
potrebbe aspettarsi `high`: è una scelta di metodo che va dichiarata. Anche `sensitivity.py`
lavora sul valore pieno, quindi i due strumenti sono coerenti fra loro. L'importante è non
mescolare le due strade nello stesso progetto.

Nessuna delle due scelte è sbagliata; sbagliato è non sapere quale si sta facendo. È proprio il
tipo di dettaglio che un codice scritto con l'AI decide in silenzio, e che una revisione
(settimana 9) deve far emergere.

## 5. Gli scenari

Uno scenario è un **nome** e un insieme di **parametri cambiati**. Il modo più semplice di
rappresentarlo è una tupla `(nome, dizionario dei parametri)`:

```python
>>> scenari = [
...     ("pesi 3:2:1", {"pesi": (3, 2, 1)}),
...     ("pesi 1:1:1", {"pesi": (1, 1, 1)}),
...     ("soglie -0.03", {"soglie": (0.47, 0.63, 0.79)}),
... ]
>>> nome, parametri = scenari[2]
>>> parametri.get("soglie", SOGLIE)
(0.47, 0.63, 0.79)
>>> parametri.get("pesi", PESI)
(4, 2, 1)
```

`get` con il valore predefinito (settimana 2) fa il lavoro: se lo scenario non tocca i pesi,
si usano quelli di base. Così ogni scenario elenca solo **ciò che cambia**.

Gli scenari si possono anche **generare** con un ciclo, invece di scriverli a mano. Per
spostare tutte le soglie di +0.02, −0.02, +0.03, −0.03:

```python
>>> for d in (0.02, -0.02, 0.03, -0.03):
...     print(d, tuple(round(s + d, 3) for s in SOGLIE))
...
0.02 (0.52, 0.68, 0.84)
-0.02 (0.48, 0.64, 0.8)
0.03 (0.53, 0.69, 0.85)
-0.03 (0.47, 0.63, 0.79)
```

`tuple(... for s in SOGLIE)` costruisce una tupla da un'espressione generatrice, come
`sorted(...)` o `"".join(...)`. Qui `round` serve davvero: senza, 0.66 + 0.03 darebbe
0.6900000000000001 e 0.82 − 0.02 darebbe 0.7999999999999999 (paragrafo 4), e una soglia
con quella coda è brutta da leggere nel rapporto.

## 6. Contare i cambi: `zip`

Ora il cuore: per ogni seg, banda di base e banda dello scenario; se sono diverse, si conta.
I seg sono dizionari con le scelte dell'annotatore (`F`, banda N, banda A):

```python
>>> segmenti = [
...     {"id": "seg-a", "F": 1, "nb": "bassa", "ab": "bassa"},
...     {"id": "seg-b", "F": 2, "nb": "bassa", "ab": "media"},
...     {"id": "seg-c", "F": 3, "nb": "alta", "ab": "alta"},
...     {"id": "seg-d", "F": 2, "nb": "media", "ab": "media"},
... ]
>>> base = [banda(impatto(s["F"], s["nb"], s["ab"])) for s in segmenti]
>>> base
['low', 'medium', 'critical', 'medium']
```

Per lo scenario «soglie −0.03» calcoli la lista delle nuove bande e poi devi confrontare le due
liste **posizione per posizione**. Lo strumento è `zip`, che percorre più liste in parallelo e
a ogni passo dà una tupla con un elemento di ciascuna:

```python
>>> list(zip(["a", "b", "c"], [1, 2, 3]))
[('a', 1), ('b', 2), ('c', 3)]
>>> nuove = [banda(impatto(s["F"], s["nb"], s["ab"]), (0.47, 0.63, 0.79)) for s in segmenti]
>>> nuove
['low', 'medium', 'critical', 'high']
>>> cambi = 0
>>> for b0, b1 in zip(base, nuove):
...     if b1 != b0:
...         cambi += 1
...
>>> cambi
1
```

(Il nome viene dalla cerniera lampo, *zip*: i denti delle due parti si accoppiano uno a uno.
`list(...)` serve solo per vedere il risultato nell'interprete: dentro un `for` non occorre.)

Abbassando le soglie di 0.03, il seg-d (I ≈ 0.6345) supera la soglia 0.63 e passa a `high`.
Gli altri restano dove sono.

Lo stesso conteggio si può scrivere in una riga con `sum` e un'espressione generatrice:

```python
>>> sum(1 for b0, b1 in zip(base, nuove) if b1 != b0)
1
```

«Somma 1 per ogni coppia diversa.» Le due forme sono equivalenti: usa quella che leggi meglio.

### La percentuale

Il rapporto finale dice «quanti seg» e «che percentuale». Con l'f-string della settimana 2:

```python
>>> f"{cambi} su {len(segmenti)}: {cambi / len(segmenti):.1%}"
'1 su 4: 25.0%'
```

## 7. I seg di frontiera

L'ultimo passo di un'analisi di sensibilità non è un numero ma un **elenco**: quali seg sono
fragili? Sono quelli il cui I sta vicinissimo a una soglia: basta un soffio per farli
cambiare. Si calcola per ciascuno la distanza dalla soglia più vicina (paragrafo 3), si
tengono quelli entro un margine e si ordinano dal più vicino.

Per ordinare per distanza c'è un trucco che conosci dal primo giorno del corso: **le tuple si
confrontano elemento per elemento**. Se metti la distanza al primo posto, `sorted` ordina per
distanza, e a parità di distanza per il secondo elemento, l'id:

```python
>>> sorted([(0.06, "seg-e"), (0.025, "seg-d"), (0.025, "seg-a")])
[(0.025, 'seg-a'), (0.025, 'seg-d'), (0.06, 'seg-e')]
```

Questi sono i seg da rileggere per primi se un revisore contesta la classificazione: non
perché siano sbagliati, ma perché la loro banda dipende più dalle soglie che dal testo.

## 8. Nel tuo codice: `sensitivity.py`

Apri [sensitivity.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/sensitivity.py).
Adesso puoi leggerlo dall'inizio alla fine.

**Righe 20–34: il modello.**

```python
N_ANCHOR = {"critica": 0.90, "alta": 0.75, "media": 0.55, "bassa": 0.30}
A_ANCHOR = {"alta": 0.85, "media": 0.675, "bassa": 0.40}
WEIGHTS  = (4.0, 2.0, 1.0)                 # F : N : A
THRESH   = (0.50, 0.66, 0.82)             # low<0.50<=medium<0.66<=high<0.82<=critical
BANDS    = ("low", "medium", "high", "critical")

def impact(F, nb, ab, w=WEIGHTS, na=N_ANCHOR, aa=A_ANCHOR):
    wf, wn, wa = w
    Fnorm = F / 3.0
    return (wf * Fnorm + wn * na[nb] + wa * aa[ab]) / (wf + wn + wa)

def band(I, th=THRESH):
    t0, t1, t2 = th
    return "low" if I < t0 else "medium" if I < t1 else "high" if I < t2 else "critical"
```

Riconosci le tue funzioni con nomi inglesi. Una forma nuova: in `band`, l'**espressione
condizionale** `A if condizione else B`, che vale A se la condizione è vera, altrimenti B. Qui
ne sono concatenate tre, e si leggono da sinistra: «low se I < t0, altrimenti medium se I < t1,
altrimenti…». È compatta ma faticosa; la tua versione con gli `if` dice la stessa cosa.

**Righe 50–64: gli scenari.**

```python
def scenarios():
    sc = []
    # pesi alternativi (baseline 4:2:1)
    for w in [(3,2,1),(5,2,1),(4,3,1),(4,1,1),(4,2,2),(1,1,1),(3,2,2)]:
        sc.append(("pesi F:N:A = %d:%d:%d" % w, dict(w=tuple(map(float, w)))))
    # ancore: shift globale +/- delta
    for d in (0.05, -0.05, 0.10, -0.10):
        na = {k: max(0.0, min(1.0, v + d)) for k, v in N_ANCHOR.items()}
        aa = {k: max(0.0, min(1.0, v + d)) for k, v in A_ANCHOR.items()}
        sc.append(("ancore N,A shift %+0.2f" % d, dict(na=na, aa=aa)))
    # soglie: shift globale +/- delta
    for d in (0.02, -0.02, 0.03, -0.03):
        th = tuple(round(t + d, 3) for t in THRESH)
        sc.append(("soglie shift %+0.2f" % d, dict(th=th)))
    return sc
```

Quindici scenari: sette sui pesi, quattro sulle ancore, quattro sulle soglie, **uno per volta**
(non si cambiano pesi e soglie insieme, altrimenti non si saprebbe a chi attribuire i cambi).
Le cose nuove:

- `"pesi F:N:A = %d:%d:%d" % w` è il modo **vecchio** di formattare le stringhe, con `%`: ogni
  `%d` (un intero) viene sostituito da un elemento della tupla `w`. Oggi si scriverebbe con un
  f-string; lo trovi spesso nel codice generato, quindi conviene riconoscerlo. `%+0.2f` è un
  decimale con due cifre e segno sempre visibile (`+0.05`, `-0.05`);
- `dict(w=...)` crea un dizionario `{"w": ...}`: è un altro modo di scrivere le graffe;
- `tuple(map(float, w))` applica `float` a ogni elemento: `(3, 2, 1)` diventa `(3.0, 2.0, 1.0)`.
  Con i numeri interi il risultato non cambierebbe; è una prudenza.

**Righe 66–91: il calcolo.**

```python
def run(path):
    segs = load(path)
    n = len(segs)
    base = [band(impact(s["F"], s["nb"], s["ab"])) for s in segs]
    ...
    for name, kw in scenarios():
        w  = kw.get("w",  WEIGHTS)
        na = kw.get("na", N_ANCHOR)
        aa = kw.get("aa", A_ANCHOR)
        th = kw.get("th", THRESH)
        changed = 0
        for s, b0 in zip(segs, base):
            b1 = band(impact(s["F"], s["nb"], s["ab"], w=w, na=na, aa=aa), th=th)
            if b1 != b0:
                changed += 1
        worst = max(worst, changed)
        print("%-28s %8d  %5.1f%%" % (name, changed, 100.0 * changed / n))
```

Ormai è tutto noto: la lista delle bande di base; per ogni scenario, i parametri presi con
`get` e il valore di base come riserva; il conteggio dei cambi con `zip`; `worst = max(worst,
changed)` tiene il peggiore visto finora. `load(path)` (righe 37–47) legge le `<fs>` dello
standOff `impact-index` con lxml e restituisce proprio dizionari con `"id"`, `"F"`, `"nb"`,
`"ab"`: la stessa forma dei tuoi esercizi. Alla riga 73 c'è il `Counter` di ieri:
`dict(Counter(base))` stampa quanti seg ci sono per banda.

**Righe 93–104: la frontiera.**

```python
    edges = THRESH
    frontier = []
    for s in segs:
        I = impact(s["F"], s["nb"], s["ab"])
        dmin = min(abs(I - e) for e in edges)
        frontier.append((dmin, s["id"], I, band(I)))
    frontier.sort()
    near = [f for f in frontier if f[0] <= 0.02]
```

Il paragrafo 7: distanza minima con `min` e `abs`, tuple con la distanza al primo posto,
ordinamento. `frontier.sort()` ordina la lista **sul posto** (la modifica), mentre
`sorted(frontier)` ne restituirebbe una nuova: il risultato è lo stesso.

**Prova tu.** Se hai il clone del Castello e lxml installata, dalla radice del repository:

```bash
python3 tools/sensitivity.py
```

Guarda la colonna `% seg`: quale famiglia di scenari (pesi, ancore, soglie) sposta più seg?

## 9. Gli esercizi di oggi

Sezione `G2` di `esercizi.py`. Le costanti `N_ANCORA`, `A_ANCORA`, `PESI`, `SOGLIE` sono già
scritte in cima alla sezione.

```bash
pytest moduli/09-calcolo-e-immagini -k g2
```

### Esercizio 1 · `impatto`

La funzione del paragrafo 2. Attenzione: **non** arrotondare (un test lo controlla).

<details>
<summary>Suggerimento</summary>

```python
    pf, pn, pa = pesi
    return (pf * f / 3 + ___ * n_ancora[nb] + ___ * a_ancora[ab]) / (___)
```
</details>

### Esercizio 2 · `banda`

Il paragrafo 2, con le soglie come parametro. I test provano anche i valori esattamente sulle
soglie: 0.50 è `medium`, 0.66 è `high`, 0.82 è `critical`.

<details>
<summary>Suggerimento</summary>

Spacchetta `s0, s1, s2 = soglie`, poi tre `if` con `<`, ciascuno con il suo `return`, e un
`return "critical"` finale.
</details>

### Esercizio 3 · `conta_cambi`

Riceve i seg e i parametri dello scenario (quelli non indicati restano di base) e restituisce
quanti seg cambiano banda.

Qui non serve `zip`: puoi calcolare le due bande dello stesso seg una dopo l'altra, dentro lo
stesso ciclo. Lo scheletro:

```python
    cambi = 0
    for s in segmenti:
        b0 = banda(impatto(s["F"], s["nb"], s["ab"]))
        b1 = ___
        if b1 != b0:
            cambi += 1
    return cambi
```

<details>
<summary>Suggerimento</summary>

`b1` chiama le stesse due funzioni, passando i parametri ricevuti:
`banda(impatto(s["F"], s["nb"], s["ab"], pesi, n_ancora, a_ancora), soglie)`.

Se ti chiedi perché `b0` si ricalcola ogni volta invece di prepararlo una volta sola come fa
`sensitivity.py`: con una sola chiamata per scenario non cambia niente. Se avessi molti
scenari, prepararlo prima con una lista e usare `zip` sarebbe più veloce.
</details>

### Esercizio 4 · `di_frontiera`

I seg il cui I di base dista al più `margine` da una soglia, come lista di tuple
`(distanza, id)`, con la distanza arrotondata a 3 decimali, in ordine.

<details>
<summary>Suggerimento 1</summary>

Per ogni seg: calcola `i` con `impatto`; la distanza è
`round(min(abs(i - soglia) for soglia in SOGLIE), 3)`; se è `<= margine`, aggiungi la tupla
`(distanza, s["id"])` a una lista. Alla fine restituisci la lista ordinata.
</details>

<details>
<summary>Suggerimento 2 · perché arrotondare la distanza</summary>

Due seg con le stesse scelte hanno la stessa distanza, e allora l'ordine lo decide l'id (lo
controlla `test_g2_di_frontiera_parita`). Arrotondare a 3 decimali rende anche il risultato
leggibile e stabile: è un valore da scrivere in un rapporto.
</details>

## 10. Verifica e diario

1. Perché in un'analisi di sensibilità si cambia **un** parametro per volta?
2. Che cosa restituisce `banda(0.6595)` e che cosa `banda(round(0.6595, 2))`? Perché?
3. A che cosa serve dividere per `pf + pn + pa` invece che per 7?
4. Che cosa produce `list(zip(["low", "high"], ["low", "critical"]))`?

<details>
<summary>Risposte</summary>

1. Per sapere a quale scelta attribuire i cambi. Se si cambiano pesi e soglie insieme e
   cambiano 30 seg, non si sa quale delle due modifiche li ha spostati.
2. `'medium'` e `'high'`: arrotondato a due decimali 0.6595 diventa 0.66, che è proprio la
   soglia fra medium e high. L'arrotondamento fatto prima della banda può spostare un seg.
3. A mantenere I fra 0 e 1 con qualunque terna di pesi: è una media pesata. Con 7 fisso, pesi
   1:1:1 darebbero al massimo (1 + 0.90 + 0.85) / 7 ≈ 0.39, e tutti i seg finirebbero in `low`.
4. `[('low', 'low'), ('high', 'critical')]`: il secondo seg ha cambiato banda.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 10 · G2».
