"""Génère le site vitrine statique dans docs/. Usage : python -I build.py
Informations légales dans LEGAL : un champ à None n'est simplement pas affiché.
Publication : commit + push sur main (GitHub Pages, dossier docs/, domaine ryuuku.ch)."""
import html, pathlib, sys

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"  # GitHub Pages : branche main, dossier /docs

LEGAL = {
    "brand": "Ryuuku App",
    "legal_name": None,      # nom légal exact du registre du commerce (ex. « Ryuuku App, Prénom Nom »)
    "address": None,         # adresse publique (rue, NPA localité), identique au D-U-N-S
    "ide": None,             # numéro IDE CHE-xxx.xxx.xxx (après inscription au RC)
    "email": "contact@ryuuku.ch",
    "phone": None,           # téléphone public (facultatif sur le site, exigé par Google)
    "domain": "ryuuku.ch",
}

APPS = [
    ("menopause", "Méno·pause", "https://wermala.github.io/sereno-privacy/menopause/", {
        "fr": "Votre carnet de ménopause privé : symptômes, saignements, traitements. Chiffré.",
        "de": "Privates Wechseljahre-Tagebuch: Beschwerden, Blutungen, Behandlungen.",
        "en": "Your private menopause journal: symptoms, bleeding, treatments. Encrypted."}),
    ("factures", {"fr": "Sereno Factures", "de": "Sereno Rechnungen", "en": "Sereno Bills"}, "https://wermala.github.io/sereno-privacy/factures/", {
        "fr": "Factures à payer, QR-factures et rappels d'échéance, sur votre téléphone.",
        "de": "Offene Rechnungen, QR-Rechnungen und Fälligkeitserinnerungen auf Ihrem Telefon.",
        "en": "Bills to pay, Swiss QR-bills and due-date reminders, on your phone."}),
    ("budget", "Sereno Budget", "https://wermala.github.io/sereno-privacy/budget/", {
        "fr": "Votre budget prévu et réel, chiffré sur votre téléphone, sans compte ni Internet.",
        "de": "Geplantes und tatsächliches Budget, verschlüsselt auf dem Handy, ohne Konto.",
        "en": "Planned and actual budget, encrypted on your phone, no account, no Internet."}),
    ("retraite", {"fr": "Sereno Retraite", "de": "Sereno Vorsorge", "en": "Sereno Retirement"}, "https://wermala.github.io/sereno-privacy/retraite/", {
        "fr": "Épargne, 3a, LPP et AVS : simulez votre retraite en Suisse, données chiffrées.",
        "de": "Sparen, 3a, BVG und AHV: Ihre Vorsorge in der Schweiz simulieren, verschlüsselt.",
        "en": "Savings, 3a, pension fund and AHV: simulate your Swiss retirement, encrypted."}),
    ("mycircle", "MyCircle", "https://wermala.github.io/mycircle-privacy/", {
        "fr": "Prenez soin de votre cercle. Carnet privé et chiffré, aucune donnée envoyée.",
        "de": "Pflegen Sie Ihren Kreis. Privates, verschlüsseltes Tagebuch, ohne Datenversand.",
        "en": "Take care of your circle. Private, encrypted notebook, no data ever sent."}),
    ("tankli", "Tankli", "https://ryuuku.ch/tankli/", {
        "fr": "Pleins et consommation de carburant : photo, phrase ou dictée. Sans compte.",
        "de": "Tankfüllungen und Verbrauch: per Foto, Satz oder Diktat. Ohne Konto.",
        "en": "Fuel fill-ups and consumption: by photo, sentence or voice. No account."}),
    ("obdninja", "OBD Ninja", "https://wermala.github.io/obdninja-privacy/", {
        "fr": "Diagnostic OBD-II clair et prudent : codes défauts expliqués, données moteur.",
        "de": "Klare, vorsichtige OBD-II-Diagnose: Fehlercodes erklärt, Motordaten.",
        "en": "Clear, careful OBD-II diagnostics: fault codes explained, engine data."}),
]

T = {
    "fr": dict(dir="", title="Applications Android privées", lead="Des applications utiles qui gardent vos données chez vous : chiffrées sur votre téléphone, sans compte, sans publicité, sans pistage.",
               apps="Nos applications", privacy="Confidentialité", contact="Contact", legal="Mentions légales",
               legal_name="Raison sociale", address="Adresse", ide="IDE", email="E-mail", phone="Téléphone", todo="à compléter",
               beta="En test sur Google Play.", principles="Nos principes",
               p=["Vos données restent sur votre appareil ; nous ne les recevons pas.", "Aucune publicité ni mesure d'audience.",
                  "Sauvegarde et export de vos données toujours gratuits.", "Achats uniques plutôt qu'abonnements."]),
    "de": dict(dir="de/", title="Private Android-Apps", lead="Nützliche Apps, bei denen Ihre Daten bei Ihnen bleiben: verschlüsselt auf dem Telefon, ohne Konto, ohne Werbung, ohne Tracking.",
               apps="Unsere Apps", privacy="Datenschutz", contact="Kontakt", legal="Impressum",
               legal_name="Firma", address="Adresse", ide="UID", email="E-Mail", phone="Telefon", todo="folgt",
               beta="Im Test auf Google Play.", principles="Unsere Grundsätze",
               p=["Ihre Daten bleiben auf Ihrem Gerät; wir erhalten sie nicht.", "Keine Werbung, keine Reichweitenmessung.",
                  "Sicherung und Export Ihrer Daten immer kostenlos.", "Einmalkäufe statt Abos."]),
    "en": dict(dir="en/", title="Private Android apps", lead="Useful apps that keep your data with you: encrypted on your phone, no account, no ads, no tracking.",
               apps="Our apps", privacy="Privacy", contact="Contact", legal="Legal notice",
               legal_name="Company", address="Address", ide="UID", email="Email", phone="Phone", todo="to be completed",
               beta="In testing on Google Play.", principles="Our principles",
               p=["Your data stays on your device; we never receive it.", "No ads, no analytics.",
                  "Backup and export of your data always free.", "One-time purchases rather than subscriptions."]),
}

