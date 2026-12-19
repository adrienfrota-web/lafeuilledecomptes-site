# -*- coding: utf-8 -*-
"""Génère le site statique LaFeuilleDeComptes (pages HTML, sitemap, robots).

Usage :
    SITE_CONTACT_EMAIL="ton-adresse" SITE_BASE_URL="https://ton-site" python3 build.py

- SITE_CONTACT_EMAIL : e-mail de contact affiché (mentions légales, contact, confidentialité).
  S'il est absent, un champ jaune [À COMPLÉTER] apparaît à la place.
- SITE_BASE_URL : URL publique du site (sitemap, balises Open Graph, données structurées).
Les informations non fournies sont marquées visiblement : classe .todo."""
import json, html, os, re
from PIL import Image

OUT = os.path.dirname(os.path.abspath(__file__))
BASE = os.environ.get("SITE_BASE_URL", "https://VOTRE-DOMAINE.example").rstrip("/")
EMAIL = os.environ.get("SITE_CONTACT_EMAIL", "").strip()
ETSY_SHOP = "https://lafeuilledecomptes.etsy.com/fr"
TODAY = "2026-12-19"
esc = lambda s: html.escape(s, quote=True)

def todo(t, kind=""):
    return ""

def mailto():
    return f'<a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a>' if EMAIL else ""

# ------------------------------------------------------------------ données
ETSY = {
 "budget-du-mois": "https://lafeuilledecomptes.etsy.com/fr/listing/4639504940/gratuit-budget-mensuel-excel-o-revenus",
 "lmnp": "https://lafeuilledecomptes.etsy.com/fr/listing/4639505307/simulateur-lmnp-excel-o-rentabilite",
 "couple": "https://lafeuilledecomptes.etsy.com/fr/listing/4639486624/budget-couple-excel-o-depenses-communes",
 "micro": "https://lafeuilledecomptes.etsy.com/fr/listing/4639483589/tableau-de-bord-micro-entrepreneur-excel",
 "mariage": "https://lafeuilledecomptes.etsy.com/fr/listing/4639475945/budget-mariage-excel-o-tableur-complet",
 "achat": "https://lafeuilledecomptes.etsy.com/fr/listing/4639457390/simulateur-achat-residence-principale",
}
DISC_CONSEIL = "Simulation pédagogique à partir des chiffres que tu saisis : ni conseil en investissement, ni conseil fiscal ou juridique, ni prévision de performance."
ETSY_QUOTE = "« Si vous avez acheté un fichier numérique pouvant être téléchargé instantanément, vous pouvez procéder au téléchargement depuis votre page Achats. »"
COMMON_INCLUS = [
    "Un fichier Excel (.xlsx), utilisable aussi dans Google Sheets",
    "Des cases jaunes à remplir, des cases grises qui se calculent seules",
    "Un mode d'emploi intégré au fichier",
    "Des captures avec des exemples fictifs : aucun chiffre réel",
]

P = [
 dict(slug="micro", file="micro-entrepreneur.html", name="Tableau de bord micro-entrepreneur", cat="Indépendant",
      price="14,99", pnum="14.99", tag="Cotisations, plafonds, TVA : tout est clair.",
      short="Suis ton chiffre d'affaires, tes cotisations, tes plafonds et ce qu'il te reste vraiment.",
      imgs=[("micro-cover.webp","Couverture « Tableau de bord micro-entrepreneur » : un homme souriant devant son ordinateur portable affichant un tableau de bord"),
            ("micro-accueil.webp","Capture du fichier : onglet Accueil avec le mode d'emploi en 5 étapes, la légende des cases et les points à savoir")],
      pour="Tu es micro-entrepreneur et tu veux suivre ton activité sans te perdre : encaissements, dépenses pro, cotisations, plafonds de chiffre d'affaires et franchise de TVA.",
      probleme="Voir d'un coup d'œil où tu en es par rapport aux plafonds, ce que tu paies en cotisations et ce qu'il te reste vraiment.",
      extra_inclus=["Les taux et plafonds 2026 sont sourcés dans l'onglet Paramètres (à vérifier chaque année)",
                    "Un journal de 500 encaissements et 300 lignes de dépenses pro",
                    "Plusieurs activités gérées en même temps (par exemple vente et prestations de services), avec leurs plafonds respectifs"],
      onglets=[("Accueil","Mode d'emploi en 5 étapes, légende des cases et points à savoir."),
               ("Paramètres","« Choisis l'année, ton option pour le versement libératoire, ta tranche d'impôt et, si tu en bénéficies, la date de début de l'ACRE. »"),
               ("Journal des encaissements","« Note chaque somme encaissée (hors taxes) avec son activité. Les cotisations et le net se calculent seuls. »"),
               ("Dépenses pro","« Note tes dépenses pour connaître ton résultat réel. »"),
               ("Suivi mensuel","« Vois le chiffre d'affaires, les prélèvements et le résultat mois par mois. »"),
               ("Synthèse","« Lis le tableau de bord : plafonds, franchise de TVA, résultat, provision d'impôt et alertes. »")],
      onglets_src="Descriptions reprises du mode d'emploi de l'onglet Accueil du fichier.",
      faq=[("Combien d'encaissements et de dépenses le fichier accepte-t-il ?","Le Journal accepte 500 encaissements et les Dépenses 300 lignes, d'après l'onglet Accueil du fichier."),
           ("Puis-je suivre plusieurs activités ?","Oui. Extrait de l'onglet Accueil : « Le fichier gère plusieurs activités en même temps (par exemple vente et prestations de services), avec leurs plafonds respectifs. »"),
           ("Est-ce que ça remplace ma déclaration ou mon comptable ?","Non. Extrait de l'onglet Accueil : « Fichier d'exemple : tout est fictif. Outil de suivi : il ne remplace pas ta déclaration à l'Urssaf ni l'avis d'un expert-comptable. »"),
           ("Les taux et plafonds sont-ils à jour ?","Extrait de l'onglet Accueil : « Les taux et plafonds 2026 sont sourcés dans l'onglet Paramètres : vérifie-les chaque année, ils évoluent. »")],
      related=["couple","budget-du-mois"], disc="Outil de suivi : il ne remplace ni ta déclaration à l'Urssaf, ni l'avis d'un expert-comptable.",
      lead_badge=None),
 dict(slug="couple", file="budget-couple.html", name="Budget couple", cat="Couple",
      price="14,99", pnum="14.99", tag="Dépenses communes, objectifs d'épargne, zéro dispute.",
      short="Le budget à deux : dépenses communes ou perso, qui a payé quoi, et objectifs d'épargne.",
      imgs=[("couple-cover.webp","Couverture « Budget couple » : un couple souriant regarde un ordinateur portable, avec une tirelire sur la table"),
            ("couple-journal.webp","Capture du fichier : journal des dépenses avec date, libellé, catégorie, montant, payé par et type Commun ou Perso"),
            ("couple-graphique.webp","Capture du fichier : graphique des revenus et des dépenses par mois")],
      pour="Tu es en couple et tu veux suivre vos dépenses à deux, sans tableau compliqué ni discussion à chaque fin de mois.",
      probleme="Savoir qui a payé quoi, séparer le commun du perso et suivre vos objectifs d'épargne dans un seul fichier.",
      extra_inclus=["Un journal des dépenses : date, libellé, catégorie, montant, payé par et type (Commun ou Perso)","Un graphique des revenus et des dépenses par mois"],
      onglets=None, onglets_note="Le journal explique : « Une ligne par dépense : date, libellé, catégorie, montant et qui a payé. Le type (Commun ou Perso) se déduit de la catégorie. »",
      faq=[("Le fichier distingue-t-il les dépenses communes et perso ?","Oui. Extrait du fichier : « Le type (Commun ou Perso) se déduit de la catégorie. »"),
           ("Peut-on indiquer qui a payé ?","Oui, le journal des dépenses comporte une colonne « Payé par ».")],
      related=["budget-du-mois","micro"], disc=None, lead_badge=None),
 dict(slug="budget-du-mois", file="mon-budget-du-mois.html", name="Mon budget du mois", cat="Budget perso",
      price="1,20", pnum="1.20", tag="La règle 50/30/20, prête à remplir.",
      short="Un budget mensuel simple : tu remplis les cases jaunes, la répartition 50 / 30 / 20 et ce qu'il te reste se calculent seuls.",
      imgs=[("budget-cover.webp","Couverture « Mon budget du mois » : un homme sourit en regardant son téléphone, avec un ruban « Gratuit » et la règle 50/30/20"),
            ("budget-mois.webp","Capture du fichier : tableau des revenus et des besoins avec les colonnes Prévu, Réel et Écart"),
            ("budget-repartition.webp","Capture du fichier : graphique de la répartition réelle face aux cibles Besoins, Envies et Épargne")],
      pour="Tu veux voir où passe ton argent chaque mois, sans te perdre dans un tableur complexe. C'est aussi le meilleur moyen de découvrir mes fichiers avant d'en acheter un autre.",
      probleme="Savoir si tes dépenses respectent les cibles de 50 % de besoins, 30 % d'envies et 20 % d'épargne.",
      extra_inclus=["Revenus, besoins (cible : 50 % des revenus) et envies (cible : 30 % des revenus), avec Prévu, Réel et Écart","Un graphique « Ta répartition réelle et les cibles »"],
      onglets=None, onglets_note=None,
      faq=[("C'est quoi la règle 50/30/20 ?","Une répartition de référence : 50 % des revenus pour les besoins, 30 % pour les envies, 20 % pour l'épargne. Le fichier compare ta répartition réelle à ces cibles.")],
      related=["couple","micro"], disc=None, lead_badge="Découverte"),
 dict(slug="mariage", file="budget-mariage.html", name="Budget mariage complet", cat="Mariage",
      price="14,99", pnum="14.99", tag="Garde le contrôle, profite du grand jour.",
      short="Un budget de mariage complet dans un seul fichier Excel et Google Sheets.",
      imgs=[("mariage-cover.webp","Couverture « Budget mariage complet » : un couple de mariés sourit devant une tablette affichant des graphiques")],
      pour="Tu prépares ton mariage et tu veux garder le contrôle de ton budget du début à la fin.",
      probleme="Suivre ton budget mariage sans mauvaise surprise.",
      extra_inclus=[],
      onglets="todo", onglets_note=None,
      faq=[],
      related=["couple","budget-du-mois"], disc=None, lead_badge=None),
 dict(slug="achat", file="simulateur-achat-residence-principale.html", name="Simulateur d'achat de résidence principale", cat="Immobilier",
      price="14,99", pnum="14.99", tag="Combien puis-je emprunter ? Réponse en 5 minutes.",
      short="Estime ta capacité d'achat d'une résidence principale à partir de tes chiffres.",
      imgs=[("achat-cover.webp","Couverture « Simulateur d'achat de résidence principale » : un couple tient les clés de sa maison devant un ordinateur portable")],
      pour="Tu prépares l'achat de ta résidence principale et tu veux une première estimation chiffrée.",
      probleme="Estimer ce que tu peux emprunter et acheter, à partir de tes propres chiffres.",
      extra_inclus=[],
      onglets="todo", onglets_note=None,
      faq=[("Est-ce un conseil financier ?","Non. "+DISC_CONSEIL)],
      related=["lmnp","couple"], disc=DISC_CONSEIL, lead_badge=None),
 dict(slug="lmnp", file="simulateur-lmnp.html", name="Simulateur LMNP", cat="Immobilier",
      price="14,99", pnum="14.99", tag="Micro-BIC ou réel ? Chiffre ta rentabilité.",
      short="Compare le micro-BIC et le régime réel pour un investissement locatif meublé et chiffre ta rentabilité.",
      imgs=[("lmnp-cover.webp","Couverture « Simulateur LMNP » : une femme tient une tablette et une clé devant un immeuble")],
      pour="Tu envisages un investissement locatif meublé (LMNP) et tu veux comparer les deux régimes fiscaux sur tes chiffres.",
      probleme="Comparer micro-BIC et régime réel et chiffrer ta rentabilité.",
      extra_inclus=[],
      onglets="todo", onglets_note=None,
      faq=[("Est-ce un conseil fiscal ?","Non. "+DISC_CONSEIL)],
      related=["achat","micro"], disc=DISC_CONSEIL, lead_badge=None),
]
BY = {p["slug"]: p for p in P}
SOON = [("famille", "Budget famille", "Un budget pour tout le foyer."),
        ("pret", "Renégocier ou rembourser son prêt ?", "Gain net, durée contre mensualité.")]

