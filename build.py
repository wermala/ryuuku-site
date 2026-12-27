"""Génère le site vitrine statique dans docs/. Usage : python -I build.py
Informations légales dans LEGAL : un champ à None n'est simplement pas affiché.
Publication : commit + push sur master (GitHub Pages, dossier docs/, domaine ryuuku.ch)."""
import html, pathlib, sys
from urllib.parse import quote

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
    ("tankli", "Tankli", "https://ryuuku.ch/tankli/", {
        "fr": "Pleins, consommation et carte des stations. Saisie par photo, phrase ou dictée. Sans compte.",
        "de": "Tankfüllungen, Verbrauch und Tankstellenkarte. Eingabe per Foto, Satz oder Diktat. Ohne Konto.",
        "en": "Fill-ups, fuel consumption and a station map. Enter by photo, sentence or voice. No account.",
        "it": "Rifornimenti, consumi e mappa delle stazioni. Inserimento con foto, frase o dettatura. Senza account."}),
    ("obdninja", "OBD Ninja", "https://wermala.github.io/obdninja-privacy/", {
        "fr": "Codes défauts expliqués et données moteur en direct, avec un adaptateur OBD-II ELM327. Gratuit.",
        "de": "Fehlercodes erklärt und Motordaten live, mit einem OBD-II-Adapter ELM327. Kostenlos.",
        "en": "Fault codes explained and live engine data, with an ELM327 OBD-II adapter. Free.",
        "it": "Codici di errore spiegati e dati del motore in tempo reale, con un adattatore OBD-II ELM327. Gratuita."}),
    ("menopause", "Méno·pause", "https://wermala.github.io/sereno-privacy/menopause/", {
        "fr": "Votre carnet de ménopause privé : symptômes, saignements, traitements. Chiffré.",
        "de": "Privates Wechseljahre-Tagebuch: Beschwerden, Blutungen, Behandlungen. Verschlüsselt.",
        "en": "Your private menopause journal: symptoms, bleeding, treatments. Encrypted.",
        "it": "Il tuo diario privato della menopausa: sintomi, sanguinamenti, terapie. Cifrato."}),
    ("factures", {"fr": "Sereno Factures", "de": "Sereno Rechnungen", "it": "Sereno Fatture", "en": "Sereno Bills"}, "https://wermala.github.io/sereno-privacy/factures/", {
        "fr": "Factures à payer, QR-factures et rappels d'échéance, sur votre téléphone.",
        "de": "Offene Rechnungen, QR-Rechnungen und Fälligkeitserinnerungen auf Ihrem Telefon.",
        "en": "Bills to pay, Swiss QR-bills and due-date reminders, on your phone.",
        "it": "Fatture da pagare, QR-fatture e promemoria delle scadenze, sul tuo telefono."}),
    ("budget", "Sereno Budget", "https://wermala.github.io/sereno-privacy/budget/", {
        "fr": "Votre budget prévu et réel, chiffré sur votre téléphone, sans compte ni Internet.",
        "de": "Geplantes und tatsächliches Budget, verschlüsselt auf dem Handy, ohne Konto.",
        "en": "Planned and actual budget, encrypted on your phone, no account, no Internet.",
        "it": "Budget previsto ed effettivo, cifrato sul tuo telefono, senza account né Internet."}),
    ("retraite", {"fr": "Sereno Retraite", "de": "Sereno Vorsorge", "it": "Sereno Previdenza", "en": "Sereno Retirement"}, "https://wermala.github.io/sereno-privacy/retraite/", {
        "fr": "Épargne, 3a, LPP et AVS : simulez votre retraite en Suisse, données chiffrées.",
        "de": "Sparen, 3a, BVG und AHV: Ihre Vorsorge in der Schweiz simulieren, verschlüsselt.",
        "en": "Savings, 3a, pension fund and AHV: simulate your Swiss retirement, encrypted.",
        "it": "Risparmi, 3a, LPP e AVS: simula la tua pensione in Svizzera, dati cifrati."}),
    ("mycircle", "MyCircle", "https://wermala.github.io/mycircle-privacy/", {
        "fr": "Prenez soin de votre cercle. Carnet privé et chiffré, aucune donnée envoyée.",
        "de": "Pflegen Sie Ihren Kreis. Privates, verschlüsseltes Tagebuch, ohne Datenversand.",
        "en": "Take care of your circle. Private, encrypted notebook, no data ever sent.",
        "it": "Prenditi cura della tua cerchia. Diario privato e cifrato, nessun dato inviato."}),
    # Seule app avec compte et serveur obligatoires (Supabase, Europe) : les textes généraux ci-dessous en tiennent compte.
    ("inbetween", "InBetween", "https://wermala.github.io/inbetween-privacy/", {
        "fr": "Parents séparés : garde, messages et frais partagés. Avec compte, données hébergées en Europe.",
        "de": "Für getrennte Eltern: Betreuung, Nachrichten, Ausgaben. Mit Konto, Daten in Europa gehostet.",
        "en": "For separated parents: custody, messages, shared costs. With an account, data hosted in Europe.",
        "it": "Genitori separati: affidamento, messaggi, spese. Con account, dati ospitati in Europa."}),
]

