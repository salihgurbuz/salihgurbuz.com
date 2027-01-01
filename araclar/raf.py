#!/usr/bin/env python3
"""Ana sayfadaki "Bölüm yazdığım kitaplar" dijital kitaplığını üretir.

Veri ozgecmis.html içindeki "Kitap bölümleri" listesinden okunur; kapaklar
KAPAK sözlüğünden gelir. index.html içinde <!--RAF-BASLA--> ile <!--RAF-BITIR-->
arasını yeniden yazar. Çalıştırma: python3 araclar/raf.py
"""
import html, re, hashlib, os
from PIL import Image

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# kitap adı -> kapak görseli (site köküne göre)
KAPAK = {
    'Eleştirel Yaklaşımlar ve Analizler': 'img/kapak-elestirel-yaklasimlar.jpg',
    '21. Yüzyılın İlk Çeyreğinde Türk Sineması': 'img/raf/turk-sinemasi.jpg',
    'Örneklerle Sosyal Bilimlerde Araştırma Yöntemleri': 'img/raf/ornekler.jpg',
    'Sinema Felsefesi': 'img/bolum-sinema-felsefesi.jpg',
    'Sinema Toplum İlişkileri Üzerine Çözümlemeler': 'img/bolum-sinema-toplum.jpg',
    "A'dan Z'ye İletişim Çalışmaları-7": 'img/raf/adan-zye.jpg',
    '21. Yüzyıl Medya Çalışmaları': 'img/raf/medya-calismalari.jpg',
    'Siyasal İletişim: Uygulamalı Tartışmalar': 'img/bolum-siyasal-uygulamali.jpg',
    'Siyasal İletişim: Teorik Tartışmalar': 'img/bolum-siyasal-teorik.jpg',
    'Toplumsal Hareketler ve Medya': 'img/raf/toplumsal-hareketler.jpg',
    'Public Relations in the Networked Publics': 'img/kapak-public-relations.jpg',
}
# sırtta yazacak kısa adlar
SIRT = {
    '21. Yüzyılın İlk Çeyreğinde Türk Sineması': '21. Yüzyılın İlk Çeyreğinde Türk Sineması',
    'Public Relations and Advertising Theories': 'PR and Advertising Theories',
    'Örneklerle Sosyal Bilimlerde Araştırma Yöntemleri': 'Sosyal Bilimlerde Araştırma Yöntemleri',
    'Research Methods and Techniques in Public Relations and Advertising': 'Research Methods in PR and Advertising',
}
# telefonda dar sırtlar için daha kısa adlar
SIRT_KISA = {
    'Eleştirel Yaklaşımlar ve Analizler': 'Eleştirel Yaklaşımlar',
    '21. Yüzyılın İlk Çeyreğinde Türk Sineması': 'Türk Sineması',
    'Örneklerle Sosyal Bilimlerde Araştırma Yöntemleri': 'Araştırma Yöntemleri',
    'Dijitalleşen Dünyada Reklamcılık ve Etik': 'Reklamcılık ve Etik',
    'Sinema Araştırmaları ve Film Çözümlemeleri': 'Sinema Araştırmaları',
    'Public Relations in the Networked Publics': 'Networked Publics',
    "A'dan Z'ye İletişim Çalışmaları-7": "A'dan Z'ye İletişim\u00a07",
    'Siyasal İletişim: Uygulamalı Tartışmalar': 'Siyasal İletişim Uygulamalı',
    'Siyasal İletişim: Teorik Tartışmalar': 'Siyasal İletişim Teorik',
    'Kültür Odaklı Halkla İlişkiler ve Reklam': 'Kültür Odaklı Halkla İlişkiler',
    'Dijital Çağın Okuryazar Bireyleri': 'Okuryazar Bireyler',
    'Toplumsal Hareketler ve Medya': 'Toplumsal Hareketler',
    'Public Relations and Advertising Theories': 'PR Theories',
    'Research Methods and Techniques in Public Relations and Advertising': 'Research Methods',
    'Sinema Toplum İlişkileri Üzerine Çözümlemeler': 'Sinema Toplum İlişkileri',
}
# sırt dibindeki yayınevi amblemi
AMBLEM = [('Nobel', 'nobel'), ('Palet', 'palet'), ('Peter Lang', 'PL'), ('Akademisyen', 'AK'),
          ('Literatürk', 'LT'), ('Eğitim', 'EĞİTİM'), ('İksad', 'İKSAD'), ('UBAK', 'UBAK'),
          ('Tablet', 'TABLET'), ('Kültür', 'KÜLTÜR'), ('MEB', 'MEB')]


