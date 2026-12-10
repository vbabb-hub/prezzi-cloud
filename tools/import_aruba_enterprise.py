"""Converte la pagina del listino Aruba Enterprise (salvata come HTML dal browser, oppure copiata come testo) nel file di riferimento
collectors/aruba_enterprise_listino.json letto da collectors/aruba_enterprise.py.

Serve quando il sito non fornisce il documento ai server di GitHub (avviso in docs/data/status.json): una volta al mese si apre il listino
Enterprise di Aruba nel browser, lo si salva ("Salva pagina con nome", HTML completo) e si lancia

    pip install requests
    python tools/import_aruba_enterprise.py listino-aruba-enterprise.html

Poi si carica il JSON aggiornato nel repo: il collector userà prezzi e versione di quel file."""
import json, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "collectors"))
import aruba_enterprise as ae

OUT = pathlib.Path(__file__).resolve().parent.parent / "collectors" / "aruba_enterprise_listino.json"


def main(path):
    raw = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
    ver, valid, rows = ae.parse_listino_full(raw)
    if not rows or not ver:
        raise SystemExit(f"nessuna versione o riga di prezzo riconosciuta in {path}: la pagina è stata salvata per intero?")
    OUT.write_text(json.dumps({"version": ver, "valid": valid, "source": pathlib.Path(path).name, "rows": rows}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{OUT.name}: versione {ver} valida dal {valid}, {len(rows)} codici servizio con prezzo")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
