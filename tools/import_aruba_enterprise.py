"""Converte il listino Aruba Enterprise nel file di riferimento collectors/aruba_enterprise_listino.json letto da collectors/aruba_enterprise.py.

Accetta il PDF scaricato da https://enterprise.aruba.it/listino-prezzi (consigliato: le tabelle si leggono per colonne, con descrizioni complete)
oppure la pagina salvata dal browser come HTML o testo. Serve quando il sito non fornisce il documento ai server di GitHub (avviso in
docs/data/status.json): una volta al mese si scarica il listino e si lancia

    pip install requests pdfplumber
    python tools/import_aruba_enterprise.py ARB-11861-1_Cloud_Listino.pdf

Poi si carica il JSON aggiornato nel repo: il collector userà prezzi e versione di quel file."""
import json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "collectors"))
import aruba_enterprise as ae

OUT = pathlib.Path(__file__).resolve().parent.parent / "collectors" / "aruba_enterprise_listino.json"


def _clean(c):
    return re.sub(r"\s+", " ", c or "").strip()


def from_pdf(path):
    import pdfplumber
    ver = valid = None
    rows = {}
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            txt = page.extract_text() or ""
            m = re.search(r"v\.\s*(ARB-\d+-\d+)\s+Valido dal\s+([0-9/]+)", txt)
            if m and not ver:
                ver, valid = m.group(1), m.group(2)
            for tb in page.extract_tables():
                for r in tb:
                    r = [_clean(c) for c in r]
                    if len(r) < 10 or not re.match(r"^[A-Z][a-z]{2}-\d{4}$", r[1]):
                        continue
                    toks = [c for c in r[4:11] if c]                        # NA oppure importo: ora, mese, 1 anno, 3 anni
                    if len(toks) < 4:
                        continue
                    acn = [c for c in r[9:] if c][-2:]
                    rows[r[1]] = {"c": r[0], "d": r[2], "u": r[3], "p": [ae._num(t) for t in toks[:4]],
                                  "a": " ".join(acn) if len(acn) == 2 else None}
    return ver, valid, rows


def main(path):
    p = pathlib.Path(path)
    if p.suffix.lower() == ".pdf":
        ver, valid, rows = from_pdf(path)
    else:
        ver, valid, rows = ae.parse_listino_full(p.read_text(encoding="utf-8", errors="ignore"))
    if not rows or not ver:
        raise SystemExit(f"nessuna versione o riga di prezzo riconosciuta in {path}: il file è completo?")
    OUT.write_text(json.dumps({"version": ver, "valid": valid, "source": p.name, "rows": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{OUT.name}: versione {ver} valida dal {valid}, {len(rows)} codici servizio con prezzo")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
