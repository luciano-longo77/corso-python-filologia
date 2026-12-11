# Settimana 10 · Giorno 3 · Grafi semplici: la rete delle catene semantiche

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- che cos'è un grafo (nodi, archi, vicini, grado) e perché le catene del Castello ne formano uno;
- rappresentare un grafo con un **dizionario di insiemi** e costruirlo dalle catene con `defaultdict(set)`;
- calcolare che cosa si perde togliendo un seg, come fa `analyze` in `delta_cohesion.py`;
- trovare le **componenti connesse** con un ciclo `while` e una lista «da visitare» (`pop`, `extend`);
- misurare in quanti pezzi si spezza la rete se togli un seg.

---

## 1. Le catene come rete

Nel Castello lo standOff `semantic-chains` raccoglie le **catene**: ogni `<link>` elenca nel
suo `@target` i seg che condividono un tema, uno stato mistico, una metafora. Per esempio
(riga 9111 del teiText) la catena `miseria-del-mondo-c1` lega dodici seg del capitolo 1 del
primo libro, e la catena `intertesto-biblico` (riga 9114) lega cinque seg sparsi fra i
capitoli 1, 4, 6 e 11.

La docstring di [delta_cohesion.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/delta_cohesion.py)
(righe 8–11) dichiara il modello:

```
Modello del grafo:
  - ogni <linkGrp>/<link @target="#a #b …"> è una CATENA (tema/stato/metafora/allegoria);
  - i <seg> elencati nel @target sono i suoi MEMBRI;
  - due seg sono ADIACENTI se condividono almeno una catena (co-membership).
```

Questo è un **grafo**: un insieme di **nodi** (qui i seg) collegati da **archi** (qui: «stanno
insieme in almeno una catena»). Il vocabolario minimo:

- i **vicini** di un nodo sono i nodi collegati a lui da un arco;
- il **grado** di un nodo è il numero dei suoi vicini;
- un grafo è **non orientato** se gli archi non hanno direzione: se A è vicino di B, B è vicino
  di A. Il nostro lo è;
- una **componente connessa** è un gruppo di nodi in cui da ognuno si può arrivare a ognuno
  passando di vicino in vicino, e da cui non si esce.

Il seg `davide-non-satio` è in tutte e due le catene citate sopra: fa da **ponte** fra il
tema della miseria del mondo e l'intertesto biblico. Se lo togli, le due catene restano, ma
perdono il loro punto di contatto. È questa l'idea di coesione che `delta_cohesion.py` misura:
quanto si degrada la rete se un seg non ci fosse.

Ci sono librerie dedicate ai grafi (la più nota è `networkx`), ma per quello che serve qui
bastano un dizionario e degli insiemi. E capire come si fa a mano ti permette di leggere e
controllare il codice che li usa.

## 2. Come si rappresenta un grafo

Il modo più naturale in Python è il **dizionario di insiemi** (in gergo *lista di adiacenza*):
a ogni nodo si associa l'insieme dei suoi vicini.

```python
>>> adj = {
...     "s1": {"s2", "s3"},
...     "s2": {"s1", "s3"},
...     "s3": {"s1", "s2", "s4"},
...     "s4": {"s3"},
... }
```

Perché insiemi e non liste?

- un vicino compare **una volta sola** anche se due seg condividono tre catene;
- la domanda «s4 è vicino di s3?» si fa con `in`, ed è immediata anche con migliaia di nodi;
- le operazioni degli insiemi (settimana 2) diventano domande sul grafo.

```python
>>> "s4" in adj["s3"]
True
>>> len(adj["s3"])
3
>>> sorted(adj["s1"] & adj["s2"])
['s3']
>>> sorted(adj["s3"] - adj["s1"])
['s1', 's4']
```

Riga per riga: s4 è vicino di s3; il grado di s3 è 3; i vicini **in comune** fra s1 e s2
(intersezione `&`) sono solo s3; i vicini di s3 che non sono vicini di s1 (differenza `-`)
sono s1 stesso e s4.