def amblem(y):
    for k, v in AMBLEM:
        if y.startswith(k) or k in y:
            return v
    return ''


# cilt sırtındaki etiket adları (kitabın başıyla eşleşir)
ETIKET = [('News Consumption', 'News Consumption'), ('Eleştirel Yaklaşımlar', 'Eleştirel Yaklaşımlar'),
          ('21. Yüzyılın İlk', 'Türk Sineması'), ('Dijitalleşmenin', 'Teknolojik Boyut'),
          ('Dijital İletişimi', 'İletişimi Anlamak\u00a05'), ('Örneklerle', 'Araştırma Yöntemleri'),
          ('Dijitalleşen', 'Reklamcılık ve Etik'), ('Sinema Araştırmaları', 'Sinema Araştırmaları'),
          ('Sinema Felsefesi', 'Sinema Felsefesi'), ('2. Küresel', 'Tarım Forumu'),
          ('Sinema Toplum', 'Sinema ve Toplum'), ("A'dan Z'ye", 'İletişim Çalışmaları\u00a07'),
          ('21. Yüzyıl Medya', 'Medya Çalışmaları'), ('Siyasal İletişim: Uygulamalı', 'Siyasal İletişim\u00a0II'),
          ('Siyasal İletişim: Teorik', 'Siyasal İletişim\u00a0I'), ('Kültür Odaklı', 'Kültür ve Halkla İlişkiler'),
          ('Dijital Çağın', 'Okuryazar Bireyler'), ('Toplumsal Hareketler', 'Toplumsal Hareketler'),
          ('Public Relations in', 'Networked Publics'), ('Public Relations and', 'PR Theories'),
          ('Research Methods', 'Research Methods')]


def etiket(kitap):
    for bas, ad in ETIKET:
        if kitap.startswith(bas):
            return ad
    return kitap.split(':')[0]


# özel cilt: (cilt bezi, deri etiket) çiftleri
CILT = [('#1f3b63', '#7a1f24'), ('#8b2a1f', '#1b1b1b'), ('#1f4a35', '#5a1f1f'), ('#c9a227', '#5a1f1f'),
        ('#5a1f1f', '#1b1b1b'), ('#e9e1cf', '#1f3b63'), ('#7a4a24', '#1f4a35'), ('#a3233f', '#1b1b1b'),
        ('#1b1b1b', '#7a1f24'), ('#d8731e', '#2a1a12'), ('#2e5c6e', '#5a1f1f'), ('#b57a3c', '#5a1f1f')]
SIRA = [0, 3, 8, 1, 6, 5, 10, 2, 9, 4, 11, 7]

# kapağı olmayan kitaplar için cilt bezi renkleri
BEZ = ['#1f3a5f', '#6b1f2a', '#2f4a3a', '#8a6a2b', '#3b3f4a', '#2b74ab', '#4a2f45', '#111111']
INGILIZCE = ('Public Relations', 'Research Methods', 'News Consumption')


def kapak_bul(kitap):
    for ad, yol in KAPAK.items():
        if kitap.startswith(ad):
            return yol
    return None


