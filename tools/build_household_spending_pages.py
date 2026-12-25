"""Build household-spending-canada.html and fr/depenses-des-menages.html (the data page, EN + FR).

Run from the site repo after the app's reference data changes (a new Survey of Household Spending
or a new CPI year), with the app repo's backend venv:

    ../loonietoonie/backend/.venv/bin/python tools/build_household_spending_pages.py ../loonietoonie/backend .

Every figure and finding comes from backend/app/reference/household_spending.json (built by
backend/scripts/build_household_spending.py), plus "Total current consumption" from Statistics
Canada table 11-10-0222-01, downloaded with that script's download(). Nothing is typed by hand.
"""

import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

BACKEND, SITE = (Path(a).resolve() for a in sys.argv[1:3])
DATA = json.loads((BACKEND / "app/reference/household_spending.json").read_text())
sys.path.insert(0, str(BACKEND / "scripts"))
from build_household_spending import download  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from analytics import apply as add_counter  # noqa: E402

ROWS = download("11100222")
CAT = "Household expenditures, summary-level categories"
SURVEY, PRICE = str(DATA["survey_year"]), str(DATA["price_year"])
ORDER = ["BC", "AB", "SK", "MB", "ON", "QC", "NB", "NS", "PE", "NL"]  # west to east
KEYS = [c["key"] for c in DATA["categories"]]

LABEL = {
    "en": {"housing": "Housing", "groceries": "Groceries", "dining_out": "Dining out", "transportation": "Transportation",
           "utilities": "Utilities", "household": "Household", "clothing": "Clothing", "entertainment": "Entertainment & hobbies",
           "personal_care": "Personal care", "health": "Health", "pets": "Pets", "education": "Education"},
    "fr": {"housing": "Logement", "groceries": "Épicerie", "dining_out": "Restaurants", "transportation": "Transport",
           "utilities": "Services publics", "household": "Maison", "clothing": "Vêtements", "entertainment": "Divertissement et loisirs",
           "personal_care": "Soins personnels", "health": "Santé", "pets": "Animaux", "education": "Éducation"},
}
PROV = {
    "en": {"NL": "Newfoundland and Labrador", "PE": "Prince Edward Island", "NS": "Nova Scotia", "NB": "New Brunswick",
           "QC": "Quebec", "ON": "Ontario", "MB": "Manitoba", "SK": "Saskatchewan", "AB": "Alberta", "BC": "British Columbia",
           "CA": "Canada"},
    "fr": {"NL": "Terre-Neuve-et-Labrador", "PE": "Île-du-Prince-Édouard", "NS": "Nouvelle-Écosse", "NB": "Nouveau-Brunswick",
           "QC": "Québec", "ON": "Ontario", "MB": "Manitoba", "SK": "Saskatchewan", "AB": "Alberta", "BC": "Colombie-Britannique",
           "CA": "Canada"},
}
TYPES = ["one_person", "couple", "couple_children", "lone_parent", "couple_others", "other"]
TYPE_LABEL = {
    "en": {"one_person": "Living alone", "couple": "Couple without children", "couple_children": "Couple with children",
           "lone_parent": "Single parent", "couple_others": "Couple living with others", "other": "Other (roommates, relatives)"},
    "fr": {"one_person": "Personne seule", "couple": "Couple sans enfants", "couple_children": "Couple avec enfants",
           "lone_parent": "Famille monoparentale", "couple_others": "Couple vivant avec d’autres personnes",
           "other": "Autre (colocataires, proches)"},
}
INCLUDES = {
    "en": {
        "housing": "Rent, or for owners: mortgage payments, repairs, condo fees, property taxes, and home insurance. Not utilities, second homes, or hotels.",
        "groceries": "Food and drinks bought from stores.",
        "dining_out": "Restaurants, cafés, and take-out.",
        "transportation": "Running a vehicle (fuel, insurance, repairs, parking, licences), leasing, transit, and taxis or ride-hailing. Not buying a vehicle.",
        "utilities": "Water, heating fuel, and electricity for your home, and communications such as phone and internet services.",
        "household": "Furniture, appliances, cleaning and paper supplies, computers, and home electronics.",
        "clothing": "Clothing, footwear, and accessories.",
        "entertainment": "Recreation (sports and hobby equipment and services, entertainment, toys) and reading material. Not package trips, recreational vehicles, or electronics.",
        "personal_care": "Hair care, toiletries, and cosmetics.",
        "health": "Prescriptions, dental and eye care, and other health costs paid directly. Not insurance premiums.",
        "pets": "Pet food, supplies, and vet care.",
        "education": "Tuition, courses, and school supplies.",
    },
    "fr": {
        "housing": "Le loyer ou, pour les propriétaires : versements hypothécaires, réparations, frais de copropriété, taxes foncières et assurance habitation. Pas les services publics, les résidences secondaires ni les hôtels.",
        "groceries": "Les aliments et boissons achetés en magasin.",
        "dining_out": "Restaurants, cafés et mets à emporter.",
        "transportation": "L’utilisation d’un véhicule (essence, assurance, réparations, stationnement, permis), la location, le transport en commun et les taxis ou le covoiturage. Pas l’achat d’un véhicule.",
        "utilities": "L’eau, le combustible de chauffage et l’électricité du logement, et les communications comme le téléphone et Internet.",
        "household": "Meubles, électroménagers, produits d’entretien et de papier, ordinateurs et appareils électroniques.",
        "clothing": "Vêtements, chaussures et accessoires.",
        "entertainment": "Les loisirs (équipement et services de sport et de passe-temps, divertissement, jouets) et la lecture. Pas les voyages organisés, les véhicules récréatifs ni l’électronique.",
        "personal_care": "Soins capillaires, articles de toilette et cosmétiques.",
        "health": "Médicaments, soins dentaires et de la vue, et autres frais de santé payés directement. Pas les primes d’assurance.",
        "pets": "Nourriture, accessoires et soins vétérinaires pour les animaux.",
        "education": "Droits de scolarité, cours et fournitures scolaires.",
    },
}


