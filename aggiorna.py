#!/usr/bin/env python3
"""
aggiorna.py: tiene aggiornato foto.txt e le miniature.

Cosa fa:
  1. guarda le immagini nella cartella foto/
  2. per ogni foto nuova aggiunge una riga a foto.txt, prendendo
       - titolo e tag dal nome del file:  titolo-della-foto_tag1_tag2.jpg
       - la data dai dati della foto (EXIF), o dalla data del file
  3. toglie da foto.txt le righe di foto che non esistono più
  4. crea le miniature per la griglia in foto/mini/ (serve Pillow)

Le righe che hai già scritto o corretto a mano non vengono mai toccate.

Uso:  python3 aggiorna.py
"""
import os, re, sys, datetime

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


def da_nome(nome_file):
    base = os.path.splitext(nome_file)[0]
    parti = [p for p in base.split("_") if p]
    titolo = parti[0].replace("-", " ").strip() if parti else base
    titolo = titolo[:1].upper() + titolo[1:]
    tag = [p.replace("-", " ").lower() for p in parti[1:]]
    return titolo, tag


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
    file_foto = sorted(f for f in os.listdir(CARTELLA)
                       if f.lower().endswith(ESTENSIONI) and not f.startswith("."))
    intestazione, righe = leggi_elenco()

    nuove = [f for f in file_foto if f not in righe]
    sparite = [f for f in righe if f not in file_foto]
    for f in nuove:
        titolo, tag = da_nome(f)
        righe[f] = f"{f} | {titolo} |  | {data_foto(os.path.join(CARTELLA, f))} | {', '.join(tag)} | "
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
    print(f"Aggiunte a foto.txt: {len(nuove)}" + (" (" + ", ".join(nuove) + ")" if nuove else ""))
    print(f"Tolte da foto.txt: {len(sparite)}" + (" (" + ", ".join(sparite) + ")" if sparite else ""))
    if Image:
        print(f"Miniature create o aggiornate: {fatte}")
    else:
        print("Miniature saltate: installa Pillow con  pip install pillow  (il sito funziona lo stesso).")


if __name__ == "__main__":
    main()