def renk(yol, anahtar):
    if not yol:
        h = int(hashlib.md5(anahtar.encode()).hexdigest(), 16)
        return BEZ[h % len(BEZ)]
    im = Image.open(os.path.join(KOK, yol)).convert('RGB').resize((40, 60))
    # en yaygın rengi al, kaba nicemleme ile
    say = {}
    for _, p in im.getcolors(2400):
        q = tuple(v // 24 * 24 + 12 for v in p)
        say[q] = say.get(q, 0) + 1
    r, g, b = max(say, key=say.get)
    # sırt için biraz koyulaştır
    k = .82
    return '#%02x%02x%02x' % (int(r * k), int(g * k), int(b * k))


def acik_mi(hexr):
    r, g, b = (int(hexr[i:i + 2], 16) for i in (1, 3, 5))
    return (0.299 * r + 0.587 * g + 0.114 * b) > 150


def veri():
    s = open(os.path.join(KOK, 'ozgecmis.html'), encoding='utf-8').read()
    a = s.index('Kitap bölümleri')
    seg = s[a:s.index('</ul>', a)]
    out = []
    for li in re.findall(r'<li>(.*?)</li>', seg, re.S):
        yil = re.search(r'class="yil">(\d+)', li).group(1)
        govde = re.search(r'<div>(.*)</div>', li, re.S).group(1)
        yazar = html.unescape(re.sub('<[^>]+>', '', govde.split('<em>')[0])).strip()
        baslik = html.unescape(re.search(r'<em>(.*?)</em>', govde).group(1))
        kitap = html.unescape(re.search(r'kitapad">(.*?)</span>', govde).group(1))
        ed = re.search(r'</em>\.\s*(Eds?\. [^<]*?),\s*<span', govde)
        kalan = html.unescape(re.sub('<[^>]+>', '', govde.split('kitapad">', 1)[1].split('</span>', 1)[1])).strip(' ,.')
        yayinevi = kalan.split(',')[0].split('. ISBN')[0].strip(' .')
        out.append(dict(yil=yil, yazar=yazar, baslik=baslik, kitap=kitap,
                        ed=ed.group(1).replace('Ed. ', '').replace('Eds. ', '') if ed else '',
                        yayinevi=yayinevi))
    return out


def e(x):
    return html.escape(x, quote=True)


YATIK = ('Public Relations', 'Research Methods')   # üst üste yatık duracaklar
EGIK = 'Sinema Felsefesi'                           # yana yaslanan kitap

SAKSI = ('<span class="obje saksi" aria-hidden="true"><svg viewBox="0 0 60 90"><g fill="none" stroke-linecap="round">'
         '<path d="M30 52 C24 38 14 34 8 36" stroke="#4f7a3a" stroke-width="5"/><path d="M30 52 C36 36 46 30 54 33" stroke="#5f8f45" stroke-width="5"/>'
         '<path d="M30 54 C28 36 30 20 34 10" stroke="#6ea24f" stroke-width="5"/><path d="M30 54 C22 44 18 30 20 22" stroke="#4a7236" stroke-width="4"/></g>'
         '<path d="M12 54h36l-5 34H17z" fill="#b5653b"/><path d="M10 50h40v8H10z" fill="#c8764a"/><path d="M12 58h36v3H12z" fill="rgba(0,0,0,.18)"/></svg></span>')
MIKROFON = ('<span class="obje mik" aria-hidden="true"><svg viewBox="0 0 50 110"><defs><linearGradient id="mk" x1="0" x2="1">'
            '<stop offset="0" stop-color="#3a3a3a"/><stop offset=".45" stop-color="#cfcfcf"/><stop offset="1" stop-color="#2a2a2a"/></linearGradient></defs>'
            '<rect x="11" y="4" width="28" height="44" rx="14" fill="url(#mk)"/><g stroke="rgba(0,0,0,.35)" stroke-width="1">'
            '<path d="M13 14h24M12 20h26M12 26h26M12 32h26M13 38h24"/></g><path d="M25 48v44" stroke="#2b2b2b" stroke-width="4"/>'
            '<ellipse cx="25" cy="102" rx="20" ry="6" fill="#1f1f1f"/><path d="M8 100h34v3H8z" fill="#444"/></svg></span>')

CERCEVE = '<span class="obje cerceve" aria-hidden="true"><span><img src="/img/portre.jpg" alt="" loading="lazy"></span></span>'

ODA_UST = ('<span class="pano p1" aria-hidden="true"></span><span class="pano p2" aria-hidden="true"></span>'
           '<span class="tablo" aria-hidden="true"><span></span></span>'
           '<span class="aplik" aria-hidden="true"><svg viewBox="0 0 40 120"><rect x="16" y="52" width="8" height="40" rx="3" fill="#b08a3e"/>'
           '<rect x="12" y="88" width="16" height="8" rx="2" fill="#8d6b2c"/><path d="M8 8h24v44H8z" fill="rgba(255,248,225,.9)"/>'
           '<path d="M8 8h24v44H8z" fill="none" stroke="#b08a3e" stroke-width="2"/><rect x="18" y="2" width="4" height="8" fill="#b08a3e"/></svg></span>'
           '<span class="pampas" aria-hidden="true"><svg viewBox="0 0 120 260"><g stroke="#8a7a5c" stroke-width="1.5" fill="none">'
           '<path d="M60 170 C58 120 40 70 22 30"/><path d="M60 170 C62 110 70 60 66 14"/><path d="M60 170 C64 120 86 76 104 44"/><path d="M60 170 C56 130 44 100 30 86"/></g>'
           '<filter id="tuy"><feTurbulence type="fractalNoise" baseFrequency=".09" numOctaves="3"/><feDisplacementMap in="SourceGraphic" scale="9"/><feGaussianBlur stdDeviation=".6"/></filter>'
           '<g fill="#eadcc0" opacity=".95" filter="url(#tuy)"><ellipse cx="24" cy="36" rx="12" ry="28" transform="rotate(-28 24 36)"/><ellipse cx="66" cy="22" rx="12" ry="30"/>'
           '<ellipse cx="100" cy="50" rx="11" ry="27" transform="rotate(30 100 50)"/><ellipse cx="32" cy="88" rx="9" ry="20" transform="rotate(-40 32 88)"/></g>'
           '<path d="M38 168 C30 200 34 244 46 256 H74 C86 244 90 200 82 168 Z" fill="#b48a62"/><path d="M40 168h40v8H40z" fill="#9a7250"/>'
           '<path d="M46 256 C40 232 40 200 46 176" stroke="rgba(255,255,255,.25)" stroke-width="4" fill="none"/></svg></span>')
KURE = ('<span class="obje kure" aria-hidden="true"><svg viewBox="0 0 80 110"><defs><radialGradient id="kg" cx=".38" cy=".35" r=".7">'
        '<stop offset="0" stop-color="#e9d8a8"/><stop offset=".6" stop-color="#b8965a"/><stop offset="1" stop-color="#6e5228"/></radialGradient></defs>'
        '<circle cx="40" cy="44" r="30" fill="url(#kg)"/><g fill="#7a6a3e" opacity=".75"><path d="M22 34c6-8 14-6 16 0s-6 10-10 14-8-2-6-14z"/>'
        '<path d="M46 26c8 0 14 6 12 12s-8 4-10 10-8 6-8-2 0-20 6-20z"/><path d="M48 58c4 2 6 6 2 10s-8 0-6-4 0-8 4-6z"/></g>'
        '<path d="M40 14a30 30 0 0 1 0 60" fill="none" stroke="#8a6a2c" stroke-width="3" transform="rotate(-20 40 44)"/>'
        '<path d="M40 74v18" stroke="#6e5228" stroke-width="4"/><path d="M22 100c4-8 32-8 36 0z" fill="#5e4420"/><path d="M20 100h40v4H20z" fill="#4a3418"/></svg></span>')
SAAT = ('<span class="obje saat" aria-hidden="true"><svg viewBox="0 0 80 90"><rect x="6" y="8" width="68" height="74" rx="4" fill="#c9a55c"/>'
        '<rect x="10" y="12" width="60" height="66" rx="3" fill="rgba(255,255,255,.35)"/><circle cx="40" cy="45" r="24" fill="#f7f3ea" stroke="#b08a3e" stroke-width="2"/>'
        '<g stroke="#333" stroke-width="1.5"><path d="M40 24v4M40 62v4M19 45h4M57 45h4"/></g><path d="M40 45V32" stroke="#222" stroke-width="2.5" stroke-linecap="round"/>'
        '<path d="M40 45l11 6" stroke="#222" stroke-width="2" stroke-linecap="round"/><circle cx="40" cy="45" r="2" fill="#222"/></svg></span>')
ODA_ALT = '<div class="zemin" aria-hidden="true"><span class="hali"></span></div>'
DOLAP_ALT = ('<div class="dolap-alt" aria-hidden="true"><span class="kapak"><i></i></span><span class="kapak"><i></i></span></div>'
             '<span class="ayak a1" aria-hidden="true"></span><span class="ayak a2" aria-hidden="true"></span>')


def uret():
    kitaplar = veri()
    parca, yigin = [], []
    for i, k in enumerate(kitaplar):
        kisa = SIRT.get(k['kitap'].split(':')[0], k['kitap'].split(':')[0])
        if k['kitap'].startswith('Siyasal İletişim'):
            kisa = k['kitap']
        yol = kapak_bul(k['kitap'])
        rk, et = CILT[SIRA[i % 12] if i < 12 else SIRA[(i * 5) % 12]]
        yazi = '#e6c66e'
        h = int(hashlib.md5(k['kitap'].encode()).hexdigest(), 16)
        gen = 32 + h % 20               # 32-51 px
        boy = 80 + (h >> 8) % 19        # sırt yüksekliği, rafın yüzdesi
        tur = (h >> 16) % 3             # 0 yaldız, 1 modern, 2 etiketli
        if tur == 2 and gen < 40:
            tur = 1
        kk = SIRT_KISA.get(k['kitap']) or SIRT_KISA.get(k['kitap'].split(':')[0])
        lang = ' lang="en"' if k['kitap'].startswith(INGILIZCE) else ''
        ad_html = f'<span class="sirt-ad"{lang}>{e(etiket(k["kitap"]))}</span>'
        if k['kitap'].startswith(YATIK):
            uz = 150 + h % 26
            yigin.append(
                f'<button type="button" class="yatik cilt" style="--r:{rk};--e:{et};--y:{yazi};--g:{int(gen*.8)}px;--u:{uz}px;--k:{(h>>4)%9-4}px"'
                f' data-kitap="{e(k["kitap"])}" data-baslik="{e(k["baslik"])}" data-yazar="{e(k["yazar"])}"'
                f' data-ed="{e(k["ed"])}" data-yayinevi="{e(k["yayinevi"])}" data-yil="{k["yil"]}"'
                f' data-kapak="{"/" + yol if yol else ""}" aria-label="{e(kisa)} ({k["yil"]}): bölümümü göster">'
                f'<span class="sirt-ic"><span class="sirt-ad"{lang}>{e(etiket(k["kitap"]))}</span><span class="sirt-yil">{k["yil"]}</span></span></button>')
            continue
        if len(parca) == 7:
            parca.append(MIKROFON + CERCEVE)
        egik = ' egik' if k['kitap'].startswith(EGIK) else ''
        parca.append(
            f'<button type="button" class="sirt cilt{egik}" style="--r:{rk};--e:{et};--y:{yazi};--g:{gen}px;--b:{boy}%"'
            f' data-kitap="{e(k["kitap"])}" data-baslik="{e(k["baslik"])}" data-yazar="{e(k["yazar"])}"'
            f' data-ed="{e(k["ed"])}" data-yayinevi="{e(k["yayinevi"])}" data-yil="{k["yil"]}"'
            f' data-kapak="{"/" + yol if yol else ""}" aria-label="{e(kisa)} ({k["yil"]}): bölümümü göster">'
            f'<span class="sirt-ic">{ad_html}<span class="sirt-yil">{k["yil"]}</span></span></button>')
    return ('<!--RAF-BASLA-->\n'
            f'      <h3 class="alt-baslik">Bölüm yazdığım kitaplar</h3>\n'
            f'      <p class="raf-not">{len(kitaplar)} kitap. Bir kitabın sırtına dokunun, bölümüm açılsın.</p>\n'
            '      <div class="oda">' + ODA_UST + '<div class="govde"><div class="dolap"><div class="kitaplik" id="kitaplik">' + ''.join(parca) + '<span class="dayak" aria-hidden="true"></span><span class="yigin">' + ''.join(yigin) + '</span>' + SAKSI + KURE + SAAT + '</div></div>' + DOLAP_ALT + '</div>' + ODA_ALT + '</div>\n'
            '      <!--RAF-BITIR-->')


if __name__ == '__main__':
    p = os.path.join(KOK, 'index.html')
    s = open(p, encoding='utf-8').read()
    yeni = re.sub(r'<!--RAF-BASLA-->.*?<!--RAF-BITIR-->', lambda m: uret(), s, flags=re.S)
    open(p, 'w', encoding='utf-8').write(yeni)
    print('raf güncellendi')
