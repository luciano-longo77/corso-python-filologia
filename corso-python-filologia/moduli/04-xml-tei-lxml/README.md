# Settimana 5 · XML/TEI con lxml (il modulo centrale)

**Obiettivo:** a fine settimana capisco ogni riga delle mie guardie TEI e so
scriverne una nuova: navigare l'albero, gestire i namespace, leggere e
modificare testo e attributi, risolvere i puntatori, validare con RelaxNG e
Schematron.

> Esercizi e test di questo modulo si preparano la settimana prima di cominciarlo.
> Lavoreranno su piccoli file TEI di prova (pochi `<seg>`, un `<subst>`, un `<app>`),
> ricavati dai miei.

## G1 · L'albero e i namespace

**Lettura.** `etree.parse`, `getroot`, `.tag`, `.attrib`, `.get`, `.set`.
Perché il tag di un elemento TEI è `{http://www.tei-c.org/ns/1.0}seg` (notazione
di Clark) e perché `xml:id` si scrive `{http://www.w3.org/XML/1998/namespace}id`.
Le funzioni di comodo `T()`, `q()`, `ln()` che ho riscritto in 22 file:
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py) (righe 32–34),
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py) (righe 25–28).

**Esercizi.** Dato un TEI di prova: contare i `<seg>`, elencare gli `xml:id`,
leggere `@ana` di ciascun `<seg>`.

## G2 · Cercare: `iter`, `findall`, XPath

**Lettura.** `root.iter(tag)`, `findall` con il dizionario dei namespace,
`xpath("//tei:seg[@ana]", namespaces=NS)`; quando usare quale. I commenti e le
istruzioni di elaborazione compaiono in `iter()`: da qui il controllo
`isinstance(e.tag, str)` in `local_iter` di
[impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py) (riga 50).

**Esercizi.** Tutti i `<seg>` con un certo token in `@ana`; tutte le letture
`<rdg>` di un testimone; il `<seg>` contenitore di un elemento (`seg_of`).

## G3 · `.text` e `.tail`: il punto in cui lxml è diverso da tutto il resto

**Lettura.** In lxml il testo che segue un elemento appartiene all'elemento
(`.tail`), non al genitore. Disegnare su carta l'albero di
`D<subst><del>e</del><add>i</add></subst>venne`. `itertext()` per il testo di
lettura. È esattamente il ragionamento di
[whitespace_guard.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/.github/workflows/scripts/whitespace_guard.py).

**Esercizi.** Ricostruire il testo di lettura di un `<seg>` scegliendo `<add>` e
scartando `<del>`; ritrovare la corruzione «d e i venne» in un file rovinato apposta.

## G4 · Modificare e serializzare

**Lettura.** `getparent().remove()`, `del el.attrib[...]`, `etree.SubElement`,
`etree.tostring(..., encoding="unicode")`, `xml_declaration`, conservare i
`.tail` quando si rimuove un elemento (errore classico). Le correzioni F1–F5 di
[migrate.py](https://github.com/luciano-longo77/bertolucci-scartafacci-TEI-edition/blob/main/build/migrate.py).

**Esercizi.** Togliere gli `@facs`; normalizzare `@wit`; rimuovere un `<pb>`
senza perdere il testo che lo segue.

## G5 · Puntatori e validazione

**Lettura.** Risolvere `@target`, `@corresp`, `@wit` verso gli `xml:id` esistenti
([guardia_puntatori.py](https://github.com/luciano-longo77/castello-dell-anima-edizione/blob/main/.github/workflows/guardia_puntatori.py));
`etree.RelaxNG` e `lxml.isoschematron.Schematron`
([impact_index.py](https://github.com/luciano-longo77/castello-anima-TEI-IA/blob/main/tools/impact_index.py), righe 108–121); `error_log`.

**Mini-progetto.** Scrivere da zero una guardia nuova, per esempio «ogni
`<rdg>` ha un `@wit` che punta a un `<witness>` dichiarato», con i test su un
file buono e uno rotto.