FR_IN = {"AB": "en Alberta", "BC": "en Colombie-Britannique", "SK": "en Saskatchewan", "MB": "au Manitoba",
         "ON": "en Ontario", "QC": "au Québec", "NB": "au Nouveau-Brunswick", "NS": "en Nouvelle-Écosse",
         "PE": "à l’Île-du-Prince-Édouard", "NL": "à Terre-Neuve-et-Labrador"}
FR_OF = {"AB": "de l’Alberta", "BC": "de la Colombie-Britannique", "SK": "de la Saskatchewan", "MB": "du Manitoba",
         "ON": "de l’Ontario", "QC": "du Québec", "NB": "du Nouveau-Brunswick", "NS": "de la Nouvelle-Écosse",
         "PE": "de l’Île-du-Prince-Édouard", "NL": "de Terre-Neuve-et-Labrador"}
FR_THE = {"AB": "L’Alberta", "BC": "La Colombie-Britannique", "SK": "La Saskatchewan", "MB": "Le Manitoba",
          "ON": "L’Ontario", "QC": "Le Québec", "NB": "Le Nouveau-Brunswick", "NS": "La Nouvelle-Écosse",
          "PE": "L’Île-du-Prince-Édouard", "NL": "Terre-Neuve-et-Labrador"}


def frb(d: dict[str, str], c: str) -> str:
    """Bold the province name inside its French form ("au <strong>Québec</strong>")."""
    name = PROV["fr"][c]
    return d[c].replace(name, f"<strong>{name}</strong>")


def r0(x: Decimal) -> int:
    return int(x.quantize(Decimal(1), rounding=ROUND_HALF_UP))


factor = {c: Decimal(p["price_factor"]) for c, p in DATA["provinces"].items()}
val = {c: {k: r0(Decimal(v) * factor[c]) for k, v in p["annual"].items()} for c, p in DATA["provinces"].items()}
for c, p in DATA["provinces"].items():
    tcc = [Decimal(r["VALUE"]) for r in ROWS
           if r["REF_DATE"] == SURVEY and r["GEO"] == p["name"] and r[CAT] == "Total current consumption"]
    val[c]["total"] = r0(tcc[0] * factor[c])