FAQ = [
 ("Où et comment je télécharge mon fichier ?",
  f"<p>L'achat se fait sur ma boutique Etsy. Le fichier se télécharge depuis ta page Achats Etsy. Extrait de l'aide d'Etsy : {ETSY_QUOTE}</p><p class=\"source\">Source : help.etsy.com/hc/fr/articles/115013196707.</p>"),
 ("Dans quels logiciels ça fonctionne ?",
  "<p>Chaque fichier est testé dans Excel et dans Google Sheets avant la mise en vente.</p>"),
 ("Faut-il maîtriser Excel ?", "<p>Non. Les cases jaunes sont à remplir, les cases grises se calculent seules, et un mode d'emploi est intégré au fichier, souvent dans l'onglet Accueil.</p>"),
 ("Mes données restent-elles chez moi ?",
  "<p>Je n'ai pas accès à ce que tu saisis dans ton exemplaire : le fichier t'appartient. Dans Excel, il reste sur ton ordinateur ; dans Google Sheets, la copie se trouve dans ton propre Drive.</p>"),
 ("Comment mettre à jour les taux et plafonds moi-même ?",
  f"<p>Dans le tableau de bord micro-entrepreneur, les taux et plafonds 2026 sont sourcés dans l'onglet Paramètres : « vérifie-les chaque année, ils évoluent » (extrait du fichier).</p>"),
 ("J'ai écrasé une formule ou une case par erreur, que faire ?",
  "<p>Les cases jaunes sont faites pour être modifiées, les cases grises non. Si tu as écrasé une formule, télécharge de nouveau le fichier d'origine depuis ta page Achats Etsy et recopie tes données dans les cases jaunes.</p>"),
 ("Une formule me semble fausse. Que faire ?", "<p>Écris-moi via la page <a href=\"contact.html\">Contact</a> avec ton cas. Je vérifie, je corrige et je t'envoie la version mise à jour. Voir aussi <a href=\"mises-a-jour.html\">Mises à jour</a>.</p>"),
 ("Puis-je me faire rembourser ou me rétracter ?",
  f"<p>L'achat se fait sur Etsy : les conditions de remboursement et de rétractation pour un fichier numérique dépendent des règles d'Etsy pour les fichiers numériques. Si un fichier pose problème, écris-moi via la page <a href=\"contact.html\">Contact</a> : je cherche une solution avec toi.</p>"),
 ("Un simulateur, est-ce un conseil ?", f"<p>Non. {DISC_CONSEIL} Pour une décision importante, rapproche-toi d'un professionnel (comptable, conseiller en investissements financiers, notaire).</p>"),
 ("Les chiffres des captures sont-ils réels ?", "<p>Non : les captures montrent des exemples fictifs, pour que tu voies le fichier en fonctionnement.</p>"),
 ("Puis-je partager ou revendre les fichiers ?", "<p>Non. La licence est personnelle. Les règles complètes sont sur la page <a href=\"licence.html\">Licence d'utilisation</a>.</p>"),
 ("Un modèle dont j'ai besoin n'existe pas ?", "<p>Budget famille et « Renégocier ou rembourser son prêt ? » sont en préparation, sans date annoncée : tu peux t'inscrire à la <a href=\"index.html#attente\">liste d'attente</a>. Pour une autre idée, écris-moi via <a href=\"contact.html\">Contact</a>.</p>"),
 ("Comment devenir testeur ?", "<p>Le programme testeurs est limité à 15 places. Le formulaire est sur la page <a href=\"testeurs.html\">Programme testeurs</a>.</p>"),
]

# ------------------------------------------------------------------ gabarit
HOT = r"""<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>"""

NAV = [("index.html#modeles", "Modèles", "modeles"), ("index.html#quiz", "Quel fichier ?", "quiz"),
       ("a-propos.html", "À propos", "a-propos.html"), ("faq.html", "FAQ", "faq.html"), ("contact.html", "Contact", "contact.html")]

def head(title, desc, fname, ld=None, og="img/og.jpg"):
    url = BASE + "/" + ("" if fname == "index.html" else fname)
    ldj = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (ld or []))
    contact = f' data-contact="{esc(EMAIL)}"' if EMAIL else ""
    return f"""<!DOCTYPE html>
<html lang="fr"{contact}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="claude:search" content="{esc(desc)}">
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="LaFeuilleDeComptes">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{BASE}/{og}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/png" href="img/favicon.png"><link rel="apple-touch-icon" href="img/logo-180.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700;800&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="css/style.css">
{ldj}
</head>
"""

def header(active="", sticky=False):
    links = "".join(f'<a href="{h}"{(" aria-current=" + chr(34) + "page" + chr(34)) if a == active else ""}>{t}</a>' for h, t, a in NAV)
    return f"""<body{' class="has-sticky"' if sticky else ''}>
<a class="skip" href="#main">Aller au contenu</a>
<div class="bar">Boutique LaFeuilleDeComptes sur Etsy · téléchargement depuis ta page Achats</div>
<header class="top"><div class="wrap nav">
<a href="index.html" class="logo"><img src="img/marque.png" alt="" width="44" height="38">LaFeuilleDeComptes</a>
<button class="burger" id="menu" aria-label="Menu" aria-expanded="false" aria-controls="nav">☰</button>
<nav id="nav" aria-label="Navigation principale">{links}</nav>
</div></header>
<main id="main">
"""

