"""Converte il listino OpenStack di WIIT (file Excel "OpenStack Pricing DE-West") in collectors/wiit_listino.json, che legge collectors/wiit.py.

Uso:   pip install openpyxl
       python tools/import_wiit.py "OpenStack_Pricing_DE-West_-_2025-08_-_English.xlsx"
Quando WIIT invia un listino aggiornato basta rilanciarlo con il nuovo file e caricare il JSON nel repo.
Il foglio è letto per sezioni (zona di disponibilità standard o Stretched Zone, famiglia di flavor, storage, servizi aggiuntivi)."""
import datetime, json, pathlib, re, sys
import openpyxl

OUT = pathlib.Path(__file__).resolve().parent.parent / "collectors" / "wiit_listino.json"


def clean(v):
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return v
    t = re.sub(r"\s+", " ", str(v)).strip()
    return t or None


def num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def main(path):
    ws = openpyxl.load_workbook(path, data_only=True).worksheets[0]
    out = {"file": pathlib.Path(path).name, "imported": datetime.date.today().isoformat(), "title": None, "valid_from": None,
           "compute": [], "storage": [], "services": [], "notes": []}
    area, zone, group = None, None, None
    for r in ws.iter_rows(values_only=True):
        c = [clean(x) for x in r[1:13]]
        a = c[0]
        if not a:
            continue
        if "Price List" in a and not out["title"]:
            out["title"] = a
        elif a.startswith("Valid from"):
            out["valid_from"] = a.split(":", 1)[1].strip()
        elif a.startswith("Standard Availability Zone"):
            area, zone = "compute", "AZ"
        elif a.startswith("Stretched Zone (Multi-AZ)"):
            area, zone = "compute", "SZ"
        elif a.startswith("Storage Services"):
            area = "storage"
        elif a.startswith("Additional services"):
            area, zone = "services", None
        elif a.startswith("Storage (AZ"):
            zone = "AZ"
        elif a.startswith("Storage (SZ"):
            zone = "SZ"
        elif a in ("Flavor Type", "Overview of all flavors and services"):
            continue
        elif area == "compute" and num(c[1]) and num(c[2]):
            out["compute"].append({"zone": zone, "group": group, "name": a.replace("✨", "").strip(), "vcores": c[1], "ram": c[2], "gpu": c[3],
                                   "payg": c[4], "r12": c[5], "r36": c[6]})
        elif area == "compute" and "Flavors" in a:
            group = a
        elif area == "storage" and num(c[3]):
            out["storage"].append({"zone": zone, "name": a, "price": c[3]})
        elif area == "services" and any(num(x) for x in c[1:4]):
            out["services"].append({"group": group, "name": a, "unit": c[1] if isinstance(c[1], str) else None,
                                    "vcores": c[1] if num(c[1]) else None, "ram": c[2] if num(c[2]) else None, "price": c[3]})
        elif len(a) > 60:
            out["notes"].append(a[:400])
        elif area == "services" and all(x is None for x in c[1:]):
            group = a
    OUT.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{OUT.name}: {out['title']} (valido da {out['valid_from']}): {len(out['compute'])} flavor, {len(out['storage'])} voci storage, {len(out['services'])} servizi")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