# État sur Google Play. "test" : bouton « Devenir testeur » (e-mail) ; "prod" : bouton vers la fiche publique ;
# None : pas de bouton. Passer une app à "prod" seulement quand Google l'a mise en production.
PLAY = {
    "tankli": ("ch.tankli.app", "test"),
    "obdninja": ("ch.obdninja.app", "test"),
    "menopause": ("ch.menoprivee.app", "test"),
    "factures": ("ch.sereno.factures", "test"),
    "budget": ("ch.sereno.budget", "test"),
    "retraite": ("ch.sereno.retraite", "test"),
    "mycircle": ("ch.mycircle.app", "test"),
    "inbetween": (None, None),  # type de test et identifiant à confirmer
}

T = {
    "fr": dict(slogan="Des applications simples, fiables et respectueuses de votre vie privée.", kicker="Applications utiles pour le quotidien", see="Voir les applications", dir="", title="Applications Android privées", lead="Des applications utiles qui protègent vos données : sans publicité, sans pistage et, sauf InBetween, sans compte à créer.",
               apps="Nos applications", privacy="Confidentialité", contact="Contact", legal="Mentions légales",
               legal_name="Raison sociale", address="Adresse", ide="IDE", email="E-mail", phone="Téléphone", todo="à compléter",
               beta="En test sur Google Play.", principles="Nos principes",
               p=["Vos données restent sur votre appareil, sauf ce que vous partagez avec InBetween ou Tankli.", "Aucune publicité ni mesure d'audience.",
                  "Sauvegarde et export de vos données toujours gratuits.", "Achats uniques de préférence aux abonnements."]),
    "de": dict(slogan="Einfache, zuverlässige Apps, die Ihre Privatsphäre respektieren.", kicker="Nützliche Apps für den Alltag", see="Apps ansehen", dir="de/", title="Private Android-Apps", lead="Nützliche Apps, die Ihre Daten schützen: ohne Werbung, ohne Tracking und, ausser bei InBetween, ohne Konto.",
               apps="Unsere Apps", privacy="Datenschutz", contact="Kontakt", legal="Impressum",
               legal_name="Firma", address="Adresse", ide="UID", email="E-Mail", phone="Telefon", todo="folgt",
               beta="Im Test auf Google Play.", principles="Unsere Grundsätze",
               p=["Ihre Daten bleiben auf Ihrem Gerät, ausser was Sie mit InBetween oder Tankli teilen.", "Keine Werbung, keine Reichweitenmessung.",
                  "Sicherung und Export Ihrer Daten immer kostenlos.", "Einmalkäufe, wo immer möglich, statt Abos."]),
    "en": dict(slogan="Simple, reliable apps that respect your privacy.", kicker="Useful apps for everyday life", see="See the apps", dir="en/", title="Private Android apps", lead="Useful apps that protect your data: no ads, no tracking and, except for InBetween, no account.",
               apps="Our apps", privacy="Privacy", contact="Contact", legal="Legal notice",
               legal_name="Company", address="Address", ide="UID", email="Email", phone="Phone", todo="to be completed",
               beta="In testing on Google Play.", principles="Our principles",
               p=["Your data stays on your device, except what you share with InBetween or Tankli.", "No ads, no analytics.",
                  "Backup and export of your data always free.", "One-time purchases preferred over subscriptions."]),
    "it": dict(slogan="App semplici, affidabili e rispettose della tua privacy.", kicker="App utili per la vita di tutti i giorni", see="Vedi le app", dir="it/", title="App Android private", lead="App utili che proteggono i tuoi dati: senza pubblicità, senza tracciamento e, tranne InBetween, senza account.",
               apps="Le nostre app", privacy="Privacy", contact="Contatto", legal="Note legali",
               legal_name="Ragione sociale", address="Indirizzo", ide="IDI", email="E-mail", phone="Telefono", todo="da completare",
               beta="In fase di test su Google Play.", principles="I nostri principi",
               p=["I tuoi dati restano sul tuo dispositivo, tranne ciò che condividi con InBetween o Tankli.", "Nessuna pubblicità né misurazione del pubblico.",
                  "Backup ed esportazione dei tuoi dati sempre gratuiti.", "Acquisti una tantum preferiti agli abbonamenti."]),
}

