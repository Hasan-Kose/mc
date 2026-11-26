#!/usr/bin/env python3
"""Paket metin denetimi (Gün 6): oyuncuya görünen metinleri `sunucu-metin-kontrolu` betiğinden (kontrol.py)
geçirir.

Kullanım:
  python3 araclar/metin_denetimi.py [paket_plugins_klasoru] [--canli sunucu/plugins] [--ayrinti]

- DeluxeMenus menüleri doğrudan menü kipinde denetlenir (lore, display_name, menu_title, [message] ...).
- Diğer YAML dosyalarından yalnızca oyuncu metni anahtarları okunur (lore, add-lore, display-name, name, title,
  Display, Lore, FullDescription, [message]/[broadcast] komutları, ConditionalEvents mesaj eylemleri,
  MythicMobs message{m="..."}). Formüller, komutlar ve ayar değerleri metin sayılmaz.
- ÜRETİCİNİN YAZDIĞI dosyalar ("yazar" grubu) için her bulgu sayılır.
- CANLIDAN TÜRETİLEN dosyalarda (canlıda aynı yolda dosya var) üretici yalnızca sayıları değiştirir; canlının kendi
  metin biçimi bu denetimin konusu değildir. Bu dosyalar canlı sürümüyle karşılaştırılır ve yalnızca YENİ
  bulgular (canlıda olmayan) sayılır.
Çıkış kodu: yazar grubunda ya da canlıya göre yeni bulgularda HATA varsa 1.
"""
import argparse
import io
import os
import re
import sys
from collections import Counter
from contextlib import redirect_stdout

import yaml

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
import kontrol  # noqa: E402  (sunucu-metin-kontrolu betiği, sürüm 2)

# Üreticinin kendi yazdığı (canlıda aynı yolda bulunsa bile tümüyle üretilen) dosyalar
YAZAR_DESENLERI = [
    r"^DeluxeMenus/gui_menus/hardsurvival/", r"^UltimateShop/", r"^ConditionalEvents/",
    r"^MythicMobs/", r"^Jobs/jobs/",
]
ETIKET = re.compile(r"(?:\(@[a-z]\)|@[a-z](?:\[[a-z]+\])?)+")


def yazar_mi(goreli):
    return any(re.search(d, goreli) for d in YAZAR_DESENLERI)


def etiket_sil(s):
    """UltimateShop add-lore koşul etiketlerini (@a, @b@v, (@n), (@w), @z[rich]) satır başından kaldırır.
    Yalnızca `{buy-click}` gibi tek yer tutucudan oluşan satır eklentide metne çevrilir; denetlenmez."""
    if s.startswith(("@", "(@")):
        s = ETIKET.match(s).group(0) and ETIKET.sub("", s, count=1) if ETIKET.match(s) else s
        s = s.lstrip()
    return "" if re.fullmatch(r"\{[a-z-]+\}", s) else s


def metin_topla(dugum, yol, cikti):
    """Oyuncu metni anahtarlarını `cikti` listesine (yol, tür, [satırlar]) olarak ekler."""
    if isinstance(dugum, dict):
        for k, v in dugum.items():
            k = str(k)
            kl = k.lower()
            if kl in ("lore", "add-lore", "fulldescription", "description") and isinstance(v, list) \
                    and all(isinstance(x, str) for x in v):
                cikti.append((f"{yol}.{k}", "lore", [etiket_sil(x) for x in v]))
            elif kl == "shop-name" and isinstance(v, str):
                cikti.append((f"{yol}.{k}", "title", [v]))
            elif kl in ("display_name", "display-name", "name", "display") and isinstance(v, str):
                cikti.append((f"{yol}.{k}", "name", [v]))
            elif kl in ("title", "menu_title") and isinstance(v, str) and "{" not in v[:1]:
                cikti.append((f"{yol}.{k}", "title", [v]))
            elif kl == "lore" and isinstance(v, list):
                cikti.append((f"{yol}.{k}", "lore", [str(x) for x in v]))
            elif kl.endswith("commands") and isinstance(v, list):
                msgs = [re.sub(r"^\[(message|broadcast)\]\s*", "", x) for x in v
                        if isinstance(x, str) and re.match(r"^\[(message|broadcast)\]", x)]
                if msgs:
                    cikti.append((f"{yol}.{k}", "chat", msgs))
                for x in v:
                    m = re.match(r"^\[sound\]\s*(\S+)", x) if isinstance(x, str) else None
                    if m and m.group(1) not in kontrol.SES_KABUL and m.group(1).upper() not in kontrol.SES_KABUL:
                        cikti.append((f"{yol}.{k}", "sound", [m.group(1)]))
            elif kl == "actions" and isinstance(v, dict):
                # ConditionalEvents: actions → grup → ["message: ...", "centered_message: ...", "actionbar: ..."]
                for grup, liste in v.items():
                    if isinstance(liste, list):
                        msgs = [re.sub(r"^(?:to_all: |to_world: )?(?:centered_message|message|actionbar): ?", "", x)
                                for x in liste if isinstance(x, str)
                                and re.match(r"^(?:to_all: |to_world: )?(?:centered_message|message|actionbar):", x)]
                        msgs = [re.sub(r";\d+$", "", x) if x.startswith("&") and re.search(r";\d+$", x) else x
                                for x in msgs]
                        if msgs:
                            cikti.append((f"{yol}.{k}.{grup}", "chat", msgs))
                        for x in liste:
                            m = re.match(r"^playsound: ?([A-Z_]+)", x) if isinstance(x, str) else None
                            if m and m.group(1) not in kontrol.SES_KABUL:
                                cikti.append((f"{yol}.{k}.{grup}", "sound", [m.group(1)]))
                    else:
                        metin_topla(liste, f"{yol}.{k}.{grup}", cikti)
            elif isinstance(v, str) and kl in ("skills",):
                pass
            else:
                metin_topla(v, f"{yol}.{k}", cikti)
    elif isinstance(dugum, list):
        for i, v in enumerate(dugum):
            if isinstance(v, str) and "message{" in v:
                m = re.search(r'message\{m="([^"]*)"\}', v)
                if m:
                    cikti.append((f"{yol}[{i}]", "chat", [m.group(1)]))
            else:
                metin_topla(v, f"{yol}[{i}]", cikti)


