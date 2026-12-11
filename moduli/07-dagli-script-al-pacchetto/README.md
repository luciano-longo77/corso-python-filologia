# Settimana 8 · Dagli script al pacchetto

Le funzioni di comodo per i namespace TEI (`T`, `q`, `ln`, `XMLID`, `seg_of`...)
sono riscritte, con piccole differenze, in più di venti file dei tuoi
repository. Questa settimana le raccogli in un modulo solo, `tei_utils`, e
strada facendo capisci come è costruito `manink`, che è già organizzato come un
pacchetto vero.

**Alla fine della settimana saprai:**
- che cosa fa `import`, dove Python cerca i moduli e che cosa sono pacchetti e
  import relativi (`from . import inchiostri as INK`);
- fare un *refactoring* con metodo: inventario, confronto delle varianti,
  scelta di un comportamento unico, verifica che l'output non cambi;
- scrivere classi e `@dataclass`, ed evitare la trappola delle liste come
  valori predefiniti;
- leggere una configurazione da un file TOML e rifiutare i parametri sconosciuti,
  come fa `parametri.py` di manink;
- leggere un `pyproject.toml` e installare un tuo pacchetto con `pip install -e .`.

## Le lezioni

| Giorno | Lezione | Esercizi |
|---|---|---|
| 1 | [Moduli e import](giorno-1.md) | `nome_da_percorso`, `moduli_importati`, `classifica` |
| 2 | [Il refactoring delle funzioni di comodo TEI](giorno-2.md) | `q`, `ln`, `ana_tokens`, `seg_of` |
| 3 | [Classi e dataclass](giorno-3.md) | `Segnalazione`, `Registro`, `Configurazione.come_dict`, `assi_mancanti` |
| 4 | [Configurazione da TOML](giorno-4.md) | `leggi_toml`, `applica`, `carica` |
| 5 | [`pyproject.toml`, layout `src/` e il pacchetto `tei_utils`](giorno-5.md) | `pyproject`, `crea_pacchetto`, `controlla_segs`; mini-progetto |

Gli esercizi costruiscono, un giorno alla volta, i pezzi di una piccola guardia:
controlla che ogni `<seg>` abbia in `@ana` un valore per ciascun asse
richiesto. Venerdì la monti e un test verifica che dia esattamente lo stesso
output della sua versione «vecchio stile», [`dati/guardia_vecchia.py`](dati/guardia_vecchia.py).

## I file di prova

Nella cartella [`dati/`](dati/):

- `prova.xml`: un piccolo TEI con quattro `<seg>` (uno completo, uno senza
  l'asse `impact`, uno senza `@ana`, uno senza `xml:id`) e un commento XML;
- `guardia.toml`: una configurazione valida per la guardia;
- `guardia-sbagliata.toml`: la stessa con un errore di battitura in una chiave;
- `guardia_vecchia.py`: la guardia scritta con le sue copie di `T` e `seg_of`,
  come le tue. Non va modificata: è il riferimento del test di regressione.

## Come si lavora

1. Leggi la lezione del giorno **provando gli esempi** nell'interprete. Molti
   esempi vanno lanciati dalla cartella del modulo
   (`cd moduli/07-dagli-script-al-pacchetto`), perché leggono i file di `dati/`.
2. Scrivi gli esercizi in [`esercizi.py`](esercizi.py), al posto delle righe
   `raise NotImplementedError("tocca a te")`. Nei giorni 3–5 trovi anche
   classi già scritte (le dataclass della configurazione): leggile, non
   vanno cambiate.
3. Lancia i test del giorno, per esempio per il giorno 2:

   ```bash
   pytest moduli/07-dagli-script-al-pacchetto -k g2
   ```

4. I suggerimenti sono nascosti nella lezione: aprili solo se sei bloccato. Le
   soluzioni complete sono in [`soluzioni.py`](soluzioni.py), da guardare dopo
   aver finito o dopo 20 minuti bloccato.
5. Scrivi una riga in [`DIARIO.md`](../../DIARIO.md).

> **Perché le funzioni di `tei_utils` stanno in `esercizi.py`?** Perché i test
> del corso caricano quel file. Il giorno 2 spiega come diventano un modulo
> `tei_utils.py`, e il mini-progetto del giorno 5 ne fa un pacchetto
> installabile, fuori dal corso.

Il mini-progetto del giorno 5 usa `pip install -e .`, che la prima volta
scarica `setuptools` da internet: serve una connessione.