TEST = {
    "fr": {'play': 'Télécharger sur Google Play', 'join': 'Devenir testeur', 'subj': 'Devenir testeur : {app}', 'body': 'Bonjour,\n\nJe souhaite tester {app}.\nAdresse Gmail de mon téléphone Android : \n', 'any': 'les apps Ryuuku', 'tt': 'Testez nos apps avant tout le monde', 'ti': "Google demande 12 testeurs pendant 14 jours avant d'ouvrir une app au public. Un téléphone Android et une adresse Gmail suffisent.", 'ts': ["Écrivez-nous l'adresse Gmail de votre téléphone et l'app qui vous intéresse.", "Nous vous envoyons le lien Google Play pour installer l'app.", 'Gardez-la au moins 14 jours et dites-nous ce qui vous gêne.'], 'tn': 'Votre adresse sert uniquement à vous inscrire au test.'},
    "de": {'play': 'Bei Google Play herunterladen', 'join': 'Tester werden', 'subj': 'Tester werden: {app}', 'body': 'Guten Tag\n\nIch möchte {app} testen.\nGmail-Adresse meines Android-Telefons: \n', 'any': 'die Ryuuku-Apps', 'tt': 'Testen Sie unsere Apps vor allen anderen', 'ti': 'Google verlangt 12 Testpersonen während 14 Tagen, bevor eine App öffentlich wird. Ein Android-Telefon und eine Gmail-Adresse genügen.', 'ts': ['Schreiben Sie uns die Gmail-Adresse Ihres Telefons und welche App Sie interessiert.', 'Wir senden Ihnen den Google-Play-Link zur Installation.', 'Behalten Sie die App mindestens 14 Tage und sagen Sie uns, was Sie stört.'], 'tn': 'Ihre Adresse dient nur der Anmeldung zum Test.'},
    "en": {'play': 'Get it on Google Play', 'join': 'Become a tester', 'subj': 'Become a tester: {app}', 'body': 'Hello,\n\nI would like to test {app}.\nGmail address of my Android phone: \n', 'any': 'the Ryuuku apps', 'tt': 'Try our apps before everyone else', 'ti': 'Google requires 12 testers for 14 days before an app can go public. All you need is an Android phone and a Gmail address.', 'ts': ["Send us your phone's Gmail address and the app you are interested in.", 'We send you the Google Play link to install the app.', 'Keep it for at least 14 days and tell us what bothers you.'], 'tn': 'Your address is only used to sign you up for the test.'},
    "it": {'play': 'Scarica su Google Play', 'join': 'Diventa tester', 'subj': 'Diventare tester: {app}', 'body': 'Buongiorno,\n\nvorrei provare {app}.\nIndirizzo Gmail del mio telefono Android: \n', 'any': 'le app Ryuuku', 'tt': 'Prova le nostre app prima di tutti', 'ti': "Google richiede 12 tester per 14 giorni prima di aprire un'app al pubblico. Bastano un telefono Android e un indirizzo Gmail.", 'ts': ["Scrivici l'indirizzo Gmail del tuo telefono e l'app che ti interessa.", "Ti inviamo il link di Google Play per installare l'app.", 'Tienila almeno 14 giorni e dicci cosa non va.'], 'tn': 'Il tuo indirizzo serve solo per iscriverti al test.'},
}
for _l, _d in TEST.items():
    T[_l].update(_d)