def footer():
    return f"""</main>
<footer class="site"><div class="wrap">
<div class="fg">
<div><a href="index.html" class="logo"><img src="img/marque.png" alt="" width="44" height="38">LaFeuilleDeComptes</a>
<p style="margin-top:12px;max-width:300px">Vos modèles Excel pour mieux planifier.</p>
<p style="margin-top:10px"><a href="{ETSY_SHOP}" rel="noopener" target="_blank">Boutique sur Etsy ↗</a></p></div>
<div><h4>Modèles</h4><a href="index.html#modeles">Tous les modèles</a><a href="index.html#exemple">Voir un exemple</a><a href="testeurs.html">Programme testeurs</a><a href="mises-a-jour.html">Mises à jour</a></div>
<div><h4>Aide</h4><a href="faq.html">FAQ</a><a href="contact.html">Contact</a><a href="a-propos.html">À propos</a></div>
<div><h4>Informations</h4><a href="mentions-legales.html">Mentions légales</a><a href="conditions.html">Conditions d'achat</a><a href="licence.html">Licence d'utilisation</a><a href="confidentialite.html">Confidentialité</a></div>
</div>
<p class="legal">Les fichiers sont des outils de suivi et de simulation à visée pédagogique. Ils ne constituent ni un conseil en investissement, ni une prévision de la performance future de tes placements, ni un conseil juridique, fiscal ou comptable. Les résultats dépendent des données que tu saisis. Les captures montrent des exemples fictifs. Les achats se font sur Etsy. Ce site n'utilise aucun cookie de suivi.</p>
</div></footer>
<script src="js/main.js"></script>
"""

def page(fname, title, desc, body, active="", ld=None, forms=False, sticky=None, og="img/og.jpg"):
    s = head(title, desc, fname, ld, og) + header(active, bool(sticky)) + body + footer()
    if sticky: s += sticky
    if forms: s += HOT
    s += "\n</body>\n</html>\n"
    s = re.sub(r"<(p|li)( class=\"[^\"]*\")?>\s*</\1>", "", s)
    open(os.path.join(OUT, fname), "w", encoding="utf-8").write(s)

def priceblock(p):
    if p["price"]:
        return f'<span class="price">{p["price"]} €<small>sur Etsy</small></span>'
    return '<span class="price na">Voir le prix sur Etsy</span>'

def img(f, alt, lazy=True, cls=""):
    with Image.open(os.path.join(OUT, "img", f)) as im:
        dims = f' width="{im.width}" height="{im.height}"'
    lz = ' loading="lazy"' if lazy else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="img/{f}" alt="{esc(alt)}"{dims}{lz}{c}>'

def card(p):
    badge = f'<span class="badge disc">{p["lead_badge"]}</span>' if p["lead_badge"] else ""
    f, alt = p["imgs"][0]
    return f"""<article class="card" data-cat="{p['cat']}">{badge}
<a class="cover" href="{p['file']}" tabindex="-1" aria-hidden="true">{img(f, alt)}</a>
<div class="body"><div class="ctag">{p['cat']}</div>
<h3><a href="{p['file']}">{p['name']}</a></h3><p>{p['short']}</p>
<div class="buy">{priceblock(p)}<a class="btn primary sm" href="{p['file']}">Voir le modèle</a></div></div></article>"""

def soon_card(sid, name, sub):
    return f"""<article class="card" data-cat="Bientôt"><span class="badge soon">Bientôt</span>
<div class="cover"><div class="ph"><h4>{name}</h4><hr><p>{sub}</p><span>Modèle Excel &amp; Google Sheets</span></div></div>
<div class="body"><div class="ctag">En préparation</div><h3>{name}</h3><p>Pas de date annoncée. Laisse ton e-mail pour être prévenu(e) à la sortie.</p>
<div class="buy"><span class="price na">Pas encore disponible</span><a class="btn ghost sm" href="#attente" data-wait="{sid}">Me prévenir</a></div></div></article>"""

def checkbox(id_, name, text, required=True):
    return f'<label class="chk" for="{id_}"><input type="checkbox" id="{id_}" name="{name}" value="oui"{" required" if required else ""}><span>{text}</span></label>'

def hp(id_):
    return f'<div class="hp" aria-hidden="true"><label for="{id_}">Ne pas remplir</label><input type="text" id="{id_}" name="website" tabindex="-1" autocomplete="off"></div>'

PRIV = '<a href="confidentialite.html">politique de confidentialité</a>'