> **Perché `sorted` negli esempi?** Un insieme non ha un ordine: Python lo stampa in un ordine
> che può cambiare da un'esecuzione all'altra. Per vedere un risultato stabile lo si ordina,
> e `sorted` restituisce una lista. Quando nei tuoi script scrivi un insieme in un file,
> ordinalo sempre: è la regola degli output riproducibili della settimana 4.

## 3. Costruire la rete dalle catene

Le catene arrivano come liste di membri. Per ogni membro di ogni catena bisogna aggiungere,
ai suoi vicini, tutti gli altri membri della stessa catena. È un raggruppamento, quindi
`defaultdict(set)` (giorno 1):

```python
>>> from collections import defaultdict
>>> catene = [["s1", "s2", "s3"], ["s3", "s4"], ["s5", "s6"], ["s7"]]
>>> adj = defaultdict(set)
>>> for membri in catene:
...     for seg in membri:
...         adj[seg] |= set(membri) - {seg}
...
>>> for seg in sorted(adj):
...     print(seg, sorted(adj[seg]))
...
s1 ['s2', 's3']
s2 ['s1', 's3']
s3 ['s1', 's2', 's4']
s4 ['s3']
s5 ['s6']
s6 ['s5']
s7 []
```

La riga centrale, `adj[seg] |= set(membri) - {seg}`, si legge da destra:

- `set(membri)` è l'insieme di tutti i membri della catena;
- `- {seg}` toglie il seg stesso: un nodo non è vicino di sé;
- `|=` è «unisci a quello che c'è già» (unione sul posto). Se `seg` non era ancora una chiave,
  il `defaultdict` crea un insieme vuoto e l'unione lo riempie.

Nota l'ultima riga: s7 è in una catena con un solo membro. Non ha vicini, ma è comunque una
chiave, con l'insieme vuoto. È voluto: anche un nodo isolato fa parte della rete, e senza
quella chiave non lo conteresti fra le componenti.

Un grafo costruito così è automaticamente **simmetrico**: se s1 e s2 sono nella stessa catena,
il ciclo aggiunge s2 ai vicini di s1 *e* s1 ai vicini di s2. Puoi verificarlo con `all` e una
generatrice doppia (settimana 2):

```python
>>> all(seg in adj[v] for seg in adj for v in adj[seg])
True
```

«Per ogni seg e per ogni suo vicino v, seg è fra i vicini di v.» È il tipo di controllo che
vale la pena scrivere in un test.

**Prova tu.** Aggiungi alle catene `["s2", "s6"]` e ricostruisci `adj`. Che cosa cambia nei
vicini di s2 e di s6?

## 4. Togliere un seg: che cosa si perde

Torniamo alla domanda di `delta_cohesion.py`: se tolgo il seg s3, che cosa succede alle
catene? Si distinguono due casi (righe 13–16 della docstring):

- una catena è **spezzata** se, senza il seg, le restano meno di 2 membri: un `<link>` con un
  solo target non lega più niente;
- una catena è **accorciata** se le restano almeno 2 membri.

Con le comprehension della settimana 2:

```python
>>> seg = "s3"
>>> toccate = [c for c in catene if seg in c]
>>> toccate
[['s1', 's2', 's3'], ['s3', 's4']]
>>> spezzate = [c for c in toccate if len([m for m in c if m != seg]) < 2]
>>> spezzate
[['s3', 's4']]
```

La seconda comprehension ne contiene una terza: `[m for m in c if m != seg]` è la catena senza
il seg, e `len(...) < 2` controlla quanti membri restano. La catena `['s3', 's4']` resterebbe
con il solo s4: spezzata.

E i vicini **distinti**? Sono i membri delle catene toccate, tolto il seg. Una
comprehension di insieme con due `for`:

```python
>>> vicini = {m for c in toccate for m in c if m != seg}
>>> sorted(vicini)
['s1', 's2', 's4']
>>> len(vicini)
3
```

