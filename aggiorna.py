#!/usr/bin/env python3
"""
aggiorna.py: tiene aggiornato foto.txt e le miniature.

Cosa fa:
  1. guarda le immagini nella cartella foto/
  2. per ogni foto nuova aggiunge una riga a foto.txt, prendendo
       - titolo e parole chiave scritti da Lightroom dentro il file
         (metadati XMP), se ci sono
       - la data dai dati della foto (EXIF), o dalla data del file
  2b. rinomina in minuscolo i file con lettere maiuscole (IMG_01.JPG -> img_01.jpg)
  3. toglie da foto.txt le righe di foto che non esistono più
  4. crea le miniature per la griglia in foto/mini/ (serve Pillow)

Le righe che hai già scritto o corretto a mano non vengono mai toccate.

Uso:  python3 aggiorna.py
"""
import os, re, sys, datetime
import xml.etree.ElementTree as ET

QUI = os.path.dirname(os.path.abspath(__file__))
CARTELLA = os.path.join(QUI, "foto")
MINI = os.path.join(CARTELLA, "mini")
ELENCO = os.path.join(QUI, "foto.txt")
ESTENSIONI = (".jpg", ".jpeg", ".png", ".webp")
LATO_MINI = 900  # pixel del lato corto delle miniature

try:
    from PIL import Image, ImageOps
except ImportError:
    Image = None


def leggi_elenco():
    """Restituisce (righe di commento iniziali, {file: riga})."""
    intestazione, righe = [], {}
    if not os.path.exists(ELENCO):
        return intestazione, righe
    with open(ELENCO, encoding="utf-8") as f:
        for riga in f.read().splitlines():
            if not righe and (riga.startswith("#") or not riga.strip()):
                intestazione.append(riga)
                continue
            if not riga.strip() or riga.startswith("#"):
                continue
            nome = riga.split("|")[0].strip()
            righe[nome] = riga
    return intestazione, righe


def data_foto(percorso):
    if Image:
        try:
            with Image.open(percorso) as im:
                exif = im.getexif()
                valore = exif.get_ifd(0x8769).get(36867) or exif.get(306)
                if valore:
                    return valore[:10].replace(":", "-")
        except Exception:
            pass
    return datetime.date.fromtimestamp(os.path.getmtime(percorso)).isoformat()


NS = {
    "rdf": "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "dc": "http://purl.org/dc/elements/1.1/",
    "photoshop": "http://ns.adobe.com/photoshop/1.0/",
    "Iptc4xmpCore": "http://iptc.org/std/Iptc4xmpCore/1.0/xmlns/",
    "xmp": "http://ns.adobe.com/xap/1.0/",
}


def metadati(percorso):
    """Legge titolo, didascalia, luogo, data e parole chiave scritti da Lightroom nel file."""
    try:
        with open(percorso, "rb") as f:
            dati = f.read()
        a = dati.find(b"<x:xmpmeta")
        b = dati.find(b"</x:xmpmeta>", a)
        if a < 0 or b < 0:
            return {}
        radice = ET.fromstring(dati[a:b + len(b"</x:xmpmeta>")].decode("utf-8", "replace"))
    except Exception:
        return {}

    def campo(nome):
        prefisso, locale = nome.split(":")
        chiave = "{%s}%s" % (NS[prefisso], locale)
        for d in radice.iter("{%s}Description" % NS["rdf"]):
            if d.get(chiave):
                return d.get(chiave).strip()
            el = d.find(nome, NS)
            if el is not None:
                li = el.find(".//rdf:li", NS)
                testo = (li.text if li is not None else el.text) or ""
                if testo.strip():
                    return testo.strip()
        return ""

    tag = []
    for el in radice.iter("{%s}subject" % NS["dc"]):
        tag += [li.text.strip().lower() for li in el.iter("{%s}li" % NS["rdf"]) if li.text and li.text.strip()]
    data = campo("photoshop:DateCreated") or campo("xmp:CreateDate")
    luogo = (campo("Iptc4xmpCore:Location") or campo("photoshop:City")
             or campo("photoshop:State") or campo("photoshop:Country"))
    if campo("Iptc4xmpCore:Location") and campo("photoshop:City"):
        luogo = campo("Iptc4xmpCore:Location") + ", " + campo("photoshop:City")
    return {"titolo": campo("dc:title"), "didascalia": campo("dc:description"),
            "luogo": luogo, "data": data[:10] if re.match(r"\d{4}-\d{2}-\d{2}", data) else "",
            "tag": list(dict.fromkeys(tag))}