# ------------------------------------------------------------------ accueil
def build_index():
    org = {"@context": "https://schema.org", "@type": "Organization", "name": "LaFeuilleDeComptes",
           "url": BASE + "/", "logo": BASE + "/img/logo-180.png", "sameAs": ["https://lafeuilledecomptes.etsy.com"]}
    if EMAIL: org["email"] = EMAIL
    cats = [("Budget perso", "Budget perso", "Disponible", '<circle cx="24" cy="24" r="16"/><path d="M24 14v20M18 19c0-3 12-3 12 1s-12 3-12 7 12 4 12 1"/>'),
            ("Couple", "Budget couple", "Disponible", '<path d="M24 40S6 29 6 17a9 9 0 0 1 18-2 9 9 0 0 1 18 2c0 12-18 23-18 23z"/>'),
            ("Mariage", "Budget mariage", "Disponible", '<circle cx="18" cy="28" r="10"/><circle cx="31" cy="28" r="10"/><path d="m14 12 3-5h6l3 5-6 5z"/>'),
            ("Immobilier", "Projet immobilier", "Disponible", '<path d="M6 24 24 8l18 16M11 21v19h26V21"/><path d="M20 40V28h8v12"/>'),
            ("Indépendant", "Indépendant", "Disponible", '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="10"/><circle cx="24" cy="24" r="3"/>'),
            ("Famille", "Budget famille", "Bientôt", '<circle cx="14" cy="14" r="5"/><circle cx="34" cy="14" r="5"/><circle cx="24" cy="26" r="4"/><path d="M5 38c0-8 4-12 9-12s9 4 9 12M25 38c0-8 4-12 9-12s9 4 9 12"/>')]
    cat_html = "".join(
        f'<a class="cat" href="{"#attente" if c=="Famille" else "#modeles"}" data-cat-link="{c}"><svg viewBox="0 0 48 48" aria-hidden="true">{s}</svg><b>{n}</b><small>{st}</small></a>'
        for c, n, st, s in cats)
    order = ["micro", "couple", "budget-du-mois", "mariage", "achat", "lmnp"]
    cards = "".join(card(BY[s]) for s in order) + "".join(soon_card(*s) for s in SOON)
    chips = "".join(f'<button class="chip" data-c="{c}" aria-pressed="{"true" if c=="Tout" else "false"}">{c}</button>'
                    for c in ["Tout", "Budget perso", "Couple", "Mariage", "Immobilier", "Indépendant"])
    quiz = [("Je veux suivre mon budget du mois", "Mon budget du mois", "mon-budget-du-mois.html"),
            ("On gère les dépenses à deux", "Budget couple", "budget-couple.html"),
            ("Je suis micro-entrepreneur", "Tableau de bord", "micro-entrepreneur.html"),
            ("Je prépare mon mariage", "Budget mariage", "budget-mariage.html"),
            ("Je prépare l'achat de ma résidence principale", "Simulateur d'achat", "simulateur-achat-residence-principale.html"),
            ("J'étudie un investissement locatif meublé", "Simulateur LMNP", "simulateur-lmnp.html")]
    qa = "".join(f'<a href="{u}">{q}<span>{n} →</span></a>' for q, n, u in quiz)
    faq_html = "".join(f"<details><summary>{q}</summary>{a}</details>" for q, a in FAQ[:5])
    body = f"""
<section class="hero"><div class="wrap">
<div><div class="eyebrow">Excel &amp; Google Sheets · en français</div>
<h1>Tes finances, <em>enfin</em> sous contrôle.</h1>
<p class="lead">Des modèles Excel et Google Sheets clairs, prêts à remplir, pour piloter ton budget, tes dépenses à deux ou ton activité d'indépendant. Tu saisis, le fichier calcule et te montre où tu en es.</p>
<div class="cta"><a class="btn primary" href="#modeles">Voir les modèles</a><a class="btn ghost" href="#quiz">Quel fichier choisir ?</a></div>
<ul class="proof"><li>Testé dans Excel et Google Sheets</li><li>Mode d'emploi intégré</li><li>Achat sur Etsy</li></ul></div>
<div class="stack">
{img("micro-cover.webp","Couverture « Tableau de bord micro-entrepreneur » : un homme souriant devant son ordinateur portable", lazy=False, cls="a")}
{img("micro-accueil.webp","Capture du fichier : onglet Accueil du tableau de bord micro-entrepreneur avec le mode d'emploi", lazy=False, cls="b")}
</div></div></section>

<div class="trust"><div class="wrap"><ul>
<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13 2 4 14h7l-1 8 9-12h-7z"/></svg><span><b>Téléchargement instantané</b>Depuis ta page Achats Etsy</span></li>
<li><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 10h18M9 4v16"/></svg><span><b>Prêt à remplir</b>Cases jaunes, calculs automatiques</span></li>
<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg><span><b>Testé</b>Dans Excel et Google Sheets</span></li>
<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16v11H8l-4 4z"/></svg><span><b>Une question ?</b><a href="contact.html" style="text-decoration:underline">Écris-moi</a></span></li>
</ul></div></div>

<section id="categories"><div class="wrap">
<div class="sh"><div class="eyebrow">Par projet de vie</div><h2>Trouve le modèle qui te correspond</h2></div>
<div class="cats">{cat_html}</div></div></section>

<section id="modeles" style="padding-top:10px"><div class="wrap">
<div class="sh"><div class="eyebrow">La boutique</div><h2>Les modèles</h2><p>Clique sur un modèle pour voir les captures et le détail. L'achat se fait sur Etsy.</p></div>
<div class="filters" role="group" aria-label="Filtrer par catégorie">{chips}</div>
<div class="grid">{cards}</div></div></section>

<section id="quiz" style="padding-top:10px"><div class="wrap"><div class="quiz">
<div><div class="eyebrow">Tu hésites ?</div><h2>Quel fichier pour quel besoin ?</h2><p>Choisis ta situation, on t'ouvre le bon modèle.</p></div>
<div class="qa">{qa}</div></div></div></section>

<section id="exemple" class="band"><div class="wrap two">
<div><div class="eyebrow">Voir un exemple avant d'acheter</div><h2>Essaie « Mon budget du mois »</h2>
<p>Un fichier simple pour découvrir ma façon de construire les modèles : cases jaunes à remplir, calculs automatiques et règle 50/30/20.</p>
<p>Reçois-le par e-mail, ou récupère-le directement sur <a href="{ETSY['budget-du-mois']}" rel="noopener" target="_blank" style="text-decoration:underline">sa fiche Etsy</a>.</p></div>
<form class="f" data-form="exemple">
<div><label for="ex-email">Ton e-mail</label><input type="email" id="ex-email" name="email" required autocomplete="email"></div>
{checkbox("ex-consent","consentement","J'accepte que mon e-mail soit utilisé pour m'envoyer le fichier « Mon budget du mois ». Détails dans la "+PRIV+".")}
{checkbox("ex-news","newsletter","(Facultatif) Je souhaite aussi être prévenu(e) des nouveaux modèles. Je peux me désinscrire à tout moment.", required=False)}
{hp("ex-hp")}
<button class="btn primary" type="submit">Recevoir le fichier</button>
<div class="form-msg" role="status"></div></form></div></section>

<section id="methode"><div class="wrap two">
<div><div class="eyebrow">Pourquoi LaFeuilleDeComptes</div><h2>Des fichiers qui répondent, pas des tableaux vides.</h2>
<p>Tu saisis tes chiffres dans les cases jaunes et tu lis un résultat : ce qu'il te reste, où tu dépasses, quel plafond approche.</p></div>
<ul class="ticks">
<li>Des modèles éprouvés.</li>
<li>Cases jaunes à remplir, calculs automatiques.</li>
<li>Un mode d'emploi intégré au fichier, souvent dans l'onglet Accueil.</li>
<li>Chaque fichier est testé dans Excel et dans Google Sheets avant la mise en vente.</li>
<li>Des exemples fictifs dans les captures : aucun chiffre réel.</li>
<li>Pour le tableau de bord micro-entrepreneur : taux et plafonds 2026 sourcés dans l'onglet Paramètres.</li>
<li>Des outils de suivi et de simulation, pas du conseil.</li></ul></div>
<div class="wrap"><div class="banner">{img("banniere.webp","LaFeuilleDeComptes, vos modèles Excel pour mieux planifier : budget mariage, couple, famille, projet immobilier et bien plus")}</div></div></section>

<section class="band"><div class="wrap">
<div class="sh"><div class="eyebrow">Simple</div><h2>Comment ça marche</h2></div>
<ol class="steps">
<li class="step"><div class="n">1</div><h3>Tu choisis</h3><p>Le modèle qui correspond à ton besoin, sur ce site ou directement sur Etsy.</p></li>
<li class="step"><div class="n">2</div><h3>Tu achètes sur Etsy</h3><p>Le paiement se fait sur ma boutique Etsy, LaFeuilleDeComptes.</p></li>
<li class="step"><div class="n">3</div><h3>Tu télécharges et tu remplis</h3><p>Le fichier se télécharge depuis ta page Achats Etsy. Remplis les cases jaunes, le reste se calcule.</p></li></ol>
<p class="source">Source Etsy : {ETSY_QUOTE} (help.etsy.com/hc/fr/articles/115013196707)</p></div></section>

<section id="attente"><div class="wrap"><div class="panel">
<div class="eyebrow">Prochains modèles</div><h2>Préviens-moi à la sortie</h2>
<p>Budget famille et « Renégocier ou rembourser son prêt ? » sont en préparation. Je n'annonce aucune date : laisse ton e-mail et je te préviens quand l'un d'eux sort.</p>
<form class="f" data-form="waitlist">
<div><label for="wl-modele">Quel modèle t'intéresse ?</label><select id="wl-modele" name="modele">
<option value="famille">Budget famille</option><option value="pret">Renégocier ou rembourser son prêt ?</option><option value="autre">Autre idée (précise-la via la page Contact)</option></select></div>
<div><label for="wl-email">Ton e-mail</label><input type="email" id="wl-email" name="email" required autocomplete="email"></div>
{checkbox("wl-consent","consentement","J'accepte d'être contacté(e) par e-mail pour être prévenu(e) de la sortie de ce modèle. Détails dans la "+PRIV+".")}
{hp("wl-hp")}
<button class="btn primary" type="submit">Me prévenir</button><div class="form-msg" role="status"></div></form></div></div></section>

<section id="avis" style="padding-top:0"><div class="wrap"><div class="panel" style="text-align:center">
<div class="eyebrow">Avis clients</div><h2>Les premiers avis arrivent</h2>
<p style="margin-inline:auto">Je n'affiche aucun avis que je n'ai pas reçu. Je cherche des testeurs : tu reçois un fichier et tu me dis honnêtement ce qui marche et ce qui coince. Les avis publiés le seront sans retouche.</p>
<div class="counter" data-places></div><br><a class="btn ghost" href="testeurs.html">Devenir testeur</a></div></div></section>

<section id="faq" style="padding-top:0"><div class="wrap">
<div class="sh" style="text-align:center"><h2>Questions fréquentes</h2></div>
<div class="faq">{faq_html}<p style="margin-top:20px;text-align:center"><a class="btn ghost" href="faq.html">Toutes les questions</a></p></div></div></section>
"""
    page("index.html", "LaFeuilleDeComptes — Modèles Excel et Google Sheets pour mieux planifier",
         "Modèles Excel et Google Sheets en français : budget du mois, budget couple, mariage, achat immobilier, LMNP et tableau de bord micro-entrepreneur. Testés dans Excel et Google Sheets, achat sur Etsy.",
         body, ld=[org], forms=True)

def build_faq():
    items = "".join(f"<details><summary>{q}</summary>{a}</details>" for q, a in FAQ)
    ld = [{"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": html.unescape(re.sub(r"<[^>]+>", "", a))}}
        for q, a in FAQ if 'class="todo"' not in a]}]
    body = f"""<div class="wrap narrow"><div class="page-h"><h1>Questions fréquentes</h1><p>Tout ce qu'il faut savoir avant et après l'achat.</p></div>
<div class="faq" style="margin:0">{items}</div><p style="margin:28px 0 60px">Une autre question ? <a href="contact.html" style="text-decoration:underline">Écris-moi</a>.</p></div>"""
    page("faq.html", "FAQ — LaFeuilleDeComptes", "Questions fréquentes sur les modèles Excel LaFeuilleDeComptes : téléchargement, compatibilité Excel et Google Sheets, mises à jour, remboursement, licence.", body, "faq.html", ld=ld)

