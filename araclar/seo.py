#!/usr/bin/env python3
"""SEO ve GEO katmani. Her sayfanin <head> bolumune kanonik adres, hreflang,
sosyal kart etiketleri ve schema.org yapisal verisi (JSON-LD) ekler.
Tekrar calistirmak guvenlidir: <!--seo--> ... <!--/seo--> arasini yeniler.
EN sayfalari en_ana.py / en_cv.py ile yeniden uretildikten sonra mutlaka calistirin:
    python3 araclar/seo.py
"""
import json, re, pathlib

KOK = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://salihgurbuz.com"
GORSEL = SITE + "/img/paylasim.jpg"

SAME_AS = [
    "https://orcid.org/0000-0002-5690-8136",
    "https://scholar.google.com/citations?user=hv8YadIAAAAJ",
    "https://www.instagram.com/dr.salihgurbuz/",
    "https://www.youtube.com/@iletisimgunlugu",
    "https://dergipark.org.tr/tr/pub/@gurbuzsalih",
]

def kisi(dil):
    tr = dil == "tr"
    return {
        "@type": "Person",
        "@id": SITE + "/#kisi",
        "name": "Salih Gürbüz",
        "alternateName": ["Doç. Dr. Salih Gürbüz", "Assoc. Prof. Dr. Salih Gürbüz", "Salih Gurbuz"],
        "honorificPrefix": "Doç. Dr." if tr else "Assoc. Prof. Dr.",
        "givenName": "Salih",
        "familyName": "Gürbüz",
        "url": SITE + ("/" if tr else "/en/"),
        "image": SITE + "/img/portre.jpg",
        "email": "mailto:sgurbuz@erbakan.edu.tr",
        "jobTitle": ("Doçent; Radyo, Televizyon ve Sinema Bölüm Başkanı" if tr
                     else "Associate Professor; Head of the Department of Radio, Television and Cinema"),
        "description": ("Bilim insanı, radyocu ve yazar. İletişim psikolojisi, eleştirel söylem analizi, "
                        "çerçeveleme, göstergebilim ve medya çalışmaları alanlarında çalışır; 25 yılı aşkın radyo deneyimi vardır."
                        if tr else
                        "Scientist, radio broadcaster and writer working on the psychology of communication, critical "
                        "discourse analysis, framing, semiotics and media studies, with more than 25 years of radio experience."),
        "worksFor": {
            "@type": "CollegeOrUniversity",
            "name": "Necmettin Erbakan Üniversitesi" if tr else "Necmettin Erbakan University",
            "url": "https://www.erbakan.edu.tr",
            "address": {"@type": "PostalAddress", "addressLocality": "Konya", "addressCountry": "TR"},
        },
        "alumniOf": [
            {"@type": "CollegeOrUniversity", "name": "Selçuk Üniversitesi" if tr else "Selçuk University"},
            {"@type": "CollegeOrUniversity", "name": "Anadolu Üniversitesi" if tr else "Anadolu University"},
        ],
        "knowsAbout": (["İletişim psikolojisi", "Eleştirel söylem analizi", "Çerçeveleme kuramı", "Göstergebilim",
                        "Medya çalışmaları", "Netnografi", "Radyo yayıncılığı", "Çocuk ve medya", "Sinema"]
                       if tr else
                       ["Psychology of communication", "Critical discourse analysis", "Framing theory", "Semiotics",
                        "Media studies", "Netnography", "Radio broadcasting", "Children and media", "Cinema"]),
        "knowsLanguage": ["tr", "en"],
        "sameAs": SAME_AS,
    }

KITAPLAR = [
    ("İletişimin Psikolojisi: Benlik, İlişkiler ve Toplumsal Bağlam", "Palet Yayınları", "2025"),
    ("En Büyük Meselemiz: İlet-İşim", "Literatürk Academia", "2022"),
    ("Kurum İmajı: Bileşenleri ve Belirleyicileri", "Literatürk Academia", "2017"),
]
PROGRAMLAR = [
    ("Medya: Görünenler ve Ötesi", "Ribat FM"),
    ("Repliklerle Terapi", "Ribat FM"),
    ("Medya ve Çocuk", "Radyo Gençlik"),
    ("İletişim Meselesi", "Radyo Gençlik"),
]

def grafik(dil, sayfa):
    tr = dil == "tr"
    url = {"ana": SITE + ("/" if tr else "/en/"),
           "cv": SITE + ("/ozgecmis.html" if tr else "/en/cv.html")}[sayfa]
    oge = [
        {"@type": "WebSite", "@id": SITE + "/#site", "url": SITE + "/", "name": "Salih Gürbüz",
         "inLanguage": ["tr", "en"], "publisher": {"@id": SITE + "/#kisi"}},
        kisi(dil),
        {"@type": "ProfilePage" if sayfa == "cv" else "WebPage", "@id": url + "#sayfa", "url": url,
         "name": ("Özgeçmiş | Salih Gürbüz" if tr else "CV | Salih Gürbüz") if sayfa == "cv" else "Salih Gürbüz",
         "inLanguage": dil, "isPartOf": {"@id": SITE + "/#site"},
         "about": {"@id": SITE + "/#kisi"}, "mainEntity": {"@id": SITE + "/#kisi"},
         "primaryImageOfPage": GORSEL},
    ]
    if sayfa == "ana":
        for ad, yayinevi, yil in KITAPLAR:
            oge.append({"@type": "Book", "name": ad, "author": {"@id": SITE + "/#kisi"},
                        "publisher": {"@type": "Organization", "name": yayinevi},
                        "datePublished": yil, "inLanguage": "tr"})
        oge.append({"@type": "Book", "name": "Yapay Zekâ Çağında Medya Ekosistemi: Temsil, Üretim ve Dönüşüm",
                    "editor": [{"@id": SITE + "/#kisi"}, {"@type": "Person", "name": "Bayram Oğuz Aydın"},
                               {"@type": "Person", "name": "Enderhan Karakoç"}],
                    "publisher": {"@type": "Organization", "name": "Palet Yayınları"},
                    "isbn": "978-625-8882-71-1", "inLanguage": "tr"})
        for ad, kanal in PROGRAMLAR:
            oge.append({"@type": "RadioSeries", "name": ad, "inLanguage": "tr",
                        "actor": {"@id": SITE + "/#kisi"},
                        "productionCompany": {"@type": "Organization", "name": kanal}})
    return {"@context": "https://schema.org", "@graph": oge}