I due `for` si leggono nell'ordine in cui li scriveresti annidati: «per ogni catena c fra le
toccate, per ogni membro m di c, se m non è il seg, prendi m». Le parentesi graffe fanno un
insieme, quindi un vicino che compare in due catene conta una volta sola. `len(vicini)` è il
grado.

## 5. Le componenti connesse

Ora una domanda più globale: la rete delle catene è **un tutto unico**, o è fatta di isole
separate? Nell'esempio si vede a occhio: s1, s2, s3, s4 sono collegati fra loro; s5 e s6
fanno un'isola; s7 è da solo. Tre componenti. Ma con centinaia di seg e catene l'occhio non
basta.

L'algoritmo è quello che faresti a mano con un elenco di nomi e una matita:

1. prendi un seg qualsiasi e mettilo in una lista **da visitare**;
2. finché la lista non è vuota: togline uno, segnalo come raggiunto, e aggiungi alla lista
   tutti i suoi vicini non ancora raggiunti;
3. quando la lista è vuota, i seg raggiunti sono una componente;
4. ricomincia da un seg non ancora raggiunto, finché non li hai raggiunti tutti.

Servono tre strumenti delle liste che non hai ancora usato:

```python
>>> pila = ["s1"]
>>> pila.extend(["s2", "s3"])
>>> pila
['s1', 's2', 's3']
>>> pila.pop()
's3'
>>> pila
['s1', 's2']
```

- `extend` aggiunge in fondo **tutti** gli elementi di un'altra sequenza (`append` ne
  aggiungerebbe uno, cioè la lista intera come un elemento solo). Accetta anche un insieme;
- `pop()` **toglie e restituisce** l'ultimo elemento. È il gesto «prendi il prossimo»;
- infine, una lista vuota conta come **falso**: `while pila:` vuol dire «finché la pila non è
  vuota». È la stessa regola di `if m:` del giorno 1.

```python
>>> bool([])
False
>>> bool(["s1"])
True
```

Ecco una componente, partendo da s1:

```python
>>> gruppo = set()
>>> da_visitare = ["s1"]
>>> while da_visitare:
...     s = da_visitare.pop()
...     if s in gruppo:
...         continue
...     gruppo.add(s)
...     da_visitare.extend(adj[s] - gruppo)
...
>>> sorted(gruppo)
['s1', 's2', 's3', 's4']
```

Segui a mano i primi passi:

| Passo | Tolgo | `gruppo` dopo | Aggiungo a `da_visitare` |
|---|---|---|---|
| 1 | s1 | {s1} | s2, s3 |
| 2 | s3 (o s2) | {s1, s3} | s2, s4 (s1 è già nel gruppo) |
| 3 | … | … | … |

Due dettagli che evitano errori:

- `adj[s] - gruppo` aggiunge solo i vicini non ancora raggiunti, altrimenti il ciclo
  rimbalzerebbe all'infinito fra s1 e s2;
- `if s in gruppo: continue` serve perché lo stesso seg può essere stato messo in lista due
  volte prima di essere visitato (s2 è vicino sia di s1 sia di s3). La seconda volta lo si salta.

L'ordine in cui i seg vengono tolti dipende dall'ordine (casuale) degli insiemi, ma il gruppo
finale è sempre lo stesso: per questo alla fine lo si ordina.

Per avere **tutte** le componenti si ripete partendo da ogni seg non ancora visto:

```python
>>> visti = set()
>>> risultato = []
>>> for partenza in adj:
...     if partenza in visti:
...         continue
...     gruppo = set()
...     da_visitare = [partenza]
...     while da_visitare:
...         s = da_visitare.pop()
...         if s in gruppo:
...             continue
...         gruppo.add(s)
...         da_visitare.extend(adj[s] - gruppo)
...     visti |= gruppo
...     risultato.append(sorted(gruppo))
...
>>> sorted(risultato)
[['s1', 's2', 's3', 's4'], ['s5', 's6'], ['s7']]
```

È più lungo di tutto quello che hai scritto finora in una funzione, ma ogni pezzo lo conosci.
Il ciclo esterno sceglie le partenze, il `while` interno esplora una componente, `visti`
ricorda chi è già stato assegnato. È l'esercizio 3 di oggi.