# ------------------------------------------------------------------ pages produit
def build_product(p):
    imgs = p["imgs"]
    thumbs = ""
    if len(imgs) > 1:
        thumbs = '<div class="thumbs">' + "".join(
            f'<button type="button" data-src="img/{f}" data-alt="{esc(a)}"{(" aria-current=" + chr(34) + "true" + chr(34)) if i == 0 else ""} aria-label="Voir la capture {i+1}">{img(f, a)}</button>'
            for i, (f, a) in enumerate(imgs)) + "</div>"
    f0, a0 = imgs[0]
    inclus = "".join(f"<li>{x}</li>" for x in COMMON_INCLUS + p["extra_inclus"])
    if p["onglets"] == "todo":
        onglets = ""
    elif p["onglets"]:
        onglets = '<div class="tabs">' + "".join(f"<div><b>{n}</b><span>{d}</span></div>" for n, d in p["onglets"]) + "</div>"
        onglets += f'<p class="source">{p["onglets_src"]}</p>'
    else:
        onglets = f'<p>{p["onglets_note"]}</p>' if p.get("onglets_note") else ""
    onglets_block = f'<div class="block"><h2>Les onglets du fichier</h2>{onglets}</div>' if onglets else ""
    base_faq = [("Dans quels logiciels ça fonctionne ?", "Chaque fichier est testé dans Excel et dans Google Sheets avant la mise en vente."),
                ("Où je télécharge le fichier ?", "Après l'achat sur Etsy, depuis ta page Achats Etsy.")]
    faq = "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in p["faq"] + base_faq)
    rel = "".join(card(BY[s]) for s in p["related"])
    disc = f'<div class="note">{p["disc"]}</div>' if p["disc"] else ""
    buy = f'<a class="btn primary" href="{ETSY[p["slug"]]}" rel="noopener" target="_blank">Acheter sur Etsy ↗</a>'
    badge = f' <span class="badge disc" style="position:static;display:inline-block">{p["lead_badge"]}</span>' if p["lead_badge"] else ""
    no_price = " Le prix exact est affiché sur la fiche Etsy." if not p["price"] else ""
    body = f"""<div class="wrap">
<nav class="crumbs" aria-label="Fil d'Ariane"><a href="index.html">Accueil</a> › <a href="index.html#modeles">Modèles</a> › {p['name']}</nav>
<div class="pd"><div class="gal"><div class="main"><img id="gal-main" src="img/{f0}" alt="{esc(a0)}"></div>{thumbs}</div>
<div class="info"><div class="ctag">{p['cat']}</div><h1>{p['name']}</h1><p class="tag">{p['tag']}</p>
<div>{priceblock(p)}{badge}</div>
<div class="buy">{buy}</div>
<p class="hint">Tu seras redirigé vers Etsy pour le paiement et le téléchargement.{no_price}</p>
{disc}</div></div>
<div class="block"><div class="cols"><div><h2>Pour qui ?</h2><p>{p['pour']}</p></div><div><h2>Le problème résolu</h2><p>{p['probleme']}</p></div></div></div>
<div class="block"><h2>Ce qui est inclus</h2><ul class="ticks">{inclus}</ul></div>
{onglets_block}
<div class="block"><h2>Compatibilité</h2><p>Chaque fichier est testé dans Excel et dans Google Sheets avant la mise en vente.</p></div>
<div class="block"><h2>Questions sur ce modèle</h2><div class="faq" style="margin:0">{faq}</div></div>
<div class="block"><h2>À associer avec</h2><div class="grid">{rel}</div></div>
<div class="block" style="text-align:center"><h2>Prêt à l'essayer ?</h2><div class="buy" style="justify-content:center">{buy}</div><p class="hint">Les captures montrent des exemples fictifs. Outil de suivi et de simulation, pas du conseil.</p></div>
</div>"""
    sticky = f'<div class="stickybuy"><div><b>{p["name"]}</b><br>{priceblock(p)}</div>{buy}</div>'
    prod = {"@context": "https://schema.org", "@type": "Product", "name": p["name"], "description": p["short"],
            "image": [f"{BASE}/img/{f}" for f, _ in imgs], "brand": {"@type": "Brand", "name": "LaFeuilleDeComptes"},
            "category": "Modèle Excel et Google Sheets"}
    if p["pnum"]:
        prod["offers"] = {"@type": "Offer", "url": ETSY[p["slug"]], "priceCurrency": "EUR", "price": p["pnum"],
                          "availability": "https://schema.org/InStock"}
    page(p["file"], f"{p['name']} — Modèle Excel et Google Sheets | LaFeuilleDeComptes",
         f"{p['name']} : {p['short']} Modèle Excel et Google Sheets, mode d'emploi intégré, achat sur Etsy.",
         body, "", ld=[prod], sticky=sticky, og="img/" + f0)

# ------------------------------------------------------------------ pages de texte
DRAFT = '<div class="draft-note"><b>Brouillon à faire relire</b> par un juriste ou un comptable : ce texte n\'est pas un avis juridique. Les champs jaunes sont à compléter. Supprime cette note avant la mise en ligne.</div>'

def text_page(fname, title, h1, lead, inner, desc, active=""):
    body = f'<div class="wrap narrow"><div class="page-h"><h1>{h1}</h1><p>{lead}</p></div><div class="prose">{inner}</div></div>'
    page(fname, title + " — LaFeuilleDeComptes", desc, body, active)