CSS = """:root{--navy:#0B1F3B;--blue:#0D6EFD;--blue-deep:#0860D8;--turq:#14C3A2;--sky:#E7F2FF;
--bg:#F4F6F9;--card:#fff;--fg:#172B45;--head:#0B1F3B;--muted:#52627A;--line:#DCE5EF;--link:#0860D8;--shadow:0 8px 28px rgba(11,31,59,.08)}
@media (prefers-color-scheme:dark){:root{--bg:#08162B;--card:#0F2544;--fg:#E6EEF9;--head:#fff;--muted:#A9BAD3;--line:#21406A;--link:#7FB4FF;--sky:#132E54;--shadow:none}}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--fg);font:17px/1.6 Inter,"Segoe UI",Arial,sans-serif}
a{color:var(--link)}a:focus-visible{outline:3px solid var(--turq);outline-offset:3px;border-radius:6px}
.wrap{max-width:1040px;margin:0 auto;padding:0 20px}h1,h2,h3{color:var(--head)}
header.wrap{padding:16px 20px}header{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap}
.brand{display:flex;align-items:center;gap:8px;font-weight:750;font-size:1.45rem;letter-spacing:-.04em;text-decoration:none;color:var(--head)}
nav{display:flex;align-items:center;gap:4px;flex-wrap:wrap}
nav a{display:inline-block;min-width:44px;padding:9px 10px;text-align:center;border-radius:8px;color:var(--muted);text-decoration:none;font-size:.95rem;font-weight:500}
nav a:hover{background:var(--sky);color:var(--head)}nav a[aria-current]{background:var(--sky);color:var(--head);font-weight:650}
.hero{position:relative;overflow:hidden;border-radius:22px;padding:56px 44px 112px;background:linear-gradient(120deg,#0B1F3B 0%,#075A9B 58%,#0D6EFD 100%);color:#fff}
.hero .deco{position:absolute;left:0;bottom:0;width:100%;height:clamp(84px,38%,220px);object-fit:cover;object-position:right bottom;pointer-events:none}
.hero>div{position:relative}.kicker{display:flex;align-items:center;gap:10px;margin:0 0 14px;color:#CFE4FA;font-size:.8rem;font-weight:600;letter-spacing:.14em;text-transform:uppercase}
.kicker svg{width:18px;height:18px;flex:none}.hero h1{color:#fff;font-size:clamp(1.8rem,4.4vw,3rem);line-height:1.15;letter-spacing:-.02em;margin:0;max-width:20ch}
.bar{width:72px;height:6px;border-radius:3px;background:var(--turq);margin:22px 0}.lead{color:#EAF4FF;max-width:56ch;margin:0 0 28px}
.btn{display:inline-block;padding:12px 22px;border-radius:8px;background:#fff;color:#0B1F3B;font-weight:600;text-decoration:none}.btn:hover{background:#E7F2FF}
h2{font-size:1.35rem;letter-spacing:-.01em;margin:56px 0 18px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(280px,100%),1fr));gap:16px}
.app{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;display:flex;gap:14px;align-items:flex-start;box-shadow:var(--shadow)}
.app:hover{border-color:var(--blue)}.app img{width:60px;height:60px;border-radius:14px;flex:none}.app h3{margin:0 0 4px;font-size:1.05rem}
.app p{margin:0 0 8px;color:var(--muted);font-size:.93rem}.app a{display:inline-block;padding:4px 0;font-size:.93rem;font-weight:500}
.app .get{display:inline-block;margin:2px 14px 6px 0;padding:8px 14px;border-radius:8px;background:var(--blue-deep);color:#fff;font-weight:600;text-decoration:none}.app .get:hover{background:var(--navy)}
.test{margin-top:56px;background:var(--card);border:1px solid var(--line);border-radius:22px;padding:28px;box-shadow:var(--shadow)}.test h2{margin-top:0}.test ol{padding-left:22px}.test li{margin:6px 0}
.test .btn{background:var(--blue-deep);color:#fff;margin-top:6px}.test .btn:hover{background:var(--navy)}
.note{color:var(--muted);font-size:.9rem}
ul.p{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(220px,100%),1fr));gap:16px}
ul.p li{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;box-shadow:var(--shadow)}
ul.p svg{display:block;width:28px;height:28px;margin-bottom:10px;fill:none;stroke:var(--link);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
dl{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;margin:0}dt{color:var(--muted)}dd{margin:0;overflow-wrap:anywhere}.todo{color:var(--link);font-style:italic}
.foot{margin-top:56px;padding-top:20px;padding-bottom:32px;border-top:1px solid var(--line);color:var(--muted);font-size:.9rem}
@media (max-width:560px){.hero{padding:32px 22px 88px}}"""

FLAG = '<svg viewBox="0 0 32 32" role="img" aria-label="CH"><rect width="32" height="32" rx="6" fill="#DA291C"/><path d="M13 6h6v7h7v6h-7v7h-6v-7H6v-6h7z" fill="#fff"/></svg>'
# Icônes des quatre principes : appareil, pas de publicité, sauvegarde, achat unique
ICONS = ['<path d="M12 3 20 6v6c0 5-3.5 8-8 9-4.500-1-8-4-8-9V6z"/><path d="m8.5 12 2.5 2.5 4.500-5"/>',
         '<circle cx="12" cy="12" r="9"/><path d="m5.6 5.6 12.8 12.8"/>',
         '<path d="M12 4v11m-5-5 5 5 5-5M5 20h14"/>',
         '<path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.500" cy="8.5" r="1.300"/>']

def val(key, t):
    v = LEGAL[key]
    return html.escape(v) if v else f'<span class="todo">{t["todo"]}</span>'

