# Il tuo sito di fotografie

## Cosa c'è nella cartella

| File | A cosa serve |
|---|---|
| `index.html` | Il sito. Non serve toccarlo. |
| `foto/` | Le tue foto. |
| `foto/mini/` | Le miniature per la griglia, create da `aggiorna.py`. Se mancano, il sito usa le foto originali. |
| `foto.txt` | L'elenco delle foto, una riga per foto. |
| `info.txt` | Il tuo nome, la tua email e il testo della pagina "info". |
| `aggiorna.py` | Il programma che compila `foto.txt` e crea le miniature. |
| `.github/workflows/aggiorna.yml` | Fa girare `aggiorna.py` da solo su GitHub. |

Le foto e i testi di adesso sono esempi: sostituiscili con i tuoi.

---

## Come si scrive `foto.txt`

Una riga per foto, con i campi separati da `|`:

```
file | titolo | luogo | data | tag, tag | didascalia
```

Per esempio:

```
nebbia.jpg | Nebbia sul Po | Boretto | 2026-11-14 | acqua, inverno | La nebbia arriva verso le quattro.
```

- La data va scritta come `AAAA-MM-GG`.
- Luogo, tag e didascalia si possono lasciare vuoti, ma i `|` vanno lasciati.
- I tag nella colonna laterale si creano da soli: basta usarli in una riga.
- Le righe che iniziano con `#` sono note per te e il sito le ignora.
- L'ordine delle righe non conta, perché il sito mescola le foto a ogni visita.

## Come si scrive `info.txt`

In cima ci sono `nome:` ed `email:`, poi una riga vuota e il testo della pagina "info". I paragrafi si separano con una riga vuota. Un blocco di righe come `Macchina: Fujifilm X100V` diventa un piccolo elenco, e i link che iniziano con `https://` diventano cliccabili.

---

## Pubblicare il sito: due strade

### Strada A: GitHub Pages, gratis, con aggiornamento automatico (consigliata)

**Una volta sola:**

1. Crea un account su github.com.
2. Crea un nuovo repository pubblico, per esempio `foto`.
3. Clicca **Add file → Upload files** e trascina **tutto il contenuto** di questa cartella. Se il browser non carica la cartella nascosta `.github`, crea il file a mano: **Add file → Create new file**, come nome scrivi `.github/workflows/aggiorna.yml` e incolla il contenuto del file.
4. Vai in **Settings → Pages**. Sotto *Branch* scegli `main` e la cartella `/ (root)`, poi clicca **Save**.
5. Dopo un minuto il sito è online a un indirizzo come `https://tuonome.github.io/foto/`.

**Per aggiungere foto:**

1. Rinomina la foto così: `titolo-della-foto_tag1_tag2.jpg`
   Per esempio `nebbia-sul-po_acqua_inverno.jpg` diventa titolo *Nebbia sul po*, con tag *acqua* e *inverno*.
2. Apri la cartella `foto` del repository e caricala con **Add file → Upload files**.
3. Entro un paio di minuti GitHub aggiunge la riga in `foto.txt`, con la data presa dalla foto, e crea la miniatura.
4. Se vuoi aggiungere il luogo o la didascalia, o mettere gli accenti nel titolo e nei tag (`citta` diventa `città`), apri `foto.txt` su GitHub, clicca la matita, correggi la riga e salva. Le righe che correggi a mano non vengono più toccate.

Per togliere una foto basta cancellarla dalla cartella `foto`: la riga in `foto.txt` sparisce da sola.

Puoi anche collegare un tuo dominio (per esempio `martarinaldi.it`) in **Settings → Pages → Custom domain**.

### Strada B: Netlify, gratis, trascinando la cartella

1. Crea un account su netlify.com.
2. Vai su **Sites → Add new site → Deploy manually** e trascina questa cartella.

Per aggiungere foto:

1. Metti le foto nella cartella `foto/`.
2. Aggiungi una riga per foto in `foto.txt`. Se preferisci, lancia prima `python3 aggiorna.py`, che scrive le righe al posto tuo (vedi sotto).
3. Su Netlify apri il sito, vai su **Deploys** e trascina di nuovo la cartella intera.

---

## Esportare da Lightroom con i tag

`aggiorna.py` legge direttamente dentro i JPG le informazioni che Lightroom ci scrive. Così non serve mettere i tag nel nome del file:

| In Lightroom | Sul sito |
|---|---|
| Parole chiave | tag |
| Titolo | titolo |
| Didascalia | didascalia |
| Località e Città (pannello Metadati, IPTC) | luogo |
| Data di scatto | data |

Nella finestra **Esporta** controlla queste impostazioni:

- **Denominazione file:** va bene il nome che preferisci. Il titolo arriva comunque dai metadati.
- **Dimensionamento immagine:** "Ridimensiona", lato lungo 2000–2500 pixel.
- **Impostazioni file:** JPEG, qualità 80–85.
- **Metadati:** "Includi: Tutti i metadati", oppure "Tutti eccetto le informazioni sulla fotocamera e su Camera Raw".
  - Togli la spunta da **"Rimuovi informazioni sulla località"** se vuoi il luogo sul sito.
  - Togli la spunta da **"Scrivi parole chiave come gerarchia Lightroom"**.

Salva queste impostazioni come **predefinito di esportazione**, così ogni volta ti basta un clic.

Una parola chiave che non vuoi sul sito, per esempio il nome di una persona, si esclude in Lightroom: fai doppio clic sulla parola chiave e togli la spunta da **"Includi in esportazione"**.

Se una foto non ha parole chiave, `aggiorna.py` usa i tag scritti nel nome del file, come prima.

Le righe già presenti in `foto.txt` non vengono mai riscritte. Se cambi le parole chiave in Lightroom e riesporti una foto, cancella la sua riga da `foto.txt`: alla prossima esecuzione viene ricreata con i dati nuovi.

## Lanciare `aggiorna.py` sul tuo computer

Serve solo per la strada B, o se vuoi vedere le modifiche prima di caricarle.

1. Installa Python da python.org. Sul Mac di solito c'è già.
2. Solo la prima volta, installa Pillow per le miniature: `pip install pillow`
3. Apri il Terminale nella cartella del sito e lancia:

```
python3 aggiorna.py
```

## Vedere il sito sul computer prima di pubblicarlo

Se apri `index.html` con un doppio clic, il browser blocca la lettura di `foto.txt`. Per vedere il sito, apri il Terminale nella cartella e lancia:

```
python3 -m http.server
```

Poi apri http://localhost:8000 nel browser.

## Consigli sulle foto

Esporta le foto a circa 2000–2500 pixel sul lato lungo, in JPG di qualità 80–85. Così si vedono bene a schermo intero e il sito resta veloce anche con molte foto.