SAYFALAR = {
    "index.html": dict(dil="tr", sayfa="ana", yol="/",
        baslik="Salih Gürbüz | Bilim insanı, radyocu, yazar",
        aciklama="Doç. Dr. Salih Gürbüz: bilim insanı, radyocu ve yazar. Necmettin Erbakan Üniversitesi; iletişim psikolojisi, medya çalışmaları, haftalık radyo yayınları, kitaplar ve İletişim Günlüğü."),
    "ozgecmis.html": dict(dil="tr", sayfa="cv", yol="/ozgecmis.html",
        baslik="Özgeçmiş | Doç. Dr. Salih Gürbüz",
        aciklama="Doç. Dr. Salih Gürbüz akademik özgeçmişi: eğitim, görevler, hakemli makaleler, kitap bölümleri, editörlükler, projeler, tez danışmanlıkları ve dersler."),
    "en/index.html": dict(dil="en", sayfa="ana", yol="/en/",
        baslik="Salih Gürbüz | Scientist, radio broadcaster, writer",
        aciklama="Assoc. Prof. Dr. Salih Gürbüz: scientist, radio broadcaster and writer. Psychology of communication, media studies, weekly radio programmes, books and the Communication Diary."),
    "en/cv.html": dict(dil="en", sayfa="cv", yol="/en/cv.html",
        baslik="CV | Assoc. Prof. Dr. Salih Gürbüz",
        aciklama="Academic CV of Assoc. Prof. Dr. Salih Gürbüz: education, positions, peer-reviewed articles, book chapters, edited volumes, projects, thesis supervision and courses."),
}
ESLER = {"/": "/en/", "/en/": "/", "/ozgecmis.html": "/en/cv.html", "/en/cv.html": "/ozgecmis.html"}

def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")

def blok(ad, b):
    tr = b["dil"] == "tr"
    url = SITE + b["yol"]
    tr_url = SITE + (b["yol"] if tr else ESLER[b["yol"]])
    en_url = SITE + (ESLER[b["yol"]] if tr else b["yol"])
    satir = [
        "<!--seo-->",
        f'<link rel="canonical" href="{url}">',
        f'<link rel="alternate" hreflang="tr" href="{tr_url}">',
        f'<link rel="alternate" hreflang="en" href="{en_url}">',
        f'<link rel="alternate" hreflang="x-default" href="{tr_url}">',
        '<meta name="author" content="Salih Gürbüz">',
        '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">',
        '<meta name="theme-color" content="#ffffff">',
        f'<link rel="manifest" href="{SITE}/manifest.webmanifest">',
        '<meta name="apple-mobile-web-app-title" content="Salih Gürbüz">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{esc(b["baslik"])}">',
        f'<meta name="twitter:description" content="{esc(b["aciklama"])}">',
        f'<meta name="twitter:image" content="{GORSEL}">',
        '<link rel="alternate" type="text/markdown" title="llms.txt" href="https://salihgurbuz.com/llms.txt">',
        '<script type="application/ld+json">',
        json.dumps(grafik(b["dil"], b["sayfa"]), ensure_ascii=False, indent=1).replace("</", "<\\/"),
        "</script>",
        "<!--/seo-->",
    ]
    if b["sayfa"] == "cv":
        satir[6:6] = [
            '<meta property="og:type" content="profile">',
            '<meta property="og:site_name" content="Salih Gürbüz">',
            f'<meta property="og:title" content="{esc(b["baslik"])}">',
            f'<meta property="og:description" content="{esc(b["aciklama"])}">',
            f'<meta property="og:url" content="{url}">',
            f'<meta property="og:image" content="{GORSEL}">',
            f'<meta property="og:locale" content="{"tr_TR" if tr else "en_US"}">',
        ]
    return "\n".join(satir)

def isle(ad, b):
    yol = KOK / ad
    h = yol.read_text(encoding="utf-8")
    h = re.sub(r"\n?<!--seo-->.*?<!--/seo-->", "", h, flags=re.S)
    # Eski elle yazilmis hreflang satirlari: tek kaynak bu betik olsun
    h = re.sub(r'\n<link rel="alternate" hreflang="[^"]*" href="[^"]*">', "", h)
    h = re.sub(r"<title>.*?</title>", f"<title>{esc(b['baslik'])}</title>", h, count=1, flags=re.S)
    h = re.sub(r'<meta name="description" content="[^"]*">',
               f'<meta name="description" content="{esc(b["aciklama"])}">', h, count=1)
    if b["sayfa"] == "ana":
        h = re.sub(r'<meta property="og:title" content="[^"]*">',
                   f'<meta property="og:title" content="{esc(b["baslik"])}">', h, count=1)
        h = re.sub(r'<meta property="og:description" content="[^"]*">',
                   f'<meta property="og:description" content="{esc(b["aciklama"])}">', h, count=1)
    h = h.replace("</head>", blok(ad, b) + "\n</head>", 1)
    yol.write_text(h, encoding="utf-8")
    print("ok", ad)

if __name__ == "__main__":
    for ad, b in SAYFALAR.items():
        isle(ad, b)
