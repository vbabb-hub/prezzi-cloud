"""Colocation e housing (altri provider oltre al PSN, che sta in psn.py): listini pubblici letti a dicembre 2026, IVA esclusa.
- Seeweb: pagina ufficiale (Rack Colocation e Shelf Colocation, Milano e Frosinone). Controllo online dei prezzi principali a ogni run.
- Hetzner: matrice ufficiale della colocation (Norimberga, Falkenstein, Helsinki). ATTENZIONE: Hetzner dichiara di non poter offrire per ora nuovo
  spazio colocation: i prezzi restano nel listino ma l'ordine potrebbe non essere possibile. La pagina è dinamica, nessun controllo automatico.
- Aruba: prezzi del servizio Colocation da un aggregatore (whtop.com, ottobre 2025 / gennaio 2026), NON dalla pagina ufficiale: fonte secondaria da verificare.
Per confrontare l'energia tra provider ci sono anche voci "EUR/kW/mese" derivate (carico continuo, 730 ore al mese): sono segnate come derivate."""
from common import check_page

SEEWEB = "https://www.seeweb.it/en/products/housing-colocation/rack-colocation"
SEEWEB_SHELF = "https://www.seeweb.it/en/products/housing-colocation/shelf-colocation"
HETZNER = "https://www.hetzner.com/colocation/matrix"
ARUBA = "https://www.whtop.com/it/plans/aruba.it/138686"
WARNINGS = []


def _r(provider, region, sku, unit, price, source, note, term="On-demand"):
    return dict(provider=provider, region=region, kind="colocation", sku=sku, unit=unit, price=price, term=term, source=source, note=note)