def _old_build_texts():
    ml = f"""{DRAFT}
<p class="source">Point de départ (Service Public, extrait fourni, non revérifié le {TODAY}) : « Les mentions légales font partie des mentions obligatoires sur tout site internet professionnel et doivent être facilement accessibles. » (entreprendre.service-public.gouv.fr/vosdroits/F23455). Autre source indiquée : economie.gouv.fr/entreprises/site-internet-mentions-obligatoires.</p>
<h2>Éditeur du site</h2>
<dl><dt>Nom commercial</dt><dd>LaFeuilleDeComptes</dd>
<dt>Éditeur</dt><dd>{todo("Prénom NOM de l'entrepreneur individuel")}, micro-entrepreneur (entrepreneur individuel)</dd>
<dt>SIREN</dt><dd>109 084 913</dd>
<dt>SIRET</dt><dd>109 084 913 00010</dd>
<dt>Adresse</dt><dd>{todo("adresse postale professionnelle (ou de domiciliation)")}</dd>
<dt>E-mail</dt><dd>{mailto()}</dd>
<dt>Directeur de la publication</dt><dd>{todo("nom, en principe l'éditeur lui-même")}</dd></dl>
<h2>TVA</h2>
<p>{todo("si tu es en franchise en base de TVA, garde la mention : « TVA non applicable, article 293 B du CGI » ; sinon indique le numéro de TVA. Source indiquée : entreprendre.service-public.gouv.fr/vosdroits/F37351 (non revérifiée). La TVA sur les ventes de fichiers numériques à des particuliers de l'UE est à faire confirmer par un comptable","À CONFIRMER")}</p>
<h2>Hébergement</h2>
<p>{todo("hébergeur définitif. Si GitHub Pages : GitHub, Inc., adresse à reprendre depuis la documentation officielle de GitHub (non vérifiée ici)","À VÉRIFIER")}</p>
<h2>Vente des modèles</h2>
<p>Les modèles sont vendus sur la boutique Etsy LaFeuilleDeComptes. Les conditions applicables à l'achat sont décrites dans les <a href="conditions.html">conditions d'achat</a>.</p>
<h2>Médiation de la consommation</h2>
<p>{todo("nom et coordonnées du médiateur de la consommation retenu (à demander à l'éditeur ; obligation à vérifier auprès d'une source officielle, par exemple donneespersonnelles.fr/mediation-consommation, source secondaire non vérifiée)")}</p>
<h2>Propriété intellectuelle</h2>
<p>Les textes, modèles, images et captures du site sont protégés. Leur reproduction ou revente est interdite sans autorisation écrite. Voir la <a href="licence.html">licence d'utilisation</a>.</p>
<h2>Responsabilité</h2>
<p>Les modèles sont des outils de suivi et de simulation à visée pédagogique. Ils ne constituent ni un conseil en investissement, ni un conseil juridique, fiscal ou comptable, ni une prévision de performance. Les résultats dépendent des données saisies.</p>
<h2>Données personnelles et cookies</h2>
<p>Voir la <a href="confidentialite.html">politique de confidentialité</a>. Ce site n'utilise aucun cookie de suivi.</p>"""
    text_page("mentions-legales.html", "Mentions légales", "Mentions légales", "Qui édite ce site et comment me joindre.", ml,
              "Mentions légales du site LaFeuilleDeComptes : éditeur, SIRET, contact, hébergement et responsabilité.")
    cg = f"""{DRAFT}
<p>Ces conditions décrivent l'achat et l'utilisation des modèles LaFeuilleDeComptes. Les ventes sont réalisées sur Etsy : les conditions d'Etsy s'appliquent à la commande, au paiement et à la facturation.</p>
<h2>1. Produits</h2><p>Les produits sont des fichiers numériques (modèles Excel, utilisables aussi dans Google Sheets), livrés par téléchargement. Aucun support physique n'est envoyé.</p>
<h2>2. Commande, prix et paiement</h2><p>La commande et le paiement se font sur la boutique Etsy LaFeuilleDeComptes. Le prix applicable est celui affiché sur la fiche Etsy au moment de la commande. {todo("TTC ou TVA non applicable, selon ton statut de TVA")}</p>
<h2>3. Livraison</h2><p>Le fichier se télécharge depuis ta page Achats Etsy. Extrait de l'aide d'Etsy (extrait fourni, non revérifié le {TODAY}) : {ETSY_QUOTE}</p>
<h2>4. Licence d'utilisation</h2><p>Voir la page <a href="licence.html">Licence d'utilisation</a> : usage personnel et du foyer, pas de revente ni de partage.</p>
<h2>5. Droit de rétractation et remboursement</h2><p>{todo("rédiger la politique applicable. Point de départ (Justice.fr, extrait fourni, non revérifié) : contenu numérique « dont l'exécution a commencé avec votre accord et pour lequel vous avez renoncé à votre droit de rétractation ». Comme l'achat se fait sur Etsy, vérifier comment Etsy recueille cet accord ; si un paiement direct est ajouté un jour, prévoir une case à cocher au moment de l'achat (à faire valider par un juriste)")}</p>
<h2>6. Garantie légale de conformité</h2><p>{todo("rédiger l'information sur la garantie légale de conformité applicable aux contenus numériques, avec la source officielle (non vérifiée ici)","À VÉRIFIER")}</p>
<h2>7. Support et mises à jour</h2><p>Une question ou une formule qui te semble fausse ? Écris via la page <a href="contact.html">Contact</a>. Je vérifie, je corrige et j'envoie la version mise à jour. Les années des paramètres sont indiquées sur la page <a href="mises-a-jour.html">Mises à jour</a>.</p>
<h2>8. Nature des fichiers</h2><p>Les fichiers sont des outils de suivi et de simulation à visée pédagogique : ni conseil en investissement, ni conseil juridique, fiscal ou comptable, ni prévision de performance.</p>
<h2>9. Médiation</h2><p>{todo("médiateur de la consommation : nom et coordonnées (même information que dans les mentions légales)")}</p>
<h2>10. Droit applicable</h2><p>{todo("à faire relire : droit français et juridiction compétente","À FAIRE RELIRE")}</p>"""
    text_page("conditions.html", "Conditions d'achat", "Conditions d'achat et d'utilisation", "Comment l'achat et l'utilisation des modèles fonctionnent.", cg,
              "Conditions d'achat et d'utilisation des modèles Excel LaFeuilleDeComptes : achat sur Etsy, téléchargement, licence, support et mises à jour.")
    lic = f"""{DRAFT}
<h2>Ce que tu peux faire</h2>
<ul><li>Utiliser le fichier pour ton usage personnel et celui de ton foyer.</li>
<li>Remplir les cases jaunes avec tes propres données.</li>
<li>{todo("autorisations à confirmer : modification de ton exemplaire pour ton usage ; usage pour ta propre activité (tableau de bord micro-entrepreneur)","À CONFIRMER")}</li></ul>
<h2>Ce que tu ne peux pas faire</h2>
<ul><li>Revendre le fichier, seul ou dans un pack.</li><li>Le partager, le publier ou le distribuer, même gratuitement.</li>
<li>Le présenter comme ta propre création.</li></ul>
<p>Une licence = un acheteur et son foyer. Si tu as un doute, écris via la page <a href="contact.html">Contact</a>.</p>"""
    text_page("licence.html", "Licence d'utilisation", "Licence d'utilisation", "Ce que ton achat te permet de faire avec les fichiers.", lic,
              "Licence d'utilisation des modèles Excel LaFeuilleDeComptes : usage personnel et foyer, revente et partage interdits.")
    conf = f"""{DRAFT}
<h2>Qui est responsable ?</h2><p>LaFeuilleDeComptes ({todo("Prénom NOM")}, SIRET 109 084 913 00010). Contact : {mailto()}.</p>
<h2>Quelles données, pourquoi, combien de temps ?</h2>
<table><tr><th>Formulaire</th><th>Données</th><th>Finalité</th><th>Durée de conservation</th></tr>
<tr><td>Fichier « Mon budget du mois »</td><td>E-mail</td><td>T'envoyer le fichier ; si tu coches la case facultative, te prévenir des nouveaux modèles</td><td>{todo("durée")}</td></tr>
<tr><td>Liste d'attente</td><td>E-mail, modèle souhaité</td><td>Te prévenir de la sortie du modèle</td><td>{todo("durée")}</td></tr>
<tr><td>Programme testeurs</td><td>Prénom, e-mail, fichier souhaité</td><td>Gérer le programme testeurs</td><td>{todo("durée")}</td></tr>
<tr><td>Contact</td><td>Nom, e-mail, message</td><td>Répondre à ta demande</td><td>{todo("durée")}</td></tr></table>
<p>Base légale : ton consentement, recueilli par une case à cocher dans chaque formulaire. Tu peux le retirer à tout moment.</p>
<h2>Qui reçoit ces données ?</h2><p>Moi, et le prestataire qui envoie les e-mails et reçoit les formulaires : {todo("nom de l'outil d'envoi d'e-mails et des formulaires, pays d'hébergement")}. Le site est hébergé par {todo("hébergeur")}.</p>
<h2>Tes droits</h2><p>Tu peux demander l'accès, la rectification, l'effacement, la limitation ou l'opposition au traitement de tes données, et la portabilité, en écrivant à {mailto()}. Tu peux aussi saisir la CNIL ({todo("vérifier l'adresse de réclamation sur cnil.fr","À VÉRIFIER")}).</p>
<h2>Cookies et mesure d'audience</h2><p>Ce site n'utilise aucun cookie de suivi. {todo("si une mesure d'audience sans cookie est ajoutée (outil, données collectées), la décrire ici")}</p>
<h2>Achats sur Etsy</h2><p>Les commandes passées sur Etsy relèvent de la politique de confidentialité d'Etsy.</p>"""
    text_page("confidentialite.html", "Politique de confidentialité", "Politique de confidentialité", "Quelles données je collecte, pourquoi, et comment les supprimer.", conf,
              "Politique de confidentialité du site LaFeuilleDeComptes : données collectées par les formulaires, finalités, durées, droits et cookies.")
    rows = "".join(f"<tr><td><a href=\"{p['file']}\">{p['name']}</a></td><td>{'2026 (onglet Paramètres)' if p['slug']=='micro' else todo('année')}</td><td>{todo('date')}</td></tr>" for p in P)
    mj = f"""<h2>Année des paramètres par fichier</h2>
<table><tr><th>Fichier</th><th>Année des paramètres</th><th>Dernière mise à jour</th></tr>{rows}</table>
<p class="source">Pour le tableau de bord micro-entrepreneur : « Les taux et plafonds 2026 sont sourcés dans l'onglet Paramètres : vérifie-les chaque année, ils évoluent » (extrait du fichier).</p>
<h2>Journal des changements</h2><ul><li>{todo("une ligne par correction ou mise à jour : date, fichier, changement")}</li></ul>
<h2>Recevoir la version corrigée</h2>
<p>Écris-moi via la page <a href="contact.html">Contact</a> en indiquant le fichier et ton cas. Je vérifie, je corrige et je t'envoie la version mise à jour. {todo("canal exact d'envoi de la version corrigée (messages Etsy, e-mail, nouveau téléchargement sur la page Achats)","À CONFIRMER")}</p>"""
    text_page("mises-a-jour.html", "Mises à jour et versions", "Mises à jour et versions", "Quelle année couvrent les paramètres, et comment obtenir une version corrigée.", mj,
              "Mises à jour des modèles Excel LaFeuilleDeComptes : année des taux et plafonds, journal des changements et obtention d'une version corrigée.")
    ap = f"""<div class="draft-note"><b>Brouillon à relire.</b> Je n'ai écrit que des éléments que tu m'as donnés ou que tu as validés plus tôt. Les champs jaunes sont à confirmer ou à compléter.</div>
<h2>Qui est derrière les fichiers ?</h2>
<p>Je suis {todo("prénom")}, micro-entrepreneur. {todo("à confirmer : ingénieur de formation","À CONFIRMER")}. Je construis des tableurs de calcul pour mon propre usage : un simulateur d'assurance-vie, un comparatif d'enveloppes d'investissement, un tableau d'amortissement de prêt. {todo("confirme ou corrige cette liste","À CONFIRMER")}</p>
<p>{todo("ton déclic en 2-3 phrases : pourquoi lancer la boutique ? (je ne l'invente pas)")}</p>
<h2>Pourquoi ces fichiers ?</h2>
<p>Je préfère un fichier qui répond à une question (« Combien me reste-t-il ? », « Où en suis-je par rapport au plafond ? », « Combien puis-je emprunter ? ») plutôt qu'un tableau vide à remplir sans savoir à quoi s'attendre.</p>
<h2>Comment sont faits les fichiers ?</h2>
<ul><li>Des cases jaunes à remplir, des cases grises qui se calculent seules.</li><li>Un mode d'emploi intégré au fichier, souvent dans l'onglet Accueil.</li>
<li>Chaque fichier est testé dans Excel et dans Google Sheets avant la mise en vente.</li>
<li>Des exemples fictifs dans les captures : aucun chiffre réel.</li>
<li>Pour le tableau de bord micro-entrepreneur : taux et plafonds 2026 sourcés dans l'onglet Paramètres.</li></ul>
<h2>Ce que je ne fais pas</h2>
<ul><li>Je ne donne pas de conseil en investissement, fiscal ou juridique : les fichiers sont des outils de suivi et de simulation.</li>
<li>Je n'affiche aucun avis que je n'ai pas reçu.</li><li>Je n'ai pas accès aux données que tu saisis dans ton exemplaire.</li></ul>
<p><a class="btn primary" href="contact.html">Me contacter</a></p>"""
    text_page("a-propos.html", "À propos", "À propos", "Qui je suis et comment je construis les modèles.", ap,
              "À propos de LaFeuilleDeComptes : qui construit les modèles Excel, pourquoi, et comment ils sont faits et testés.", active="a-propos.html")