types = {t: {k: r0(Decimal(v) * factor["CA"]) for k, v in DATA["household_types"][t]["annual"].items()} for t in TYPES}


def money(n: int, lang: str) -> str:
    if lang == "en":
        return f"${n:,}"
    return f"{n:,}".replace(",", " ") + " $"


def pct(a: int, b: int) -> int:
    return round((a - b) * 100 / b)


def hi_lo(key: str) -> tuple[str, str]:
    provs = sorted(ORDER, key=lambda c: val[c][key])
    return provs[-1], provs[0]


def bars(key: str, lang: str, note: dict[str, str] | None = None) -> str:
    top = max(val[c][key] for c in ORDER + ["CA"])
    rows = []
    for c in sorted(ORDER, key=lambda c: -val[c][key]) + ["CA"]:
        v = val[c][key]
        w = v * 100 / top
        mark = "<sup>*</sup>" if note and c in note else ""
        cls = ' class="bar-row bar-canada"' if c == "CA" else ' class="bar-row"'
        rows.append(f'          <div{cls}><span class="bar-label">{PROV[lang][c]}{mark}</span>'
                    f'<span class="bar-track"><span class="bar-fill" style="width:{w:.1f}%"></span></span>'
                    f'<span class="bar-value">{money(v, lang)}</span></div>')
    return "\n".join(rows)


def estimated(entry: dict) -> set[str]:
    """Category keys with a line Statistics Canada suppressed and the app's build script estimated."""
    return {e.split(":")[0] for e in entry.get("estimated", [])}


EST_PROV = {c: estimated(p) for c, p in DATA["provinces"].items()}
EST_TYPE = {t: estimated(DATA["household_types"][t]) for t in TYPES}
STAR = "<sup>*</sup>"
NOTE_PROV = {
    "en": "* Estimated in part: Statistics Canada didn't publish one of the amounts that make up this figure (too unreliable), so it was estimated from the Canadian average.",
    "fr": "* Estimé en partie : Statistique Canada n’a pas publié l’un des montants qui composent ce chiffre (trop peu fiable); il a été estimé à partir de la moyenne canadienne.",
}
NOTE_TYPE = {
    "en": "* Estimated in part: Statistics Canada didn't publish one of the amounts that make up this figure (too unreliable), so it was estimated from the average of all households.",
    "fr": "* Estimé en partie : Statistique Canada n’a pas publié l’un des montants qui composent ce chiffre (trop peu fiable); il a été estimé à partir de la moyenne de tous les ménages.",
}