def bulgular(dosya):
    """Dosyadaki bulguları [(düzey, konum, ileti)] olarak döndürür. YAML okunamazsa HATA."""
    try:
        veri = yaml.safe_load(open(dosya, encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return [("HATA", "dosya", f"okunamadı: {str(e).splitlines()[0]}")]
    ogeler = []
    metin_topla(veri, "", ogeler)
    sonuc = []
    for yol, tur, satirlar in ogeler:
        for i, satir in enumerate(satirlar):
            cikis = []
            tur_ = tur
            if tur == "chat" and "&l" in satir and len(kontrol.visible(satir).split()) <= 3:
                tur_ = "title"        # sohbet bloğu başlığı (kalın small caps): cümle değildir, yalnızca glif denetimi
            kontrol.check_line(satir, satirlar[i + 1] if i + 1 < len(satirlar) else None, tur_,
                               kontrol.LORE_SINIR, cikis, False)
            for dz, ileti in dict.fromkeys(cikis):
                konum = yol.lstrip(".") + (f"[{i}]" if len(satirlar) > 1 else "")
                sonuc.append((dz, konum, ileti))
    return sonuc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("paket", nargs="?", default="sunucu/plugins/_HardSurvival-Paket/plugins")
    ap.add_argument("--canli", default="sunucu/plugins")
    ap.add_argument("--ayrinti", action="store_true")
    a = ap.parse_args()
    paket, canli = os.path.abspath(a.paket), os.path.abspath(a.canli)
    yazar_h = yazar_u = yeni_h = yeni_u = 0
    satirlar = []
    ayrinti = []
    for kok, _, dosyalar in sorted(os.walk(paket)):
        for ad in sorted(dosyalar):
            if not ad.endswith(".yml"):
                continue
            yol = os.path.join(kok, ad)
            goreli = os.path.relpath(yol, paket).replace(os.sep, "/")
            b = bulgular(yol)
            canli_yol = os.path.join(canli, goreli)
            if yazar_mi(goreli) or not os.path.exists(canli_yol):
                grup = "yazar"
                say = Counter(d for d, _, _ in b)
                yazar_h += say["HATA"]
                yazar_u += say["UYARI"]
                yeni = b
            else:
                grup = "canlıdan"
                eski = Counter((d, k, m) for d, k, m in bulgular(canli_yol))
                yeni = []
                for bulgu in b:
                    if eski[bulgu] > 0:
                        eski[bulgu] -= 1
                    else:
                        yeni.append(bulgu)
                say = Counter(d for d, _, _ in yeni)
                yeni_h += say["HATA"]
                yeni_u += say["UYARI"]
            if yeni or a.ayrinti:
                satirlar.append(f"{grup:9} {say['HATA']:4} hata {say['UYARI']:4} uyarı  {goreli}")
            for d, k, m in yeni:
                ayrinti.append(f"  {d:5} {goreli} :: {k}: {m}")
    print("\n".join(satirlar) if satirlar else "Bulgu yok.")
    if a.ayrinti:
        print("\n".join(ayrinti))
    print(f"\nYazar (üretici şablonları): {yazar_h} hata, {yazar_u} uyarı")
    print(f"Canlıdan türetilenler: canlıya göre yeni {yeni_h} hata, {yeni_u} uyarı")
    return 1 if (yazar_h or yeni_h) else 0


if __name__ == "__main__":
    sys.exit(main())
