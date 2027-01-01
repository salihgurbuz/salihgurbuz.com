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


def uret():
    kitaplar = veri()
    parca = []
    for i, k in enumerate(kitaplar):
        kisa = SIRT.get(k['kitap'].split(':')[0], k['kitap'].split(':')[0])
        if k['kitap'].startswith('Siyasal İletişim'):
            kisa = k['kitap']
        yol = kapak_bul(k['kitap'])
        rk = renk(yol, k['kitap'])
        yazi = '#111' if acik_mi(rk) else '#fff'
        h = int(hashlib.md5(k['kitap'].encode()).hexdigest(), 16)
        gen = 32 + h % 20               # 32-51 px
        boy = 80 + (h >> 8) % 19        # sırt yüksekliği, rafın yüzdesi
        tur = (h >> 16) % 3             # 0 yaldız, 1 modern, 2 etiketli
        if tur == 2 and gen < 40:
            tur = 1
        kk = SIRT_KISA.get(k['kitap']) or SIRT_KISA.get(k['kitap'].split(':')[0])
        lang = ' lang="en"' if k['kitap'].startswith(INGILIZCE) else ''
        if kk and kk != kisa:
            ad_html = f'<span class="sirt-ad uzun"{lang}>{e(kisa)}</span><span class="sirt-ad kisa"{lang}>{e(kk)}</span>'
        else:
            ad_html = f'<span class="sirt-ad"{lang}>{e(kisa)}</span>'
        parca.append(
            f'<button type="button" class="sirt v{tur}" style="--r:{rk};--y:{yazi};--g:{gen}px;--b:{boy}%"'
            f' data-kitap="{e(k["kitap"])}" data-baslik="{e(k["baslik"])}" data-yazar="{e(k["yazar"])}"'
            f' data-ed="{e(k["ed"])}" data-yayinevi="{e(k["yayinevi"])}" data-yil="{k["yil"]}"'
            f' data-kapak="{"/" + yol if yol else ""}" aria-label="{e(kisa)} ({k["yil"]}): bölümümü göster">'
            f'<span class="sirt-ic">{ad_html}<span class="sirt-amb">{e(amblem(k["yayinevi"]))}</span></span></button>')
    return ('<!--RAF-BASLA-->\n'
            f'      <h3 class="alt-baslik">Bölüm yazdığım kitaplar</h3>\n'
            f'      <p class="raf-not">{len(kitaplar)} kitap. Bir kitabın sırtına dokunun, bölümüm açılsın.</p>\n'
            '      <div class="dolap"><div class="kitaplik" id="kitaplik">' + ''.join(parca) + '<span class="dayak" aria-hidden="true"></span></div></div>\n'
            '      <!--RAF-BITIR-->')


if __name__ == '__main__':
    p = os.path.join(KOK, 'index.html')
    s = open(p, encoding='utf-8').read()
    yeni = re.sub(r'<!--RAF-BASLA-->.*?<!--RAF-BITIR-->', lambda m: uret(), s, flags=re.S)
    open(p, 'w', encoding='utf-8').write(yeni)
    print('raf güncellendi')
