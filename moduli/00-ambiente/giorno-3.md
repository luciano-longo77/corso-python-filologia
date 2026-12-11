# Settimana 1 · Giorno 3 · Eseguire uno script

**Tempo:** circa un'ora: 25 minuti di lettura e prove, 30 di esercizi, 5 per il diario.

**Alla fine di oggi saprai:**
- lanciare un file `.py` dal terminale e passargli dei nomi di file;
- leggere un file di testo con due righe di Python;
- che cosa vogliono dire `sys.argv`, `print(..., file=sys.stderr)` e il
  *codice d'uscita*;
- perché tutte le tue guardie finiscono con `if __name__ == "__main__":`;
- scrivere il tuo primo script completo, provato come lo proverebbe GitHub Actions.

---

## 1. Dall'interprete al file

Finora hai scritto istruzioni nell'interprete, una alla volta. Uno **script** è
un file `.py` che contiene le istruzioni tutte insieme. Crea nella cartella del
corso un file `prova.py` con questo contenuto:

```python
print("Comincio")
testimoni = 3
print("Testimoni:", testimoni)
print("Fatto")
```

E lancialo:

```bash
python3 prova.py
```

```
Comincio
Testimoni: 3
Fatto
```

Python ha eseguito le righe dall'alto in basso. `print` scrive sul terminale;
se riceve più valori separati da virgole, li scrive separati da uno spazio.

Nell'interprete bastava scrivere `testimoni` per vederne il valore; in uno
script no: si vede solo ciò che passa per `print`.

(Quando hai finito puoi cancellare `prova.py`.)

## 2. Passare informazioni a uno script: `sys.argv`

Le tue guardie si lanciano così:

```bash
python3 whitespace_guard.py tei/text/castello-anima-teiText.xml
```

Il nome del file XML dopo il nome dello script è un **argomento**. Lo script lo
ritrova in `sys.argv`, una lista con tutto quello che è stato scritto dopo
`python3`. Prova con un file `argomenti.py`:

```python
import sys
print(sys.argv)
```

```bash
python3 argomenti.py uno.xml due.xml
```

```
['argomenti.py', 'uno.xml', 'due.xml']
```

L'elemento `[0]` è sempre il nome dello script; gli argomenti veri cominciano
da `[1]`. Per avere solo quelli si scrive `sys.argv[1:]`, «dal secondo elemento
fino alla fine»:

```python
>>> lista = ["argomenti.py", "uno.xml", "due.xml"]
>>> lista[1:]
['uno.xml', 'due.xml']
>>> len(lista[1:])
2
```

Questa notazione con i due punti si chiama *fetta*: ci torniamo la settimana
prossima.

## 3. Leggere un file di testo

La ricetta moderna, che userai sempre, è questa:

```python
from pathlib import Path

testo = Path("README.md").read_text(encoding="utf-8")
```

- `from pathlib import Path` carica lo strumento `Path` dalla libreria standard.
- `Path("README.md")` rappresenta un percorso di file.
- `.read_text(encoding="utf-8")` legge tutto il file e lo restituisce come una
  stringa. `encoding="utf-8"` dice come interpretare i byte del file: **mettilo
  sempre**, altrimenti su Windows gli accenti possono uscire storpiati. Ne
  parliamo a fondo nella settimana 3.

E per sapere se un file esiste:

```python
>>> Path("README.md").exists()
True
>>> Path("non-esiste.xml").exists()
False
```

**Prova tu** nell'interprete, dalla cartella del corso:

```python
>>> from pathlib import Path
>>> testo = Path("README.md").read_text(encoding="utf-8")
>>> righe = testo.splitlines()
>>> len(righe)
>>> righe[0]
```

L'ultimo comando mostra il titolo del README.

## 4. Due uscite: standard output e standard error

Un programma ha due canali per scrivere sul terminale:

- **standard output** (*stdout*): i risultati. È dove scrive `print` normalmente.
- **standard error** (*stderr*): i messaggi di errore e gli avvisi.

A schermo sembrano uguali, ma un altro programma (o GitHub Actions) li può
tenere separati: per esempio salvare i risultati in un file e mostrare solo gli
errori. Per scrivere su stderr:

```python
import sys
print("manca il file", file=sys.stderr)
```

## 5. Il codice d'uscita

Quando un programma finisce, restituisce al sistema un numero, il **codice
d'uscita**:

- `0` vuol dire «tutto bene»;
- qualsiasi altro numero vuol dire «qualcosa non va».

GitHub Actions guarda **solo questo numero** per decidere se mettere la spunta
verde o la X rossa. Ecco perché le tue guardie, quando trovano un problema,
finiscono con `sys.exit(1)`: è così che la X rossa compare.

In questo corso usiamo la convenzione più diffusa:

| Codice | Significato |
|---|---|
| 0 | tutto a posto |
| 1 | lo script ha funzionato e ha trovato problemi |
| 2 | lo script è stato usato male (per esempio mancano gli argomenti) |

Puoi vedere il codice d'uscita dell'ultimo comando con `echo $?` (Mac) o
`echo $LASTEXITCODE` (Windows).

## 6. `if __name__ == "__main__":`

Un file Python si può usare in due modi:

1. **eseguirlo**: `python3 esercizi.py README.md`;
2. **importarlo** da un altro file, per usarne le funzioni. È quello che fanno i
   test del corso: caricano `esercizi.py` per chiamare le tue funzioni.