> **La stessa idea, sui pixel.** In `manink` ritroverai le componenti connesse su
> un'immagine: i pixel d'inchiostro che si toccano formano una componente, cioè un tratto o una
> lettera. Lì lo fa una funzione di OpenCV (`cv2.connectedComponentsWithStats`), ma il concetto
> è identico. Lo vediamo il giorno 5.

## 6. Quanto conta un seg per la rete

Ultimo passo: **in quanti pezzi si divide la rete se togli un seg?** Se la risposta è «nello
stesso numero di prima, o uno di meno perché il seg era isolato», il seg non tiene insieme
niente. Se aumenta, quel seg è un ponte: senza di lui, due parti dell'interpretazione non si
parlano più.

Togliere un nodo da un dizionario di insiemi vuol dire due cose: togliere la sua chiave e
toglierlo dai vicini di tutti gli altri. Con una comprehension di dizionario, **senza toccare
l'originale**:

```python
>>> ridotta = {k: vicini - {"s3"} for k, vicini in adj.items() if k != "s3"}
>>> sorted(ridotta)
['s1', 's2', 's4', 's5', 's6', 's7']
>>> sorted(ridotta["s4"])
[]
```

Ora s4 non ha più vicini: era legato al resto solo da s3. Contando le componenti di `ridotta`
si trovano quattro pezzi ({s1, s2}, {s4}, {s5, s6}, {s7}) invece di tre: s3 era un ponte.

> **Perché non modificare `adj` direttamente?** Perché chi ti ha passato la rete la vuole
> riusare per il seg successivo. Una funzione che modifica di nascosto i dati che riceve è una
> delle fonti di errore più difficili da trovare; i test di oggi controllano che `adj` resti
> com'era.

## 7. Nel tuo codice: `analyze` in `delta_cohesion.py`

Righe 87–113 di [delta_cohesion.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/delta_cohesion.py):

```python
def analyze(chains, seg):
    touched = [c for c in chains if seg in c[2]]
    broken = [c for c in touched if len([m for m in c[2] if m != seg]) < 2]
    shortened = [c for c in touched if len([m for m in c[2] if m != seg]) >= 2]
    neighbors = defaultdict(int)
    for c in touched:
        for m in c[2]:
            if m != seg:
                neighbors[m] += 1
    degree = len(neighbors)
    delta_connectivity = sum(neighbors.values())
    isolated = 0
    for nb in neighbors:
        surviving = sum(1 for c in shortened if nb in c[2])
        if surviving == 0:
            isolated += 1
    return {
        "seg": seg,
        "chains_touched": len(touched),
        "chains_broken": len(broken),
        "chains_shortened": len(shortened),
        "members_lost": len(touched),
        "degree": degree,
        "neighbors_isolated": isolated,
        "delta_connectivity": delta_connectivity,
        "_touched": touched, "_broken": broken,
    }
```

- `chains` è la lista prodotta da `load_chains` (righe 48–70): tuple `(tipo, sottotipo,
  membri)`, quindi i membri sono `c[2]`. Nei tuoi esercizi una catena è direttamente la lista
  dei membri, e `c[2]` diventa `c`;
- `touched`, `broken`, `shortened`: le tre comprehension del paragrafo 4. `shortened` ripete
  il calcolo di `broken` con la condizione opposta; si poteva ottenere anche per differenza, ed
  è ciò che fa la tua soluzione con `len(toccate) - len(spezzate)`;
- `neighbors` e `degree`: li hai letti ieri l'altro. `degree` è il numero di vicini distinti,
  lo stesso numero della tua comprehension di insieme;
- `isolated`: per ogni vicino, conta in quante catene *accorciate* (cioè sopravvissute) si
  trova ancora. Se in nessuna, quel vicino perde ogni legame che aveva con il seg tolto. È una
  misura **locale**: guarda solo i vicini immediati;
