"""WIIT: listino OpenStack DE-WEST-01 (valido da agosto 2025), fornito dall'utente: non è un listino pubblico. IVA esclusa.
I dati stanno in collectors/wiit_listino.json, generato da tools/import_wiit.py dal file Excel di WIIT. Prezzi mensili Pay-as-you-go (su 730 ore),
Reserved Instances a 12 e 36 mesi (impegno 1 e 3 anni), storage, rete, Kubernetes e flavor GPU (nel listino "Soon", non ancora disponibili).
Il disco root delle VM NON è compreso: si paga a parte come block storage. Zone: AZ1-AZ3 (disponibilità standard, SLA 99,5%) e Stretched Zone SZ1
(distribuita su tre AZ, SLA 99,7%, prezzi più alti). Rapporto RAM/vCPU atteso per famiglia (s1 = 2, d1 = 8, m1 = 4): se il listino riporta un valore
diverso si corregge e si segnala (nel listino agosto 2025 m1.medium della zona standard ha 26 GB invece di 16: probabile refuso)."""
import json
import pathlib
import re
from common import vm

DATA = pathlib.Path(__file__).with_name("wiit_listino.json")
PROVIDER = "WIIT"
URL = "https://www.wiit.cloud/"
REGION = {"AZ": "DE-WEST-01 (AZ1-AZ3)", "SZ": "DE-WEST-01 (Stretched Zone SZ1)", None: "DE-WEST-01"}
RATIO = {"s1": 2, "d1": 8, "m1": 4}
HOURS = 730
WARNINGS = []


def collect():
    WARNINGS.clear()
    d = json.loads(DATA.read_text(encoding="utf-8"))
    valid = d.get("valid_from") or "n.d."
    base = f"listino OpenStack DE-WEST-01 da {valid}; IVA esclusa"
    out = []
    for f in d["compute"]:
        zone, name, v, ram = f.get("zone"), f["name"], f["vcores"], f["ram"]
        gpu = f.get("gpu") if f.get("gpu") not in (None, "N/A") else None
        sla = "SLA 99,7%" if zone == "SZ" else "SLA 99,5%"
        terms = (("On-demand", f["payg"], "pay-as-you-go, fatturazione oraria"),
                 ("Impegno 1 anno", f["r12"], "Reserved Instance 12 mesi: si prenota via Sales, rinnovo automatico di 12 mesi se non si disdice 6 settimane prima"),
                 ("Impegno 3 anni", f["r36"], "Reserved Instance 36 mesi: si prenota via Sales, rinnovo automatico di 36 mesi se non si disdice 6 settimane prima"))
        if gpu:
            m = re.match(r"(\d+)x\s+(.+)", gpu)
            n, model = int(m.group(1)), "NVIDIA " + m.group(2)
            for term, monthly, how in terms:
                if monthly:
                    out.append(dict(provider=PROVIDER, region=REGION[zone], kind="gpu", sku=f"{model} ({name})", unit="EUR/ora", price=round(monthly / HOURS / n, 4), term=term,
                                    source=URL, note=f"flavor {name}: {n} GPU, {v} vCPU, {ram} GB RAM, {monthly:,.0f} EUR/mese per il flavor; {how}; nel listino è 'Soon' (non ancora disponibile); {base}"))
            continue
        fam = name.split(".")[0]
        fix = ""
        if fam in RATIO and ram != RATIO[fam] * v:
            fix = f"; RAM nel listino {ram} GB, corretta a {RATIO[fam] * v} GB (rapporto {RATIO[fam]}:1 della famiglia, probabile refuso)"
            WARNINGS.append(f"{name} ({zone}): RAM {ram} GB corretta a {RATIO[fam] * v} GB")
            ram = RATIO[fam] * v
        for term, monthly, how in terms:
            if monthly:
                out.append(vm(PROVIDER, REGION[zone], name, v, ram, monthly / HOURS, monthly=monthly, source=URL, term=term,
                              note=f"{how}; disco root escluso (block storage a parte); {sla}; {base}{fix}"))
    for s in d["storage"]:
        n = s["name"].replace(" per GB", "")
        kind_label = {"Block Storage Standard IOPS": "Block Storage Standard IOPS (block)", "Block Storage High IOPS": "Block Storage High IOPS (block)",
                      "Object Storage": "Object Storage (object)", "Custom Images (Glance)": "Custom Images Glance"}.get(n, n)
        out.append(dict(provider=PROVIDER, region=REGION[s["zone"]], kind="storage", sku=kind_label, unit="EUR/GB/mese", price=s["price"], term="On-demand",
                        source=URL, note=f"{base}" + ("; nel listino compare sotto Storage (SZ1)" if n == "Object Storage" else "")))
    for s in d["services"]:
        n, price, grp = s["name"], s["price"], s.get("group") or ""
        if grp.startswith("Kubernetes"):
            out.append(dict(provider=PROVIDER, region=REGION[None], kind="k8s", sku="Kubernetes Cluster (gestione)", unit="EUR/mese", price=price, term="On-demand", source=URL,
                            note=f"per cluster; i nodi worker si pagano a parte come VM; {base}"))
        elif n == "Internet bandwidth":
            per_tb = price / (HOURS * 3600 * 1e6 / 8 / 1e12)
            out.append(dict(provider=PROVIDER, region=REGION[None], kind="rete", sku="Internet bandwidth (per Mbit/s medio)", unit="EUR/mese per Mbit/s", price=price, term="On-demand",
                            source=URL, note=f"per Mbit/s di banda media; equivale a circa {per_tb:.1f} EUR/TB se la banda è usata al 100%; {base}"))
        elif n.startswith("LB amphora"):
            out.append(dict(provider=PROVIDER, region=REGION[None], kind="rete", sku=f"Load Balancer {n[3:]} (Octavia)", unit="EUR/mese", price=price, term="On-demand", source=URL,
                            note=f"{s['vcores']} vCPU / {s['ram']} GB; {base}"))
        else:
            label = {"Public IPs": "Public IP (per IP allocato)"}.get(n, n)
            out.append(dict(provider=PROVIDER, region=REGION[None], kind="rete", sku=label, unit="EUR/mese", price=price, term="On-demand", source=URL,
                            note=f"{s.get('unit') or ''}; {base}".lstrip("; ")))
    return out
