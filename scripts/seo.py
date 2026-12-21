"""Post-render: enlaces hreflang entre ES, PT y EN, y datos estructurados (schema.org).

- En cada página agrega <link rel="canonical"> con la dirección limpia y <link rel="alternate" hreflang="..."> hacia sus versiones en
  los otros idiomas (solo si existen) y x-default hacia la versión en español.
- En el inicio y en Sobre mí de cada idioma agrega JSON-LD con Person (Emanuel Otazu)
  y, en el inicio, WebSite. Así Google asocia el sitio y los perfiles con el nombre.
"""
import json
import os
import re

out = os.environ.get("QUARTO_PROJECT_OUTPUT_DIR", "docs")
SITE = "https://emanuelotazu.com"
PREFIX = {"es": "", "pt": "pt/", "en": "en/"}
JOB = {
    "es": "Científico de datos e investigador social",
    "pt": "Cientista de dados e pesquisador social",
    "en": "Data scientist and social researcher",
}
PERSON = {
    "@type": "Person",
    "@id": SITE + "/#person",
    "name": "Emanuel Otazu",
    "url": SITE + "/",
    "image": SITE + "/images/og.png",
    "alumniOf": {"@type": "CollegeOrUniversity", "name": "Macalester College"},
    "knowsLanguage": ["es", "pt", "gn", "en"],
    # variantes del nombre en la prensa: el nombre principal sigue siendo "Emanuel Otazu"
    "alternateName": [
        "Emanuel Deleon Otazu",
        "Emanuel Deleon",
        "Rosalino Emanuel Deleon Otazu",
        "Emanuel de León Otazu",
        "Emanuel de Leon Otazu",
        "Emanuel de León",
        "Emanuel Otazú",
    ],
    # prensa y otras páginas que lo mencionan (las mismas que figuran en Sobre mí)
    "subjectOf": [
        {"@type": "NewsArticle", "headline": "Joven pedrojuanino disfruta de su beca universitaria en los Estados Unidos obtenida por desarrollo de proyecto idiomático",
         "url": "https://www.elnordestino.com/id-6661-cat-6-d-joven-pedrojuanino-disfruta-de-su-beca-universitaria-en-los-estados-unidos-obtenida-por-desarrollo-de-proyecto-idiom-tico.html", "datePublished": "2022-07-19", "inLanguage": "es", "publisher": {"@type": "Organization", "name": "El Nordestino"}},
        {"@type": "NewsArticle", "headline": "Un espacio para compartir culturas",
         "url": "https://revistafoco.com.py/destacado-foco/2021/05/12/un-espacio-para-compartir-culturas/", "datePublished": "2021-05-12", "inLanguage": "es", "publisher": {"@type": "Organization", "name": "Revista Foco"}},
        {"@type": "NewsArticle", "headline": "Proyecto InterKultura: promoviendo la enseñanza gratuita de inglés y japonés para jóvenes con recursos económicos limitados",
         "url": "https://www.elnordestino.com/id-5516-cat-13-url-proyecto-interkultura-promoviendo-la-ense-anza-gratuita-de-ingl-s-y-japon-s-para-j-venes-con-recursos-econ-micos-limitados.html", "datePublished": "2019-06-26", "inLanguage": "es", "publisher": {"@type": "Organization", "name": "El Nordestino"}},
        {"@type": "CreativeWork", "name": "The Digital, the Critical, and Beyond: Perspectives on Technology and Society",
         "url": "https://www.macalester.edu/dla/the-digital-the-critical-and-beyond-perspectives-on-technology-and-society/", "creator": {"@id": "https://emanuelotazu.com/#person"},
         "publisher": {"@type": "CollegeOrUniversity", "name": "Macalester College"}},
        {"@type": "WebPage", "name": "Transforming Our Pedagogies", "url": "https://www.macalester.edu/serie-center/transforming-our-pedagogies/"},
        {"@type": "WebPage", "name": "Senior Books 2025", "url": "https://libguides.macalester.edu/seniorbooks/2025",
         "publisher": {"@type": "CollegeOrUniversity", "name": "Macalester College"}},
        {"@type": "WebPage", "name": "Young Researchers in STEM", "url": "https://www.macalester.edu/student-research/funded-summer-experiences-for-students/young-researchers-in-stem/"},
        {"@type": "WebPage", "name": "De Pedro Juan Caballero a Minnesota", "url": "https://www.facebook.com/EducationUSAPy/posts/de-pedro-juan-caballero-a-minnesota-emanuel-deleon-regular-advisee-de-la-ofi-est/4271223059595376/",
         "publisher": {"@type": "Organization", "name": "EducationUSA Paraguay"}},
        {"@type": "WebPage", "name": "De Pedro Juan Caballero a Minnesota", "url": "https://www.facebook.com/CentroCulturalParaguayoAmericano/posts/de-pedro-juan-caballero-a-minnesota-emanuel-deleon-ex-alumno-del-ccpa-y-regular-/4318842078134411/",
         "publisher": {"@type": "Organization", "name": "Centro Cultural Paraguayo Americano"}},
    ],
    "sameAs": [
        "https://github.com/emanuelotazu2",
        "https://www.linkedin.com/in/emanuelotazu",
        "https://us-elections.emanuelotazu.com/",
    ],
}
MARK = "<!-- seo.py -->"