def findings(lang: str) -> list[str]:
    P, M = PROV["en"], (lambda n: money(n, lang))
    out = []
    if lang == "en":
        hi, lo = hi_lo("total")
        out.append(f"Households in <strong>{P[hi]}</strong> spend the most on goods and services, {M(val[hi]['total'])} a year on average; "
                   f"in <strong>{P[lo]}</strong>, {M(val[lo]['total'])}. The Canadian average is {M(val['CA']['total'])}.")
        hi, lo = hi_lo("housing")
        ratio = Decimal(val[hi]["housing"]) / Decimal(val[lo]["housing"])
        out.append(f"Housing costs the most in <strong>{P[hi]}</strong>, {M(val[hi]['housing'])} a year: about {ratio:.1f} times as much "
                   f"as in <strong>{P[lo]}</strong> ({M(val[lo]['housing'])}).")
        hi, lo = hi_lo("groceries")
        tail = ", even though they spend less than average overall" if val[hi]["total"] < val["CA"]["total"] else ""
        out.append(f"Households in <strong>{P[hi]}</strong> spend the most on groceries, {M(val[hi]['groceries'])}: "
                   f"{pct(val[hi]['groceries'], val['CA']['groceries'])}% above the Canadian average{tail}.")
        hi, lo = hi_lo("dining_out")
        out.append(f"Eating out: households in <strong>{P[hi]}</strong> spend {M(val[hi]['dining_out'])} a year, "
                   f"those in <strong>{P[lo]}</strong> {M(val[lo]['dining_out'])}.")
        hi, lo = hi_lo("utilities")
        out.append(f"<strong>{P[lo]}</strong> has the lowest utility bills, {M(val[lo]['utilities'])}: "
                   f"{-pct(val[lo]['utilities'], val['CA']['utilities'])}% below the Canadian average. "
                   f"<strong>{P[hi]}</strong> has the highest, {M(val[hi]['utilities'])}.")
        return out
    hi, lo = hi_lo("total")
    out.append(f"Les ménages {frb(FR_OF, hi)} dépensent le plus en biens et services : {M(val[hi]['total'])} par année en moyenne, "
               f"contre {M(val[lo]['total'])} {frb(FR_IN, lo)}. La moyenne canadienne est de {M(val['CA']['total'])}.")
    hi, lo = hi_lo("housing")
    ratio = str(round(Decimal(val[hi]["housing"]) / Decimal(val[lo]["housing"]), 1)).replace(".", ",")
    out.append(f"Le logement coûte le plus {frb(FR_IN, hi)}, {M(val[hi]['housing'])} par année : environ {ratio} fois plus "
               f"qu’{frb(FR_IN, lo)} ({M(val[lo]['housing'])}).")
    hi, lo = hi_lo("groceries")
    tail = ", même s’ils dépensent moins que la moyenne au total" if val[hi]["total"] < val["CA"]["total"] else ""
    out.append(f"Les ménages {frb(FR_OF, hi)} dépensent le plus à l’épicerie, {M(val[hi]['groceries'])} : "
               f"{pct(val[hi]['groceries'], val['CA']['groceries'])}\u00a0% de plus que la moyenne canadienne{tail}.")
    hi, lo = hi_lo("dining_out")
    out.append(f"Au restaurant, les ménages {frb(FR_OF, hi)} dépensent {M(val[hi]['dining_out'])} par année, "
               f"ceux {frb(FR_OF, lo)} {M(val[lo]['dining_out'])}.")
    hi, lo = hi_lo("utilities")
    out.append(f"{frb(FR_THE, lo)} a les factures de services publics les plus basses, {M(val[lo]['utilities'])} : "
               f"{-pct(val[lo]['utilities'], val['CA']['utilities'])}\u00a0% sous la moyenne canadienne. "
               f"{frb(FR_THE, hi)} a les plus élevées, {M(val[hi]['utilities'])}.")
    return out


def full_table(lang: str) -> str:
    head = "".join(f"<th>{PROV[lang][c]}</th>" for c in ORDER + ["CA"])
    body = []
    for k in KEYS + ["total"]:
        name = LABEL[lang].get(k) or ("Total, all goods and services" if lang == "en" else "Total, tous les biens et services")
        cells = "".join(f"<td>{money(val[c][k], lang)}{STAR if k in EST_PROV[c] else ''}</td>" for c in ORDER + ["CA"])
        tag = ' class="row-total"' if k == "total" else ""
        body.append(f"            <tr{tag}><th scope=\"row\">{name}</th>{cells}</tr>")
    first = "Category" if lang == "en" else "Catégorie"
    return f"""        <div class="table-scroll">
          <table class="data-table">
            <thead><tr><th>{first}</th>{head}</tr></thead>
            <tbody>
{chr(10).join(body)}
            </tbody>
          </table>
        </div>"""


def types_table(lang: str) -> str:
    head = "".join(f"<th>{TYPE_LABEL[lang][t]}</th>" for t in TYPES)
    body = []
    for k in KEYS:
        cells = "".join(f"<td>{money(types[t][k], lang) + (STAR if k in EST_TYPE[t] else '') if k in types[t] else '—'}</td>" for t in TYPES)
        body.append(f"            <tr><th scope=\"row\">{LABEL[lang][k]}</th>{cells}</tr>")
    first = "Category" if lang == "en" else "Catégorie"
    return f"""        <div class="table-scroll">
          <table class="data-table">
            <thead><tr><th>{first}</th>{head}</tr></thead>
            <tbody>
{chr(10).join(body)}
            </tbody>
          </table>
        </div>"""