CFG = json.load(open(os.path.join(OUT, "config.json"), encoding="utf-8"))
def row(label, value):
    return f"<dt>{label}</dt><dd>{value}</dd>" if value else ""

def build_texts():
    editor = (esc(CFG["editor_name"]) + ", ") if CFG["editor_name"] else ""
    ml = f"""<h2>Éditeur du site</h2>
<dl>{row("Nom commercial", "LaFeuilleDeComptes")}
{row("Éditeur", editor + "micro-entrepreneur (entrepreneur individuel)")}
{row("SIREN", "109 084 913")}{row("SIRET", "109 084 913 00010")}
{row("Adresse", esc(CFG["address"]))}{row("E-mail", mailto() if EMAIL else "")}
{row("Directeur de la publication", esc(CFG["director"]))}</dl>
{('<h2>TVA</h2><p>' + esc(CFG["vat_mention"]) + '</p>') if CFG["vat_mention"] else ''}
{('<h2>Hébergement</h2><p>' + esc(CFG["host"]) + '</p>') if CFG["host"] else ''}
<h2>Vente des modèles</h2>
<p>Les modèles sont vendus sur la boutique Etsy LaFeuilleDeComptes. Les conditions applicables à l'achat sont décrites dans les <a href="conditions.html">conditions d'achat</a>.</p>
{('<h2>Médiation de la consommation</h2><p>' + esc(CFG["mediator"]) + '</p>') if CFG["mediator"] else ''}
<h2>Propriété intellectuelle</h2>
<p>Les textes, modèles, images et captures du site sont protégés. Leur reproduction ou revente est interdite sans autorisation écrite. Voir la <a href="licence.html">licence d'utilisation</a>.</p>
<h2>Responsabilité</h2>
<p>Les modèles sont des outils de suivi et de simulation à visée pédagogique. Ils ne constituent ni un conseil en investissement, ni un conseil juridique, fiscal ou comptable, ni une prévision de performance. Les résultats dépendent des données saisies.</p>
<h2>Données personnelles et cookies</h2>
<p>Voir la <a href="confidentialite.html">politique de confidentialité</a>. Ce site n'utilise aucun cookie de suivi.</p>"""
    text_page("mentions-legales.html", "Mentions légales", "Mentions légales", "Qui édite ce site et comment me joindre.", ml,
              "Mentions légales du site LaFeuilleDeComptes : éditeur, SIRET, contact, hébergement et responsabilité.")
    cg = f"""<p>Ces conditions décrivent l'achat et l'utilisation des modèles LaFeuilleDeComptes. Les ventes sont réalisées sur Etsy : les conditions d'Etsy s'appliquent à la commande, au paiement et à la facturation.</p>
<h2>1. Produits</h2><p>Les produits sont des fichiers numériques (modèles Excel, utilisables aussi dans Google Sheets), livrés par téléchargement. Aucun support physique n'est envoyé.</p>
<h2>2. Commande, prix et paiement</h2><p>La commande et le paiement se font sur la boutique Etsy LaFeuilleDeComptes. Le prix applicable est celui affiché sur la fiche Etsy au moment de la commande.</p>
<h2>3. Livraison</h2><p>Le fichier se télécharge depuis ta page Achats Etsy. Extrait de l'aide d'Etsy : {ETSY_QUOTE} (help.etsy.com/hc/fr/articles/115013196707)</p>
<h2>4. Licence d'utilisation</h2><p>Voir la page <a href="licence.html">Licence d'utilisation</a> : usage personnel et du foyer, pas de revente ni de partage.</p>
<h2>5. Rétractation et remboursement</h2><p>Les fichiers sont des contenus numériques livrés par téléchargement. Les conditions de rétractation et de remboursement qui s'appliquent à ta commande sont celles prévues par Etsy pour les fichiers numériques et par la loi. Si un fichier pose problème, écris-moi via la page <a href="contact.html">Contact</a>.</p>
<h2>6. Garantie légale de conformité</h2><p>Tu bénéficies de la garantie légale de conformité applicable aux contenus numériques. Si un fichier ne fonctionne pas comme décrit, écris-moi via la page <a href="contact.html">Contact</a>.</p>
<h2>7. Support et mises à jour</h2><p>Une question ou une formule qui te semble fausse ? Écris via la page <a href="contact.html">Contact</a>. Je vérifie, je corrige et j'envoie la version mise à jour. Les années des paramètres sont indiquées sur la page <a href="mises-a-jour.html">Mises à jour</a>.</p>
<h2>8. Nature des fichiers</h2><p>Les fichiers sont des outils de suivi et de simulation à visée pédagogique : ni conseil en investissement, ni conseil juridique, fiscal ou comptable, ni prévision de performance.</p>
{('<h2>9. Médiation</h2><p>' + esc(CFG["mediator"]) + '</p>') if CFG["mediator"] else ''}
<h2>{'10' if CFG["mediator"] else '9'}. Droit applicable</h2><p>Les présentes conditions sont soumises au droit français.</p>"""
    text_page("conditions.html", "Conditions d'achat", "Conditions d'achat et d'utilisation", "Comment l'achat et l'utilisation des modèles fonctionnent.", cg,
              "Conditions d'achat et d'utilisation des modèles Excel LaFeuilleDeComptes : achat sur Etsy, téléchargement, licence, support et mises à jour.")
    lic = """<h2>Ce que tu peux faire</h2>
<ul><li>Utiliser le fichier pour ton usage personnel et celui de ton foyer.</li>
<li>Remplir les cases jaunes avec tes propres données.</li></ul>
<h2>Ce que tu ne peux pas faire</h2>
<ul><li>Revendre le fichier, seul ou dans un pack.</li><li>Le partager, le publier ou le distribuer, même gratuitement.</li>
<li>Le présenter comme ta propre création.</li></ul>
<p>Une licence = un acheteur et son foyer. Si tu as un doute, écris via la page <a href="contact.html">Contact</a>.</p>"""
    text_page("licence.html", "Licence d'utilisation", "Licence d'utilisation", "Ce que ton achat te permet de faire avec les fichiers.", lic,
              "Licence d'utilisation des modèles Excel LaFeuilleDeComptes : usage personnel et foyer, revente et partage interdits.")
    R = CFG["retention"]; has_ret = all(R.values())
    th = "<th>Durée de conservation</th>" if has_ret else ""
    def tr(a, b, c, d, k): return f"<tr><td>{a}</td><td>{b}</td><td>{c}</td>{('<td>' + esc(R[k]) + '</td>') if has_ret else ''}</tr>"
    who = f"LaFeuilleDeComptes{(' (' + esc(CFG['editor_name']) + ')') if CFG['editor_name'] else ''}, SIRET 109 084 913 00010." + ((" Contact : " + mailto() + ".") if EMAIL else "")
    conf = f"""<h2>Qui est responsable ?</h2><p>{who}</p>
<h2>Quelles données, pourquoi ?</h2>
<table><tr><th>Formulaire</th><th>Données</th><th>Finalité</th>{th}</tr>
{tr("Fichier « Mon budget du mois »","E-mail","T'envoyer le fichier ; si tu coches la case facultative, te prévenir des nouveaux modèles","","exemple")}
{tr("Liste d'attente","E-mail, modèle souhaité","Te prévenir de la sortie du modèle","","attente")}
{tr("Programme testeurs","Prénom, e-mail, fichier souhaité","Gérer le programme testeurs","","testeurs")}
{tr("Contact","Nom, e-mail, message","Répondre à ta demande","","contact")}</table>
<p>Base légale : ton consentement, recueilli par une case à cocher dans chaque formulaire. Tu peux le retirer à tout moment.</p>
<h2>Qui reçoit ces données ?</h2><p>Moi, et le prestataire technique qui reçoit les formulaires et envoie les e-mails.</p>
<h2>Tes droits</h2><p>Tu peux demander l'accès, la rectification, l'effacement, la limitation ou l'opposition au traitement de tes données, et la portabilité{(', en écrivant à ' + mailto()) if EMAIL else ', via la page <a href="contact.html">Contact</a>'}. Tu peux aussi introduire une réclamation auprès de la CNIL (cnil.fr).</p>
<h2>Cookies et mesure d'audience</h2><p>Ce site n'utilise aucun cookie de suivi.</p>
<h2>Achats sur Etsy</h2><p>Les commandes passées sur Etsy relèvent de la politique de confidentialité d'Etsy.</p>"""
    text_page("confidentialite.html", "Politique de confidentialité", "Politique de confidentialité", "Quelles données je collecte, pourquoi, et comment les supprimer.", conf,
              "Politique de confidentialité du site LaFeuilleDeComptes : données collectées par les formulaires, finalités, droits et cookies.")
    mj = """<h2>Année des paramètres</h2>
<table><tr><th>Fichier</th><th>Année des paramètres</th></tr><tr><td><a href="micro-entrepreneur.html">Tableau de bord micro-entrepreneur</a></td><td>2026 (onglet Paramètres)</td></tr></table>
<p class="source">Extrait du fichier : « Les taux et plafonds 2026 sont sourcés dans l'onglet Paramètres : vérifie-les chaque année, ils évoluent. »</p>
<h2>Journal des changements</h2><p>Les corrections et mises à jour des fichiers seront listées ici.</p>
<h2>Recevoir la version corrigée</h2>
<p>Écris-moi via la page <a href="contact.html">Contact</a> en indiquant le fichier et ton cas. Je vérifie, je corrige et je t'envoie la version mise à jour.</p>"""
    text_page("mises-a-jour.html", "Mises à jour et versions", "Mises à jour et versions", "Quelle année couvrent les paramètres, et comment obtenir une version corrigée.", mj,
              "Mises à jour des modèles Excel LaFeuilleDeComptes : année des taux et plafonds, journal des changements et obtention d'une version corrigée.")
    who_am = f"Je suis {esc(CFG['about_firstname'])}, micro-entrepreneur." if CFG["about_firstname"] else "LaFeuilleDeComptes est une micro-entreprise indépendante."
    story = f"<p>{esc(CFG['about_story'])}</p>" if CFG["about_story"] else ""
    ap = f"""<h2>Qui est derrière les fichiers ?</h2>
<p>{who_am} Je construis des tableurs de calcul : simulateurs, tableaux de bord et budgets, que je propose aux particuliers et aux indépendants.</p>{story}
<h2>Pourquoi ces fichiers ?</h2>
<p>Je préfère un fichier qui répond à une question (« Combien me reste-t-il ? », « Où en suis-je par rapport au plafond ? », « Combien puis-je emprunter ? ») plutôt qu'un tableau vide à remplir sans savoir à quoi s'attendre.</p>
<h2>Comment sont faits les fichiers ?</h2>
<ul><li>Des modèles éprouvés.</li><li>Des cases jaunes à remplir, des cases grises qui se calculent seules.</li><li>Un mode d'emploi intégré au fichier, souvent dans l'onglet Accueil.</li>
<li>Chaque fichier est testé dans Excel et dans Google Sheets avant la mise en vente.</li>
<li>Des exemples fictifs dans les captures : aucun chiffre réel.</li>
<li>Pour le tableau de bord micro-entrepreneur : taux et plafonds 2026 sourcés dans l'onglet Paramètres.</li></ul>
<h2>Ce que je ne fais pas</h2>
<ul><li>Je ne donne pas de conseil en investissement, fiscal ou juridique : les fichiers sont des outils de suivi et de simulation.</li>
<li>Je n'affiche aucun avis que je n'ai pas reçu.</li><li>Je n'ai pas accès aux données que tu saisis dans ton exemplaire.</li></ul>
<p><a class="btn primary" href="contact.html">Me contacter</a></p>"""
    text_page("a-propos.html", "À propos", "À propos", "Qui je suis et comment je construis les modèles.", ap,
              "À propos de LaFeuilleDeComptes : qui construit les modèles Excel, pourquoi, et comment ils sont faits et testés.", active="a-propos.html")