def url_of(rel):
    rel = rel.replace(os.sep, "/")
    if rel.endswith("index.html"):
        rel = rel[: -len("index.html")]
    return SITE + "/" + rel


for root, _, files in os.walk(out):
    for name in files:
        if not name.endswith(".html"):
            continue
        path = os.path.join(root, name)
        rel = os.path.relpath(path, out).replace(os.sep, "/")
        with open(path, encoding="utf-8") as f:
            html = f.read()
        if MARK in html or "</head>" not in html or len(html) < 500:
            continue  # ya procesada, o página vacía (borradores)
        # Quarto agrega " – Emanuel Otazu" al título; en el inicio el nombre ya va primero
        html = re.sub(r"<title>(Emanuel Otazu – [^<]*?) – Emanuel Otazu</title>", r"<title>\1</title>", html)
        if "<title>Redirect" in html:
            continue  # páginas viejas que redirigen (aliases): sin canonical ni hreflang
        lang = "pt" if rel.startswith("pt/") else "en" if rel.startswith("en/") else "es"
        base = rel[len(PREFIX[lang]):]
        # canonical: la dirección limpia (/pt/ y no /pt/index.html), para que Google no vea duplicados
        tags = [f'<link rel="canonical" href="{url_of(rel)}">']
        for l, p in PREFIX.items():
            if os.path.exists(os.path.join(out, p + base)):
                tags.append(f'<link rel="alternate" hreflang="{l}" href="{url_of(p + base)}">')
        if len(tags) > 2:
            tags.append(f'<link rel="alternate" hreflang="x-default" href="{url_of(base)}">')
        else:
            tags = tags[:1]
        if base in ("index.html", "about.html"):
            person = dict(PERSON, jobTitle=JOB[lang])
            graph = [person]
            if base == "index.html":
                graph.append({
                    "@type": "WebSite",
                    "@id": SITE + "/#website",
                    "name": "Emanuel Otazu",
                    "url": SITE + "/",
                    "inLanguage": ["es", "pt", "en"],
                    "author": {"@id": SITE + "/#person"},
                })
            data = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
            tags.append(f'<script type="application/ld+json">{data}</script>')
        if not tags:
            continue
        block = MARK + "\n" + "\n".join(tags) + "\n"
        html = html.replace("</head>", block + "</head>", 1)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)

# el sitemap de Quarto lista ".../index.html"; se cambia por la dirección limpia, la misma del canonical
sm = os.path.join(out, "sitemap.xml")
if os.path.exists(sm):
    with open(sm, encoding="utf-8") as f:
        xml = f.read()
    xml = re.sub(r"/index\.html</loc>", "/</loc>", xml)
    with open(sm, "w", encoding="utf-8") as f:
        f.write(xml)

print("SEO: canonical, hreflang, datos estructurados y sitemap con direcciones limpias")