def mail(t, app):
    return f'mailto:{LEGAL["email"]}?subject={quote(t["subj"].format(app=app))}&amp;body={quote(t["body"].format(app=app).replace(chr(10), chr(13) + chr(10)))}'

def button(k, name, t):
    pid, state = PLAY[k]
    if state == "prod":
        return f'<a class="get" href="https://play.google.com/store/apps/details?id={pid}">{t["play"]}</a>'
    if state == "test":
        return f'<a class="get" href="{mail(t, name)}" aria-label="{html.escape(t["join"] + " : " + name)}">{t["join"]}</a>'
    return ""

def page(lang):
    t = T[lang]; up = "../" if t["dir"] else ""
    cur = ' aria-current="page"'
    navl = " ".join(f'<a href="{up}{T[l]["dir"] or "./"}" lang="{l}"{cur if l == lang else ""}>{l.upper()}</a>' for l in T)
    cards = "\n".join(f'''<article class="app"><img src="{up}img/{k}.png" alt="" width="56" height="56">
<div><h3>{html.escape(n[lang] if isinstance(n, dict) else n)}</h3><p>{html.escape(d[lang])}</p>{button(k, n[lang] if isinstance(n, dict) else n, t)}<a href="{u}">{t["privacy"]}</a></div></article>''' for k, n, u, d in APPS)
    rows = [("legal_name", "legal_name"), ("address", "address"), ("ide", "ide")]
    dl = "".join(f"<dt>{t[lab]}</dt><dd>{val(k, t)}</dd>" for k, lab in rows if LEGAL[k])
    dl += f'<dt>{t["email"]}</dt><dd><a href="mailto:{LEGAL["email"]}">{LEGAL["email"]}</a></dd>'
    if LEGAL["phone"]: dl += f'<dt>{t["phone"]}</dt><dd>{html.escape(LEGAL["phone"])}</dd>'
    princ = "".join(f'<li><svg viewBox="0 0 24 24" aria-hidden="true">{i}</svg>{html.escape(x)}</li>' for i, x in zip(ICONS, t["p"]))
    test = "" if not any(st == "test" for _, st in PLAY.values()) else (
        f'<section class="test" id="test"><h2>{html.escape(t["tt"])}</h2><p>{html.escape(t["ti"])}</p><ol>'
        + "".join(f"<li>{html.escape(x)}</li>" for x in t["ts"])
        + f'</ol><a class="btn" href="{mail(t, t["any"])}">{t["join"]}</a><p class="note">{html.escape(t["tn"])}</p></section>')
    base = "https://" + LEGAL["domain"] + "/"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{base}{T[l]["dir"]}">' for l in T)
    return f'''<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ryuuku — {t["title"]}</title><meta name="description" content="{html.escape(t["lead"])}">
<link rel="canonical" href="{base}{t["dir"]}">{alts}<meta name="theme-color" content="#0B1F3B">
<meta property="og:type" content="website"><meta property="og:url" content="{base}{t["dir"]}"><meta property="og:title" content="Ryuuku — {html.escape(t["slogan"])}">
<meta property="og:description" content="{html.escape(t["lead"])}"><meta property="og:image" content="{base}brand/og.png">
<link rel="icon" href="{up}brand/favicon.svg" type="image/svg+xml"><link rel="icon" href="{up}brand/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{up}brand/apple-touch-icon.png"><style>{CSS}</style></head>
<body><header class="wrap"><a class="brand" href="{up}{t["dir"] or "./"}"><img src="{up}brand/ryuuku-symbol.svg" alt="" width="40" height="40">Ryuuku</a>
<nav><a href="#apps">Apps</a><a href="#contact">{t["contact"]}</a>{navl}</nav></header>
<main class="wrap"><section class="hero"><img class="deco" src="{up}brand/hero.svg" alt=""><div>
<p class="kicker">{t["kicker"]} {FLAG}</p><h1>{html.escape(t["slogan"])}</h1><div class="bar"></div>
<p class="lead">{html.escape(t["lead"])}</p><a class="btn" href="#apps">{t["see"]}</a></div></section>
<h2 id="apps">{t["apps"]}</h2><div class="grid">{cards}</div><p class="note">{t["beta"]}</p>
{test}
<h2>{t["principles"]}</h2><ul class="p">{princ}</ul>
<h2 id="contact">{t["contact"] if not LEGAL["legal_name"] else t["contact"] + " · " + t["legal"]}</h2><dl>{dl}</dl></main>
<footer class="foot wrap">© 2026 {html.escape(LEGAL["legal_name"] or LEGAL["brand"])}</footer></body></html>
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