def build_forms_pages():
    opts = "".join(f'<option value="{p["slug"]}">{p["name"]}</option>' for p in P)
    t = f"""<div class="wrap narrow"><div class="page-h"><h1>Programme testeurs</h1><p>Teste un fichier avant tout le monde et dis-moi honnêtement ce que tu en penses.</p></div>
<div class="prose"><div class="counter" data-places></div>
<p>Je cherche 15 testeurs. Tu reçois un fichier et tu t'engages à donner un avis honnête : positif ou non. <b>Les avis publiés le sont sans retouche</b>, et je n'en publie aucun tant que je n'en ai pas reçu.</p>
<form class="f" data-form="testeurs">
<div><label for="t-prenom">Prénom</label><input type="text" id="t-prenom" name="prenom" required autocomplete="given-name"></div>
<div><label for="t-email">E-mail</label><input type="email" id="t-email" name="email" required autocomplete="email"></div>
<div><label for="t-fichier">Fichier souhaité</label><select id="t-fichier" name="fichier">{opts}</select></div>
{checkbox("t-engage","engagement","Je m'engage à donner un avis honnête après avoir utilisé le fichier.")}
{checkbox("t-consent","consentement","J'accepte que mes données soient utilisées pour gérer le programme testeurs. Détails dans la "+PRIV+".")}
{hp("t-hp")}
<button class="btn primary" type="submit">Je candidate</button><div class="form-msg" role="status"></div></form></div></div>"""
    page("testeurs.html", "Programme testeurs — LaFeuilleDeComptes", "Programme testeurs LaFeuilleDeComptes : reçois un modèle Excel et donne un avis honnête. Places limitées, avis publiés sans retouche.", t, forms=True)
    c = f"""<div class="wrap narrow"><div class="page-h"><h1>Contact</h1><p>Une question, une formule à vérifier, une idée de modèle ? Écris-moi.</p></div>
<div class="prose">{('<p>E-mail : ' + mailto() + '</p>') if EMAIL else ''}
<form class="f" data-form="contact">
<div><label for="c-nom">Nom</label><input type="text" id="c-nom" name="nom" required autocomplete="name"></div>
<div><label for="c-email">E-mail</label><input type="email" id="c-email" name="email" required autocomplete="email"></div>
<div><label for="c-sujet">Sujet</label><select id="c-sujet" name="sujet"><option>Question avant achat</option><option>Question sur un fichier que j'ai acheté</option><option>Une formule me semble fausse</option><option>Idée de modèle</option><option>Autre</option></select></div>
<div><label for="c-msg">Message</label><textarea id="c-msg" name="message" required></textarea></div>
{checkbox("c-consent","consentement","J'accepte que mes données soient utilisées pour répondre à ma demande. Détails dans la "+PRIV+".")}
{hp("c-hp")}
<button class="btn primary" type="submit">Envoyer</button><div class="form-msg" role="status"></div></form></div></div>"""
    page("contact.html", "Contact — LaFeuilleDeComptes", "Contacter LaFeuilleDeComptes : question avant achat, formule à vérifier, idée de modèle Excel.", c, "contact.html", forms=True)

def build_404():
    body = '<div class="wrap narrow"><div class="page-h"><h1>Page introuvable</h1><p>Cette page n\'existe pas ou a été déplacée.</p></div><div class="prose"><a class="btn primary" href="index.html">Retour à l\'accueil</a></div></div>'
    page("404.html", "Page introuvable — LaFeuilleDeComptes", "Page introuvable sur le site LaFeuilleDeComptes.", body)

def build_seo():
    pages = ["index.html"] + [p["file"] for p in P] + ["a-propos.html", "faq.html", "mises-a-jour.html", "testeurs.html", "contact.html",
             "mentions-legales.html", "conditions.html", "licence.html", "confidentialite.html"]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(
        f"<url><loc>{BASE}/{'' if f=='index.html' else f}</loc><lastmod>{TODAY}</lastmod></url>\n" for f in pages) + "</urlset>\n"
    open(os.path.join(OUT, "sitemap.xml"), "w").write(sm)
    open(os.path.join(OUT, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")

if __name__ == "__main__":
    build_index(); build_faq()
    for p in P: build_product(p)
    build_texts(); build_forms_pages(); build_404(); build_seo()
    print("OK", len([f for f in os.listdir(OUT) if f.endswith('.html')]), "pages HTML ; e-mail injecté :", bool(EMAIL))