def pulisci(testo):
    return " ".join(str(testo).replace("|", "/").split())


def miniatura(nome_file):
    if not Image:
        return False
    sorgente = os.path.join(CARTELLA, nome_file)
    destinazione = os.path.join(MINI, os.path.splitext(nome_file)[0] + ".jpg")
    if os.path.exists(destinazione) and os.path.getmtime(destinazione) >= os.path.getmtime(sorgente):
        return False
    os.makedirs(MINI, exist_ok=True)
    with Image.open(sorgente) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        lato = min(im.size)
        if lato > LATO_MINI:
            k = LATO_MINI / lato
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        im.save(destinazione, "JPEG", quality=82, optimize=True, progressive=True)
    return True


def data_di(riga):
    campi = [c.strip() for c in riga.split("|")]
    return campi[3] if len(campi) > 3 else ""


def main():
    if not os.path.isdir(CARTELLA):
        sys.exit("Non trovo la cartella foto/ accanto a questo file.")
    intestazione, righe = leggi_elenco()

    # niente maiuscole nei nomi dei file
    rinominati = []
    for f in os.listdir(CARTELLA):
        if f.lower().endswith(ESTENSIONI) and f != f.lower():
            nuovo = f.lower()
            if os.path.exists(os.path.join(CARTELLA, nuovo)):
                print(f"Non rinomino {f}: esiste già {nuovo}")
                continue
            os.rename(os.path.join(CARTELLA, f), os.path.join(CARTELLA, nuovo))
            if f in righe:
                righe[nuovo] = nuovo + righe.pop(f)[len(f):]
            rinominati.append(f"{f} -> {nuovo}")

    file_foto = sorted(f for f in os.listdir(CARTELLA)
                       if f.lower().endswith(ESTENSIONI) and not f.startswith("."))

    nuove = [f for f in file_foto if f not in righe]
    sparite = [f for f in righe if f not in file_foto]
    for f in nuove:
        percorso = os.path.join(CARTELLA, f)
        # il nome del file non conta: titolo e tag arrivano solo da Lightroom
        m = metadati(percorso)
        titolo = m.get("titolo", "")
        tag = m.get("tag", [])
        data = m.get("data") or data_foto(percorso)
        tag = [pulisci(t).replace(",", " ") for t in tag]
        # luogo e didascalia restano vuoti: se servono si scrivono a mano in foto.txt
        righe[f] = f"{f} | {pulisci(titolo)} |  | {data} | {', '.join(tag)} | "
    for f in sparite:
        del righe[f]

    if not intestazione:
        intestazione = [
            "# Una riga per foto:",
            "# file | titolo | luogo | data (AAAA-MM-GG) | tag, separati da virgola | didascalia",
            "# Luogo, tag e didascalia si possono lasciare vuoti.",
            "",
        ]
    ordinate = sorted(righe.values(), key=data_di, reverse=True)
    with open(ELENCO, "w", encoding="utf-8") as f:
        f.write("\n".join(intestazione + ordinate) + "\n")

    fatte = sum(miniatura(f) for f in file_foto)
    if os.path.isdir(MINI):
        attese = {os.path.splitext(f)[0] + ".jpg" for f in file_foto}
        for m in os.listdir(MINI):
            if m not in attese:
                os.remove(os.path.join(MINI, m))

    print(f"Foto in cartella: {len(file_foto)}")
    if rinominati:
        print("Rinominati in minuscolo: " + ", ".join(rinominati))
    print(f"Aggiunte a foto.txt: {len(nuove)}" + (" (" + ", ".join(nuove) + ")" if nuove else ""))
    print(f"Tolte da foto.txt: {len(sparite)}" + (" (" + ", ".join(sparite) + ")" if sparite else ""))
    if Image:
        print(f"Miniature create o aggiornate: {fatte}")
    else:
        print("Miniature saltate: installa Pillow con  pip install pillow  (il sito funziona lo stesso).")


if __name__ == "__main__":
    main()