def chart(key: str, title: str, lang: str, note: bool = False) -> str:
    n = {"BC": "x"} if note else None
    extra = f'\n        <p class="muted small">{NOTE_PROV[lang]}</p>' if note else ""
    return f"""      <section class="chart" aria-label="{title}">
        <h3>{title}</h3>
        <div class="bars">
{bars(key, lang, n)}
        </div>{extra}
      </section>"""


TEXT = {
    "en": dict(
        file="household-spending-canada.html", other="fr/depenses-des-menages.html", up="",
        title=f"What Canadian households spend, by province ({PRICE} dollars) | LoonieToonie Tracker",
        desc=f"Average yearly household spending in each Canadian province: housing, groceries, dining out, transportation, utilities, and more. Statistics Canada's Survey of Household Spending, brought to {PRICE} prices.",
        h1="What Canadian households spend, by province",
        lead=f"How much does a household spend on groceries in Alberta, or on housing in British Columbia? These are the average yearly amounts per household in each province, from Statistics Canada's Survey of Household Spending ({SURVEY}), brought to {PRICE} prices.",
        swap='<a href="fr/depenses-des-menages.html" hreflang="fr-CA" lang="fr-CA">Français</a>',
        k_find="What stands out", k_charts="Province by province",
        c_total="All goods and services", c_housing="Housing", c_groceries="Groceries", c_dining="Dining out",
        c_trans="Transportation", c_util="Utilities",
        k_table="All categories", table_note="Average per household per year, in Canadian dollars at " + PRICE + " prices. Scroll sideways to see every province.",
        k_types="By type of household (Canada)", types_note=f"Canadian averages, at {PRICE} prices. Statistics Canada publishes these by household type for Canada as a whole, not by province.",
        k_inc="What each category includes", k_read="How to read these numbers",
        read=[
            "They are <strong>averages over all households</strong>, including those that spent nothing in a category. That's why pets and education look low: many households have no pets and no tuition.",
            "<strong>The total</strong> is everything a household spends on goods and services (Statistics Canada's “total current consumption”). It leaves out income taxes, pension and insurance contributions, and gifts. The 12 categories above don't add up to it: some spending, such as travel, vehicle purchases, tobacco and alcohol, and child care, isn't shown.",
            f"<strong>Prices:</strong> the survey covers {SURVEY}. Each province's amounts are raised by its own all-items Consumer Price Index from {SURVEY} to {PRICE} (Canada: +{(factor['CA'] - 1) * 100:.1f}%). Real spending habits may have changed since.",
            "The territories aren't included in the survey's provincial table.",
        ],
        k_you="How does your household compare?",
        you="LoonieToonie: Expense Tracker shows your own spending next to these averages, for a household like yours in your province, category by category. It's in <strong>Patterns</strong>, once you set your household type and province in Account.",
        k_src="Source",
        src=f'Adapted from Statistics Canada, <a href="https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1110022201">Table 11-10-0222-01</a> (household spending by province), <a href="https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1110022401">Table 11-10-0224-01</a> (by household type), and <a href="https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid=1810000501">Table 18-10-0005-01</a> (Consumer Price Index), under the <a href="https://www.statcan.gc.ca/en/terms-conditions/open-licence">Statistics Canada Open Licence</a>. This does not constitute an endorsement by Statistics Canada of this product. Categories were grouped by LoonieToonie as described above.',
        cta1="Get the Android app", cta2="Open the web app", home="LoonieToonie: Expense Tracker home",
        play="https://play.google.com/store/apps/details?id=com.loonietoonie.app&amp;referrer=utm_source%3Dloonietoonietracker.com%26utm_medium%3Dwebsite%26utm_campaign%3Dhousehold-spending",
    ),
    "fr": dict(
        file="fr/depenses-des-menages.html", other="household-spending-canada.html", up="../",
        title=f"Ce que dépensent les ménages canadiens, par province (en dollars de {PRICE}) | LoonieToonie : suivi des dépenses",
        desc=f"Les dépenses annuelles moyennes des ménages dans chaque province : logement, épicerie, restaurants, transport, services publics et plus. Enquête sur les dépenses des ménages de Statistique Canada, aux prix de {PRICE}.",
        h1="Ce que dépensent les ménages canadiens, par province",
        lead=f"Combien un ménage dépense-t-il à l’épicerie au Québec, ou pour se loger en Colombie-Britannique? Voici les montants annuels moyens par ménage dans chaque province, tirés de l’Enquête sur les dépenses des ménages de Statistique Canada ({SURVEY}), aux prix de {PRICE}.",
        swap='<a href="../household-spending-canada.html" hreflang="en" lang="en">English</a>',
        k_find="Ce qui ressort", k_charts="Province par province",
        c_total="Tous les biens et services", c_housing="Logement", c_groceries="Épicerie", c_dining="Restaurants",
        c_trans="Transport", c_util="Services publics",
        k_table="Toutes les catégories", table_note=f"Moyenne par ménage et par année, en dollars canadiens aux prix de {PRICE}. Faites défiler le tableau de côté pour voir toutes les provinces.",
        k_types="Selon le type de ménage (Canada)", types_note=f"Moyennes canadiennes, aux prix de {PRICE}. Statistique Canada publie ces données par type de ménage pour l’ensemble du Canada, pas par province.",
        k_inc="Ce que comprend chaque catégorie", k_read="Comment lire ces chiffres",
        read=[
            "Ce sont des <strong>moyennes sur tous les ménages</strong>, y compris ceux qui n’ont rien dépensé dans une catégorie. C’est pourquoi les animaux et l’éducation semblent bas : bien des ménages n’ont ni animal ni frais de scolarité.",
            "<strong>Le total</strong> comprend tout ce qu’un ménage dépense en biens et services (la « consommation courante totale » de Statistique Canada). Il exclut les impôts sur le revenu, les cotisations de retraite et d’assurance, et les dons. Les 12 catégories ci-dessus n’y arrivent pas : certaines dépenses, comme les voyages, l’achat de véhicules, le tabac et l’alcool, et les services de garde, ne sont pas présentées.",
            f"<strong>Prix :</strong> l’enquête porte sur {SURVEY}. Les montants de chaque province sont majorés selon son propre Indice des prix à la consommation (ensemble) de {SURVEY} à {PRICE} (Canada : +{str(round((factor['CA'] - 1) * 100, 1)).replace('.', ',')} %). Les habitudes de dépense ont pu changer depuis.",
            "Les territoires ne figurent pas dans le tableau provincial de l’enquête.",
        ],
        k_you="Et votre ménage?",
        you="LoonieToonie : suivi des dépenses montre vos propres dépenses à côté de ces moyennes, pour un ménage comme le vôtre dans votre province, catégorie par catégorie. C’est dans <strong>Tendances</strong>, une fois votre type de ménage et votre province indiqués dans Compte.",
        k_src="Source",
        src=f'Adapté de Statistique Canada, <a href="https://www150.statcan.gc.ca/t1/tbl1/fr/tv.action?pid=1110022201">tableau 11-10-0222-01</a> (dépenses des ménages par province), <a href="https://www150.statcan.gc.ca/t1/tbl1/fr/tv.action?pid=1110022401">tableau 11-10-0224-01</a> (par type de ménage) et <a href="https://www150.statcan.gc.ca/t1/tbl1/fr/tv.action?pid=1810000501">tableau 18-10-0005-01</a> (Indice des prix à la consommation), selon la <a href="https://www.statcan.gc.ca/fr/conditions-utilisation/licence-ouverte">Licence ouverte de Statistique Canada</a>. Ceci ne constitue pas une approbation de ce produit par Statistique Canada. Les catégories ont été regroupées par LoonieToonie comme décrit ci-dessus.',
        cta1="Obtenir l’application Android", cta2="Ouvrir l’application Web", home="Accueil de LoonieToonie : suivi des dépenses",
        play="https://play.google.com/store/apps/details?id=com.loonietoonie.app&amp;hl=fr_CA&amp;referrer=utm_source%3Dloonietoonietracker.com%26utm_medium%3Dwebsite%26utm_campaign%3Dhousehold-spending-fr",
    ),
}