Nel secondo caso non vogliamo che lo script parta da solo. Python mette a
disposizione una variabile speciale, `__name__`, che vale `"__main__"` solo
quando il file è eseguito direttamente. Da qui la riga che chiude quasi tutti i
tuoi script:

```python
if __name__ == "__main__":
    main()
```

«Se mi hanno eseguito, lancia `main`; se mi hanno solo importato, non fare
niente.» In fondo a `esercizi.py` c'è la versione con il codice d'uscita:

```python
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

Si legge dall'interno verso l'esterno: prendi gli argomenti (`sys.argv[1:]`),
passali a `main`, e usa il numero che `main` restituisce come codice d'uscita.

## 7. Nel tuo codice

La guardia NFC del Castello,
[guardia_nfc.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_nfc.py),
è un intero script in 17 righe. Eccone la parte centrale:

```python
d = sys.argv[1] if len(sys.argv) > 1 else "."
...
if bad:
    print("::error::File non in forma Unicode NFC:")
    for f in bad:
        print("  -", f)
    sys.exit(1)
print(f"Guardia NFC superata in {d}/ ({len(files)} file XML/ODD)")
```

Adesso riconosci quasi tutto:

- la prima riga legge un argomento: «se ce n'è almeno uno, usa il primo,
  altrimenti usa `"."`», cioè la cartella corrente;
- se la lista `bad` contiene qualcosa, stampa gli errori e termina con codice 1:
  è la X rossa su GitHub;
- `::error::` all'inizio di un messaggio è un segnale per GitHub Actions, che
  lo mostra in rosso nella pagina dell'esecuzione;
- altrimenti stampa un messaggio di successo e termina normalmente, con 0.

## 8. Gli esercizi di oggi

Sezione `G3` di `esercizi.py`. Oggi scrivi uno script vero: conta le righe dei
file che gli passi.

### Esercizio 1 · `conta_righe`

Riceve un percorso e restituisce il numero di righe del file. Usa la ricetta
del paragrafo 3: leggi il testo, spezzalo in righe, contale con `len`.

<details>
<summary>Suggerimento</summary>

```python
    testo = Path(percorso).read_text(encoding="utf-8")
    return len(testo.splitlines())
```
</details>

### Esercizio 2 · `main`

È il cuore dello script. Riceve la lista degli argomenti e deve:

1. se la lista è vuota, scrivere `uso: esercizi.py FILE...` su **stderr** e
   restituire `2`;
2. altrimenti, per ogni nome di file:
   - se il file **non esiste**, scrivere `manca: ` seguito dal nome su stderr, e
     ricordarsi che alla fine si dovrà restituire `1`;
   - se esiste, stampare su stdout il numero di righe, la parola `righe`, due
     spazi e il nome. Per esempio `12 righe  README.md`;
3. alla fine restituire `0` se tutti i file esistevano, `1` se ne mancava qualcuno.

Lo scheletro, da copiare al posto del segnaposto e completare:

```python
    if len(argv) == 0:
        print(___, file=sys.stderr)
        return ___
    esito = 0
    for nome in argv:
        if not Path(nome).exists():
            print(___, file=sys.stderr)
            esito = ___
        else:
            print(str(conta_righe(nome)) + " righe  " + nome)
    return esito
```

`not` rovescia un valore di verità: `not True` è `False`. Quindi
`if not Path(nome).exists():` vuol dire «se il file non esiste».

La variabile `esito` parte da 0 e diventa 1 appena un file manca. Il ciclo però
continua con gli altri file: lo script segnala **tutti** i problemi, non solo il
primo. È lo stesso principio delle tue guardie.

<details>
<summary>Suggerimento</summary>

I quattro buchi sono: `"uso: esercizi.py FILE..."`, `2`, `"manca: " + nome`, `1`.
</details>

### Provalo come lo proverebbe GitHub

Quando i test passano, lancia il tuo script a mano dalla cartella del corso:

```bash
python3 moduli/00-ambiente/esercizi.py README.md DIARIO.md
```

```bash
python3 moduli/00-ambiente/esercizi.py README.md inesistente.xml
```

```bash
python3 moduli/00-ambiente/esercizi.py
```

Dopo ciascuno, guarda il codice d'uscita con `echo $?` (Mac) o
`echo $LASTEXITCODE` (Windows): devi ottenere 0, 1 e 2.

I test di oggi fanno esattamente questo: lanciano il file come un programma
separato e controllano che cosa scrive e con quale codice esce.

```bash
pytest moduli/00-ambiente -k g3
```

## 9. Verifica e diario

1. Lanci `python3 guardia.py a.xml b.xml`. Che cosa contiene `sys.argv[1:]`?
2. Perché è importante mettere `encoding="utf-8"` quando si legge un file?
3. Come fa GitHub Actions a decidere se una guardia è passata?
4. A che cosa serve `if __name__ == "__main__":`?

<details>
<summary>Risposte</summary>

1. `['a.xml', 'b.xml']`.
2. Perché senza, su alcuni sistemi (Windows soprattutto), i caratteri accentati vengono letti in modo sbagliato.
3. Dal codice d'uscita: 0 è riuscita, qualsiasi altro numero è fallita.
4. A eseguire `main` solo quando il file è lanciato direttamente, e non quando viene importato da un altro file (per esempio dai test).
</details>

Scrivi la tua riga nel diario, alla voce «Settimana 1 · G3».
