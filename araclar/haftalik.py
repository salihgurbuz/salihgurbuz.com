#!/usr/bin/env python3
"""Haftalık radyo yayınını günceller (index.html ve en/index.html).
Kullanım:
  python3 araclar/haftalik.py mc  <DRIVE_DOSYA_ID> <BOLUM_NO> <GG.AA.YYYY> [KISIM]
  python3 araclar/haftalik.py mgo <DRIVE_DOSYA_ID> <BOLUM_NO> <GG.AA.YYYY> [KISIM]
  python3 araclar/haftalik.py yt  <SIRA>   (Dinle ve izle: oynatma listesinin kaçıncı kaydı öne çıksın)
mc  = Medya ve Çocuk, mgo = Medya: Görünenler ve Ötesi.
Sitede her program için yalnızca bu haftanın bölümü durur; liste sitede yer almaz.
"""
import re, sys, pathlib
AY_TR=['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık']
AY_EN=['January','February','March','April','May','June','July','August','September','October','November','December']
def youtube(sira):
    kok = pathlib.Path(__file__).resolve().parent.parent
    for dosya in (kok/'index.html', kok/'en/index.html'):
        s = dosya.read_text(encoding='utf-8')
        s2, n = re.subn(r'(<iframe id="haftaVideo" data-sira=")\d+(" src="[^"]*?index=)\d+', lambda m: m.group(1)+str(sira)+m.group(2)+str(sira), s)
        if n != 1: sys.exit(f'{dosya.name}: haftanın videosu bulunamadı')
        dosya.write_text(s2, encoding='utf-8'); print(dosya.relative_to(kok), '→ video sırası', sira)
def sitemap_tazele():
    import datetime
    kok = pathlib.Path(__file__).resolve().parent.parent
    sm = kok/'sitemap.xml'; bugun = datetime.date.today().isoformat()
    s = sm.read_text(encoding='utf-8')
    s2 = re.sub(r'(<loc>https://salihgurbuz.com/(?:en/)?</loc>\s*<lastmod>)[^<]*', lambda m: m.group(1)+bugun, s)
    sm.write_text(s2, encoding='utf-8'); print('sitemap.xml → lastmod', bugun)
def main():
    if len(sys.argv)==3 and sys.argv[1]=='yt' and sys.argv[2].isdigit():
        youtube(int(sys.argv[2])); return sitemap_tazele()
    if len(sys.argv) not in (5,6) or sys.argv[1] not in ('mc','mgo'):
        sys.exit(__doc__)
    prog, fid, no, tarih = sys.argv[1:5]; kisim = sys.argv[5] if len(sys.argv)==6 else ''
    if not re.fullmatch(r'[A-Za-z0-9_-]{20,}', fid): sys.exit('Geçersiz Drive dosya kimliği')
    g,a,y = (int(x) for x in tarih.split('.'))
    kok = pathlib.Path(__file__).resolve().parent.parent
    for dosya, dil in ((kok/'index.html','tr'),(kok/'en/index.html','en')):
        s = dosya.read_text(encoding='utf-8')
        if dil=='tr':
            bolum = f'{int(no)}. bölüm' + (f' · {kisim}. kısım' if kisim else ''); t = f'{g} {AY_TR[a-1]} {y}'
        else:
            bolum = f'Episode {int(no)}' + (f' · part {kisim}' if kisim else ''); t = f'{AY_EN[a-1]} {g}, {y}'
        desen = re.compile(r'(<article class="hafta-kart" data-program="'+prog+r'" data-id=")[^"]*(">.*?<b class="hafta-bolum">)[^<]*(</b>[^<]*<span class="hafta-tarih">)[^<]*(</span>)', re.S)
        s2, n = desen.subn(lambda m: m.group(1)+fid+m.group(2)+bolum+m.group(3)+t+m.group(4), s)
        if n != 1: sys.exit(f'{dosya.name}: {prog} kartı bulunamadı')
        dosya.write_text(s2, encoding='utf-8'); print(dosya.relative_to(kok), '→', bolum, t)
main()
if len(sys.argv)>=5: sitemap_tazele()