def page(lang: str) -> str:
    t = TEXT[lang]
    up = t["up"]
    canon = f"https://loonietoonietracker.com/{t['file']}"
    en_url = "https://loonietoonietracker.com/household-spending-canada.html"
    fr_url = "https://loonietoonietracker.com/fr/depenses-des-menages.html"
    dataset = {
        "@context": "https://schema.org", "@type": "Dataset",
        "name": t["h1"] + (f" ({PRICE} dollars)" if lang == "en" else f" (en dollars de {PRICE})"),
        "description": t["desc"], "url": canon, "inLanguage": "en-CA" if lang == "en" else "fr-CA",
        "temporalCoverage": SURVEY, "spatialCoverage": {"@type": "Place", "name": "Canada"},
        "creator": {"@type": "Organization", "name": "LoonieToonie Tracker", "url": "https://loonietoonietracker.com/"},
        "isBasedOn": [f"https://www150.statcan.gc.ca/t1/tbl1/en/tv.action?pid={p}" for p in ("1110022201", "1110022401", "1810000501")],
        "license": "https://www.statcan.gc.ca/en/terms-conditions/open-licence",
    }
    find = "\n".join(f"        <li>{f}</li>" for f in findings(lang))
    inc = "\n".join(f"        <dt>{LABEL[lang][k]}</dt>\n        <dd>{INCLUDES[lang][k]}</dd>" for k in KEYS)
    read = "\n".join(f"        <li>{r}</li>" for r in t["read"])
    charts = "\n".join([
        chart("total", t["c_total"], lang), chart("housing", t["c_housing"], lang), chart("groceries", t["c_groceries"], lang),
        chart("dining_out", t["c_dining"], lang), chart("transportation", t["c_trans"], lang), chart("utilities", t["c_util"], lang),
    ])
    return f"""<!doctype html>
<html lang="{'en' if lang == 'en' else 'fr-CA'}">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>{t['title']}</title>
    <meta name="description" content="{t['desc']}" />
    <link rel="canonical" href="{canon}" />
    <link rel="alternate" hreflang="en-CA" href="{en_url}" />
    <link rel="alternate" hreflang="fr-CA" href="{fr_url}" />
    <link rel="icon" type="image/png" href="{up}favicon.png" />
    <link rel="stylesheet" href="{up}style.css" />
    <script type="application/ld+json">
{json.dumps(dataset, ensure_ascii=False, indent=2)}
    </script>
  </head>
  <body>
    <main class="data-page">
      <p class="lang-switch">{t['swap']}</p>
      <header>
        <img class="logo" src="{up}loon-badge.png" alt="" width="56" height="56" />
        <h1>{t['h1']}</h1>
      </header>
      <p>{t['lead']}</p>

      <h2>{t['k_find']}</h2>
      <ul>
{find}
      </ul>

      <h2>{t['k_charts']}</h2>
      <p class="muted">{t['table_note'].split('.')[0]}.</p>
{charts}

      <h2>{t['k_table']}</h2>
      <p class="muted">{t['table_note']}</p>
{full_table(lang)}
{f'      <p class="muted small">{NOTE_PROV[lang]}</p>' if any(EST_PROV[c] for c in ORDER) else ''}

      <h2>{t['k_types']}</h2>
      <p class="muted">{t['types_note']}</p>
{types_table(lang)}
{f'      <p class="muted small">{NOTE_TYPE[lang]}</p>' if any(EST_TYPE.values()) else ''}

      <h2>{t['k_inc']}</h2>
      <dl class="includes">
{inc}
      </dl>

      <h2>{t['k_read']}</h2>
      <ul>
{read}
      </ul>

      <h2>{t['k_you']}</h2>
      <p>{t['you']}</p>
      <p>
        <a href="{t['play']}">{t['cta1']}</a> ·
        <a href="https://app.loonietoonietracker.com/">{t['cta2']}</a>
      </p>

      <h2>{t['k_src']}</h2>
      <p class="muted small">{t['src']}</p>

      <footer><a href="./">{t['home']}</a></footer>
    </main>
  </body>
</html>
"""


for lang in ("en", "fr"):
    (SITE / TEXT[lang]["file"]).write_text(add_counter(page(lang)))
print({c: val[c]["total"] for c in ORDER + ["CA"]})
for lang in ("en", "fr"):
    for f in findings(lang):
        print("-", f)