CSS = """:root{--bg:#f8f6f2;--fg:#1f1d1b;--muted:#625c55;--card:#fff;--line:#e4ded6;--accent:#8a3b2e}
@media (prefers-color-scheme:dark){:root{--bg:#151413;--fg:#ece8e3;--muted:#a9a29a;--card:#1e1c1a;--line:#34302c;--accent:#e39a8a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:920px;margin:0 auto;padding:28px 20px 64px}header{display:flex;justify-content:space-between;align-items:baseline;gap:16px;flex-wrap:wrap}
.brand{font-weight:700;font-size:1.25rem;text-decoration:none;color:var(--fg)}nav a{color:var(--muted);margin-left:12px;text-decoration:none}nav a[aria-current]{color:var(--fg);font-weight:600}
h1{font-size:clamp(1.9rem,4vw,2.6rem);line-height:1.15;margin:48px 0 12px;max-width:20ch}.lead{color:var(--muted);max-width:60ch;margin:0 0 40px}
h2{font-size:1.15rem;margin:48px 0 16px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}
.app{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;display:flex;gap:14px;align-items:flex-start}
.app img{width:56px;height:56px;border-radius:14px;flex:none}.app h3{margin:0 0 4px;font-size:1.02rem}.app p{margin:0 0 8px;color:var(--muted);font-size:.93rem}
.app a,.foot a{color:var(--accent)}.note{color:var(--muted);font-size:.9rem}ul.p{padding-left:20px;color:var(--muted)}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:0}dt{color:var(--muted)}dd{margin:0}.todo{color:var(--accent);font-style:italic}
.foot{margin-top:56px;padding-top:16px;border-top:1px solid var(--line);color:var(--muted);font-size:.9rem}"""

def val(key, t):
    v = LEGAL[key]
    return html.escape(v) if v else f'<span class="todo">{t["todo"]}</span>'

def page(lang):
    t = T[lang]; up = "../" if t["dir"] else ""
    cur = ' aria-current="page"'
    navl = " ".join(f'<a href="{up}{T[l]["dir"]}" lang="{l}"{cur if l == lang else ""}>{l.upper()}</a>' for l in T)
    cards = "\n".join(f'''<article class="app"><img src="{up}img/{k}.png" alt="" width="56" height="56">
<div><h3>{html.escape(n[lang] if isinstance(n, dict) else n)}</h3><p>{html.escape(d[lang])}</p><a href="{u}">{t["privacy"]}</a></div></article>''' for k, n, u, d in APPS)
    rows = [("legal_name", "legal_name"), ("address", "address"), ("ide", "ide")]
    dl = "".join(f"<dt>{t[lab]}</dt><dd>{val(k, t)}</dd>" for k, lab in rows if LEGAL[k])
    dl += f'<dt>{t["email"]}</dt><dd><a href="mailto:{LEGAL["email"]}">{LEGAL["email"]}</a></dd>'
    if LEGAL["phone"]: dl += f'<dt>{t["phone"]}</dt><dd>{html.escape(LEGAL["phone"])}</dd>'
    princ = "".join(f"<li>{html.escape(x)}</li>" for x in t["p"])
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{LEGAL["brand"]} — {t["title"]}</title><meta name="description" content="{html.escape(t["lead"])}">
<link rel="icon" href="{up}img/menopause.png"><style>{CSS}</style></head>
<body><main><header><a class="brand" href="{up}{t["dir"]}">{LEGAL["brand"]}</a><nav>{navl}</nav></header>
<h1>{t["title"]}</h1><p class="lead">{html.escape(t["lead"])}</p>
<h2>{t["apps"]}</h2><div class="grid">{cards}</div><p class="note">{t["beta"]}</p>
<h2>{t["principles"]}</h2><ul class="p">{princ}</ul>
<h2 id="contact">{t["contact"] if not LEGAL["legal_name"] else t["contact"] + " · " + t["legal"]}</h2><dl>{dl}</dl>
<div class="foot">© 2026 {html.escape(LEGAL["legal_name"] or LEGAL["brand"])}</div></main></body></html>
'''

(OUT / "img").mkdir(parents=True, exist_ok=True)
(OUT / "CNAME").write_text(LEGAL["domain"] + "\n", encoding="utf-8")
(OUT / ".nojekyll").write_text("", encoding="utf-8")
for lang, t in T.items():
    d = OUT / t["dir"]; d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page(lang), encoding="utf-8")
missing = [k for k in ("legal_name", "address", "domain") if not LEGAL[k]]
print("ok", "| manquant :", ", ".join(missing) if missing else "rien")
sys.exit(0)