- il dizionario finale ha anche due chiavi che cominciano con `_`: per convenzione vuol dire
  «per uso interno», qui servono a stampare il dettaglio con `--detail` (righe 162–165).

Nota che `delta_cohesion.py` **non** calcola le componenti connesse: misura la perdita intorno
al seg, non l'effetto sulla rete intera. Le funzioni `componenti` e `pezzi_senza` di oggi sono
un'estensione: se ti sembrano utili per la prova D2, ora sai scriverle e, soprattutto,
verificarle con dei test prima di aggiungerle allo strumento.

**Prova tu.** Se hai il clone e lxml, dalla radice del Castello:

```bash
python3 tools/delta_cohesion.py tei/text/castello-anima-teiText.xml --detail seg-b1-c1p6-davide-non-satio
```

Quante catene tocca? Ne spezza qualcuna?

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`.

```bash
pytest moduli/09-calcolo-e-immagini -k g3
```

### Esercizio 1 · `adiacenze`

Dalle catene al dizionario di insiemi, come al paragrafo 3. Restituisci un dizionario normale
(un test controlla che il tipo sia proprio `dict`).

<details>
<summary>Suggerimento</summary>

Il ciclo del paragrafo 3, con `defaultdict(set)`, e alla fine `return dict(adj)`.
</details>

### Esercizio 2 · `effetto_rimozione`

La versione ridotta di `analyze`, con quattro chiavi: `"toccate"`, `"spezzate"`,
`"accorciate"`, `"grado"`. Se il seg non è in nessuna catena, tutti zero.

<details>
<summary>Suggerimento</summary>

```python
    toccate = [c for c in catene if seg in c]
    spezzate = ___
    vicini = {m for c in toccate for m in c if m != seg}
    return {
        "toccate": len(toccate),
        "spezzate": len(spezzate),
        "accorciate": ___,
        "grado": ___,
    }
```
</details>

### Esercizio 3 · `componenti`

Il ciclo completo del paragrafo 5, che restituisce `sorted(risultato)`. Ricopialo scrivendolo,
non incollandolo: è il modo per accorgerti di ogni riga.

<details>
<summary>Suggerimento · se il test non finisce mai</summary>

Se `pytest` resta fermo, il `while` non termina: quasi sempre manca `- gruppo` in
`da_visitare.extend(adj[s] - gruppo)`, oppure manca il controllo `if s in gruppo: continue`.
Interrompi con `Ctrl+C`.
</details>

### Esercizio 4 · `pezzi_senza`

In quante componenti si divide la rete togliendo `seg`. Due righe: la comprehension del
paragrafo 6 (con `seg` al posto di `"s3"`) e `len(componenti(...))`.

<details>
<summary>Suggerimento</summary>

```python
    ridotta = {k: vicini - {seg} for k, vicini in adj.items() if k != seg}
    return len(componenti(ridotta))
```
</details>

## 9. Verifica e diario

1. Perché i vicini si tengono in un insieme e non in una lista?
2. In un grafo costruito con `adiacenze`, se `"a" in adj["b"]` è vero, che cosa puoi dire di `adj["a"]`?
3. Che cosa restituisce `[].pop()`? (Provalo: l'errore è istruttivo.)
4. Che differenza c'è fra `degree` di `delta_cohesion.py` e il numero restituito da `pezzi_senza`?

<details>
<summary>Risposte</summary>

1. Perché ogni vicino deve comparire una volta sola anche se condivide più catene, e perché
   con un insieme `in`, `&` e `-` rispondono subito alle domande sul grafo.
2. Che contiene `"b"`: il grafo è simmetrico, perché due membri della stessa catena vengono
   aggiunti ciascuno ai vicini dell'altro.
3. `IndexError: pop from empty list`. Per questo il ciclo è `while da_visitare:`: si toglie un
   elemento solo se la lista non è vuota.
4. `degree` è locale: quanti seg sono direttamente legati a quello studiato. `pezzi_senza` è
   globale: guarda la rete intera dopo la rimozione, e dice se il seg teneva unite parti che
   senza di lui restano separate.
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 10 · G3».