def collect():
    WARNINGS.clear()
    out = []
    # ---- Seeweb (pagina ufficiale)
    sw = "Milano (via Caldera) e Frosinone"
    out += [
        _r("Seeweb", sw, "Rack 42U 2000 mm con serratura (solo spazio)", "EUR/mese", 148.50, SEEWEB,
           "rack 600x1000 mm, 42U, 2 linee elettriche 2x16A, pacchetto base 1.500 W; energia, banda e accesso autonomo a parte; contratto 12 mesi con fatturazione mensile", "Impegno 1 anno"),
        _r("Seeweb", sw, "Rack 42U: energia elettrica (opzione di default del configuratore)", "EUR/mese", 768.00, SEEWEB,
           "importo indicato dal configuratore per l'opzione di default (potenza non specificata nella pagina: 1.500 o 2.000 W); varia ogni trimestre: confermare con Seeweb", "Impegno 1 anno"),
        _r("Seeweb", sw, "Rack 42U: setup", "EUR una tantum", 240.00, SEEWEB, "costo di attivazione una tantum", "Impegno 1 anno"),
        _r("Seeweb", "Frosinone", "2U in rack condiviso (solo spazio)", "EUR/mese", 30.60, SEEWEB_SHELF, "adatto a un singolo apparato di rete; energia a parte"),
        _r("Seeweb", "Milano (via Caldera)", "2U in rack condiviso (solo spazio)", "EUR/mese", 53.60, SEEWEB_SHELF, "adatto a un singolo apparato di rete; energia a parte"),
        _r("Seeweb", sw, "2U in rack condiviso: energia 100 W", "EUR/mese per 100 W", 35.00, SEEWEB_SHELF, "importo indicativo (\"circa\") della pagina, varia ogni trimestre"),
        _r("Seeweb", sw, "Energia (derivata dalla quota 2U da 100 W)", "EUR/kW/mese", 350.00, SEEWEB_SHELF, "DERIVATA: circa 35 EUR per 100 W, quindi circa 350 EUR/kW al mese; varia ogni trimestre"),
        _r("Seeweb", sw, "Remote hands in orario d'ufficio", "EUR una tantum", 63.50, SEEWEB, "per intervento; gratuito (lun-ven 8:30-17:00) con Prestige Assurance"),
        _r("Seeweb", sw, "Remote hands fuori orario d'ufficio", "EUR una tantum", 103.00, SEEWEB, "per intervento"),
        _r("Seeweb", sw, "Interconnessione cloud 1 Gbps", "EUR/mese", 49.00, SEEWEB, "collegamento a risorse di più provider con bassa latenza"),
        _r("Seeweb", sw, "Interconnessione cloud 10 Gbps", "EUR/mese", 291.00, SEEWEB, "collegamento a risorse di più provider con bassa latenza"),
        _r("Seeweb", sw, "Interconnessione cloud 100 Gbps", "EUR/mese", 583.00, SEEWEB, "collegamento a risorse di più provider con bassa latenza"),
    ]
    w = check_page(SEEWEB, [148.5, 30.6, 53.6, 49.0, 291.0, 583.0])
    if w:
        WARNINGS.append(w)
    # ---- Hetzner (matrice ufficiale, IVA esclusa)
    hz = "DE (Norimberga, Falkenstein) e FI (Helsinki)"
    nota = "listino ufficiale, ma Hetzner dichiara di non poter offrire per ora nuovo spazio colocation: verificare la disponibilità"
    out += [
        _r("Hetzner", hz, "1/3 Rack (da)", "EUR/mese", 100.00, HETZNER, f"prezzo \"da\" della matrice; setup 199,00 EUR; energia a consumo; {nota}"),
        _r("Hetzner", hz, "Rack Basic 42U (1 Gbit/s, 10 TB di traffico)", "EUR/mese", 167.23, HETZNER, f"prezzo mensile massimo indicato dalla matrice; setup 167,23 EUR; 2 linee 2x16A (carico massimo 2x10A); {nota}"),
        _r("Hetzner", hz, "Rack Advanced (da)", "EUR/mese", 251.26, HETZNER, f"prezzo \"da\" della matrice; setup 499,00 EUR; corridoio freddo chiuso; {nota}"),
        _r("Hetzner", hz, "Setup 1/3 Rack", "EUR una tantum", 199.00, HETZNER, nota),
        _r("Hetzner", hz, "Setup Rack Basic", "EUR una tantum", 167.23, HETZNER, nota),
        _r("Hetzner", hz, "Setup Rack Advanced", "EUR una tantum", 499.00, HETZNER, nota),
        _r("Hetzner", "DE", "Energia a consumo", "EUR/kWh", 0.33, HETZNER, f"tariffa tedesca; {nota}"),
        _r("Hetzner", "FI", "Energia a consumo", "EUR/kWh", 0.22, HETZNER, f"tariffa finlandese; {nota}"),
        _r("Hetzner", "DE", "Energia (derivata dalla tariffa a consumo)", "EUR/kW/mese", 240.90, HETZNER, f"DERIVATA: 0,33 EUR/kWh x 730 ore a carico continuo; {nota}"),
        _r("Hetzner", "FI", "Energia (derivata dalla tariffa a consumo)", "EUR/kW/mese", 160.60, HETZNER, f"DERIVATA: 0,22 EUR/kWh x 730 ore a carico continuo; {nota}"),
    ]
    # ---- Aruba (fonte secondaria)
    sec = "fonte secondaria (whtop.com, ottobre 2025 / gennaio 2026), da verificare su aruba.it; prezzo di listino senza promozioni"
    out += [
        _r("Aruba Cloud", "IT", "Colocation Standard", "EUR/mese", 59.00, ARUBA, f"unità rack e potenza di base definite in fase d'ordine; {sec}"),
        _r("Aruba Cloud", "IT", "Colocation: unità rack aggiuntiva", "EUR/mese per RU", 7.50, "https://www.whtop.com/plans/aruba.it/138687", sec),
        _r("Aruba Cloud", "IT", "Colocation: potenza aggiuntiva 100 W", "EUR/mese per 100 W", 33.90, "https://www.whtop.com/plans/aruba.it/138688", sec),
        _r("Aruba Cloud", "IT", "Energia (derivata dalla potenza aggiuntiva)", "EUR/kW/mese", 339.00, "https://www.whtop.com/plans/aruba.it/138688", f"DERIVATA: 33,90 EUR per 100 W; {sec}"),
    ]
    return out
