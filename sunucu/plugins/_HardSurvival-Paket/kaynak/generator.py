#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
HARD SURVIVAL ◆ CONFIG ÜRETİCİ
Tek kaynak (denge.yml + deger_kayit.yml) → tüm eklenti config'leri.

Kullanım:  python generator.py
           SUNUCU_PLUGINS=/yol/plugins python generator.py   (canlı klasör başka yerdeyse)
Girdi:     kaynak/denge.yml, kaynak/deger_kayit.yml ve canlı config'ler
           (SUNUCU_PLUGINS, varsayılan: paketin bir üst klasörü = sunucunun plugins/).
           Temel dosya: duzeltmeler/<yol>, yoksa kaynak/temel/<yol>, yoksa canlı dosya (canli_yol; S68). Hepsi yalnızca
           OKUNUR; temel alınan dosya yoksa üretici hata verir.
Çıktı:     ../plugins/<Eklenti>/...   (sunucunun plugins klasörüne kopyalanır)
           ../veri/*.csv              (denge tabloları)
"""
import csv
import math
import os
import re
import sys

import yaml

BURASI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BURASI)
from tr_isimler import ESYA, YARATIK, MENU_AD  # noqa: E402
import menu_sablon as SB  # noqa: E402

KOK = os.path.dirname(BURASI)
PLG = os.path.join(KOK, "plugins")
VERI = os.path.join(KOK, "veri")
# Canlı sunucu plugins/ klasörü (yalnızca okunur). Paket plugins/_HardSurvival-Paket/ altında durur.
SUNUCU_PLUGINS = os.path.abspath(os.environ.get("SUNUCU_PLUGINS", os.path.dirname(KOK)))
# Metin/hata düzeltilmiş kopyalar (kök = plugins/ karşılığı). Karşılığı olan dosyada canlı yerine bu okunur (canli_yol).
# Sıra: duzeltmeler/ → kaynak/temel/ → canlı. kaynak/temel/, çıktısı paket plugins/ altında da bulunan (ekonomi + metin
# birlikte üretilen) dosyaların düzeltilmiş temelidir; kurulumda kopyalanmaz, yalnızca üretici okur (S68).
DUZELTME = os.path.join(KOK, "duzeltmeler")
TEMEL = os.path.join(BURASI, "temel")

# Artık üretilmeyen, kurulursa zarar veren eski çıktılar (üretici her çalışmada siler).
# Temel alınan / doğrulama için okunan canlı dosyalar (üretim başlamadan hepsi denetlenir)
CANLI_GEREKLI = [
    "DeluxeMenus/config.yml",
    "Jobs/generalConfig.yml",
    "MythicMobs/config/config-mobs.yml",
    "ExcellentEconomy/currencies/souls.yml",
    "UltimateShop/languages/tr_TR.yml",
    "AxTrade/config.yml",
]

ESKI_CIKTILAR = [
    # S10: canlıdaki survivalmenu1 kaydını silen eski tam kopya → yerine config.YAMA.yml
    "plugins/DeluxeMenus/config.yml",
    # Gün 6: tek şablon yerine dükkân sayfası başına şablon (hs-sablon-<dosya>.yml)
    "plugins/UltimateShop/shop_menu_templates/hs-sablon.yml",
]

D = yaml.safe_load(open(os.path.join(BURASI, "denge.yml"), encoding="utf-8"))
R = yaml.safe_load(open(os.path.join(BURASI, "deger_kayit.yml"), encoding="utf-8"))

EK, CG, MS, YT, YR, OL, DN, PH = (D["ekonomi"], D["caglar"], D["meslek"], D["yetenek"],
                                  D["yaratik"], D["olum"], D["dunyalar"], D["placeholder"])
CAPA = EK["capa_saatlik_emek"]
YK = D["yutaklar"]          # Gün 4: gider kapıları (yutaklar)
KR = D["kararlar"]          # SORUNLAR kararları (S26, S27, S30, S38, S39, S40, S43, S44, S57); docs/KARARLAR_UYGULAMA.md
EV_SINIRI = YK["essentials"]["ev_siniri"]

# ── Renk paleti ──────────────────────────────────────────────
ALTIN, TOPRAK, CAMGOBEGI, TURKUAZ = "#E8C46A", "#B08D57", "#2EC4B6", "#4FE3E0"
GRI, KOYU, KIRMIZI, YESIL = "#8A9399", "#5C6670", "#E06C6C", "#7FD48A"
AYRAC = "&#5C6670▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬▬"


class Yaz(yaml.SafeDumper):
    pass


def _str(d, v):
    stil = "'" if (any(c in v for c in ":#{}[]&%*!|>'\",") or v == "" or v.strip() != v) else None
    return d.represent_scalar("tag:yaml.org,2002:str", v, style=stil)


Yaz.add_representer(str, _str)


class Kot(str):
    """Her zaman tek tırnaklı yazılan metin (UltimateShop yerleşim satırları: 1E5 gibi sayı sanılmasın)."""


Yaz.add_representer(Kot, lambda d, v: d.represent_scalar("tag:yaml.org,2002:str", str(v), style="'"))
Yaz.ignore_aliases = lambda self, data: True   # aynı liste iki yerde kullanılsa da takma ad (&id001) yazılmaz


def yaz(yol, veri, baslik="", genislik=200):
    tam = os.path.join(KOK, yol)
    os.makedirs(os.path.dirname(tam), exist_ok=True)
    with open(tam, "w", encoding="utf-8", newline="\n") as f:
        if baslik:
            f.write(baslik.rstrip() + "\n")
        if isinstance(veri, str):
            f.write(veri)
        else:
            yaml.dump(veri, f, Dumper=Yaz, allow_unicode=True, sort_keys=False, width=genislik)
    return tam


def r2(x):
    return float(f"{x:.2f}")


def yuvarla_guzel(x):
    """Maliyetleri okunur sayılara yuvarlar (2 anlamlı basamak)."""
    if x <= 0:
        return 0
    us = 10 ** (int(math.log10(x)) - 1)
    return int(round(x / us) * us)


def baslik(ad, aciklama):
    return (f"# ══════════════════════════════════════════════════════════════\n"
            f"#  HARD SURVIVAL ◆ {ad}\n#  {aciklama}\n"
            f"#  Bu dosya generator.py tarafından üretildi. Elle düzenlemeyin;\n"
            f"#  kaynak/denge.yml veya kaynak/deger_kayit.yml'yi değiştirin.\n"
            f"# ══════════════════════════════════════════════════════════════\n")


def nokta(x):
    """12000 → '12.000' (Türkçe binlik ayırıcı)."""
    return f"{x:,}".replace(",", ".")


# ── Canlı dosya okuma ve yorum koruyan yama ──────────────────
def canli_yol(goreli):
    """Temel alınacak dosyanın yolu: duzeltmeler/<goreli> varsa o, sonra kaynak/temel/<goreli> (metin/hata
    düzeltilmiş kopyalar, S68), yoksa canlı sunucu dosyası. Böylece çıktı hem düzeltmeyi hem ekonomi değerlerini
    taşır ve aynı dosya iki yerde (duzeltmeler/ + plugins/) bulunmaz. Yoksa sessizce atlamak yerine açık hata verir (S15)."""
    for kok in (DUZELTME, TEMEL):
        duzeltme = os.path.join(kok, goreli)
        if os.path.isfile(duzeltme):
            return duzeltme
    yol = os.path.join(SUNUCU_PLUGINS, goreli)
    if not os.path.isfile(yol):
        raise SystemExit(
            f"HATA: Temel alınacak canlı dosya bulunamadı: {yol}\n"
            f"      SUNUCU_PLUGINS ortam değişkeniyle sunucunun plugins/ klasörünü gösterin\n"
            f"      (şu an: {SUNUCU_PLUGINS}). Üretim durduruldu.")
    return yol


def canli_oku(goreli):
    with open(canli_yol(goreli), encoding="utf-8") as f:
        return f.read()


def temel_denetle():
    """kaynak/temel/ kopyaları yalnızca metni düzeltir: anahtar kümesi canlı dosyayla aynı kalmalı (S68)."""
    for kok, _, adlar in sorted(os.walk(TEMEL)):
        for ad in sorted(adlar):
            yol = os.path.join(kok, ad)
            goreli = os.path.relpath(yol, TEMEL).replace(os.sep, "/")
            canli = os.path.join(SUNUCU_PLUGINS, goreli)
            if not os.path.isfile(canli):
                raise SystemExit(f"HATA: kaynak/temel/{goreli}: canlıda karşılığı yok: {canli}")
            anahtarlar = lambda y: {tuple(map(str, p)) for p, _ in _yapraklar(yaml.safe_load(open(y, encoding="utf-8")) or {})}
            fark = anahtarlar(yol) ^ anahtarlar(canli)
            if fark:
                raise SystemExit(f"HATA: kaynak/temel/{goreli}: anahtar kümesi canlıdan farklı: "
                                 f"{sorted('.'.join(f) for f in fark)[:5]}")


def derin_birlestir(taban, ek):
    """ek'teki anahtarlar tabanın üzerine yazılır; boş olmayan sözlükler iç içe birleşir."""
    sonuc = dict(taban)
    for k, v in ek.items():
        if isinstance(v, dict) and v and isinstance(sonuc.get(k), dict):
            sonuc[k] = derin_birlestir(sonuc[k], v)
        else:
            sonuc[k] = v
    return sonuc


def _yapraklar(d, yol=()):
    for k, v in d.items():
        if isinstance(v, dict) and v:
            yield from _yapraklar(v, yol + (k,))
        else:
            yield yol + (k,), v


_ANAHTAR = re.compile(r"""^(\s*)('[^']*'|"[^"]*"|[^\s#'"\-][^:#]*?|-[^\s][^:#]*?):(?:\s|$)""")


def _icerik(s):
    t = s.strip()
    return bool(t) and not t.startswith("#")


def _girinti(s):
    return len(s) - len(s.lstrip(" "))


def _cocuklar(satirlar, bas, son, ust_girinti):
    """[bas, son) aralığında ust_girinti'den derin ilk düzeydeki anahtarlar: {ad: satır_no}."""
    adaylar = []
    for i in range(bas, son):
        m = _ANAHTAR.match(satirlar[i])
        if m and len(m.group(1)) > ust_girinti:
            adaylar.append((i, len(m.group(1)), m.group(2).strip("'\"")))
    if not adaylar:
        return {}, ust_girinti + 2
    duzey = min(a[1] for a in adaylar)
    return {ad: i for i, g, ad in adaylar if g == duzey}, duzey


def _blok_sonu(satirlar, i, son):
    """i satırındaki anahtarın bloğunun bittiği satır (dahil değil)."""
    d = _girinti(satirlar[i])
    for j in range(i + 1, son):
        s = satirlar[j]
        if not _icerik(s):
            continue
        g = _girinti(s)
        if g < d or (g == d and not s.lstrip().startswith("-")):
            return j
    return son


def _son_icerik(satirlar, bas, son):
    """[bas, son) aralığındaki son içerik satırı; yoksa bas - 1."""
    for j in range(son - 1, bas - 1, -1):
        if _icerik(satirlar[j]):
            return j
    return bas - 1


def _dok(anahtar, deger, girinti):
    metin = yaml.dump({anahtar: deger}, Dumper=Yaz, allow_unicode=True, sort_keys=False, width=200)
    return [" " * girinti + s for s in metin.rstrip("\n").split("\n")]


def yorumlu_yama(metin, degisiklik, ad):
    """Canlı YAML metnine yalnızca `degisiklik` içindeki anahtarları yazar; yorumlar ve diğer
    anahtarlar olduğu gibi kalır. Sonuç, derin_birlestir(canlı, değişiklik) ile birebir
    karşılaştırılır; tutmazsa üretim durur."""
    satirlar = metin.rstrip("\n").split("\n")
    for yol, deger in _yapraklar(degisiklik):
        bas, son, ust = 0, len(satirlar), -1
        for derinlik, k in enumerate(yol):
            cocuk, duzey = _cocuklar(satirlar, bas, son, ust)
            if k not in cocuk:
                # Eksik dal: kalan yolu iç içe sözlük olarak ebeveynin sonuna ekle
                alt = deger
                for kk in reversed(yol[derinlik + 1:]):
                    alt = {kk: alt}
                yer = max(_son_icerik(satirlar, bas, son) + 1, bas)
                satirlar[yer:yer] = _dok(k, alt, duzey if cocuk else (ust + 2 if ust >= 0 else 0))
                break
            i = cocuk[k]
            bitis = _blok_sonu(satirlar, i, son)
            if derinlik == len(yol) - 1:
                satirlar[i:_son_icerik(satirlar, i, bitis) + 1] = _dok(k, deger, duzey)
            else:
                bas, son, ust = i + 1, bitis, duzey
    sonuc = "\n".join(satirlar) + "\n"
    beklenen = derin_birlestir(yaml.safe_load(metin) or {}, degisiklik)
    if yaml.safe_load(sonuc) != beklenen:
        raise SystemExit(f"HATA: {ad} için yorum koruyan yama doğrulanamadı (yapı beklenenden farklı).")
    return sonuc


def eski_ciktilari_sil():
    for yol in ESKI_CIKTILAR:
        tam = os.path.join(KOK, yol)
        if os.path.exists(tam):
            os.remove(tam)
            print(f"  ✗ eski çıktı silindi: {yol}")


# ══════════════════════════════════════════════════════════════
# 1) EŞYA FİYATLARI
# ══════════════════════════════════════════════════════════════
def esya_tablosu():
    satirlar = []
    for dukkan, esyalar in R.items():
        if dukkan in ("yaratik_emek", "kirma_emek"):
            continue
        for mat, e in esyalar.items():
            H = EK["yari_omur"][e["kat"]]
            V = e["T"] * CAPA / 3600
            S0, B0 = V * EK["satis_orani"], V * EK["alis_orani"]
            satirlar.append(dict(
                dukkan=dukkan, mat=mat, ad=ESYA.get(mat, mat.title()), T=e["T"], kat=e["kat"],
                H=H, V=r2(V), S0=r2(max(S0, 0.01)), taban=r2(max(S0 * EK["taban_orani"], 0.01)),
                B0=r2(max(B0, 0.01)), Bmax=r2(max(B0 * EK["alis_tavan"], 0.02)),
                D=H * 10, sat=e.get("sat", True), al=e.get("al")))
    return satirlar


ESYALAR = esya_tablosu()

# Arbitraj güvencesi: en düşük alış > en yüksek satış
for e in ESYALAR:
    if e["sat"] and e["al"]:
        assert e["B0"] > e["S0"] * 1.5, f"Arbitraj riski: {e['mat']}"

# Kategori adı, simge ve çarşı lore'u için aday giriş cümleleri (menu_sablon.giris_sec piksel dengesine uyanı seçer)
DUKKAN_ADLARI = {
    "madenler": ("Madenler", "IRON_PICKAXE", [
        "Külçeler, cevherler ve değerli taşlar burada alınır ve satılır; fiyatlar gün boyunca değişir.",
        "Külçeler, cevherler ve değerli taşlar burada alınıp satılır; fiyatlar gün içinde değişir."]),
    "ciftlik": ("Çiftlik", "WHEAT", [
        "Ekinler, tohumlar ve hayvan ürünleri burada alınır ve satılır; fiyatlar gün içinde değişir."]),
    "odun": ("Ormancılık", "OAK_LOG", [
        "Kütükler, kök kütükleri ve fidan burada alınıp satılır; fiyatlar gün içinde değişir."]),
    "ganimet": ("Ganimetler", "BONE", [
        "Yaratıklardan düşen ganimetler burada alınıp satılır; fiyatlar gün içinde değişir."]),
    "bloklar": ("Yapı Blokları", "STONE_BRICKS", [
        "Taş, toprak, kum ve yapı blokları burada alınıp satılır; fiyatlar gün içinde değişir.",
        "Taş, toprak ve diğer yapı blokları burada alınıp satılır; fiyatlar gün içinde değişir."]),
}
KIMLIKLER = list("ABCDEFGHIJKLMNOPQRSTUVWXYZab")  # 28 ürün / sayfa
# Şablon düğme anahtarları: ürün kimlikleri A-Z, a, b olduğu için düğmeler rakamdır (canlı şablonlarla aynı)
D_CERCEVE, D_ZEMIN, D_BILGI, D_GERI, D_ONCEKI, D_SONRAKI, D_KAPAT = "1", "0", "2", "3", "4", "5", "6"
LORE_CANLI = "UltimateShop/languages/tr_TR.yml"
ALIS_CAPA = "@a&r&8▸ &7Alış Fiyatı"
SATIS_CAPA = "@b&r&8▸ &7Satış Fiyatı"


def canli_urun_lore():
    """Canlı dil dosyasındaki display-item.add-lore satırları. Ürün başına add-lore, genel add-lore'un
    YERİNE geçer (ObjectItem.getAddLore: öğe düzeyi boş değilse onu döndürür); bu yüzden canlı satırlar
    olduğu gibi korunur, yalnızca ürüne özgü satırlar araya eklenir. Beklenen satırlar yoksa üretim durur."""
    canli = yaml.safe_load(canli_oku(LORE_CANLI)) or {}
    satirlar = (((canli.get("override-lang") or {}).get("display-item") or {}).get("add-lore"))
    if not isinstance(satirlar, list) or not satirlar:
        raise SystemExit(f"HATA: {LORE_CANLI} içinde override-lang.display-item.add-lore listesi yok.")
    for capa in (ALIS_CAPA, SATIS_CAPA):
        if not any(s.startswith(capa) for s in satirlar):
            raise SystemExit(f"HATA: canlı add-lore içinde '{capa}…' satırı yok; ürün lore'u eklenemez.")
    return satirlar


def urun_lore(e, canli):
    """Ürünün add-lore'u: canlı satırlar + (satılıyorsa) çürüme bilgisi + (çağ kilidi varsa) kilit satırı.
    `{...}` UltimateShop'un gerçek yer tutucularıdır (ModifyDisplayItem: buy-price, sell-price,
    sell-times-player …). Kalan tam fiyat adedi için yer tutucu YOK: bu yüzden sabit sayılar (yarı ömür ve
    taban adedi, denge.yml'den) ve bugün satılan adet (`{sell-times-player}`) birlikte verilir."""
    K = SB.K
    cikis = []
    for s in canli:
        cikis.append(s)
        if s.startswith(ALIS_CAPA) and e["al"] and e["al"] > 1:
            c = CAGLAR[e["al"] - 1]
            renk_ = K["cag_" + str(e["al"])]
            cikis.append(f"@a&r&8▸ &7Alış Kilidi &8› {renk_}{c['sembol']} {c['ad']} &file açılır. "
                         f"&8({K['kilit']}{SB.DURUM_SEMBOL['kilit']}&8)")
        if s.startswith(SATIS_CAPA) and e["sat"]:
            taban_adet = math.ceil(e["H"] * math.log2(1 / EK["taban_orani"]))
            cikis += [
                f"@b&r&8▸ &7Çürüme &8› &fHer {K['sayi']}{nokta(e['H'])}&f adette fiyat yarıya iner.",
                f"@b&r&8▸ &7Taban &8› {K['akce']}{e['taban']} ⛃&f, {K['sayi']}{nokta(taban_adet)}&f adetten sonra.",
                f"@b&r&8▸ &7Bugün Satılan &8› {K['sayi']}{{sell-times-player}}&f adet.",
            ]
    return cikis


def dukkan_uret():
    sayfalar = []
    canli = canli_urun_lore()
    for dk, (ad, ikon, _giris) in DUKKAN_ADLARI.items():
        liste = [e for e in ESYALAR if e["dukkan"] == dk]
        parcalar = [liste[i:i + 28] for i in range(0, len(liste), 28)]
        for si, parca in enumerate(parcalar, 1):
            dosya = f"hs_{dk}" + ("" if si == 1 else f"_{si}")
            items = {}
            for kid, e in zip(KIMLIKLER, parca):
                SB.malzeme_dogrula(e["mat"], f"dükkân {dosya}")
                urun = {
                    "display-name": SB.ad(e["ad"]),
                    "price-mode": "ANY",
                    "product-mode": "CLASSIC_ALL",
                    "products": {1: {"material": e["mat"], "amount": 1}},
                }
                if e["al"]:
                    urun["buy-prices"] = {1: {
                        "economy-plugin": "Vault",
                        "amount": f"{e['B0']} * (1 + {EK['talep_k']} * {{buy-times-server}} / {e['D']})",
                        "min-amount": e["B0"], "max-amount": e["Bmax"], "start-apply": 0,
                        "placeholder": f"{SB.K['akce']}{{amount}} ⛃ &fakçe"}}
                    urun["buy-times-reset-mode"] = "TIMED"
                    urun["buy-times-reset-time"] = EK["sifirlama_saati"]
                    if e["al"] > 1:
                        urun["buy-conditions"] = {1: {"type": "permission",
                                                      "permission": f"hs.cag.{e['al']}"}}
                if e["sat"]:
                    urun["sell-prices"] = {1: {
                        "economy-plugin": "Vault",
                        "amount": f"{e['S0']} * (0.5 ^ ({{sell-times-player}} / {e['H']}))",
                        "min-amount": e["taban"], "max-amount": e["S0"], "start-apply": 0,
                        "placeholder": f"{SB.K['akce']}{{amount}} ⛃ &fakçe"}}
                    urun["sell-times-reset-mode"] = "TIMED"
                    urun["sell-times-reset-time"] = EK["sifirlama_saati"]
                urun["add-lore"] = urun_lore(e, canli)
                items[kid] = urun
            baslik_ = "&8" + SB.kucuk_harf(ad) + ("" if si == 1 else f" &8· {si}")
            veri = {"settings": {
                "menu": f"hs-sablon-{dosya}", "buy-more": True,
                "shop-name": baslik_, "hide-message": False}, "items": items}
            yaz(f"plugins/UltimateShop/shops/{dosya}.yml", veri,
                baslik("DÜKKÂN · " + ad.upper(), "Çürüyen satış + talep duyarlı alış fiyatları."))
            sayfalar.append((dosya, ad, ikon, si, parca, len(parcalar), dk))
    return sayfalar


def _duz_tik(eylem_ses):
    return {1: {"type": "sound", "sound": SB.SES_ANAHTAR[eylem_ses]}}


def sablon_uret(sayfalar):
    """Her dükkân sayfası için ayrı şablon (sunucu-menu-duzeni, 54'lük iskelet): bilgi 4, geri 45, önceki 48,
    kapat 49, sonraki 50; boş içerik yuvaları zemin camı; sayfa okları yalnızca komşu sayfa varsa."""
    for dosya, ad, ikon, si, parca, toplam, dk in sayfalar:
        bilgi_adaylari = [
            ("Her satış, o günkü satış fiyatınızı düşürür.", "Sattıkça o günkü satış fiyatınız düşer."),
            (f"Fiyatlar her gece {SB.K['sure']}00:00&f'da yenilenir.",
             f"Bütün fiyatlar her gece {SB.K['sure']}00:00&f'da yenilenir."),
            ("Çok alınan ürünlerin alış fiyatı yükselir.", "Çok alınan ürünlerin alış fiyatı da yükselir.",
             "Sunucuda çok alınan ürünün alış fiyatı artar.")]
        yari = sorted({e["H"] for e in parca})
        yari_m = (f"Yarı ömür {SB.K['sayi']}{nokta(yari[0])}&f adetten {SB.K['sayi']}{nokta(yari[-1])}&f adede kadar.",
                  f"Çürüme yarı ömrü {SB.K['sayi']}{nokta(yari[0])}&f ile {SB.K['sayi']}{nokta(yari[-1])}&f adet arasında.")
        grup = SB.grup_sec([(None, a) for a in bilgi_adaylari] + [(None, yari_m)], f"dükkân bilgi {dosya}",
                           alt=190)
        giris_b = SB.giris_sec(["Fiyatlar gün içinde değişir; ne kadar sattığınız ve sunucunun ne kadar aldığı "
                                "fiyatları belirler."], "dükkân bilgi girişi")
        butonlar = {
            D_CERCEVE: {"display-item": {"material": "GRAY_STAINED_GLASS_PANE", "name": " "}},
            D_ZEMIN: {"display-item": {"material": "BLACK_STAINED_GLASS_PANE", "name": " "}},
            D_BILGI: {"display-item": {"material": "BOOK", "name": SB.ad("Fiyatlar Nasıl İşler?"),
                                       "lore": SB.lore(giris_b, [(SB.baslik("Nasıl Okunur", "bilgi"), grup)])}},
            D_GERI: {"display-item": {"material": "ARROW", "name": SB.ad("Geri Dön"),
                                      "lore": ["&r&8· &7Çarşı menüsüne dönersiniz."]},
                     "actions": {**_duz_tik("gecis"), 2: {"type": "open_menu", "menu": "hs-carsi"}}},
            D_KAPAT: {"display-item": {"material": "BARRIER", "name": SB.ad("Kapat", "olumsuz"),
                                       "lore": ["&r&8· &7Menüyü kapatırsınız."]},
                      "actions": {**_duz_tik("gecis"), 2: {"type": "close"}}},
        }
        def sayfa_adi(n, dk=dk):
            return f"hs_{dk}" + ("" if n == 1 else f"_{n}")
        onceki = sayfa_adi(si - 1) if si > 1 else None
        sonraki = sayfa_adi(si + 1) if si < toplam else None
        for kimlik, hedef, yazi in ((D_ONCEKI, onceki, "Önceki Sayfa"), (D_SONRAKI, sonraki, "Sonraki Sayfa")):
            if hedef:
                butonlar[kimlik] = {"display-item": {
                    "material": "SPECTRAL_ARROW", "name": SB.ad(yazi),
                    "lore": [f"&r&8▸ &7Sayfa &8› {SB.K['sayi']}{si - 1 if kimlik == D_ONCEKI else si + 1}&f / "
                             f"{SB.K['sayi']}{toplam}&f."]},
                    "actions": {**_duz_tik("sayfa"), 2: {"type": "shop_menu", "shop": hedef}}}
        satirlar = [D_CERCEVE * 4 + D_BILGI + D_CERCEVE * 4]
        for r in range(4):
            kalan = len(parca) - r * 7
            adet = max(0, min(7, kalan))
            # Dolmayan son satır, çift sayıda boş yuva kalıyorsa ortalanır (sol-sağ yarı birbirinin aynası)
            sol = (7 - adet) // 2 if (adet < 7 and (7 - adet) % 2 == 0) else 0
            satir = D_CERCEVE
            for c in range(7):
                k_ = c - sol
                satir += KIMLIKLER[r * 7 + k_] if 0 <= k_ < adet else D_ZEMIN
            satirlar.append(satir + D_CERCEVE)
        satirlar.append(D_GERI + D_CERCEVE * 2 + (D_ONCEKI if onceki else D_CERCEVE) + D_KAPAT
                        + (D_SONRAKI if sonraki else D_CERCEVE) + D_CERCEVE * 3)
        assert all(len(s) == 9 for s in satirlar) and len(satirlar) == 6
        sablon = {"title": "{shop-name}", "size": 54,
                  "open-actions": {1: {"type": "sound", "sound": SB.SES_ANAHTAR["acilis"]}},
                  "layout": [Kot(s) for s in satirlar], "buttons": butonlar}
        yaz(f"plugins/UltimateShop/shop_menu_templates/hs-sablon-{dosya}.yml", sablon,
            baslik("DÜKKÂN ŞABLONU · " + ad.upper() + (f" · {si}" if toplam > 1 else ""),
                   "54'lük iskelet: bilgi 4, geri 45, önceki 48, kapat 49, sonraki 50; ürünler 10-43."))

    # ── Çarşı ana menüsü (UltimateShop menus/): kategori başına bir düğme ──
    kategoriler = []
    for dosya, ad, ikon, si, parca, toplam, dk in sayfalar:
        if si == 1:
            kategoriler.append((dosya, ad, ikon, sum(len(p) for d, a, i, s, p, t, k_ in sayfalar if k_ == dk), dk))
    harfler = "abcde"[:len(kategoriler)]
    bos = 7 - len(harfler)
    orta = D_ZEMIN * (bos // 2) + harfler + D_ZEMIN * (bos - bos // 2)   # 7 içerik yuvası, kategoriler ortada
    satirlar = [D_CERCEVE * 4 + D_BILGI + D_CERCEVE * 4, D_CERCEVE + D_ZEMIN * 7 + D_CERCEVE,
                D_CERCEVE + orta + D_CERCEVE, D_CERCEVE + D_ZEMIN * 7 + D_CERCEVE,
                D_CERCEVE + D_ZEMIN * 7 + D_CERCEVE, D_GERI + D_CERCEVE * 3 + D_KAPAT + D_CERCEVE * 4]
    assert all(len(s) == 9 for s in satirlar)
    carsi_giris = SB.giris_sec(["Sunucu dükkânlarının tamamı bu menüdedir; bir kategori seçerek alışverişe "
                                "başlayabilirsiniz."], "çarşı bilgi girişi")
    butonlar = {
        D_CERCEVE: {"display-item": {"material": "GRAY_STAINED_GLASS_PANE", "name": " "}},
        D_ZEMIN: {"display-item": {"material": "BLACK_STAINED_GLASS_PANE", "name": " "}},
        D_BILGI: {"display-item": {"material": "BOOK", "name": SB.ad("Çarşı"),
                                   "lore": SB.lore(carsi_giris, [], [])}},
        D_GERI: {"display-item": {"material": "ARROW", "name": SB.ad("Geri Dön"),
                                  "lore": ["&r&8· &7Çağ menüsüne dönersiniz."]},
                 "actions": {**_duz_tik("gecis"), 2: {"type": "player_command", "command": "cag"}}},
        D_KAPAT: {"display-item": {"material": "BARRIER", "name": SB.ad("Kapat", "olumsuz"),
                                   "lore": ["&r&8· &7Menüyü kapatırsınız."]},
                  "actions": {**_duz_tik("gecis"), 2: {"type": "close"}}},
    }
    for h, (dosya, ad, ikon, adet, dk) in zip(harfler, kategoriler):
        giris_k = SB.giris_sec(DUKKAN_ADLARI[dk][2], f"çarşı {ad}")
        butonlar[h] = {
            "display-item": {
                "material": ikon, "name": SB.ad(ad),
                "lore": SB.lore(giris_k, [(SB.baslik("Ürünler", "ozel"), [
                    SB.madde_sec("Çeşit", [f"Bu kategoride {SB.K['sayi']}{adet}&f çeşit ürün bulunur.",
                                           f"Bu dükkânda toplam {SB.K['sayi']}{adet}&f çeşit ürün bulunur."],
                                 f"çarşı {ad} çeşit")])],
                                [SB.tik_sec("sol", [f"{ad} dükkânını açmak", "Bu dükkânı açmak"], f"çarşı {ad} tık")])},
            "actions": {**_duz_tik("gecis"), 2: {"type": "shop_menu", "shop": dosya}}}
    for b in butonlar.values():
        SB.malzeme_dogrula(b["display-item"]["material"], "hs-carsi")
    carsi = {"title": "&8" + SB.kucuk_harf("Çarşı"), "size": 54,
             "open-actions": {1: {"type": "sound", "sound": SB.SES_ANAHTAR["acilis"]}},
             "layout": [Kot(s) for s in satirlar], "buttons": butonlar}
    yaz("plugins/UltimateShop/menus/hs-carsi.yml", carsi,
        baslik("ÇARŞI", "Dükkân kategorileri ana menüsü. Komut: /shop menu hs-carsi"))


def sellwand_uret():
    satir = [baslik("AXSELLWANDS FİYATLARI",
                    "Asalar günlük çürümeyi atladığı için TABAN fiyattan öder.")]
    for e in ESYALAR:
        if e["sat"]:
            satir.append(f"{e['mat']}: {r2(e['S0'] * EK['sellwand_orani'])}")
    yaz("plugins/AxSellwands/prices.yml", "\n".join(satir) + "\n")
    satis_cubuklari_uret()


# Satış çubukları (UltimateShop sell_sticks/<kimlik>.yml). Canlı klasördeki her çubuk üretilir (S55/S66): kullanım
# sayısı canlıdan okunur, çarpan denge.yml → ekonomi.sellstick_carpani (≤ 0,9; 1'in üstü para basar). Canlıda bu
# listede olmayan bir çubuk varsa üretim durur (gözden kaçan, para basan çubuk kalmasın).
SATIS_CUBUKLARI = {"A": "Satış Çubuğu", "B": "Gelişmiş Satış Çubuğu", "C": "Destansı Satış Çubuğu"}
SATIS_CUBUGU_TAVAN = 0.90
# Canlı çubuk dosyasında bulunabilecek anahtarlar (ObjectSellStick: display-item, usage-times, multiplier, infinite,
# actions, conditions). Üretilen dosya hepsini yazar; canlıda bunların dışında bir anahtar varsa üretim durur.
SATIS_CUBUGU_ANAHTARLARI = {"display-item", "usage-times", "multiplier", "infinite", "actions", "conditions"}


def satis_cubuklari_uret():
    import glob
    carpan = EK["sellstick_carpani"]
    if not 0 < carpan <= SATIS_CUBUGU_TAVAN:
        raise SystemExit(f"HATA: ekonomi.sellstick_carpani {carpan}: 0 ile {SATIS_CUBUGU_TAVAN} arasında olmalı "
                         f"(çubuk dükkânın çürüyen fiyatını × çarpan öder; 1'in üstü para basar).")
    kok = canli_yol("UltimateShop/sell_sticks/A.yml").rsplit(os.sep, 1)[0]
    canli = {os.path.basename(y)[:-4]: y for y in sorted(glob.glob(os.path.join(kok, "*.yml")))}
    eksik = sorted(set(canli) - set(SATIS_CUBUKLARI))
    if eksik:
        raise SystemExit(f"HATA: canlı UltimateShop/sell_sticks içinde üreticinin tanımadığı çubuk: {eksik}. "
                         f"SATIS_CUBUKLARI'na ekleyin (çarpanı denetlenmeyen çubuk para basabilir).")
    kesinti = int(round((1 - carpan) * 100))
    giris_s = SB.giris_sec(["Sandığa sağ tıklayıp içindeki eşyaları satarsınız; satışta dükkândaki güncel fiyatlar "
                            "geçerlidir."], "satış çubuğu girişi")
    for kimlik, ad_ in SATIS_CUBUKLARI.items():
        if kimlik not in canli:
            raise SystemExit(f"HATA: canlı UltimateShop/sell_sticks/{kimlik}.yml yok; temel alınacak dosya bulunamadı.")
        c = yaml.safe_load(open(canli[kimlik], encoding="utf-8")) or {}
        fazla = sorted(set(c) - SATIS_CUBUGU_ANAHTARLARI)
        if fazla:
            raise SystemExit(f"HATA: sell_sticks/{kimlik}.yml canlıda bilinmeyen anahtar: {fazla} (üretici yazmaz).")
        kullanim = int(c["usage-times"])
        sinirsiz = kullanim < 0 or bool(c.get("infinite"))     # ObjectSellStick: usage-times < 0 veya infinite: true
        kalan = (["Bu çubuğun kullanım sınırı yoktur.", "Çubuğun kullanım sınırı yoktur."] if sinirsiz else
                 [f"Çubuğun {SB.K['sayi']}{{times}}&f kullanımı daha kaldı.",
                  f"Çubuğun {SB.K['sayi']}{{times}}&f kullanımı kaldı.",
                  f"Çubukta {SB.K['sayi']}{{times}}&f kullanım kaldı."])
        ozel = SB.grup_sec([
            ("Kesinti", [f"Satıştan {SB.K['sayi']}%{kesinti}&f kolaylık bedeli düşülür.",
                         f"Kolaylık bedeli {SB.K['sayi']}%{kesinti}&f olarak düşülür."]),
            ("Kullanım" if sinirsiz else "Kalan", kalan)], f"satış çubuğu {kimlik}", alt=170)
        stick = {
            "display-item": {"material": "STICK", "name": SB.ad(ad_),
                             "lore": SB.lore(giris_s, [(SB.baslik("Bilgiler", "bilgi"), ozel)],
                                             [SB.tik_sec("sag", ["Sandıktaki eşyaları satmak",
                                                                 "Sandıktaki her şeyi satmak"],
                                                         f"satış çubuğu {kimlik} tık")])},
            "usage-times": kullanim, "multiplier": carpan,
            "actions": {1: {"type": "sound", "sound": SB.SES_ANAHTAR["satis"]}}, "conditions": []}
        eski = float(c.get("multiplier", 1.0))
        if eski != carpan:
            yutak_kaydet("UltimateShop", f"UltimateShop/sell_sticks/{kimlik}.yml", "multiplier", eski, carpan,
                         f"kolaylık bedeli %{kesinti}; kullanım {'sınırsız' if sinirsiz else kullanim} (canlıdan)")
        yaz(f"plugins/UltimateShop/sell_sticks/{kimlik}.yml", stick,
            baslik(f"{ad_.replace('i', 'İ').upper()} ({kimlik})",
                   f"Çarpan {carpan} < 1: kolaylık bedeli = enflasyon emici. Kullanım canlıdan "
                   f"({'sınırsız' if sinirsiz else kullanim})."))


# ══════════════════════════════════════════════════════════════
# 2) MESLEKLER (Jobs Reborn)
# ══════════════════════════════════════════════════════════════
def xp_seviye(L):
    return MS["xp_a"] * L + MS["xp_b"] * L * L + MS["xp_c"] * L ** 3


TOPLAM_XP = sum(xp_seviye(L) for L in range(1, MS["max_seviye"]))
HEDEF_SAAT_MAX = 320  # tek meslekte 100. seviyeye medyan süre
XP_SN = TOPLAM_XP / (HEDEF_SAAT_MAX * 3600)  # emek saniyesi başına XP


def meslek_degeri(T):
    V = T * CAPA / 3600
    gelir = V * MS["gelir_payi"] / (1 - MS["gelir_payi"]) * EK["satis_orani"]
    return r2(max(gelir, 0.01)), r2(max(gelir * 0.25, 0.01)), r2(max(T * XP_SN, 0.05))


DENKLEMLER = {
    "leveling-progression-equation":
        f"{MS['xp_a']}*joblevel+{MS['xp_b']}*joblevel*joblevel+{MS['xp_c']}*joblevel*joblevel*joblevel",
    "income-progression-equation":
        f"baseincome*(1+{MS['seviye_A']}*joblevel/(joblevel+{MS['seviye_K']}))*(1-{MS['coklu_ceza']}*(numjobs-1))",
    "points-progression-equation":
        f"basepoints*(1+{MS['seviye_A']}*joblevel/(joblevel+{MS['seviye_K']}))*(1-{MS['coklu_ceza']}*(numjobs-1))",
    "experience-progression-equation": "baseexperience*(1-0.05*(numjobs-1))",
}


# Olgunluk soneki (S11). Jobs, "wheat-7" anahtarını "WHEAT:7" adıyla yükler ve kırılan bloğun
# Ageable yaşıyla (CMIMaterial.getBlockAge) eşleştirir. Soneksiz "wheat" ise HER yaşta eşleşir
# (Job.getJobInfo düz ad karşılaştırması) → olgunlaşmamış ekin de para verir.
# Değerler vanilla en yüksek yaş (Ageable.getMaximumAge).
OLGUNLUK_YASI = {"WHEAT": 7, "CARROTS": 7, "POTATOES": 7, "BEETROOTS": 3,
                 "NETHER_WART": 3, "COCOA": 2, "SWEET_BERRY_BUSH": 3}


def jobs_anahtari(bolum, ad_):
    if bolum == "MMKill":
        return ad_                     # MythicMobs iç adı, harf duyarlı
    if bolum == "Break" and ad_.upper() in OLGUNLUK_YASI:
        return f"{ad_.lower()}-{OLGUNLUK_YASI[ad_.upper()]}"
    return ad_.lower()


# ── J6 (S23): meslek dosyaları canlıdan türetilir ─────────────
# Yalnızca ödeme/XP değerleri yazılır: eylem girdilerinin income/points/experience değerleri, dört
# *-progression-equation ve max-level. Ad, kısa ad, açıklama, renk, GUI, rejoinCooldown, izinler, komutlar,
# görevler, limitli eşyalar ve canlıdaki bütün eylem bölümleri canlıdan korunur.
#   A) Tasarım tablosundaki eylem (deger_kayit.yml → kirma_emek / yaratik_emek, denge.yml → elitler):
#      T = medyan emek, değerler meslek_degeri(T).
#   B) Canlıda olup tasarım tablosunda olmayan eylem (aynı meslekte ya da tasarım dışı meslekte):
#      T = canlı gelir / meslek.canli_kalibrasyon (canlı ⛃ / emek-sn); negatif (ceza) girdiler işaretini korur.
#      Bölüm çapası varsa (BOLUM_CAPASI) kalibrasyon o bölümün bilinen emeğinden alınır.
#   B1) Aynı malzeme meslekte bir tasarım bölümünde de varsa: T = T_tasarım × canlı gelir / canlı tasarım-bölüm geliri
#      (yerleştirme cezası ve TNT kırma, kırma ödemesine canlıdaki oranla bağlı kalır).
#   C) denge.yml → meslek.odemesiz: girdi dosyada kalır, değerleri 0 (çift sayım / otomatik çiftlik).
# Canlıda olmayan meslek düzeyi anahtarı yazılmaz (üretim durur). Yeni eylem bölümü yalnızca JOBS_YENI_BOLUM.
JOBS_EYLEM = {"Break", "StripLogs", "TNTBreak", "Place", "Kill", "MMKill", "ForceKill", "Fish", "PyroFishingPro",
              "CustomFishing", "Craft", "VTrade", "Smelt", "Brew", "Enchant", "Repair", "Breed", "Tame", "Dye",
              "Shear", "Milk", "Explore", "Eat", "custom-kill", "Collect", "Bake", "Bucket", "Brush", "Wax",
              "Scrape", "EvenMoreFish"}      # Jobs 5.2.6.6 ActionType (jar: com.gamingmesh.jobs.container.ActionType)
JOBS_YENI_BOLUM = {"MMKill"}                 # canlıda yoksa eklenebilen bölüm (MythicMobs elitleri, jar: MMKILL)
JOBS_MESLEK_DUZEY = ["max-level"] + list(DENKLEMLER)
# Bölüm çapası: (dosya, bölüm) → (girdi, emek sn). Balıkçının av emeği ödül bütçesindeki balık emeğiyle aynı.
BOLUM_CAPASI = {("fisherman", "EvenMoreFish"): ("common", D["oduller"]["balik"]["av_emegi_sn"])}
MESLEK_KAYIT = []          # veri/meslek_eylemleri.csv satırları
MESLEK_DURUM = {}
MESLEK_GIRDI = {}          # dosya → [(bölüm, girdi, canlı (gelir, puan, xp), yeni (gelir, puan, xp))] canlı sırasıyla
MESLEK_YENI = {}           # dosya → [(bölüm, girdi, (gelir, puan, xp))]: tasarımla eklenen (A+), bilgi menüsünde gösterilir


def meslek_tasarimi():
    KE = R["kirma_emek"]
    return {
        "miner": {"Break": KE["madenci"]},
        "digger": {"Break": KE["kazici"]},
        "farmer": {"Break": KE["ciftci"]},
        "lumberjack": {"Break": KE["oduncu"]},
        "hunter": {"Kill": dict(R["yaratik_emek"]),
                   "MMKill": {ad: e["jobs_emek"] for ad, e in D["elitler"].items()}},
    }


def _isaretli_deger(T):
    """meslek_degeri işareti koruyarak (negatif T: yerleştirme cezası gibi)."""
    if T == 0:
        return 0.0, 0.0, 0.0
    g, p, x = meslek_degeri(abs(T))
    return (g, p, x) if T > 0 else (-g, -p, -x)


def _materials(liste):
    """Jobs `materials` liste biçimi: 'ad;gelir;puan;xp' (ConfigManager: split(';', 4), MONEY/POINTS/EXP)."""
    sira = []
    for satir in liste or []:
        parca = str(satir).split(";")
        sira.append((parca[0], [float(v) for v in parca[1:4]]))
    return sira


def _sayi(x):
    return f"{x:g}" if x != int(x) else f"{x:.1f}"


def _canli_uclu(v):
    return tuple(float(v.get(k) or 0) for k in ("income", "points", "experience"))


def jobs_anahtar_sil(metin, yollar, ad):
    """Canlı YAML metninden verilen anahtar bloklarını siler (yalnızca olgunluk soneki yeniden adlandırması, S11)."""
    satirlar = metin.rstrip("\n").split("\n")
    beklenen = yaml.safe_load(metin)
    for yol in yollar:
        bas, son, ust = 0, len(satirlar), -1
        for derinlik, k in enumerate(yol):
            cocuk, duzey = _cocuklar(satirlar, bas, son, ust)
            if k not in cocuk:
                raise SystemExit(f"HATA: {ad}: silinecek anahtar bulunamadı: {'.'.join(yol)}")
            i = cocuk[k]
            bitis = _blok_sonu(satirlar, i, son)
            if derinlik == len(yol) - 1:
                del satirlar[i:_son_icerik(satirlar, i, bitis) + 1]
            else:
                bas, son, ust = i + 1, bitis, duzey
        d = beklenen
        for k in yol[:-1]:
            d = d[k]
        del d[yol[-1]]
    sonuc = "\n".join(satirlar) + "\n"
    if yaml.safe_load(sonuc) != beklenen:
        raise SystemExit(f"HATA: {ad}: anahtar silme doğrulanamadı.")
    return sonuc


def meslek_turet(dosya, tasarim):
    goreli = f"Jobs/jobs/{dosya}.yml"
    metin = canli_oku(goreli)
    canli = yaml.safe_load(metin) or {}
    if len(canli) != 1:
        raise SystemExit(f"HATA: {goreli}: tek meslek bekleniyordu, {len(canli)} üst anahtar var.")
    (meslek, j), = canli.items()
    kal = MS["canli_kalibrasyon"]
    odemesiz = {b: {str(a).lower() for a in liste} for b, liste in (MS["odemesiz"].get(dosya) or {}).items()}
    degisiklik, silinecek = {}, []
    sira = MESLEK_GIRDI.setdefault(dosya, [])

    for k in JOBS_MESLEK_DUZEY:                   # canlıda olmayan meslek düzeyi anahtarına yazılmaz
        if k not in j:
            raise SystemExit(f"HATA: {goreli}: canlıda '{k}' yok; meslek düzeyi anahtarı eklenmez.")
    duzey = {"max-level": MS["max_seviye"], **DENKLEMLER}
    for k, v in duzey.items():
        if j[k] != v:
            degisiklik[k] = v

    def kaydet(bolum, ad_, kural, T, eski, yeni):
        MESLEK_KAYIT.append([dosya, bolum, ad_, kural, "" if T is None else round(T, 3),
                             eski[0] if eski else "", yeni[0], yeni[1], yeni[2]])

    # B1: aynı malzeme meslekte tasarım bölümünde de varsa (ör. Place iron_ore ↔ Break iron_ore, TNTBreak stone),
    # emek tasarım emeğine canlıdaki iki değerin oranıyla bağlanır: yerleştirme cezası kırma ödemesiyle orantılı kalır.
    malzeme_capa = {}
    for tb, liste in tasarim.items():
        ic = j.get(tb) or {}
        cg = {str(a).lower(): v.get("income") for a, v in ic.items() if isinstance(v, dict)}
        cg.update({m.lower(): d[0] for m, d in _materials(ic.get("materials"))})
        for a, T in liste.items():
            g = cg.get(jobs_anahtari(tb, a).lower(), cg.get(a.lower()))
            if g:
                malzeme_capa[a.lower()] = (tb, T, float(g))

    for bolum in list(dict.fromkeys(list(j) + list(tasarim))):
        if bolum not in JOBS_EYLEM:
            if bolum in tasarim:
                raise SystemExit(f"HATA: {goreli}: '{bolum}' Jobs eylem türü değil.")
            continue
        icerik = j.get(bolum)
        if icerik is None and bolum not in JOBS_YENI_BOLUM:
            raise SystemExit(f"HATA: {goreli}: canlıda '{bolum}' bölümü yok; yalnızca {sorted(JOBS_YENI_BOLUM)} eklenir.")
        if icerik is not None and not isinstance(icerik, dict):
            raise SystemExit(f"HATA: {goreli}: '{bolum}' bölümü sözlük değil.")
        icerik = icerik or {}
        tas = {jobs_anahtari(bolum, a).lower(): (jobs_anahtari(bolum, a), T) for a, T in tasarim.get(bolum, {}).items()}
        tas_taban = {a.rsplit("-", 1)[0]: a for a in tas if "-" in a and bolum == "Break"}
        capa = BOLUM_CAPASI.get((dosya, bolum))
        bkal = kal
        if capa:
            gc = icerik.get(capa[0])
            if not isinstance(gc, dict) or not gc.get("income"):
                raise SystemExit(f"HATA: {goreli}: bölüm çapası {bolum}.{capa[0]} canlıda yok.")
            bkal = float(gc["income"]) / capa[1]
        kullanilan = set()

        def yeni_deger(ad_, canli_gelir):
            anahtar = str(ad_).lower()
            if anahtar in odemesiz.get(bolum, set()):
                return "C", None, (0.0, 0.0, 0.0)
            if anahtar in tas:
                kullanilan.add(anahtar)
                T = tas[anahtar][1]
                return "A", T, meslek_degeri(T)
            mc = malzeme_capa.get(anahtar.rsplit("-", 1)[0] if anahtar.rsplit("-", 1)[-1].isdigit() else anahtar)
            if mc and mc[0] != bolum:
                T = mc[1] * float(canli_gelir) / mc[2]
                return "B1", T, _isaretli_deger(T)
            T = float(canli_gelir) / bkal
            return "B", T, _isaretli_deger(T)

        yeni_bolum = {}
        for ad_, v in icerik.items():
            if ad_ == "materials":
                satirlar = []
                for m, eski in _materials(v):
                    kural, T, d = yeni_deger(m, eski[0])
                    kaydet(bolum, m, kural, T, eski, d)
                    satirlar.append((m, d))
                    sira.append((bolum, m, tuple(eski), d))
                for a, (gorunen, T) in tas.items():     # tasarımın listede olmayan girdileri listeye eklenir
                    if a not in kullanilan and a not in {str(x).lower() for x in icerik if x != "materials"}:
                        kullanilan.add(a)
                        d = meslek_degeri(T)
                        kaydet(bolum, gorunen, "A+", T, None, d)
                        MESLEK_YENI.setdefault(dosya, []).append((bolum, gorunen, d))
                        satirlar.append((gorunen, d))
                liste = [f"{m};{_sayi(d[0])};{_sayi(d[1])};{_sayi(d[2])}" for m, d in satirlar]
                if liste != [str(x) for x in v]:
                    yeni_bolum["materials"] = liste
                continue
            if not isinstance(v, dict):
                continue
            anahtar = str(ad_).lower()
            if anahtar in tas_taban and anahtar not in tas:
                # Soneksiz canlı anahtar (ör. nether_wart) her yaşta eşleşir: sonekli tasarım anahtarıyla değişir (S11)
                silinecek.append((meslek, bolum, ad_))
                kaydet(bolum, ad_, "S11 sil", None, (v.get("income"),), ("—", "—", "—"))
                sira.append((bolum, ad_, _canli_uclu(v), meslek_degeri(tas[tas_taban[anahtar]][1])))
                continue
            kural, T, d = yeni_deger(ad_, v.get("income", 0) or 0)
            kaydet(bolum, ad_, kural, T, (v.get("income"),), d)
            sira.append((bolum, ad_, _canli_uclu(v), d))
            # Canlı girdide olmayan alan eklenmez (ör. enchanter girdilerinde points yok)
            yeni = {k2: v2 for k2, v2 in zip(("income", "points", "experience"), d) if k2 in v}
            fark = {k2: v2 for k2, v2 in yeni.items() if v.get(k2) != v2 or type(v.get(k2)) is not type(v2)}
            if fark:
                yeni_bolum[ad_] = fark
        degisen_taban = {str(ad_).lower() for (_, bl, ad_) in silinecek if bl == bolum}
        for a, (gorunen, T) in tas.items():             # tasarımda olup canlıda olmayan girdiler eklenir
            if a not in kullanilan:
                d = meslek_degeri(T)
                kaydet(bolum, gorunen, "A+", T, None, d)
                yeni_bolum[gorunen] = dict(zip(("income", "points", "experience"), d))
                if a.rsplit("-", 1)[0] not in degisen_taban:   # S11: soneksiz canlı satırın yerine geçen girdi menüde zaten var
                    MESLEK_YENI.setdefault(dosya, []).append((bolum, gorunen, d))
        if yeni_bolum:
            degisiklik[bolum] = yeni_bolum

    if silinecek:
        metin = jobs_anahtar_sil(metin, silinecek, goreli)
    yeni = yorumlu_yama(metin, {meslek: degisiklik}, goreli) if degisiklik else metin
    yaz(f"plugins/{goreli}", yeni,
        "# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca ödeme/XP değerleri (income, points, experience,\n"
        "# *-progression-equation, max-level) yazıldı. Gelir = emek değeri × %40 payı, doygun seviye çarpanı (J6).\n")
    MESLEK_DURUM[dosya] = {"bolum": len([b for b in j if b in JOBS_EYLEM]), "kalibrasyon": bkal}


def meslek_kalibrasyon_denetle(tasarim):
    """canli_kalibrasyon = canlı gelir / tasarım emeği oranlarının medyanı (eşleşen girdiler); %10'dan çok
    saparsa durur (canlı meslek dosyaları değişti → denge.yml'de değer yeniden belirlenmeli)."""
    oranlar = []
    for dosya, bolumler in tasarim.items():
        (_, j), = yaml.safe_load(canli_oku(f"Jobs/jobs/{dosya}.yml")).items()
        for bolum, liste in bolumler.items():
            icerik = j.get(bolum) or {}
            canli = {str(a).lower(): v.get("income") for a, v in icerik.items() if isinstance(v, dict)}
            canli.update({m.lower(): d[0] for m, d in _materials(icerik.get("materials"))})
            for a, T in liste.items():
                g = canli.get(jobs_anahtari(bolum, a).lower(), canli.get(a.lower()))
                if g and g > 0:
                    oranlar.append(float(g) / T)
    oranlar.sort()
    n = len(oranlar)
    medyan = (oranlar[(n - 1) // 2] + oranlar[n // 2]) / 2
    if abs(medyan / MS["canli_kalibrasyon"] - 1) > 0.10:
        raise SystemExit(f"HATA: meslek.canli_kalibrasyon {MS['canli_kalibrasyon']} ama canlı medyan {medyan:.3f} "
                         f"({n} eşleşen girdi). denge.yml'yi güncelleyin.")
    return medyan, n


def meslek_uret():
    tasarim = meslek_tasarimi()
    medyan, n = meslek_kalibrasyon_denetle(tasarim)
    klasor = os.path.join(SUNUCU_PLUGINS, "Jobs", "jobs")
    dosyalar = sorted(os.path.splitext(f)[0] for f in os.listdir(klasor) if f.endswith(".yml"))
    for dosya in tasarim:
        if dosya not in dosyalar:
            raise SystemExit(f"HATA: tasarımdaki meslek canlıda yok: Jobs/jobs/{dosya}.yml")
    for dosya in dosyalar:
        (_, j), = yaml.safe_load(canli_oku(f"Jobs/jobs/{dosya}.yml")).items()
        if not any(b in JOBS_EYLEM for b in j) and dosya not in tasarim:
            continue                                   # eylemi olmayan meslek (none.yml): dokunulmaz
        meslek_turet(dosya, tasarim.get(dosya, {}))
    os.makedirs(VERI, exist_ok=True)
    with open(os.path.join(VERI, "meslek_eylemleri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Meslek", "Bölüm", "Girdi", "Kural", "Emek T (sn)", "Canlı gelir", "Gelir", "Puan", "XP"])
        w.writerows(MESLEK_KAYIT)
    MESLEK_DURUM["_kalibrasyon"] = (medyan, n)
    jobs_bilgi_menu_uret()
    jobs_yama_uret()


# Canlı DeluxeMenus meslek bilgi menüleri (gui_menus/jobs/info/<meslek>.yml) ödemeyi %math% ile eski denklemden
# ve eski taban değerlerden hesaplıyor (J6). Yalnızca bu ifadeler yeni denkleme ve yeni taban değere çevrilir; satır
# canlı meslek dosyasındaki girdiye taban değerleriyle eşlenir (canlı sırası; eşit değerli girdiler yeni değerleri de
# aynıysa yer değiştirebilir). Eşlenemeyen ya da belirsiz satırda üretim durur.
_MENU_GELIR = re.compile(r"%math_2_\((-?[\d.]+)\+\((-?[\d.]+)\*\(\{(jobsr_user_jlevel_\w+)\}-1\)\*0\.01\)\)-\(\((-?[\d.]+)"
                         r"\+\((-?[\d.]+)\*\(\{jobsr_user_jlevel_\w+\}-1\)\*0\.01\)\)\*\(\(\{jobsr_user_joinedjobcount\}-1\)"
                         r"\*0\.05\)\)%")
_MENU_XP = re.compile(r"%math_2_(-?[\d.]+)-\((-?[\d.]+)\*\(\(\{jobsr_user_joinedjobcount\}-1\)\*0\.01\)\)%")


def _menu_gelir(b, seviye):
    L = "{" + seviye + "}"
    return (f"%math_2_{_sayi(b)}*(1+{MS['seviye_A']}*{L}/({L}+{MS['seviye_K']}))"
            f"*(1-{MS['coklu_ceza']}*({{jobsr_user_joinedjobcount}}-1))%")


def _menu_xp(x):
    return f"%math_2_{_sayi(x)}*(1-0.05*({{jobsr_user_joinedjobcount}}-1))%"


# Tasarımla eklenen girdilerin (MESLEK_YENI) gösterileceği menü öğeleri: (meslek, bölüm) → (küçük harf başlık, malzeme).
# Öğe, canlı menüdeki başlığı ve malzemesiyle bulunur; o türün son sayfasına satır eklenir, dolarsa aynı biçimde yeni
# öğe açılır, sonra öğe anahtarları ve yuvalar ızgarada baştan sıralanır. Bölüm tabloda yoksa üretim durur
# (yeni eylem türü için menü sayfası elle tanımlanmalı).
MENU_SAYFA_SATIR = 10          # canlı menüde sayfa başına 4–11 satır; yeni satırlar sayfayı en çok 10'a tamamlar
MENU_IZGARA = [s for r in (10, 19, 28) for s in range(r, r + 7)]     # 3 satır × 7 yuva; 40 geri düğmesi, 4. satır boş
MENU_ESLEME = {
    ("miner", "Break"): ("ᴋıʀᴍᴀ", "STONE_PICKAXE"),
    ("digger", "Break"): ("ᴋᴀᴢı", "WOODEN_SHOVEL"),
    ("farmer", "Break"): ("ᴋıʀᴍᴀ", "WOODEN_HOE"),
    ("lumberjack", "Break"): ("ᴋᴇsᴍᴇ", "OAK_LOG"),
    ("hunter", "Kill"): ("ᴀᴠʟᴀɴᴍᴀ", "BOW"),
    ("hunter", "MMKill"): ("ᴀᴠʟᴀɴᴍᴀ", "BOW"),      # Kill ile aynı öğe türü: elitler Kill satırlarından sonra
}
_MENU_SATIR = re.compile(r"^      - '&r&8▸ &7(.+?) &8› &#FF77FF(%math_2_[^%]*%) &#FFC94D⛃ &8· &#FF77FF(%math_2_[^%]*%) "
                         r"&fpuan &8· &#FF77FF(%math_2_[^%]*%) &fXP&7\.'$")
_MENU_BLOK = re.compile(r"^  '?([A-Za-z0-9_]+)'?:\s*$")


def _menu_yeni_ad(bolum, ad_):
    if bolum == "MMKill":
        if ad_ not in ELIT_GORUNUM:
            raise SystemExit(f"HATA: bilgi menüsü: elit '{ad_}' ELIT_GORUNUM'da yok.")
        return f"{ELIT_GORUNUM[ad_]['ad']} (elit)"
    if ad_.lower() not in MENU_AD:
        raise SystemExit(f"HATA: bilgi menüsü: '{ad_}' için görünen ad yok (kaynak/tr_isimler.py → MENU_AD).")
    return MENU_AD[ad_.lower()]


def menu_yeni_girdileri_ekle(goreli, dosya, satirlar):
    """Canlıdan türetilmiş bilgi menüsüne tasarımla eklenen girdileri (A+: J7 yaratıkları, yeni bloklar, elitler)
    ekler. Dönüş: yeni satır listesi."""
    yeniler = MESLEK_YENI.get(dosya)
    if not yeniler:
        return satirlar
    bas = next(i for i, s in enumerate(satirlar) if s == "items:") + 1
    bloklar, i = [], bas                      # [[anahtar, [satırlar]]]; blok sonu: sonraki anahtar ya da dosya sonu
    while i < len(satirlar):
        m = _MENU_BLOK.match(satirlar[i])
        if not m:
            raise SystemExit(f"HATA: {goreli}:{i + 1}: öğe başlığı bekleniyordu: {satirlar[i]!r}")
        j = i + 1
        while j < len(satirlar) and not _MENU_BLOK.match(satirlar[j]):
            j += 1
        bloklar.append([m.group(1), satirlar[i:j]])
        i = j
    seviye = {x for _, blok in bloklar for s in blok for x in re.findall(r"jobsr_user_jlevel_(\w+)", s)}
    if len(seviye) != 1:
        raise SystemExit(f"HATA: {goreli}: seviye değişkeni tek değil: {sorted(seviye)}")
    seviye = "jobsr_user_jlevel_" + seviye.pop()

    def alan(blok, ad_):
        return next((s.split(":", 1)[1].strip() for s in blok if s.startswith(f"    {ad_}:")), None)

    def satir_kur(bolum, ad_, d):
        return (f"      - '&r&8▸ &7{_menu_yeni_ad(bolum, ad_)} &8› &#FF77FF{_menu_gelir(d[0], seviye)} &#FFC94D⛃ &8· "
                f"&#FF77FF{_menu_gelir(d[1], seviye)} &fpuan &8· &#FF77FF{_menu_xp(d[2])} &fXP&7.'")

    hedefler = {}                             # (başlık, malzeme) → [(bölüm, girdi, değer)], eklenme sırasıyla
    for bolum, ad_, d in yeniler:
        if (dosya, bolum) not in MENU_ESLEME:
            raise SystemExit(f"HATA: {goreli}: '{bolum}' bölümü için menü eşlemesi yok (MENU_ESLEME).")
        hedefler.setdefault(MENU_ESLEME[(dosya, bolum)], []).append((bolum, ad_, d))
    for (baslik_, malzeme), liste in hedefler.items():
        aday = [k for k, (anahtar, blok) in enumerate(bloklar) if anahtar.startswith("info")
                and alan(blok, "material") == malzeme and (alan(blok, "display_name") or "").endswith(baslik_ + "'")]
        if not aday:
            raise SystemExit(f"HATA: {goreli}: menü öğesi bulunamadı ({baslik_}, {malzeme}).")
        k = aday[-1]
        sablon = bloklar[k][1]
        satir_no = [i for i, s in enumerate(sablon) if "▸" in s]
        ilk, son = satir_no[0], satir_no[-1]
        if satir_no != list(range(ilk, son + 1)) or not all(_MENU_SATIR.match(sablon[i]) for i in satir_no):
            raise SystemExit(f"HATA: {goreli}: {sablon[0].strip()} satırları beklenen biçimde değil.")
        ekle = [satir_kur(bl, ad_, d) for bl, ad_, d in liste]
        bos = max(0, MENU_SAYFA_SATIR - len(satir_no))
        bloklar[k][1] = sablon[:son + 1] + ekle[:bos] + sablon[son + 1:]
        kalan_, yeni_bloklar = ekle[bos:], []
        while kalan_:
            parca, kalan_ = kalan_[:MENU_SAYFA_SATIR], kalan_[MENU_SAYFA_SATIR:]
            yeni_bloklar.append(["info", sablon[:ilk] + parca + [""]])
        bloklar[k + 1:k + 1] = yeni_bloklar
    sayfalar = sum(1 for anahtar, _ in bloklar if anahtar.startswith("info"))
    if sayfalar > len(MENU_IZGARA):
        raise SystemExit(f"HATA: {goreli}: {sayfalar} öğe ızgaraya ({len(MENU_IZGARA)} yuva) sığmıyor.")
    sonuc, n = satirlar[:bas], 0
    for anahtar, blok in bloklar:
        if anahtar.startswith("info"):
            n += 1
            blok = [f"  'info{n}':"] + [f"    slot: {MENU_IZGARA[n - 1]}" if s.startswith("    slot:") else s
                                         for s in blok[1:]]
        sonuc += blok
    MESLEK_DURUM.setdefault("_menu_yeni", 0)
    MESLEK_DURUM["_menu_yeni"] += len(yeniler)
    return sonuc


def jobs_bilgi_menu_uret():
    toplam = 0
    for dosya, girdiler in sorted(MESLEK_GIRDI.items()):
        goreli = f"DeluxeMenus/gui_menus/jobs/info/{dosya}.yml"
        if not os.path.isfile(os.path.join(SUNUCU_PLUGINS, goreli)):
            continue
        metin = canli_oku(goreli)
        kalan = list(girdiler)
        satirlar = metin.split("\n")
        for i, satir in enumerate(satirlar):
            if "%math_2_" not in satir:
                continue
            gm, xm = _MENU_GELIR.findall(satir), _MENU_XP.findall(satir)
            if not gm or len(xm) != 1 or satir.count("%math_2_") != len(gm) + 1 or len(gm) > 2:
                raise SystemExit(f"HATA: {goreli}:{i + 1}: tanınmayan meslek ödeme ifadesi.")
            for m in gm:
                if not (m[0] == m[1] == m[3] == m[4]):
                    raise SystemExit(f"HATA: {goreli}:{i + 1}: ödeme ifadesinde taban değerler tutarsız.")
            gelir = float(gm[0][0])
            puan = float(gm[1][0]) if len(gm) == 2 else None
            xp = float(xm[0][0])

            def uyar(g):
                c = g[2]
                return c[0] == gelir and (puan is None or c[1] == puan) and c[2] == xp

            adaylar = [g for g in kalan if uyar(g)]
            if not adaylar:
                raise SystemExit(f"HATA: {goreli}:{i + 1}: satır canlı meslek dosyasındaki hiçbir girdiyle eşleşmiyor "
                                 f"({gelir}/{puan}/{xp}).")
            secilen = adaylar[0] if uyar(kalan[0]) is False else kalan[0]
            if any(g[3] != secilen[3] for g in adaylar) and secilen is not kalan[0]:
                raise SystemExit(f"HATA: {goreli}:{i + 1}: satır sırası canlı dosyadan farklı ve eşit değerli "
                                 f"girdilerin yeni değerleri ayrışıyor ({[g[1] for g in adaylar]}).")
            kalan.remove(secilen)
            d = secilen[3]
            yeni = satir
            yeni = yeni.replace(f"%math_2_{xm[0][0]}-({xm[0][1]}*(({{jobsr_user_joinedjobcount}}-1)*0.01))%", _menu_xp(d[2]), 1)
            seviye = gm[0][2]
            for j_, m in enumerate(gm):
                eski = (f"%math_2_({m[0]}+({m[1]}*({{{seviye}}}-1)*0.01))-(({m[3]}+({m[4]}*({{{seviye}}}-1)*0.01))"
                        f"*(({{jobsr_user_joinedjobcount}}-1)*0.05))%")
                if eski not in yeni:
                    raise SystemExit(f"HATA: {goreli}:{i + 1}: ifade yeniden kurulamadı.")
                yeni = yeni.replace(eski, _menu_gelir(d[0] if j_ == 0 else d[1], seviye), 1)
            satirlar[i] = yeni
            toplam += 1
        if kalan:
            raise SystemExit(f"HATA: {goreli}: menüde gösterilmeyen canlı girdi var: {[g[1] for g in kalan][:5]}")
        satirlar = menu_yeni_girdileri_ekle(goreli, dosya, satirlar)
        if MESLEK_YENI.get(dosya):
            baslik_ = ("# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; %math% ödeme ifadeleri yeni meslek denklemine ve\n"
                       "# taban değerlerine çevrildi (J6); tasarımla eklenen girdiler (J7 yaratıkları, yeni bloklar,\n"
                       "# elitler) canlı satırların yanına eklendi, öğe anahtarları ve yuvalar yeniden sıralandı.\n")
        else:
            baslik_ = ("# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca %math% ödeme ifadeleri yeni meslek\n"
                       "# denklemine ve taban değerlerine çevrildi (J6). Tasarımla eklenen girdiler menüde gösterilmez.\n")
        yaz(f"plugins/{goreli}", "\n".join(satirlar), baslik_)
    MESLEK_DURUM["_menu"] = toplam


# Jobs 5.2.6.6 GeneralConfigManager sınırları: CMINumber.clamp(..., 900) ve (..., 60)
JOBS_YERLESTIR_AZAMI, JOBS_KIR_AZAMI = 900, 60


def jobs_yama_uret():
    """generalConfig.YAMA.yml. Anahtar adları ve harf durumu Jobs 5.2.6.6 GeneralConfigManager
    sabitleri ve canlı generalConfig.yml ile birebir aynıdır; üretici canlı dosyada olmayan
    bir yaprak anahtar yazarsa durur (S12)."""
    yt, kt = MS["blok_koruma_yerlestir_sn"], MS["blok_koruma_kir_sn"]
    assert 0 < yt <= JOBS_YERLESTIR_AZAMI, f"Jobs Place.Timer en fazla {JOBS_YERLESTIR_AZAMI} olabilir"
    assert 0 < kt <= JOBS_KIR_AZAMI, f"Jobs Break.Timer en fazla {JOBS_KIR_AZAMI} olabilir"
    yama = f"""{baslik('JOBS generalConfig.yml YAMASI', 'Aşağıdaki anahtarları mevcut generalConfig.yml içinde güncelleyin.')}
# Anahtarlar ve harf durumu Jobs 5.2.6.6 ile doğrulandı (Taxes/DynamicPayment: küçük "use",
# Limit.Money: büyük "Use"). Bukkit YAML harf duyarlıdır; "Use" yazılırsa vergi devreye girmez.

# max-jobs  →  Varsayılan 2; Demir Çağı (hs.cag.3) ile 3. meslek açılır (LuckPerms: jobs.max.3)
max-jobs: 2

# Spawner yakınında ödeme açık kalır; oran LuckPerms izniyle düşürülür:
#   jobs.nearspawner.-{1 - MS['spawner_odeme']:.2f}  → ödemenin %{round(MS['spawner_odeme'] * 100)}'i (kurulum/luckperms_komutlari.txt)
enable-pay-near-spawner: true

Economy:
  Taxes:
    use: true
    # Kesinti oyuncunun ödemesinden alınır ve hiçbir hesaba aktarılmaz → saf para yutağı
    AccountName: Server
    Amount: {MS['vergi_yuzde']}.0
    TransferToServerAccount: false
    TakeFromPlayersPayment: true
  Limit:
    Money:
      Use: true
      StopWithExp: false
      # Saatlik para tavanı: {MS['limit_taban']} + {MS['limit_egim']} × toplam meslek seviyesi
      MoneyLimit: {MS['limit_taban']}+{MS['limit_egim']}*totallevel
      TimeLimit: 3600
      AnnouncementDelay: 30
  DynamicPayment:
    use: true
    equation: totalworkers / totaljobs / jobstotalplayers - 1
    MaxPenalty: 30.0
    MaxBonus: 30.0

ExploitProtections:
  General:
    PlaceAndBreak:
      Enabled: true
      # Yerleştirilen blok bu süre boyunca ödeme vermez (yerleştir-kır istismarı).
      # Jobs üst sınırları: Place {JOBS_YERLESTIR_AZAMI} sn, Break {JOBS_KIR_AZAMI} sn. Daha uzun koruma
      # restrictedBlocks.yml → blocksTimer içinde blok bazında tanımlanır (-1 = kalıcı).
      GlobalBlockTimer:
        Place:
          Use: true
          Timer: {yt}
        Break:
          Use: true
          Timer: {kt}
      # İpek dokunuşla kırılan restrictedBlocks blokları ödeme vermez
      SilkTouchProtection: true
"""
    # Eski sürümde yazılan ama Jobs 5.2.6.6'da okunmayan anahtarlar (bilerek çıkarıldı):
    #   ExploitProtections.General.StopFishing      → jar'da yok
    #   ExploitProtections.Spawner.BonusMultiplier  → jar'da yok (yerine jobs.nearspawner izni)
    #   ExploitProtections.Spawner.PreventSlimeSplit / PreventMagmaCubeSplit
    #       → yalnızca Version.isCurrentLower(v1_14_R1) iken okunur; 26.2'de etkisiz
    canli = yaml.safe_load(canli_oku("Jobs/generalConfig.yml"))
    for yol, _ in _yapraklar(yaml.safe_load(yama)):
        d = canli
        for k in yol:
            if not isinstance(d, dict) or k not in d:
                raise SystemExit(f"HATA: Jobs yaması canlı generalConfig.yml'de olmayan anahtar içeriyor: "
                                 f"{'.'.join(yol)}")
            d = d[k]
        if isinstance(d, dict):
            raise SystemExit(f"HATA: Jobs yaması {'.'.join(yol)} bölümünü düz değerle eziyor.")
    yaz("plugins/Jobs/generalConfig.YAMA.yml", yama)


# ══════════════════════════════════════════════════════════════
# 3) AURASKILLS + MYTHICMOBS ÖLÇEKLEME
# ══════════════════════════════════════════════════════════════
def aura_uret():
    v = {"default": {"expression": f"multiplier * (level - 1) ^ {YT['us']} + base",
                     "multiplier": float(YT["carpan"]), "base": float(YT["taban"])}}
    yaz("plugins/AuraSkills/xp_requirements.yml", v,
        baslik("AURASKILLS XP EĞRİSİ", f"XP(L) = {YT['carpan']} × (L−1)^{YT['us']} + {YT['taban']}"))


def mm_config_uret():
    """config-mobs.yml: canlı dosya temel alınır, yalnızca ölçekleme anahtarları yazılır (S15).
    Yorumlar ve paketin dokunmadığı anahtarlar (ör. world2, world2_nether) korunur."""
    b = YR["blok_basina_seviye"]
    degisiklik = {"Configuration": {
        "MobDrops": {"DoPerPlayerDropsByDefault": False},
        "MobLeveling": {
            "ScalingEquations": {"Health": f"V * (1 + {YR['can_egim']} * (L - 1))",
                                 "Damage": f"V * (1 + {YR['hasar_egim']} * (L - 1))"},
            "WorldScaling": {
                "Default": {"Enabled": False, "ScaleVanillaMobs": False, "PerBlocksFromSpawn": b},
                DN["hayatta_kalma"]: {"Enabled": True, "ScaleVanillaMobs": True, "PerBlocksFromSpawn": b},
                DN["nether"]: {"Enabled": True, "ScaleVanillaMobs": True, "PerBlocksFromSpawn": b // 4},
                DN["end"]: {"Enabled": True, "ScaleVanillaMobs": False, "PerBlocksFromSpawn": b * 2},
            }}}}
    goreli = "MythicMobs/config/config-mobs.yml"
    metin = yorumlu_yama(canli_oku(goreli), degisiklik, goreli)
    yaz(f"plugins/{goreli}", metin,
        baslik("MYTHICMOBS · YARATIK ÖLÇEKLEME",
               "Canlı config-mobs.yml + yalnızca ölçekleme anahtarları (doğrusal, öngörülebilir)."))


# ── Elit yaratıklar (S13) ────────────────────────────────────
# Ekonomi sayıları (can, hasar, zırh, ruh, parça şansı, Jobs emeği, spawn şansı) denge.yml →
# elitler'den gelir. Aşağıdaki tablo yalnızca görünüm ve davranıştır.
ELIT_GORUNUM = {
    "hs_gece_avcisi": dict(
        Type="ZOMBIE", sembol=SB.TEHDIT_SEMBOL["gece_avcisi"], ad="Gece Avcısı",
        Options={"MovementSpeed": 0.27, "FollowRange": 32, "KnockbackResistance": 0.4,
                 "PreventSunburn": False, "PreventOtherDrops": True, "PreventItemPickup": True,
                 "Despawn": True},
        Equipment=["IRON_HELMET HEAD", "IRON_SWORD HAND"],
        Skills=["skill{s=hs_avci_sicrama} @target ~onTimer:80",
                "potion{type=SLOWNESS;duration=40;level=0} @target ~onAttack 0.3"],
        esya=["ROTTEN_FLESH 1-2 0.6"],
        spawn=dict(dunya="hayatta_kalma", kosul=["night true", "outside true"])),
    "hs_kemik_okcu": dict(
        Type="SKELETON", sembol=SB.TEHDIT_SEMBOL["kemik_okcu"], ad="Kemik Okçu",
        Options={"MovementSpeed": 0.26, "FollowRange": 28, "PreventOtherDrops": True,
                 "PreventItemPickup": True},
        Equipment=["BOW HAND", "CHAINMAIL_HELMET HEAD"],
        Skills=["skill{s=hs_okcu_yagmur} @target ~onTimer:160"],
        esya=["ARROW 2-5 0.8", "BONE 1-2 0.6"],
        spawn=dict(dunya="hayatta_kalma", kosul=["night true", "outside true"])),
    "hs_magara_dokumacisi": dict(
        Type="SPIDER", sembol=SB.TEHDIT_SEMBOL["magara_dokumacisi"], ad="Mağara Dokumacısı",
        Options={"MovementSpeed": 0.32, "FollowRange": 24, "PreventOtherDrops": True},
        Skills=["potion{type=POISON;duration=60;level=0} @target ~onAttack 0.35",
                "skill{s=hs_dokumaci_ag} @target ~onTimer:120"],
        esya=["STRING 1-3 0.8", "SPIDER_EYE 1 0.3"],
        # height = konumun Y değeri (HeightCondition, ILocationCondition). "altitude" yerden
        # yüksekliği ölçer (AltitudeCondition, "heightfromsurface") → y<40 niyetini karşılamaz.
        spawn=dict(dunya="hayatta_kalma", kosul=["height{{h=<{magara_azami_y}}} true"])),
    "hs_kul_muhafiz": dict(
        Type="WITHER_SKELETON", sembol=SB.TEHDIT_SEMBOL["kul_muhafiz"], ad="Kül Muhafız",
        Options={"MovementSpeed": 0.28, "FollowRange": 32, "KnockbackResistance": 0.6,
                 "PreventOtherDrops": True},
        Equipment=["STONE_SWORD HAND", "NETHERITE_HELMET HEAD"],
        DamageModifiers=["FIRE 0", "FIRE_TICK 0", "LAVA 0"],
        Skills=["skill{s=hs_kul_aura} @self ~onTimer:60",
                "potion{type=WITHER;duration=60;level=0} @target ~onAttack 0.4"],
        esya=["COAL 1-2 0.5"],
        spawn=dict(dunya="nether", kosul=[])),
    "hs_hiclik_gezgini": dict(
        Type="ENDERMAN", sembol=SB.TEHDIT_SEMBOL["hiclik_gezgini"], ad="Hiçlik Gezgini",
        Options={"MovementSpeed": 0.32, "FollowRange": 40, "PreventOtherDrops": True,
                 "PreventTeleport": True},
        Skills=["skill{s=hs_hiclik_arkadan} @target ~onTimer:140"],
        esya=["ENDER_PEARL 1 0.4"],
        spawn=dict(dunya="end", kosul=["distanceFromSpawn{{d=>{end_min_uzaklik}}} true"])),
    "hs_curuk_lord": dict(
        Type="HUSK", sembol=SB.TEHDIT_SEMBOL["curuk_lord"], ad="Çürük Lord",
        Modules={"ThreatTables": True},
        BossBar={"Enabled": True, "Title": f"{SB.K['tehdit']}{SB.TEHDIT_SEMBOL['curuk_lord']} Çürük Lord", "Range": 48, "Color": "RED",
                 "Style": "SEGMENTED_10", "CreateFog": True, "DarkenSky": True},
        Options={"MovementSpeed": 0.25, "FollowRange": 48, "KnockbackResistance": 0.9,
                 "PreventOtherDrops": True, "Despawn": False, "Persistent": True},
        Equipment=["NETHERITE_AXE HAND", "IRON_CHESTPLATE CHEST"],
        Skills=[f'message{{m="{s}"}} @PlayersInRadius{{r=60}} ~onSpawn'
                for s in SB.sohbet_blok("tehdit", "Çürük Lord", "Gecenin içinden Çürük Lord yükseldi.",
                                        "Eşyalarınızı toplayıp savaşa hazırlanın.")] + [
                "skill{s=hs_lord_dalga} @self ~onTimer:200",
                "skill{s=hs_lord_cagri} @self ~onDamaged 0.08",
                "skill{s=hs_avci_sicrama} @target ~onTimer:100"],
        Skills_olum=['message{m="' + SB.mesaj("basari", "<trigger.name> Çürük Lord'u alt etti.", onek=False) + '"} '
                     '@PlayersInRadius{r=80} ~onDeath'],
        esya=["DIAMOND 1-2 0.35"],
        spawn=dict(dunya="hayatta_kalma",
                   kosul=["night true", "outside true", "distanceFromSpawn{{d=>{lord_min_uzaklik}}} true"])),
}

ELIT_YETENEK = {
    "hs_avci_sicrama": {"Cooldown": 4, "Conditions": ["targetwithin{d=12} true", "targetwithin{d=3} false"],
                        "Skills": ["sound{s=entity.zombie.ambient;p=0.6;v=1} @self",
                                   "particles{p=smoke;a=12;hs=0.3;vs=0.2;speed=0.02} @self",
                                   "delay 10", "leap{velocity=110;noise=0} @target"]},
    "hs_okcu_yagmur": {"Cooldown": 8, "Conditions": ["targetwithin{d=24} true"],
                       "Skills": ["sound{s=entity.skeleton.ambient;p=0.7;v=1} @self",
                                  "particles{p=crit;a=20;hs=0.4;vs=0.4;speed=0.1} @self", "delay 15",
                                  "arrowvolley{amount=6;spread=18;velocity=12;fireTicks=0;removeDelay=100} @target"]},
    "hs_dokumaci_ag": {"Cooldown": 6, "Conditions": ["targetwithin{d=10} true"],
                       "Skills": ["sound{s=entity.spider.ambient;p=0.5;v=1} @self", "delay 8",
                                  "particles{p=item;material=COBWEB;a=25;hs=0.6;vs=0.3} @target",
                                  "potion{type=SLOWNESS;duration=50;level=2} @target"]},
    "hs_kul_aura": {"Skills": ["particles{p=flame;a=18;hs=1.6;vs=0.2;speed=0.01} @self",
                               "ignite{ticks=40} @PlayersInRadius{r=2.5}"]},
    "hs_hiclik_arkadan": {"Cooldown": 7, "Conditions": ["targetwithin{d=24} true"],
                          "Skills": ["sound{s=entity.enderman.stare;p=1.2;v=0.8} @target",
                                     "particles{p=portal;a=40;hs=0.5;vs=1} @self", "delay 20",
                                     "teleport{spreadh=2;spreadv=0} @target",
                                     "potion{type=BLINDNESS;duration=30;level=0} @target",
                                     "damage{amount=6} @target"]},
    "hs_lord_dalga": {"Cooldown": 10,
                      "Skills": ["sound{s=entity.ravager.roar;p=0.6;v=1.2} @self",
                                 "particles{p=campfire_cosy_smoke;a=40;hs=3;vs=0.1;speed=0.02} @self",
                                 "delay 25", "damage{amount=10} @PlayersInRadius{r=6}",
                                 "throw{velocity=8;velocityY=4} @PlayersInRadius{r=6}",
                                 "particles{p=explosion;a=4;hs=2;vs=0.2} @self"]},
    # healthpercent{p=<50%}: HealthPercentCondition '%' sonekini soyup 100 ile ölçekler.
    # health{h=<50%} ise mutlak can (HealthCondition) karşılaştırır → yanlıştı.
    "hs_lord_cagri": {"Cooldown": 25, "Conditions": ["healthpercent{p=<50%} true"],
                      "Skills": ['message{m="&r&8▸ ' + SB.K["tehdit"] + SB.TEHDIT_SEMBOL["curuk_lord"]
                                 + ' &fÇürük Lord hizmetkârlarını çağırıyor! &8(' + SB.K["uyari"] + '⚠&8)"} '
                                 '@PlayersInRadius{r=40}',
                                 "summon{type=hs_gece_avcisi;amount=2;radius=4} @self"]},
    "hs_olum_efekt": {"Skills": ["particles{p=soul;a=20;hs=0.4;vs=0.6;speed=0.04} @self",
                                 "sound{s=particle.soul_escape;p=1;v=1} @self"]},
}

# Kadim teçhizat: görünüm ve güç (ekonomi değil). Bedeller denge.yml → kadim_tezgah.
KADIM_ESYA = {
    "KadimKilic": dict(Id="NETHERITE_SWORD", ad="Kadim Kılıç", kimlik="kilic", tur="netherit bir kılıçtır",
                       Lore=["Çağların külünden dövüldü,", "sahibinin adını taşır."],
                       Enchantments=["SHARPNESS:5", "UNBREAKING:4", "LOOTING:3"],
                       Attributes={"MainHand": {"AttackDamage": 9.5, "AttackSpeed": -2.4}},
                       Options={"Unbreakable": False}, Hide=["ATTRIBUTES"]),
    "KadimKazma": dict(Id="NETHERITE_PICKAXE", ad="Kadim Kazma", kimlik="kazma", tur="netherit bir kazmadır",
                       Lore=["Taş ona boyun eğer,", "cevher ona yol açar."],
                       Enchantments=["EFFICIENCY:6", "UNBREAKING:4", "FORTUNE:3"]),
    "KadimGogusluk": dict(Id="NETHERITE_CHESTPLATE", ad="Kadim Göğüslük", kimlik="gogusluk", tur="netherit bir göğüslüktür",
                          Lore=["Gecenin pençesi bu zırhta", "kendi gölgesine çarpar."],
                          Enchantments=["PROTECTION:5", "UNBREAKING:4"],
                          Attributes={"Chest": {"Armor": 8, "ArmorToughness": 3.5,
                                                "KnockbackResistance": 0.12}}),
    "KadimTilsim": dict(Id="TOTEM_OF_UNDYING", ad="Kadim Tılsım", kimlik="tilsim", tur="bir ölümsüzlük tılsımıdır",
                        Lore=["Bir kez ölümü geri çevirir;", "ikinci kez değil."],
                        etki=["Ölümcül bir darbede sizi bir kez kurtarır.", "Ölümcül darbede sizi bir kez kurtarır."]),
}


BUYU_TR = {"SHARPNESS": "Keskinlik", "UNBREAKING": "Dayanıklılık", "LOOTING": "Yağmalama",
           "EFFICIENCY": "Verimlilik", "FORTUNE": "Servet", "PROTECTION": "Koruma"}


def buyu_adaylari(k):
    """'SHARPNESS:5' → 'Keskinlik V' (Enchantments listesinden türetilir, elle yazılmaz); piksel dengesi için
    birkaç yazım biçimi döndürür. Büyüsüz eşyada `etki` metni kullanılır."""
    if not k.get("Enchantments"):
        return k["etki"] if isinstance(k["etki"], list) else [k["etki"]]
    ad_ = [f"{BUYU_TR[b.split(':')[0]]} {SB_ROMA[int(b.split(':')[1]) - 1]}" for b in k["Enchantments"]]
    virgul = ", ".join(ad_)
    ve = (", ".join(ad_[:-1]) + " ve " + ad_[-1]) if len(ad_) > 1 else ad_[0]
    return [virgul + ".", ve + ".", ve + " büyüleri.", virgul + " büyüleri."]


SB_ROMA = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def mm_elit_uret():
    EL, ES = D["elitler"], D["elit_spawn"]
    assert set(EL) == set(ELIT_GORUNUM), "denge.yml elitler ile ELIT_GORUNUM aynı yaratıkları içermeli"
    mobs, spawns = {}, {}
    for ad, g in ELIT_GORUNUM.items():
        e = EL[ad]
        m = {"Type": g["Type"],
             "Display": f"{SB.K['tehdit']}{g['sembol']} {g['ad']} &7[<caster.level>]",
             "Health": e["can"], "Damage": e["hasar"]}
        if e.get("zirh"):
            m["Armor"] = e["zirh"]
        m["Faction"] = "hs_gece"
        for k in ("Modules", "BossBar", "Options", "Equipment", "DamageModifiers"):
            if k in g:
                m[k] = g[k]
        m["Skills"] = g["Skills"] + [
            "skill{s=hs_olum_efekt} @self ~onDeath",
            # Ödül = taban (Drops) + seviye (bu satır); seviye WorldScaling'den gelir
            'command{c="souls give <trigger.name> <caster.level>"} @trigger ~onDeath',
        ] + g.get("Skills_olum", [])
        dusme = [f'cmd{{cmd="souls give <trigger.name> {e["ruh_taban"]}"}} 1']
        if e.get("parca_garanti"):
            dusme.append(f'cmd{{cmd="parca give <trigger.name> {e["parca_garanti"]}"}} 1')
        dusme.append(f'cmd{{cmd="parca give <trigger.name> 1"}} {e["parca_sans"]}')
        m["Drops"] = dusme + g["esya"]
        mobs[ad] = m

        sp = g["spawn"]
        r = {"Action": "REPLACE", "Type": ad, "Worlds": DN[sp["dunya"]], "Reason": "NATURAL",
             "Chance": e["spawn_sans"], "Priority": e["spawn_oncelik"], "PositionType": "LAND",
             "UseWorldScaling": True}
        if e.get("spawn_bekleme"):
            r["Cooldown"] = e["spawn_bekleme"]
        kosul = [k.format(**ES) for k in sp["kosul"]]
        if kosul:
            r["Conditions"] = kosul
        spawns["hs_rs_" + ad[3:]] = r

    for ad_, m_ in mobs.items():      # 26.2 öğe kaydı: ekipman, düşen eşya ve Kadim eşya kimlikleri
        for e_ in m_.get("Equipment", []):
            SB.malzeme_dogrula(e_.split()[0], f"{ad_} ekipman")
        for d_ in m_["Drops"]:
            if not d_.startswith("cmd"):
                SB.malzeme_dogrula(d_.split()[0], f"{ad_} düşen eşya")
    for ad_, k_ in KADIM_ESYA.items():
        SB.malzeme_dogrula(k_["Id"], f"{ad_} kimliği")
    yaz("plugins/MythicMobs/mobs/hs_elitler.yml", mobs,
        baslik("ELİT YARATIKLAR", f"Seviye = spawn'a uzaklık / {YR['blok_basina_seviye']} (config-mobs.yml). "
                                  "Ödül = taban + seviye ✧; Ruh ve Parça devredilemez."))
    yaz("plugins/MythicMobs/skills/hs_elitler.yml", ELIT_YETENEK,
        baslik("ELİT YETENEKLERİ", "Her yetenek: uyarı (ses/partikül) + kısa gecikme + etki."))
    yaz("plugins/MythicMobs/randomspawns/hs_gece.yml", spawns,
        baslik("GECE SPAWN TABLOSU", "Action: REPLACE → vanilla doğal spawn'ı devralır; ek spawn ve TPS maliyeti yok."))

    esyalar = {}
    for ad, k in KADIM_ESYA.items():
        x = {"Id": k["Id"], "Display": SB.ad(f"⚜ {k['ad']}", "kadim"),
             "Lore": SB.lore(SB.giris(k["Lore"]), [], [SB.madde("Köken", "Kadim Tezgâh'ta dövüldü.")])}
        for alan in ("Enchantments", "Attributes", "Options", "Hide"):
            if alan in k:
                x[alan] = k[alan]
        esyalar[ad] = x
    yaz("plugins/MythicMobs/items/hs_kadim.yml", esyalar,
        baslik("KADİM TEÇHİZAT", "Yalnızca Kadim Tezgâh'tan (DeluxeMenus) alınır; asıl değeri yakılan Ruh ve Parça."))


# ══════════════════════════════════════════════════════════════
# 4) ÇAĞ SİSTEMİ  (LuckPerms + DeluxeMenus + ConditionalEvents)
# ══════════════════════════════════════════════════════════════
def ucret(e):
    return CG["ucret_taban"] * CG["ucret_carpan"] ** (e - 1)


CAGLAR = []
for c in CG["liste"]:
    n = c["sira"]
    maliyet = yuvarla_guzel(ucret(n - 1) * c["saat_yuku"]) if n > 1 else 0
    CAGLAR.append(dict(c, ucret=round(ucret(n)), maliyet=maliyet))

# ── Çağ menüsü metinleri (Gün 6): yalnızca metin; sayılar denge.yml'den gelir ─────────────────
# Menü, lore ve mesaj kuralları kaynak/menu_sablon.py içindedir (palet, sembol, ses, yuva düzeni).
# Her cümle için birkaç aday yazılır; menu_sablon.giris_sec / satir_sec piksel dengesine uyanı seçer
# (giriş satırları arası ≤ 12 px, madde satırı 200-250 px). Uyan aday yoksa üretim durur.
CAG_METIN = {
    1: dict(yonelme="Çakıl Çağı'na", giris=[
        "Yolculuk bu çağda başlar; temel dükkân ürünleri ve günlük görevler ilk günden itibaren açıktır.",
        "Yolculuk bu çağda başlar; temel dükkân ürünleri ve günlük görevler ilk günden açıktır."]),
    2: dict(yonelme="Bakır Çağı'na", giris=[
        "Oyuncular arasındaki ticaret bu çağda başlar; takas, mezat ve kelle ödülü koyma yetkisi açılır.",
        "Oyuncular arasındaki ticaret bu çağda başlar; takas, mezat ve kelle ödülü yetkisi açılır."]
        if KR["S38_pay_kaldir"] else [
        "Oyuncular arasındaki ticaret bu çağda başlar; takas, mezat ve para gönderme yetkisi açılır."]),
    3: dict(yonelme="Demir Çağı'na", giris=[
        "Nether kapısı bu çağda açılır; üçüncü bir meslek yuvasını da kullanmaya başlarsınız."]),
    4: dict(yonelme="Elmas Çağı'na", giris=[
        "Zindan I bu çağda açılır; dükkânda Elmas Çağı ürünleri de satın alınabilir hâle gelir."]),
    5: dict(yonelme="Netherit Çağı'na", giris=[
        "End kapısı ve Zindan II bu çağda açılır; Netherit atölyesi de bu çağdan itibaren kullanıma girer."]),
    6: dict(yonelme="Kadim Çağ'a", giris=[
        "Kadim unvanı ve etiketi bu çağda kazanılır; Kadim Tezgâh da teçhizat dövmeye başlar."]),
}


def _ev(n):
    return [f"{n} ev noktası kurup dilediğinizde dönebilirsiniz."]


# Çağın açtığı özellikler: her madde için aday listesi. Ev sayısı denge.yml → yutaklar.essentials.ev_siniri.
ACILIR = {
    1: [_ev(EV_SINIRI[1]), ["Temel dükkân ürünlerini çarşıdan alabilirsiniz.",
                            "Temel dükkân ürünlerini çarşıdan satın alabilirsiniz."],
        ["Günlük görevlerle düzenli gelir elde edersiniz."]],
    2: [_ev(EV_SINIRI[2]), ["Takas ve mezat menülerine erişim kazanırsınız."],
        ["Takasla diğer oyunculara akçe aktarabilirsiniz.", "Takas yoluyla oyunculara akçe aktarırsınız.",
         "Takasla oyunculara akçe aktarma yetkisi kazanırsınız."]
        if KR["S38_pay_kaldir"] else
        ["Oyunculara akçe gönderme yetkisi kazanırsınız.", "Diğer oyunculara akçe gönderebilirsiniz."]],
    3: [_ev(EV_SINIRI[3]), ["Nether'e açılan kapı bu çağda kullanıma girer."],
        ["Üçüncü bir meslek yuvası kullanımınıza sunulur."]],
    4: [_ev(EV_SINIRI[4]), ["Zindan I'e girip güçlü yaratıklarla savaşırsınız."],
        ["Dükkânda Elmas Çağı ürünlerini satın alırsınız."]],
    5: [_ev(EV_SINIRI[5]), ["End kapısı ve Zindan II artık sizin için açıktır.", "End kapısı ve Zindan II bu çağda erişime açılır."],
        ["Netherit atölyesi bu çağda kullanıma açılır."]],
    6: [_ev(EV_SINIRI[6]), ["Kadim unvanı adınızın yanında görünür.",
                            "Kadim unvanı ve etiketi adınızın yanında yer alır."],
        ["Kadim teçhizatı Kadim Tezgâh'ta dövebilirsiniz."]],
}

# Çağ menüsü yuvaları (54'lük menü, sunucu-menu-duzeni): satır 3 simetrik, ortada çağ sırası bilgisi
CAG_YUVALARI = {1: 19, 2: 20, 3: 21, 4: 23, 5: 24, 6: 25}
CAG_BILGI_YUVASI, MUHUR_YUVASI, REHBER_YUVASI, CARSI_YUVASI = 22, 40, 38, 42
ROMA = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
CAG_MALZEME = {"tamam": "LIME_STAINED_GLASS_PANE", "hazir": "LIME_CONCRETE",
               "yetersiz": "RED_STAINED_GLASS_PANE", "bekliyor": "YELLOW_STAINED_GLASS_PANE",
               "kilit": "IRON_BARS"}

MUHURLER = []


def _izin(izin):
    return {"type": "has permission", "permission": izin}


def _cag_gereksinimleri(c):
    """Çağa yükselmek için gereken koşullar (DeluxeMenus gereksinimleri)."""
    req = {
        "para": {"type": "has money", "amount": c["maliyet"]},
        "sure": {"type": ">=", "input": PH["oyun_saati"], "output": str(c["sure"])},
        "guc": {"type": ">=", "input": PH["yetenek_gucu"], "output": str(c["guc"])},
        "meslek": {"type": ">=", "input": PH["meslek_toplam"], "output": str(c["meslek"])},
    }
    if c["ruh"]:
        req["ruh"] = {"type": ">=", "input": PH["ruh_bakiye"], "output": str(c["ruh"])}
    if c["parca"]:
        req["parca"] = {"type": ">=", "input": PH_PARCA, "output": str(c["parca"])}
    return req


PH_PARCA = "%excellenteconomy_balance_raw_parca%"
# Bedel satırı öneki adayları (genişlik ayarı için; hepsi aynı anlamı söyler)
BEDEL_KALIPLARI = ["Yakılır: {}.", "Hesaptan yakılır: {}.", "Bedel olarak yakılır: {}.", "Hesabınızdan yakılır: {}.",
                   "{} yakılır.", "{} hesaptan yakılır.", "{} hesabınızdan yakılır.", "Kalıcı yakılır: {}.",
                   "Bedel yakılır: {}.", "Yakılacak: {}.", "Toplam yakılır: {}.", "Toplam {} yakılır."]


def _sohbet_siniri_denetle(satir, baglam):
    """Oyuncu adı en uzun (16 karakter) olduğunda sohbet satırı 320 px'i aşmamalı."""
    olcu = SB.genislik(satir.replace("%player_name%", "M" * 16))
    if olcu > SB.CHAT_SINIR:
        raise SystemExit(f"HATA: sohbet satırı {olcu} px > {SB.CHAT_SINIR} px ({baglam}).")


def _cag_ogeleri(c, slot):
    n = c["sira"]
    rol = f"cag_{n}"
    m = CAG_METIN[n]
    assert c["sembol"] == SB.CAG_SEMBOL[n], f"çağ {n} sembolü sembol sözlüğüne uymuyor"
    cag_adi = f"{c['sembol']} {c['ad']}"
    giris = SB.giris_sec(m["giris"], f"çağ {n} girişi")
    acilir = SB.grup_sec([(None, adaylar) for adaylar in ACILIR[n]], f"çağ {n} açılır")
    acilir_b = SB.baslik("Açılır")
    items = {}

    def oge(durum, malzeme, sembol_rol, bolumler, alt, **ek):
        o = {"material": malzeme, "slot": slot, "priority": len(items) + 1, "update": True}
        o.update(ek)
        o["display_name"] = SB.ad(cag_adi, rol, sembol_rol)
        o["lore"] = SB.lore(giris, bolumler, alt)
        items[f"cag_{n}_{durum}"] = o

    # ✔ Ulaşıldı
    oge("tamam", "LIME_STAINED_GLASS_PANE" if n < 6 else "NETHER_STAR", "olumlu",
        [(acilir_b, acilir)],
        [SB.durum_sec(["Bu çağa ulaştınız; haklarınız açıldı."],
                      "olumlu", baglam=f"çağ {n} tamam")],
        view_requirement={"requirements": {"cag": _izin(f"hs.cag.{n}")}},
        enchantment_glint_override=True, item_flags=["HIDE_ATTRIBUTES"])
    if n == 1:
        return items
    onceki = {"onceki": _izin(f"hs.cag.{n - 1}")}
    ger = _cag_gereksinimleri(c)
    para_say = 1 + bool(c["ruh"]) + bool(c["parca"])
    bedel_adaylari = [k_.format(SB.bedel_listesi(c['maliyet'], c['ruh'], c['parca'])) for k_ in BEDEL_KALIPLARI]
    if para_say == 1:
        bedel_adaylari.append(f"Hesabınızdan {SB.bedel_listesi(c['maliyet'])} akçe yakılır.")
    s, g_, me = SB.K["sure"], SB.K["sayi"], SB.K["sayi"]
    gerekler = SB.grup_sec([
        ("Bedel", bedel_adaylari),
        ("Oyun Süresi", [f"En az {s}{c['sure']} saat&f oynamalısınız.",
                         f"Toplam {s}{c['sure']} saat&f oynamalısınız.",
                         f"Toplam {s}{c['sure']} saat&f oynamış olmalısınız."]),
        ("Yeterlilik", [f"Yetenek gücü {g_}{c['guc']}&f, meslek {me}{c['meslek']}&f olmalı.",
                        f"Güç {g_}{c['guc']}&f, meslek {me}{c['meslek']}&f olmalı.",
                        f"Yetenek gücü {g_}{c['guc']}&f, meslek {me}{c['meslek']}&f.",
                        f"Güç {g_}{c['guc']}&f, meslek seviyesi {me}{c['meslek']}&f.",
                        f"Yetenek gücü {g_}{c['guc']}&f, meslek seviyesi {me}{c['meslek']}&f."])],
        f"çağ {n} gereksinimler")
    bolumler = [(SB.baslik("Gereksinimler"), gerekler), (acilir_b, acilir)]
    # ✔ Hazır: bütün koşullar karşılanıyor → yükseltme düğmesi
    komutlar = [f"[sound] {SB.SES['odul']}", f"[takemoney] {c['maliyet']}"]
    if c["ruh"]:
        komutlar.append(f"[console] souls take %player_name% {c['ruh']}")
    if c["parca"]:
        komutlar.append(f"[console] parca take %player_name% {c['parca']}")
    duyuru = SB.mesaj("basari", f"%player_name% artık {SB.K[rol]}{cag_adi} &fmensubu.", onek=False)
    _sohbet_siniri_denetle(duyuru, f"çağ {n} duyurusu")
    komutlar += [
        "[console] lp user %player_name% promote cag",
        f"[console] title %player_name% title {{\"text\":\"{cag_adi}\",\"color\":\"{SB.CAG_JSON_RENK[n]}\"}}",
        "[console] title %player_name% subtitle {\"text\":\"Yeni bir çağ başladı.\",\"color\":\"#AAAAAA\"}",
        f"[broadcast] {duyuru}",
        "[refresh]",
    ]
    oge("hazir", CAG_MALZEME["hazir"], "olumlu", bolumler,
        [SB.durum_sec("Gereksinimlerin tamamı karşılandı.", "olumlu", baglam=f"çağ {n} hazır"),
         SB.durum_sec("Bedel geri alınamaz biçimde yakılır.", "uyari", "Uyarı", f"çağ {n} uyarı"),
         SB.tik_sec("sol", "Bir üst çağa yükselmek", f"çağ {n} tık")],
        view_requirement={"requirements": {**onceki, **ger}},
        left_click_requirement={"requirements": ger, "deny_commands": [
            f"[sound] {SB.SES['red']}",
            f"[message] {SB.mesaj('hata', 'Gereksinimler karşılanmıyor.')}"]},
        left_click_commands=komutlar)
    # ✘ Yetersiz: süre dolmuş ama bedel, güç veya meslek eksik
    oge("yetersiz", CAG_MALZEME["yetersiz"], "olumsuz", bolumler,
        [SB.durum_sec(["Bedel, güç veya meslek yetersiz.", "Bedel, güç ya da meslek yetersiz.", "Bedel, güç veya meslek eksik."],
                      "olumsuz", baglam=f"çağ {n} yetersiz")],
        view_requirement={"requirements": {**onceki, "sure": ger["sure"]}})
    # ⌛ Bekliyor: oyun süresi henüz dolmadı
    oge("bekliyor", CAG_MALZEME["bekliyor"], "sure", bolumler,
        [SB.durum_sec(["Gereken oyun süresi dolmadı.", "Oyun süresi henüz dolmadı."],
                      "sure", baglam=f"çağ {n} bekliyor")],
        view_requirement={"requirements": onceki})
    # ⛓ Kilitli: önceki çağ tamamlanmadı
    oge("kilit", CAG_MALZEME["kilit"], "kilit", bolumler,
        [SB.durum_sec([f"Önce {CAG_METIN[n - 1]['yonelme']} ulaşmalısınız.",
                       f"Bu çağdan önce {CAG_METIN[n - 1]['yonelme']} ulaşmalısınız."],
                      "kilit", baglam=f"çağ {n} kilit")])
    return items


def cag_menu_uret():
    boyut = 54
    items = {}
    kullanilan = [SB.STD[boyut]["bilgi"], SB.STD[boyut]["kapat"]]
    items.update(SB.cerceve_ogeleri(boyut, kullanilan))
    # Bilgi (yuva 4): oyuncunun kaynakları. Yer tutucu genişliği oyuncuya göre değişir (30 px varsayılır).
    items["profil"] = {
        "material": "head-%player_name%", "slot": 4, "priority": 1, "update": True,
        "display_name": SB.ad("Çağlar"),
        "lore": SB.lore(
            SB.giris_sec(["Çağlar sırayla açılır; her yükselişin bedeli kalıcı olarak yakılır ve geri alınamaz.",
                          "Çağlar sırayla açılır; her yükselişin bedeli kalıcı olarak yakılır ve asla geri alınamaz."],
                         "profil girişi"),
            [(SB.baslik("Hesabınız"), SB.grup_sec([
                ("Bakiye", [f"Hesabınızda {SB.K['akce']}%vault_eco_balance_commas% ⛃&f akçe mevcut.",
                            f"Hesabınızda {SB.K['akce']}%vault_eco_balance_commas% ⛃&f akçe var.",
                            f"{SB.K['akce']}%vault_eco_balance_commas% ⛃&f akçeniz var."]),
                ("Ruh", [f"Cüzdanınızda {SB.K['ruh']}{PH['ruh_bakiye']} ✧&f Ruh var.",
                         f"Hesabınızda {SB.K['ruh']}{PH['ruh_bakiye']} ✧&f Ruh bulunuyor.",
                         f"{SB.K['ruh']}{PH['ruh_bakiye']} ✧&f Ruhunuz var."]),
                ("Kadim Parça", [f"Elinizde {SB.K['kadim']}{PH_PARCA} ⚜&f parça var.",
                                 f"{SB.K['kadim']}{PH_PARCA} ⚜&f Kadim Parçanız var."]),
                ("Oyun Süresi", [f"Toplam {SB.K['sure']}{PH['oyun_saati']} saat&f oynadınız.",
                                 f"Şimdiye kadar {SB.K['sure']}{PH['oyun_saati']} saat&f oynadınız."]),
                ("Yetenek Gücü", [f"Yetenek gücünüz {SB.K['sayi']}{PH['yetenek_gucu']}&f.",
                                  f"Yetenek gücünüz {SB.K['sayi']}{PH['yetenek_gucu']}&f seviyesinde."]),
                ("Meslek", [f"Meslek seviyeniz toplam {SB.K['sayi']}{PH['meslek_toplam']}&f oldu.",
                            f"Meslek seviyeniz toplam {SB.K['sayi']}{PH['meslek_toplam']}&f.",
                            f"Toplam meslek seviyeniz {SB.K['sayi']}{PH['meslek_toplam']}&f."])],
                "profil hesap"))])}
    # Çağ sırası (yuva 22): tıklanmaz
    items["sira"] = {
        "material": "AMETHYST_SHARD", "slot": CAG_BILGI_YUVASI, "priority": 1,
        "display_name": SB.ad("Çağ Sırası"),
        "lore": SB.lore(SB.giris_sec(["Çağlar sırayla açılır ve atlama yapılamaz; yükselmek için koşulların "
                                      "hepsi gerekir."], "çağ sırası girişi"), [], [])}
    for c in CAGLAR:
        items.update(_cag_ogeleri(c, CAG_YUVALARI[c["sira"]]))

    # ── Kadim Mühür (prestij) ──
    MH = D["muhur"]
    k_son = MH["kademe"]
    items["muhur_tam"] = {
        "material": "NETHER_STAR", "slot": MUHUR_YUVASI, "priority": 1, "update": True,
        "view_requirement": {"requirements": {"p": _izin(f"hs.muhur.{k_son}")}},
        "enchantment_glint_override": True,
        "display_name": SB.ad(f"⚜ Kadim Mühür {ROMA[k_son - 1]}", "kadim", "olumlu"),
        "lore": SB.lore(SB.giris_sec(["Son mühür de kırıldı ve Kadim unvanınız adınızın yanında kalıcı olarak görünecek.",
                                      "Son mühür de kırıldı; Kadim unvanınız adınızın yanında kalıcı olarak yer alacak.",
                                      "Son mühür de kırıldı; Kadim unvanınız adınızın yanında kalıcı olarak görünecek."],
                                     "mühür tam girişi"),
                        [], [SB.durum_sec(["Tüm mühürler kırıldı; unvan kalıcı.", "Tüm mühürler kırıldı ve unvan kalıcı."], "olumlu",
                                          baglam="mühür tam")])}
    muhur_giris = SB.giris_sec(["Kadim Çağ sonrasında kalıcı unvan kazandıran prestij mührüdür; güç vermez, öne çıkarır.",
                                "Kadim Çağ sonrasında kalıcı unvan kazandıran prestij mührüdür; güç vermez, "
                                "yalnızca öne çıkarır."], "mühür girişi")
    sira = 1
    for k in range(k_son, 0, -1):
        bedel = yuvarla_guzel(MH["taban"] * MH["carpan"] ** (k - 1))
        ruh = yuvarla_guzel(MH["ruh_taban"] * MH["carpan"] ** (k - 1))
        onceki = "hs.cag.6" if k == 1 else f"hs.muhur.{k - 1}"
        MUHURLER.insert(0, (k, bedel, ruh))
        sira += 1
        req = {"para": {"type": "has money", "amount": bedel},
               "ruh": {"type": ">=", "input": PH["ruh_bakiye"], "output": str(ruh)}}
        bolum = [(SB.baslik("Bedel", "akce"), SB.grup_sec([
            ("Bedel", [k_.format(SB.bedel_listesi(bedel, ruh)) for k_ in BEDEL_KALIPLARI]),
            ("Ödül", [f"Kalıcı {SB.K['kadim']}⚜ {ROMA[k - 1]}&f unvanı adınızın yanında görünür.",
                      f"Kalıcı {SB.K['kadim']}⚜ {ROMA[k - 1]}&f unvanını kazanırsınız.",
                      f"Kalıcı {SB.K['kadim']}⚜ {ROMA[k - 1]}&f unvanı hesabınıza işlenir.",
                      f"Kalıcı {SB.K['kadim']}⚜ {ROMA[k - 1]}&f unvanı sohbette görünür.",
                      f"Adınızın yanında {SB.K['kadim']}⚜ {ROMA[k - 1]}&f unvanı görünür."]),
            ("Kırılan", [f"Toplam {SB.K['sayi']}{k_son}&f mühürden {SB.K['sayi']}{k - 1}&f tanesi kırıldı.",
                         f"{SB.K['sayi']}{k_son}&f mühürden {SB.K['sayi']}{k - 1}&f tanesini kırdınız.",
                         f"Şimdiye dek {SB.K['sayi']}{k - 1}&f / {SB.K['sayi']}{k_son}&f mühür kırıldı."])],
            f"mühür {k}"))]
        duyuru = SB.mesaj("basari", f"%player_name% Kadim Mühür {SB.K['kadim']}{ROMA[k - 1]} &fkırdı.", onek=False)
        _sohbet_siniri_denetle(duyuru, f"mühür {k} duyurusu")
        ad_m = SB.ad(f"⚜ Kadim Mühür {ROMA[k - 1]}", "kadim")
        o_hazir = {
            "material": "ECHO_SHARD", "slot": MUHUR_YUVASI, "priority": sira, "update": True,
            "view_requirement": {"requirements": {"onceki": _izin(onceki), **req}},
            "display_name": ad_m + f" &8({SB.K['olumlu']}✔&8)",
            "lore": SB.lore(muhur_giris, bolum, [
                SB.durum_sec(["Bedel ve Ruh miktarınız yeterli."], "olumlu", baglam=f"mühür {k} hazır"),
                SB.durum_sec("Bedel geri alınamaz biçimde yakılır.", "uyari", "Uyarı", f"mühür {k} uyarı"),
                SB.tik_sec("sol", ["Bir sonraki mührü kırmak", "Sıradaki mührü kırmak"], f"mühür {k} tık")]),
            "left_click_requirement": {"requirements": req, "deny_commands": [
                f"[sound] {SB.SES['red']}",
                f"[message] {SB.mesaj('hata', 'Bedel ve Ruh yetersiz.')}"]},
            "left_click_commands": [
                f"[sound] {SB.SES['odul']}", f"[takemoney] {bedel}",
                f"[console] souls take %player_name% {ruh}",
                f"[console] lp user %player_name% permission set hs.muhur.{k} true",
                f"[console] lp user %player_name% meta setsuffix 60 \" {SB.K['kadim']}⚜{ROMA[k - 1]}\"",
                f"[broadcast] {duyuru}", "[refresh]"]}
        sira += 1
        o_yetersiz = {
            "material": "GRAY_DYE", "slot": MUHUR_YUVASI, "priority": sira, "update": True,
            "view_requirement": {"requirements": {"onceki": _izin(onceki)}},
            "display_name": ad_m + f" &8({SB.K['olumsuz']}✘&8)",
            "lore": SB.lore(muhur_giris, bolum,
                            [SB.durum_sec(["Bedel veya Ruh yetersiz.", "Bedel veya Ruh miktarınız yetersiz."],
                                          "olumsuz", baglam=f"mühür {k} yetersiz")])}
        items[f"muhur_{k}_hazir"] = o_hazir
        items[f"muhur_{k}_yetersiz"] = o_yetersiz
    sira += 1
    items["muhur_kilit"] = {
        "material": "IRON_BARS", "slot": MUHUR_YUVASI, "priority": sira,
        "display_name": SB.ad("⚜ Kadim Mühür", "kilit", "kilit"),
        "lore": SB.lore(SB.giris_sec(["Mühürler Kadim Çağ sonrasında kırılır; her biri kalıcı bir unvan kazandırır.",
                                      "Mühürler Kadim Çağ sonrasında kırılır ve her biri kalıcı bir unvan kazandırır."],
                                     "mühür kilit girişi"),
                        [], [SB.durum_sec(["Bu mühür Kadim Çağ ile açılır.", "Kadim Çağ'a ulaşınca açılır."],
                                          "kilit", baglam="mühür kilit", alt=150)])}

    # ── Rehber (38) ve Çarşı (42) ──
    items["rehber"] = {
        "material": "BOOK", "slot": REHBER_YUVASI, "priority": 1,
        "display_name": SB.ad("Ekonomi Rehberi"),
        "lore": SB.lore(
            SB.giris_sec(["Fiyatlar gün içinde değişir; ne kadar sattığınız ve sunucunun ne kadar aldığı fiyatları belirler."],
                         "rehber girişi"),
            [(SB.baslik("Nasıl Okunur", "bilgi"), SB.grup_sec([
                (None, ["Her satış, o günkü satış fiyatınızı düşürür.", "Sattıkça o günkü satış fiyatınız düşer."]),
                (None, [f"Fiyatlar her gece {SB.K['sure']}00:00&f'da yenilenir.",
                        f"Bütün fiyatlar her gece {SB.K['sure']}00:00&f'da yenilenir."]),
                (None, ["Çok alınan ürünlerin alış fiyatı yükselir.", "Çok alınan ürünlerin alış fiyatı da yükselir."])],
                "rehber", alt=200)),
             (SB.baslik("Ölüm"), [
                 SB.madde_sec(None, [f"Bakiyenizin {SB.K['sayi']}%{OL['yuzde']}&f'ü yanar; üst sınır {SB.para(OL['tavan'])}."],
                              "rehber ölüm")])], [])}
    items["carsi"] = {
        "material": "EMERALD", "slot": CARSI_YUVASI, "priority": 1,
        "display_name": SB.ad("Çarşı"),
        "lore": SB.lore(SB.giris_sec(["Madenler, çiftlik, ormancılık, ganimet ve yapı blokları için sunucu dükkânlarını açar.",
                                      "Madenler, çiftlik, ormancılık, ganimet ve yapı blokları dükkânlarını bu düğmeyle açarsınız."],
                                     "çarşı girişi"), [],
                        [SB.tik_sec("sol", ["Çarşıyı açmak", "Sunucu çarşısını açmak"], "çarşı tık")]),
        "left_click_commands": [f"[sound] {SB.SES['gecis']}", "[player] shop menu hs-carsi"]}
    items["kapat"] = SB.kapat_ogesi(boyut)
    SB.ogeleri_dogrula(items, "caglar.yml")
    # Başlık small caps (S60): izinli kümede ğ yok, "Çağlar" yazılamaz → ğ'siz eş anlamlı "İlerleme"
    menu = {"menu_title": "&8" + SB.kucuk_harf("İlerleme"), "open_command": ["cag", "caglar", "era"],
            "size": boyut, "update_interval": 2,
            "open_commands": [f"[sound] {SB.SES['acilis']}"], "items": items}
    yaz("plugins/DeluxeMenus/gui_menus/hardsurvival/caglar.yml", menu,
        baslik("ÇAĞ MENÜSÜ", "Yükselme: para + ruh + parça yakılır (kalıcı para yutağı)."))


def kadim_tezgah_uret():
    """Kadim Tezgâh menüsü; bedeller denge.yml → kadim_tezgah (S15/D3)."""
    KT = D["kadim_tezgah"]
    assert set(KT) <= set(KADIM_ESYA), "kadim_tezgah yalnızca KADIM_ESYA içindeki eşyaları satabilir"
    boyut = 45
    kullanilan = [SB.STD[boyut]["bilgi"], SB.STD[boyut]["kapat"]]
    items = SB.cerceve_ogeleri(boyut, kullanilan)
    items["bilgi"] = {
        "material": "BOOK", "slot": 4, "priority": 1,
        "display_name": SB.ad("Kadim Tezgâh"),
        "lore": SB.lore(SB.giris_sec(["Kadim Çağ'a özel teçhizat burada dövülür; bedeli akçe, Ruh ve Parça olarak yakılır."],
                                     "tezgâh girişi"),
                        [(SB.baslik("Nasıl Okunur", "bilgi"), [
                            SB.madde_sec(None, ["Bedeller her eşyanın açıklamasında yazar."], "tezgâh 1"),
                            SB.madde_sec(None, ["Kaynaklar yeterliyse eşyaya sol tıklarsınız."], "tezgâh 2")])],
                        [])}
    for ad_, b in KT.items():
        k = KADIM_ESYA[ad_]
        req = {"para": {"type": "has money", "amount": b["bedel"]},
               "ruh": {"type": ">=", "input": PH["ruh_bakiye"], "output": str(b["ruh"])},
               "parca": {"type": ">=", "input": PH_PARCA, "output": str(b["parca"])}}
        giris_e = SB.giris_sec([f"Kadim Çağ mensuplarına özel {k['tur'][:-1] + k['tur'][-1]}; {son}"
                                for son in ("yalnızca Kadim Tezgâh'ta dövülür.", "yalnızca bu tezgâhta dövülür.",
                                            "yalnızca bu tezgâhta dövülebilir.", "yalnızca bu tezgâhta üretilir.")],
                               f"{ad_} girişi")
        buyu = buyu_adaylari(k)
        bolum = [(SB.baslik("İçerik", "ozel"), [
                    SB.madde_sec("Büyü" if k.get("Enchantments") else "Etki", buyu, f"{ad_} içerik")]),
                 (SB.baslik("Bedel", "akce"), [
                     SB.madde_sec("Bedel", [k_.format(SB.bedel_listesi(b['bedel'], b['ruh'], b['parca']))
                                           for k_ in BEDEL_KALIPLARI], f"{ad_} bedel")])]
        ortak = {"material": k["Id"], "slot": b["yuva"], "update": True}
        if k["Id"] != "TOTEM_OF_UNDYING":
            ortak["item_flags"] = ["HIDE_ATTRIBUTES"]
        ad_e = SB.ad(f"⚜ {k['ad']}", "kadim")
        items[k["kimlik"] + "_hazir"] = dict(
            ortak, priority=1,
            view_requirement={"requirements": req},
            display_name=ad_e + f" &8({SB.K['olumlu']}✔&8)",
            lore=SB.lore(giris_e, bolum, [SB.durum_sec(["Gereken kaynakların hepsi yeterli."],
                                                       "olumlu", baglam=f"{ad_} hazır"),
                                          SB.tik_sec("sol", ["Kadim teçhizatı dövmek"],
                                                     f"{ad_} tık")]),
            left_click_requirement={"requirements": req, "deny_commands": [
                f"[sound] {SB.SES['red']}", f"[message] {SB.mesaj('hata', 'Dövmek için kaynaklarınız yetersiz.')}"]},
            left_click_commands=[
                f"[sound] {SB.SES['onay']}",
                f"[takemoney] {b['bedel']}",
                f"[console] souls take %player_name% {b['ruh']}",
                f"[console] parca take %player_name% {b['parca']}",
                f"[console] mm items give %player_name% {ad_} 1",
                f"[message] {SB.mesaj('basari', k['ad'] + ' dövüldü.')}"])
        items[k["kimlik"] + "_yetersiz"] = dict(
            ortak, priority=2, display_name=ad_e + f" &8({SB.K['olumsuz']}✘&8)",
            lore=SB.lore(giris_e, bolum, [SB.durum_sec(["Kaynaklarınız yetersiz.", "Gereken kaynaklarınız yetersiz."],
                                                       "olumsuz", baglam=f"{ad_} yetersiz")]))
    items["kapat"] = SB.kapat_ogesi(boyut)
    SB.ogeleri_dogrula(items, "kadim_tezgah.yml")
    menu = {"menu_title": "&8" + SB.kucuk_harf("Kadim Tezgâh"),
            "open_command": ["kadimtezgah"], "size": boyut, "update_interval": 2,
            "open_commands": [f"[sound] {SB.SES['acilis']}"],
            "open_requirement": {
                "requirements": {"cag": _izin("hs.cag.6")},
                "deny_commands": [
                    f"[sound] {SB.SES['red']}",
                    f"[message] {SB.mesaj('hata', 'Kadim Tezgâh, ' + SB.K['kadim'] + '⚜ Kadim Çağ &file açılır.', 'kilit')}"]},
            "items": items}
    yaz("plugins/DeluxeMenus/gui_menus/hardsurvival/kadim_tezgah.yml", menu,
        baslik("KADİM TEZGÂH", "Yalnızca ⚜ Kadim Çağ (hs.cag.6). Para + Ruh + Parça yakılır. Komut: /kadimtezgah"))


def _yuzde(x):
    """0.025 → '2,5'; 3 → '3' (Türkçe ondalık)."""
    return f"{x:g}".replace(".", ",")


def rehber_menu_uret():
    """Yeni oyuncu rehberi (/rehber): çağlar, para birimleri, ticaret kilidi, ölüm cezası, çürüyen satış, meslekler.
    Bütün sayılar denge.yml'den (ve kararlar) gelir; metin kuralları menu_sablon (palet, sembol, ses, 45 yuva şablonu,
    piksel dengesi). Uygun aday cümle bulunamazsa üretim durur."""
    boyut = 45
    kullanilan = [SB.STD[boyut]["bilgi"], SB.STD[boyut]["kapat"]]
    items = SB.cerceve_ogeleri(boyut, kullanilan)
    K, P = SB.K, SB.para
    w1, w6 = round(ucret(1)), round(ucret(6))
    c2, c6 = CAGLAR[1], CAGLAR[5]
    tk, n_tk = YK["ticaret_kilidi"], YK["ticaret_kilidi"]["cag"]
    el = D["elitler"]
    ruh_min = min(e["ruh_taban"] for a, e in el.items() if not e.get("parca_garanti"))
    sans = sorted(e["parca_sans"] for a, e in el.items() if not e.get("parca_garanti"))
    lord = next(e for e in el.values() if e.get("parca_garanti"))
    boss = KR["S27_boss_ruh"]
    yo = EK["yari_omur"]
    il = YK["mezat"]["ilan_siniri"]
    cag_ilk = next(c for c in CAGLAR if c["ruh"])          # Ruh'un ilk istendiği çağ
    parca_ilk = next(c for c in CAGLAR if c["parca"])      # Parça'nın ilk istendiği çağ

    def oge(kimlik, slot, malzeme, ad_, rol, giris, bolumler, alt=(), **ek):
        o = {"material": malzeme, "slot": slot, "priority": 1}
        o.update(ek)
        o["display_name"] = SB.ad(ad_, rol)
        o["lore"] = SB.lore(SB.giris_sec(giris, f"rehber {kimlik} girişi"), bolumler, list(alt))
        items[kimlik] = o

    oge("bilgi", 4, "BOOK", "Yeni Oyuncu Rehberi", "vurgu",
        ["Sunucunun ekonomisini ve ilerleme kurallarını bu menüden kısa özetler hâlinde öğrenebilirsiniz.",
         "Sunucunun ekonomisini ve ilerleme kurallarını bu menüden kısaca öğrenebilirsiniz."],
        [(SB.baslik("Nasıl Okunur", "bilgi"), SB.grup_sec([
            (None, ["Her öğe bir kuralı güncel değerleriyle anlatır.",
                    "Her öğe bir kuralı güncel değerleriyle özetler."]),
            (None, ["Çağlar ve Çürüyen Satış öğelerine tıklanabilir.",
                    "Çağlar ve Çürüyen Satış öğeleri tıklanabilir."]),
            (None, ["Rehberi istediğiniz an &f/rehber &fyazarak açın.",
                    "Rehberi dilediğiniz an &f/rehber &fyazarak açarsınız."])], "rehber bilgi", alt=200))])
    # ── 1. satır: para birimleri (11 · 13 · 15) ──
    oge("akce", 11, "GOLD_NUGGET", "⛃ Akçe", "akce",
        ["Sunucunun ana parası akçedir; meslek ve satış emeğiyle kazanılır, bedeller ve ücretlerle yakılır."],
        [(SB.baslik("Bilgiler", "akce"), SB.grup_sec([
            ("Çakıl", [f"Hedef kazanç saatte yaklaşık {P(w1)}."]),
            ("Kadim", [f"Hedef kazanç saatte yaklaşık {P(w6)}."]),
            ("Gider", ["Çağ bedeli, komut ücreti ve ölüm cezası.", "Çağ bedeli, komut ücretleri ve ölüm.",
                       "Çağ bedelleri, komut ücretleri ve ölüm cezası."])], "rehber akçe"))])
    oge("ruh", 13, "SOUL_LANTERN", "✧ Ruh", "ruh",
        ["Elit yaratıklar ile zindan bosslarından düşer; takas edilemez ve hiç kimseye devredilemez."],
        [(SB.baslik("Bilgiler", "ruh"), SB.grup_sec([
            ("Elitler", [f"En az {P(ruh_min, 'ruh')}, bölge seviyesiyle artar.",
                         f"Elit başına en az {P(ruh_min, 'ruh')}; seviyeyle artar."]),
            ("Boss", [f"Son vuruşa {P(boss['boss_1'], 'ruh')} ya da {P(boss['boss_2'], 'ruh')} düşer.",
                      f"Son vuruşu yapana {P(boss['boss_1'], 'ruh')} / {P(boss['boss_2'], 'ruh')} verir.",
                      f"Son vuruşa {P(boss['boss_1'], 'ruh')} / {P(boss['boss_2'], 'ruh')} düşer.",
                      f"Son vuruşa {P(boss['boss_1'], 'ruh')} / {P(boss['boss_2'], 'ruh')}."]),
            ("Harcama", [f"{cag_ilk['ad']}'ndan itibaren istenir."])], "rehber ruh"))])
    oge("kadim", 15, "ECHO_SHARD", "⚜ Kadim Parça", "kadim",
        [f"Elit yaratıklardan şansla düşen nadir parçadır; {parca_ilk['ad']}'ndan itibaren bedellerde istenir.",
         f"Elitlerden şansla düşen nadir bir parçadır; {parca_ilk['ad']}'ndan itibaren bedellerde istenir."],
        [(SB.baslik("Bilgiler", "kadim"), SB.grup_sec([
            ("Şans", [f"Elit başına {K['sayi']}%{_yuzde(sans[0] * 100)}&f – {K['sayi']}%{_yuzde(sans[-1] * 100)}&f düşme olasılığı.",
                      f"Elit başına {K['sayi']}%{_yuzde(sans[0] * 100)}&f ile {K['sayi']}%{_yuzde(sans[-1] * 100)}&f arası."]),
            ("Çürük Lord", [f"Kesin {P(lord['parca_garanti'], 'kadim')} ve {K['sayi']}%{_yuzde(lord['parca_sans'] * 100)}&f ek şans.",
                            f"Kesin {P(lord['parca_garanti'], 'kadim')}, ayrıca {K['sayi']}%{_yuzde(lord['parca_sans'] * 100)}&f şans."]),
            ("Aktarım", ["Takas edilemez, satılamaz, verilemez."])],
            "rehber kadim"))])
    # ── 2. satır: çağlar · ticaret kilidi · meslekler (20 · 22 · 24) ──
    oge("caglar", 20, "AMETHYST_SHARD", "Çağlar", "vurgu",
        ["İlerleme altı çağdan oluşur; her yükselişte bedel kalıcı olarak yakılır ve yeni haklar açılır.",
         "İlerleme altı çağdan oluşur; her yükselişin bedeli kalıcı olarak yakılır, yeni haklar açılır."],
        [(SB.baslik("Bedeller", "akce"), SB.grup_sec([
            ("İlk adım", [f"{_cag_adi(2)} &f{P(c2['maliyet'])} ister.", f"{_cag_adi(2)} &fiçin {P(c2['maliyet'])} yakılır.",
                          f"{_cag_adi(2)} &fbedeli {P(c2['maliyet'])}."]),
            ("Son adım", [f"{_cag_adi(6)} &f{P(c6['maliyet'])} ister.", f"{_cag_adi(6)} &fiçin {P(c6['maliyet'])} yakılır.",
                          f"{_cag_adi(6)} &fbedeli {P(c6['maliyet'])}."]),
            ("Koşullar", ["Bedel, süre, güç ve meslek seviyesi.", "Bedel, oyun süresi, güç ve meslek."])],
            "rehber çağlar"))],
        [SB.tik_sec("sol", ["Çağ menüsünü açmak", "İlerleme menüsünü açmak"], "rehber çağlar tık")],
        left_click_commands=[f"[sound] {SB.SES['gecis']}", "[openguimenu] caglar"])
    aktarim = (["/pay kapalı; akçe takasla aktarılır.", "Para takasla aktarılır, /pay kapalı."]
               if KR["S38_pay_kaldir"] else ["Para göndermek de bu çağda açılır."])
    oge("ticaret", 22, "IRON_CHAIN", "Ticaret Kilidi", "vurgu",
        [f"Alt hesaplarla para taşınmasın diye oyuncular arasındaki ticaret ancak {CAGLAR[n_tk - 1]['ad']}'nda açılır.",
         f"Alt hesapla para taşınmasın diye oyuncular arasındaki bütün ticaret {CAGLAR[n_tk - 1]['ad']}'nda açılır."],
        [(SB.baslik("Kurallar", "uyari"), SB.grup_sec([
            ("Açılan", ["Takas, mezattan alım, teklif ve kelle ödülü.", "Takas, mezat alımı, teklif ve kelle ödülü."]),
            ("Vergi", [f"Takas, mezat ve ödülde {K['sayi']}%{YK['devir_vergisi_yuzde']}&f yakılır.",
                       f"Takasta, mezatta ve ödülde {K['sayi']}%{YK['devir_vergisi_yuzde']}&f yakılır."]),
            ("Mezat", [f"{CAGLAR[min(il) - 1]['ad']}'nda {K['sayi']}{il[min(il)]}&f, Kadim'de {K['sayi']}{il[max(il)]}&f ilan hakkı.",
                       f"İlan hakkı {K['sayi']}{il[min(il)]}&f ile {K['sayi']}{il[max(il)]}&f arası, çağla artar."]),
            ("Aktarım", aktarim)], "rehber ticaret"))])
    oge("meslekler", 24, "IRON_PICKAXE", "Meslekler", "vurgu",
        [f"Meslekler kazancın yaklaşık %{round(MS['gelir_payi'] * 100)}'ını sağlar; geri kalanı ürettiğiniz eşyaları satarak elde edilir."],
        [(SB.baslik("Kurallar", "bilgi"), SB.grup_sec([
            ("Yuva", [f"Başta {K['sayi']}2&f meslek; {CAGLAR[2]['ad']}'nda {K['sayi']}{MS['max_meslek']}&f olur.",
                      f"Başta {K['sayi']}2&f meslek, {CAGLAR[2]['ad']}'nda {K['sayi']}{MS['max_meslek']}&f meslek."]),
            ("Seviye", [f"Tavan {K['sayi']}{MS['max_seviye']}&f; kazanç seviyeyle artar.",
                        f"Tavan {K['sayi']}{MS['max_seviye']}&f, kazanç seviyeyle artar."]),
            ("Saatlik sınır", [f"{K['akce']}{MS['limit_taban']} ⛃&f + {K['sayi']}{MS['limit_egim']}&f × toplam seviye.",
                               f"{K['akce']}{MS['limit_taban']} ⛃&f artı {K['sayi']}{MS['limit_egim']}&f × toplam seviye."]),
            ("Vergi", [f"Meslek gelirinin {K['sayi']}%{MS['vergi_yuzde']}&f'i yakılır.",
                       f"Meslek gelirinin {K['sayi']}%{MS['vergi_yuzde']}&f'i kalıcı olarak yakılır."])],
            "rehber meslekler"))])
    # ── 3. satır: ölüm cezası · çürüyen satış (30 · 32) ──
    oge("olum", 30, "SKELETON_SKULL", "Ölüm Cezası", "tehdit",
        ["Yaratıklara yenildiğinizde bakiyenizin bir kısmı yanar; başka bir oyuncu öldürürse ceza yoktur.",
         "Yaratıklara yenildiğinizde bakiyenizin bir kısmı yanar; oyuncu öldürmesinde ceza uygulanmaz."],
        [(SB.baslik("Kurallar", "tehdit"), SB.grup_sec([
            ("Oran", [f"Bakiyenin {K['sayi']}%{OL['yuzde']}&f'ü kalıcı olarak yanar.",
                      f"Bakiyenizin {K['sayi']}%{OL['yuzde']}&f'ü kalıcı olarak yakılır."]),
            ("Tavan", [f"Tek ölümde en fazla {P(OL['tavan'])} yanar.", f"Bir ölümde en çok {P(OL['tavan'])} yakılır."]),
            ("Muafiyet", [f"Bakiye {P(OL['muafiyet_alti'])} altındaysa ceza yok.",
                          f"Bakiye {P(OL['muafiyet_alti'])} altında ise yanmaz.",
                          f"{P(OL['muafiyet_alti'])} altı bakiyeye ceza yok."]),
            ("Dünya", ["Ana dünya, Nether ve End'de geçerli.", "Ana dünyada, Nether'da ve End'de."])],
            "rehber ölüm"))])
    oge("satis", 32, "HOPPER", "Çürüyen Satış", "vurgu",
        ["Aynı eşyayı gün içinde sattıkça fiyatı düşer; her gece fiyatlar yeniden tam değere döner.",
         "Aynı eşyayı gün içinde sattıkça fiyatı düşer; her gece fiyatlar yeniden tam değerine döner."],
        [(SB.baslik("Kurallar", "bilgi"), SB.grup_sec([
            ("Yarılanma", [f"Blokta {K['sayi']}{nokta(yo['toplu_blok'])}&f, nadirde {K['sayi']}{yo['nadir']}&f satışta."]),
            ("Taban", [f"Fiyat tam değerin {K['sayi']}%{round(EK['taban_orani'] * 100)}&f'unda durur.",
                       f"En düşük fiyat tam değerin {K['sayi']}%{round(EK['taban_orani'] * 100)}&f'u."]),
            ("Sıfırlama", [f"Her gece {K['sure']}{EK['sifirlama_saati'][:5]}&f'da yeniden başlar."]),
            ("Alış", [f"Sunucudan alış satış fiyatının {K['sayi']}{_yuzde(round(EK['alis_orani'] / EK['satis_orani'], 2))}&f katı.",
                      f"Sunucudan alış fiyatı satışın {K['sayi']}{_yuzde(round(EK['alis_orani'] / EK['satis_orani'], 2))}&f katı."])],
            "rehber satış"))],
        [SB.tik_sec("sol", ["Çarşıyı açmak", "Sunucu çarşısını açmak"], "rehber satış tık")],
        left_click_commands=[f"[sound] {SB.SES['gecis']}", "[player] shop menu hs-carsi"])
    items["kapat"] = SB.kapat_ogesi(boyut)
    SB.ogeleri_dogrula(items, "rehber.yml")
    menu = {"menu_title": "&8" + SB.kucuk_harf("Rehber"), "open_command": ["rehber"], "size": boyut,
            "open_commands": [f"[sound] {SB.SES['acilis']}"], "items": items}
    yaz("plugins/DeluxeMenus/gui_menus/hardsurvival/rehber.yml", menu,
        baslik("YENİ OYUNCU REHBERİ", "Çağlar, para birimleri, ticaret kilidi, ölüm, çürüyen satış, meslekler. Komut: /rehber"))


# Paketin DeluxeMenus'e eklediği menü kayıtları (gui_menus altına)
DM_MENULER = {"caglar": "hardsurvival/caglar.yml", "kadim_tezgah": "hardsurvival/kadim_tezgah.yml",
              "rehber": "hardsurvival/rehber.yml"}


def deluxemenus_yama_uret():
    """S10: Canlı DeluxeMenus/config.yml'nin üzerine yazılacak tam kopya ÜRETİLMEZ.
    Yalnızca eklenecek kayıtları içeren config.YAMA.yml üretilir; mevcut kayıtlar (survivalmenu1
    dahil) canlı dosyada kalır. Canlı dosya okunur ve ad çakışması varsa üretim durur."""
    canli = yaml.safe_load(canli_oku("DeluxeMenus/config.yml")) or {}
    gm = canli.get("gui_menus")
    if not isinstance(gm, dict):
        raise SystemExit("HATA: Canlı DeluxeMenus/config.yml içinde gui_menus bölümü yok.")
    eklenecek, zaten = {}, []
    for ad, dosya in DM_MENULER.items():
        if ad in gm:
            mevcut = (gm[ad] or {}).get("file")
            if mevcut != dosya:
                raise SystemExit(f"HATA: DeluxeMenus '{ad}' adı canlıda başka dosyaya bağlı: {mevcut}")
            zaten.append(ad)
        else:
            eklenecek[ad] = {"file": dosya}
    not_ = (f"#  Canlı dosyada {len(gm)} kayıt var; hiçbiri değiştirilmez.\n"
            + (f"#  Zaten kayıtlı (eklemeyin): {', '.join(zaten)}\n" if zaten else ""))
    yaz("plugins/DeluxeMenus/config.YAMA.yml", {"gui_menus": eklenecek},
        baslik("DELUXEMENUS config.yml YAMASI",
               "Aşağıdaki kayıtları canlı config.yml → gui_menus: altına EKLEYİN (üzerine yazmayın).")
        + not_)


def luckperms_uret():
    """LuckPerms komutları. Çağ grupları ve track (Gün 1–2) + Gün 4 gider/kilit izinleri.
    Bütün izin anahtarları jar'dan doğrulandı (docs/GIDER_ENVANTERI.md). Sayısal sınır izinleri
    (pa.limit.N, playerwarps.limit.N, ultimateclaims.maxclaims.N) eklentide en büyük değerle okunur;
    çağ grupları birbirini miras aldığı için üst çağ alt çağın sınırını da taşır, en büyüğü geçerlidir."""
    s = ["# HARD SURVIVAL ◆ LuckPerms kurulum komutları (konsola sırayla yapıştırın)",
         "lp creategroup cag-1"]
    for c in CAGLAR:
        n = c["sira"]
        if n > 1:
            s += [f"lp creategroup cag-{n}", f"lp group cag-{n} parent add cag-{n - 1}"]
        s.append(f"lp group cag-{n} permission set hs.cag.{n} true")
        s.append(f"lp group cag-{n} setweight {10 + n}")
    s.append("lp createtrack cag")
    s.append("lp track cag append cag-1")
    s += [f"lp track cag append cag-{n}" for n in range(2, 7)]
    for n in EV_SINIRI:
        s.append(f"lp group cag-{n} permission set essentials.sethome.multiple.cag{n} true")
    tk = YK["ticaret_kilidi"]
    acilan = [i for i in tk["izinler"] if not (KR["S38_pay_kaldir"] and i == "essentials.pay")]
    s += [f"lp group cag-{tk['cag']} permission set {izin} true" for izin in acilan]
    if KR["S38_pay_kaldir"]:
        # S38 (b): /pay hiçbir çağda açılmaz (aktarım AxTrade takasıyla, %5 vergili). Önceki kurulumdan kalan izin silinir.
        s += ["# S38 (b): /pay kapalı; para aktarımı takasla. Önceki kurulumdan kalan cag-2 iznini kaldırır (yoksa zararsız).",
              f"lp group cag-{tk['cag']} permission unset essentials.pay"]
    s += ["lp group cag-3 permission set jobs.max.3 true"]
    s += [f"lp group default permission set {izin} false" for izin in tk["izinler"]]
    if KR["S44_essentials_min_para"] is not None:
        s += ["# S44: borçlanma izni. ÖNCE bakın: lp group default permission info (essentials.eco.loan var mı?);",
              "# min-money 0 olduğundan izin etkisizdir, yine de açıkça kapatılır.",
              "lp group default permission set essentials.eco.loan false"]
    s += [f"lp group default permission set jobs.nearspawner.-{1 - MS['spawner_odeme']:.2f} true",
          "lp group default permission set jobs.max.2 true"]
    # ── Gün 4: gider kapıları (denge.yml → yutaklar) ──
    s.append("# ── Gün 4: gider kapıları ve çağa bağlı sınırlar (denge.yml → yutaklar) ──")
    s.append(f"# Mezat ilan hakkı (PlayerAuctions pa.limit.N; izin yoksa sınır 0 → Çakıl'da mezata ilan verilemez).")
    s.append("# ÖNCE default grupta pa.limit.* olmadığını doğrulayın: lp group default permission info")
    s += [f"lp group cag-{n} permission set pa.limit.{a} true" for n, a in sorted(YK["mezat"]["ilan_siniri"].items())]
    s.append("# Oyuncu warpı sayısı (PlayerWarps playerwarps.limit.N, varsayılan default-limit-size).")
    s += [f"lp group cag-{n} permission set playerwarps.limit.{a} true" for n, a in sorted(YK["warp"]["sinir"].items())]
    s.append("# Claim büyüklüğü (UltimateClaims ultimateclaims.maxclaims.N = en fazla chunk).")
    s += [f"lp group cag-{n} permission set ultimateclaims.maxclaims.{a} true"
          for n, a in sorted(YK["claim"]["chunk_siniri"].items())]
    s.append("# Rastgele ışınlanma fiyat grubu (BetterRTP betterrtp.group.<grup>; BetterRTP/config.YAMA.yml).")
    s += [f"lp group cag-{n} permission set betterrtp.group.cag{n} true" for n in range(1, 7)]
    s += ["# Mevcut oyuncuları çağa atamak için: lp user <ad> parent settrack cag cag-N",
          "# (bulkupdate KULLANMAYIN: default grubunu düşürür. Ayrıntı: docs/GECIS.md)"]
    yaz("kurulum/luckperms_komutlari.txt", "\n".join(s) + "\n")


# Essentials komutları ve takma adları: EssentialsX 2.22.1 plugin.yml → commands (jar'dan doğrulandı)
ESS_TAKMA = {
    "pay": ["pay", "epay"], "home": ["home", "ehome", "homes", "ehomes"],
    "warp": ["warp", "ewarp", "warps", "ewarps"],
    "tpa": ["tpa", "call", "ecall", "etpa", "tpask", "etpask"], "tpahere": ["tpahere", "etpahere"],
    "back": ["back", "eback", "return", "ereturn"], "hat": ["hat", "ehat", "head", "ehead"],
    "enderchest": ["enderchest", "echest", "eechest", "eenderchest", "endersee", "eendersee", "ec", "eec"],
    "feed": ["feed", "eat", "eeat", "efeed"], "repair": ["repair", "fix", "efix", "erepair"],
    "heal": ["heal", "eheal"], "ptime": ["ptime", "playertime", "eplayertime", "eptime"],
}
# Çağ kilidi izni → (ifade, komut listesi). Komut adları: Essentials plugin.yml, AxTrade canlı
# command-aliases. pa.purchase / pa.bid / notbounties.* alt komutlara bağlıdır (/pauction, /bounty ana komutu
# serbest); onlar için eklentinin kendi izin mesajı kullanılır (docs/GUN6_MENU_METIN.md).
KILIT_MESAJLARI = {"essentials.pay": ("Para göndermek", "pay"), "axtrade.trade": ("Oyuncu takası", "axtrade")}
CE_ACIKLAMA = "Karşılama, ölüm cezası, çağ kapıları, ticaret kilidi ve komut ücreti bildirimleri."


def _cag_adi(n):
    c = CAGLAR[n - 1]
    return f"{SB.K['cag_' + str(n)]}{c['sembol']} {c['ad']}"


def _ce_komut_kosulu(komutlar):
    return " or ".join(f"%main_command% == /{k}" for k in komutlar)


def ce_uret():
    w = DN
    olum_esik_tavan = int(OL["tavan"] / (OL["yuzde"] / 100))
    komut = OL["komut"]
    karsilama = SB.sohbet_blok("vurgu", "Hard Survival", "Burada her eşyanın bir emek bedeli vardır.",
                               "İlerlemenizi görmek için &f/cag &7komutunu yazın.")
    ev = {"Events": {
        "hs_ilk_giris": {
            "type": "player_join",
            "conditions": ["%player_has_permission_hs.cag.1% == no"],
            "actions": {"default": [
                "console_command: lp user %player% parent add cag-1",
                "wait: 2",
                *[f"message: {s}" for s in karsilama],
                f"playsound: {SB.SES['bilgi']};10;1"]}},
        "hs_olum_cezasi": {
            "type": "player_death",
            "conditions": [
                f"%player_world% == {w['hayatta_kalma']} or %player_world% == {w['nether']} or %player_world% == {w['end']}",
                "%killer_type% != PLAYER",
                f"%vault_eco_balance% >= {OL['muafiyet_alti']}",
                f"%vault_eco_balance% >= {olum_esik_tavan} execute tavan"],
            "actions": {
                "default": [
                    "console_command: " + komut.replace("{miktar}", f"%math_0_{{vault_eco_balance}}*{OL['yuzde'] / 100}%"),
                    f"message: {SB.mesaj('uyari', 'Ölüm bedeli olarak bakiyenizin ' + SB.K['sayi'] + '%' + str(OL['yuzde']) + '&f' + chr(39) + 'ü yandı.')}",
                    f"playsound: {SB.SES['uyari']};10;1"],
                "tavan": [
                    "console_command: " + komut.replace("{miktar}", str(OL["tavan"])),
                    f"message: {SB.mesaj('uyari', 'Ölüm bedeli olarak ' + SB.para(OL['tavan']) + ' yandı.')}",
                    f"playsound: {SB.SES['uyari']};10;1"]}},
    }}
    # Çağ kapıları: ışınlanma iptal edilir, eylem çubuğunda kilit nedeni gösterilir (başlık/eylem çubuğu
    # oyunda otomatik ortalanır; boşluk eklenmez)
    for kimlik, dunya, n, ad_ in (("hs_kapi_nether", "nether", 3, "Nether kapısı"),
                                  ("hs_kapi_end", "end", 5, "End kapısı"),
                                  ("hs_kapi_zindan1", "zindan_1", 4, "Zindan I"),
                                  ("hs_kapi_zindan2", "zindan_2", 5, "Zindan II")):
        ev["Events"][kimlik] = {
            "type": "player_teleport",
            "conditions": [f"%to_world% == {w[dunya]}", f"%player_has_permission_hs.cag.{n}% == no"],
            "actions": {"default": [
                "cancel_event: true",
                f"actionbar: &f{ad_}, {_cag_adi(n)} &file açılır. &8({SB.K['kilit']}{SB.DURUM_SEMBOL['kilit']}&8);60",
                f"playsound: {SB.SES['red']};10;1"]}}
    yaz("plugins/ConditionalEvents/events/hs_sistem.yml", ev, baslik("SİSTEM OLAYLARI", "İlk giriş, ölüm cezası, çağ kapıları."))
    ce_mesajlar_uret()


def ce_mesajlar_uret():
    """Ticaret kilidi reddi ve komut ücreti bildirimleri (Gün 3-4 kapıları için oyuncu metni).
    Kilit: denge.yml → yutaklar.ticaret_kilidi; ücret: yutaklar.essentials.komut_oran × W(referans çağ).
    Komut adları Essentials jar'ından ve canlı AxTrade config'inden gelir."""
    tk = YK["ticaret_kilidi"]
    n = tk["cag"]
    axtrade = (yaml.safe_load(canli_oku("AxTrade/config.yml")) or {}).get("command-aliases") or []
    if not axtrade:
        raise SystemExit("HATA: Canlı AxTrade/config.yml içinde command-aliases yok.")
    komutlar_kilit = {"pay": ESS_TAKMA["pay"], "axtrade": [str(a) for a in axtrade]}
    events, atlanan = {}, []
    for izin in tk["izinler"]:
        if izin not in KILIT_MESAJLARI:
            atlanan.append(izin)
            continue
        ifade, anahtar = KILIT_MESAJLARI[izin]
        if izin == "essentials.pay" and KR["S38_pay_kaldir"]:
            # S38 (b): /pay kimsede yok (yetkililer hariç: izin koşulu); aktarım AxTrade takasıyla yapılır.
            takas = "/takas" if "takas" in komutlar_kilit["axtrade"] else "/" + komutlar_kilit["axtrade"][0]
            for ek, kosul, cumle in (
                    ("", "yes", f"Para aktarımı için takas kullanın: &f{takas}&f."),
                    ("_cakil", "no", f"/pay kapalı; takas {_cag_adi(n)} &file açılır.")):
                events[f"hs_kilit_{anahtar}{ek}"] = {
                    "type": "player_command",
                    "conditions": [_ce_komut_kosulu(komutlar_kilit[anahtar]),
                                   "%player_has_permission_essentials.pay% == no",
                                   f"%player_has_permission_hs.cag.{n}% == {kosul}"],
                    "actions": {"default": [
                        "cancel_event: true",
                        f"message: {SB.mesaj('hata', cumle, 'kilit' if kosul == 'no' else None)}",
                        f"playsound: {SB.SES['red']};10;1"]}}
            continue
        events[f"hs_kilit_{anahtar}"] = {
            "type": "player_command",
            "conditions": [_ce_komut_kosulu(komutlar_kilit[anahtar]),
                           f"%player_has_permission_hs.cag.{n}% == no"],
            "actions": {"default": [
                "cancel_event: true",
                f"message: {SB.mesaj('hata', f'{ifade}, {_cag_adi(n)} &file açılır.', 'kilit')}",
                f"playsound: {SB.SES['red']};10;1"]}}
    ko = YK["essentials"]["komut_oran"]
    # /repair all (S60): Essentials Commandrepair, args[0] "all" (equalsIgnoreCase) ve essentials.repair.all izni
    # varsa "repair-all" bedelini alır; yoksa eldeki eşyayı onarır ("repair" bedeli). CE player_command komut
    # metnini boşlukla böler: %main_command% = ilk parça, %arg_1% = ikinci (jar: PlayerEventsListener).
    tumu = "%arg_1% equalsIgnoreCase all"
    tumu_izin = "%player_has_permission_essentials.repair.all%"
    for k in sorted(ko):
        ucret_ = yuvarla_odul(yutak(ko[k]))
        komut = "repair" if k == "repair-all" else k
        kosullar = [_ce_komut_kosulu(ESS_TAKMA[komut]), f"%vault_eco_balance% >= {ucret_}",
                    "%player_has_permission_essentials.nocommandcost.all% == no"]
        if k == "pay":             # kilitliyse önce kilit mesajı çalışır
            kosullar.append(f"%player_has_permission_hs.cag.{n}% == yes")
            if KR["S38_pay_kaldir"]:   # S38 (b): ücret bildirimi yalnızca /pay izni olan (yetkili) için
                kosullar.append("%player_has_permission_essentials.pay% == yes")
        if k == "repair-all":
            kosullar[1:1] = [tumu, f"{tumu_izin} == yes"]
        elif k == "repair":
            kosullar.insert(1, f"%arg_1% !equalsIgnoreCase all or {tumu_izin} == no")
        gorunen = "repair all" if k == "repair-all" else k
        events[f"hs_ucret_{k.replace('-', '_')}"] = {
            "type": "player_command", "cooldown": 300,
            "conditions": kosullar,
            "actions": {"default": [
                f"message: {SB.mesaj('bilgi', f'/{gorunen} komutunun ücreti ' + SB.para(ucret_) + '.')}"]}}
    for kimlik, e in events.items():
        for dz in e["actions"]["default"]:
            if dz.startswith("message: "):
                _sohbet_siniri_denetle(dz[len("message: "):], kimlik)
    not_ = ("#  Atlanan kilitler (alt komutlara bağlı; eklentinin kendi izin mesajı çıkar"
            + ("; S57: PlayerAuctions/NotBounties dil dosyası Bakır Çağı'na yönlendirir" if KR["S57_dil_kilit_mesaji"] else "")
            + "): " + (", ".join(atlanan) or "yok") + "\n"
            + ("#  S38 (b): /pay hiçbir çağda açılmaz; reddi takasa yönlendirir (essentials.pay izni olan yetkili hariç).\n"
               if KR["S38_pay_kaldir"] else "")
            + "#  Ücret bildirimi 5 dakikada bir gösterilir (cooldown: 300). /repair all (essentials.repair.all izniyle)\n"
            "#  ayrı bildirilir; izni olmayanın /repair all komutu eldeki eşyayı onarır ve /repair ücretini öder.\n")
    yaz("plugins/ConditionalEvents/events/hs_mesajlar.yml", {"Events": events},
        baslik("TİCARET KİLİDİ VE KOMUT ÜCRETİ MESAJLARI",
               "Gün 3-4 kapıları: Bakır Çağı kilidi reddi, komut ücreti bildirimi.") + not_, genislik=10000)


def para_birimi_uret():
    """ExcellentEconomy para birimleri (S15/E1). Temel: CANLI currencies/souls.yml (paketin kendi
    çıktısı değil). Yalnızca denge.yml → para_birimleri altındaki anahtarlar yazılır; yorumlar ve
    canlı değerler (ör. Prefix: ʀᴜʜ) korunur. Canlı dosya yoksa üretim durur."""
    goreli = "ExcellentEconomy/currencies/souls.yml"
    canli = canli_oku(goreli)
    PB = D["para_birimleri"]
    yaz("plugins/ExcellentEconomy/currencies/souls.yml", yorumlu_yama(canli, PB["souls"], goreli),
        baslik("PARA BİRİMİ · RUH", "Canlı souls.yml + yalnızca denge.yml → para_birimleri.souls anahtarları."))
    yaz("plugins/ExcellentEconomy/currencies/parca.yml", yorumlu_yama(canli, PB["parca"], "parca.yml"),
        baslik("PARA BİRİMİ · KADİM PARÇA",
               "Canlı souls.yml şablon alındı; elit yaratıklardan düşer, devredilemez (alt hesap / RMT kalkanı)."))


# ══════════════════════════════════════════════════════════════
# 6) ÖDÜLLER (GELİR KAPILARI) — Gün 3
#    Canlı dosyalar okunur; yalnızca ödül değerleri (para miktarı, eşya adedi, çağ izni,
#    ödül olasılığı) değişir. Her çıktı canlı YAML ile karşılaştırılarak doğrulanır.
#    Değerler: denge.yml → oduller.  ödül = oran × W(e),  eşya ⛃ = S0 = T × capa/3600 × satis_orani
# ══════════════════════════════════════════════════════════════
OD = D["oduller"]
ODUL_DEGISIKLIK = []   # (eklenti, dosya, öğe, eski, yeni, not) → veri/odul_degisiklikleri.csv
ODUL_BUTCE = []        # (kalem, yeni günlük ⛃, eski günlük ⛃, açıklama) → veri/odul_butcesi.csv
ODUL_DURUM = {}        # ödüller arası paylaşılan sonuçlar (kasa beklenen değerleri, altın değeri …)
ESYA_T = {e["mat"]: e["T"] for e in ESYALAR}
ESYA_T.update(OD["esya_emek_tahmini"])

CANLI_GEREKLI += [
    "Quests/quests/mining1cobblestone.yml",
    "ODailyQuests/config.yml",
    "ODailyQuests/quests/easy.yml", "ODailyQuests/quests/medium.yml", "ODailyQuests/quests/hard.yml",
    "ExcellentCrates/config.yml",
    *[f"ExcellentCrates/crates/{k}.yml" for k in OD["kasalar"]],
    "DeluxeMenus/gui_menus/rewards/rewards.yml", "DeluxeMenus/gui_menus/rewards/ranked_rewards.yml",
    "DeluxeMenus/gui_menus/battlepass/rewards_1.yml", "DeluxeMenus/gui_menus/battlepass/rewards_2.yml",
    "DeluxeMenus/gui_menus/battlepass/rewards_3.yml", "DeluxeMenus/gui_menus/coinshop/keys.yml",
    "EvenMoreFish/config.yml", "AT-PinataParty/config.yml", "ChatGames/rewards.yml",
    "AxAFKZone/zones/afk.yml", "CrazyVouchers/codes/Starter-Money.yml",
]


def odul(oran, e=1):
    return oran * ucret(e)


def yuvarla_odul(x):
    """Ödül miktarları: <100 → 5'in katı, <1000 → 10, <10000 → 50, üstü → 100; en az 5."""
    adim = 5 if x < 100 else 10 if x < 1000 else 50 if x < 10000 else 100
    return max(5, int(x / adim + 0.5) * adim)


def esya_degeri(mat):
    """Eşyanın ⛃ karşılığı = S0 (satış tabanı). Emek değeri bilinmeyen eşya üretimi durdurur."""
    mat = mat.upper().removeprefix("MINECRAFT:")
    if mat not in ESYA_T:
        raise SystemExit(f"HATA: '{mat}' ödül eşyasının emek değeri yok. deger_kayit.yml'e veya "
                         f"denge.yml → oduller.esya_emek_tahmini'ne ekleyin.")
    return ESYA_T[mat] * CAPA / 3600 * EK["satis_orani"]


def esya_cagi(mat):
    mat = mat.upper().removeprefix("MINECRAFT:")
    en_uzun, cag = 0, 1
    for onek, c in OD["esya_cagi"].items():
        if mat.startswith(onek) and len(onek) > en_uzun:
            en_uzun, cag = len(onek), c
    return cag


def degisiklik_kaydet(eklenti, dosya, oge, eski, yeni, not_=""):
    if str(eski) != str(yeni):
        ODUL_DEGISIKLIK.append((eklenti, dosya, oge, eski, yeni, not_))


def _yaml_esit(eski_metin, yeni_metin, donustur, ad):
    """yeni YAML == eski YAML'ın her string değerine `donustur` uygulanmış hâli olmalı."""
    def gez(v):
        if isinstance(v, dict):
            return {k: gez(x) for k, x in v.items()}
        if isinstance(v, list):
            return [gez(x) for x in v]
        return donustur(v) if isinstance(v, str) else v
    if yaml.safe_load(yeni_metin) != gez(yaml.safe_load(eski_metin)):
        raise SystemExit(f"HATA: {ad} ödül ölçeklemesi doğrulanamadı (yapı beklenenden farklı).")


# ── Komut değerleme (kasa, piñata, menü, kupon) ──────────────
K_PARA = re.compile(r"\beco give (\S+) (\d+)\b")
K_ALTIN = re.compile(r"\bcoins give (\S+) (\d+)\b")
K_ANAHTAR = re.compile(r"\bkey give (\S+) ([a-z0-9_]+) (\d+)\b")
K_ESYA = re.compile(r"^(?:\[console\] )?(?:minecraft:)?give (\S+) ([a-z_:]+)(?:\[[^\]]*\])? (\d+)$")
K_XP = re.compile(r"\b(?:experience add|xp give) (\S+) (\d+)\b")


def komut_degeri(cmd, anahtar_ev, altin):
    """(tür, ⛃) — kozmetik/kalıcı izin ödülleri 0 ⛃ sayılır (değeri ekonomi dışı)."""
    if m := K_PARA.search(cmd):
        return "para", int(m.group(2))
    if m := K_ALTIN.search(cmd):
        return "altin", int(m.group(2)) * altin
    if m := K_ANAHTAR.search(cmd):
        return "anahtar", int(m.group(3)) * anahtar_ev.get(m.group(2), 0.0)
    if m := K_ESYA.search(cmd):
        return "esya", int(m.group(3)) * esya_degeri(m.group(2))
    if m := K_XP.search(cmd):
        return "xp", int(m.group(2)) * esya_degeri("XP_PUANI")
    return "kozmetik", 0.0


def sayi_degistir(metin, eski, yeni):
    """Görünen metindeki sayıyı (1.500 / 1500 biçimleri) değiştirir."""
    for e_, y_ in ((nokta(eski), nokta(yeni)), (str(eski), str(yeni))):
        metin = re.sub(rf"(?<![\d.,]){re.escape(e_)}(?![\d.,])", y_, metin)
    return metin


def ikili_arama(fonk, hedef, alt=0.0, ust=1.0, adim=48):
    """fonk(f) ≤ hedef koşulunu sağlayan en büyük f ∈ [alt, ust] (fonk artan)."""
    if fonk(ust) <= hedef:
        return ust
    if fonk(alt) > hedef:
        return alt
    for _ in range(adim):
        orta = (alt + ust) / 2
        alt, ust = (orta, ust) if fonk(orta) <= hedef else (alt, orta)
    return alt


# ── Quests: tek seferlik başarımlar (~417 dosya) ─────────────
Q_PARA = re.compile(r"(eco give \{player\} )(\d+)")
Q_LORE = re.compile(r"(Ödül &8› &#FF77FF)([\d.]+)( &#FFC94D⛃)")


def basarim_cagi(veri, kimlik):
    metin = kimlik.lower() + " " + " ".join(
        f"{t.get('type', '')} {t.get('item', '')} {t.get('block', '')} {t.get('mob', '')} "
        f"{t.get('entity', '')}".lower() for t in (veri.get("tasks") or {}).values())
    cag = 1
    for c, anahtarlar in OD["basarim"]["cag_anahtarlari"].items():
        if any(a in metin for a in anahtarlar):
            cag = max(cag, int(c))
    return cag


def basarim_odulu(eski, cag=1):
    b = OD["basarim"]
    return yuvarla_odul(eski / b["kademe_taban"] * b["birim_oran"] * ucret(cag))


def quests_uret():
    klasor = os.path.dirname(canli_yol("Quests/quests/mining1cobblestone.yml"))
    toplam_eski = toplam_yeni = 0
    sayac = {1: 0, 3: 0, 5: 0}
    for ad in sorted(os.listdir(klasor)):
        if not ad.endswith(".yml"):
            continue
        goreli = f"Quests/quests/{ad}"
        metin = canli_oku(goreli)
        veri = yaml.safe_load(metin)
        paralar = [m for r in veri.get("rewards") or [] for m in Q_PARA.finditer(r)]
        if not paralar:
            continue                      # battlepass görevleri: para vermez, dokunulmaz
        if len(paralar) != 1 or (veri.get("options") or {}).get("repeatable"):
            raise SystemExit(f"HATA: {goreli} beklenmeyen ödül yapısı (tek 'eco give', tekrarlanamaz).")
        eski = int(paralar[0].group(2))
        cag = basarim_cagi(veri, ad[:-4])
        yeni = basarim_odulu(eski, cag)
        n_para = n_lore = 0

        def satir(s):
            nonlocal n_para, n_lore
            s, a = Q_PARA.subn(lambda m: m.group(1) + str(yeni) if int(m.group(2)) == eski else m.group(0), s)
            s, b = Q_LORE.subn(lambda m: m.group(1) + nokta(yeni) + m.group(3)
                               if m.group(2) == nokta(eski) else m.group(0), s)
            n_para, n_lore = n_para + a, n_lore + b
            return s

        yeni_metin = "\n".join(satir(s) for s in metin.split("\n"))
        if n_para != 1 or n_lore != 1:
            raise SystemExit(f"HATA: {goreli}: ödül satırı {n_para}, lore satırı {n_lore} (beklenen 1/1).")
        _yaml_esit(metin, yeni_metin, lambda s: Q_LORE.sub(
            lambda m: m.group(1) + nokta(yeni) + m.group(3) if m.group(2) == nokta(eski) else m.group(0),
            Q_PARA.sub(lambda m: m.group(1) + str(yeni) if int(m.group(2)) == eski else m.group(0), s)), goreli)
        yaz(f"plugins/{goreli}", yeni_metin,
            f"# HARD SURVIVAL ◆ generator.py: canlı dosyadan türetildi; yalnızca ödül ({eski} → {yeni} ⛃, "
            f"çağ {cag}) değişti.\n")
        degisiklik_kaydet("Quests", goreli, "rewards (eco give)", eski, yeni, f"tek seferlik, çağ {cag}")
        toplam_eski += eski
        toplam_yeni += yeni
        sayac[cag] += 1
    ODUL_DURUM["quests"] = dict(eski=toplam_eski, yeni=toplam_yeni, sayac=sayac)


# ── ODailyQuests: günlük görevler ────────────────────────────
OQ_BLOK = re.compile(r"^  (\d+):\s*$")
OQ_MIKTAR = re.compile(r"^(\s+amount: )(\d+)\s*$")
OQ_LORE = re.compile(r"(&#FFC94D)([\d.]+)( ⛃)")


def odailyquests_uret():
    ozet = {}
    for kat, oran in OD["gunluk_gorev"].items():
        goreli = f"ODailyQuests/quests/{kat}.yml"
        metin = canli_oku(goreli)
        veri = yaml.safe_load(metin)["quests"]
        eski = {int(k): int(q["reward"]["amount"]) for k, q in veri.items()
                if (q.get("reward") or {}).get("reward_type") == "MONEY"}
        if len(eski) != len(veri):
            raise SystemExit(f"HATA: {goreli} içinde MONEY dışı ödül var; üretici yalnızca para ölçekler.")
        ort = sum(eski.values()) / len(eski)
        hedef = odul(oran)
        yeni = {k: yuvarla_odul(v * hedef / ort) for k, v in eski.items()}
        satirlar, blok, sayac = metin.split("\n"), None, {}
        for i, s in enumerate(satirlar):
            if m := OQ_BLOK.match(s):
                blok = int(m.group(1))
                continue
            if blok is None or blok not in eski:
                continue
            e_, y_ = eski[blok], yeni[blok]
            if m := OQ_MIKTAR.match(s):
                if int(m.group(2)) != e_:
                    raise SystemExit(f"HATA: {goreli} görev {blok}: amount {m.group(2)} ≠ {e_}")
                satirlar[i] = m.group(1) + str(y_)
                sayac[blok] = sayac.get(blok, 0) + 1
            elif "Ödül" in s and OQ_LORE.search(s):
                satirlar[i] = OQ_LORE.sub(lambda m: m.group(1) + nokta(y_) + m.group(3)
                                          if m.group(2) == nokta(e_) else m.group(0), s)
                sayac[blok] = sayac.get(blok, 0) + 10
        if any(sayac.get(k) != 11 for k in eski):
            raise SystemExit(f"HATA: {goreli}: her görevde 1 amount + 1 lore satırı beklenirdi: {sayac}")
        yeni_metin = "\n".join(satirlar)
        beklenen = yaml.safe_load(metin)
        for k, q in beklenen["quests"].items():
            q["reward"]["amount"] = yeni[int(k)]
            q["description"] = [OQ_LORE.sub(lambda m: m.group(1) + nokta(yeni[int(k)]) + m.group(3)
                                            if m.group(2) == nokta(eski[int(k)]) else m.group(0), d)
                                if "Ödül" in d else d for d in q["description"]]
        if yaml.safe_load(yeni_metin) != beklenen:
            raise SystemExit(f"HATA: {goreli} ödül ölçeklemesi doğrulanamadı.")
        yaz(f"plugins/{goreli}", yeni_metin,
            f"# HARD SURVIVAL ◆ generator.py: canlı dosyadan türetildi; yalnızca ödül miktarları "
            f"(ortalama {round(ort)} → {round(sum(yeni.values()) / len(yeni))} ⛃) değişti.\n")
        for k in sorted(eski):
            degisiklik_kaydet("ODailyQuests", goreli, f"quests.{k}.reward.amount", eski[k], yeni[k],
                              f"günlük, kategori {kat}")
        ozet[kat] = (ort, sum(yeni.values()) / len(yeni))
    ODUL_DURUM["gunluk_gorev"] = ozet
    # Yeniden çekme (reroll) güvenliği: anahtarlar canlıda var; yalnızca öneri yaması
    canli = yaml.safe_load(canli_oku("ODailyQuests/config.yml"))
    for k in ("reroll_only_if_not_achieved", "reroll_maximum", "global_reward", "categories_rewards"):
        if k not in canli:
            raise SystemExit(f"HATA: ODailyQuests/config.yml içinde '{k}' yok; yama yazılamaz.")
    acik = [k for k in ("global_reward",) if canli["global_reward"].get("enabled")] + \
           [f"categories_rewards.{k}" for k, v in canli["categories_rewards"].items() if v.get("enabled")]
    yaz("plugins/ODailyQuests/config.YAMA.yml",
        {"reroll_only_if_not_achieved": True, "reroll_maximum": 1},
        baslik("ODAILYQUESTS config.yml YAMASI",
               "Aşağıdaki anahtarları canlı config.yml içinde güncelleyin (üzerine yazmayın).")
        + "#  Neden: reroll_only_if_not_achieved: false iken tamamlanan görev yeniden çekilip tekrar\n"
          "#  ödül alınabilir (odailyquests.reroll izni verilirse sınırsız gelir). Canlıda\n"
          "#  global_reward ve categories_rewards kapalı" + (f"; AÇIK: {', '.join(acik)}" if acik else "")
        + " (elmas ödülleri içerir, açmayın).\n")


# ── ExcellentCrates: kasalar ─────────────────────────────────
def _kasa_ogeleri(veri):
    ogeler = {}
    for k, r in veri["Rewards"]["List"].items():
        esyalar = []
        for idx, it in (r.get("ItemsData") or {}).items():
            v = it["Data"]["Value"]
            mid = re.search(r'id:"minecraft:([a-z_]+)"', v)
            say = re.search(r"count:(\d+)", v)
            esyalar.append((idx, mid.group(1).upper(), int(say.group(1)) if say else 1))
        ogeler[k] = dict(r=r, esyalar=esyalar, komutlar=list(r.get("Commands") or []))
    return ogeler


def _kasa_cagi(o):
    c = max([esya_cagi(m) for _, m, _ in o["esyalar"]] + [1])
    for cmd in o["komutlar"]:
        if m := K_ESYA.search(cmd):
            c = max(c, esya_cagi(m.group(2)))
    return c


def _olcekli(o, f):
    """f ölçeğiyle yeni eşya adetleri ve komutlar (para/altın/eşya miktarı)."""
    adet = {idx: max(1, int(n * f + 0.5)) for idx, _, n in o["esyalar"]}

    def cmd_olcek(cmd):
        cmd = cmd.replace("coins give Shanvir ", "coins give %player_name% ")   # canlı hata: sabit oyuncu adı
        if m := K_PARA.search(cmd):
            return cmd[:m.start(2)] + str(yuvarla_odul(int(m.group(2)) * f)) + cmd[m.end(2):]
        if m := K_ALTIN.search(cmd):
            return cmd[:m.start(2)] + str(max(1, int(int(m.group(2)) * f + 0.5))) + cmd[m.end(2):]
        if m := K_ESYA.search(cmd):
            return cmd[:m.start(3)] + str(max(1, int(int(m.group(3)) * f + 0.5))) + cmd[m.end(3):]
        if m := K_XP.search(cmd):
            return cmd[:m.start(2)] + str(yuvarla_odul(int(m.group(2)) * f)) + cmd[m.end(2):]
        return cmd
    return adet, [cmd_olcek(c) for c in o["komutlar"]]


def _kasa_ev(ogeler, nadirlik, e, f, anahtar_ev, altin):
    """ExcellentCrates 6.6.1 Crate.rollReward: önce nadirlik (Rarity.Weight, yalnızca kazanılabilir
    ödülü olan nadirlikler), sonra nadirlik içinde ödül ağırlığı. canWin = Weight > 0 ve
    Required_Permissions'tan en az biri (anyMatch)."""
    havuz = {}
    for k, o in ogeler.items():
        if o["r"]["Weight"] <= 0:
            continue
        izin = o.get("izin") or []
        if izin and not any(p.startswith("hs.cag.") and int(p[7:]) <= e for p in izin):
            continue
        adet, komutlar = _olcekli(o, f)
        deger = sum(adet[idx] * esya_degeri(m) for idx, m, _ in o["esyalar"])
        deger += sum(komut_degeri(c, anahtar_ev, altin)[1] for c in komutlar)
        havuz.setdefault(o["r"]["Rarity"], []).append((o["r"]["Weight"], deger))
    if not havuz:
        return 0.0
    tw = sum(nadirlik[n] for n in havuz)
    return sum(nadirlik[n] / tw * sum(w * d for w, d in lst) / sum(w for w, _ in lst)
               for n, lst in havuz.items())


def kasa_hedefi(ad):
    oran = OD["kasalar"][ad]["oran"]
    if oran == "oy":
        oran = OD["oy"]["gunluk_toplam_oran"] / OD["butce"]["oy_sitesi"]
    return odul(oran)


def kasa_uret():
    nadirlik = {k: v["Weight"] for k, v in
                yaml.safe_load(canli_oku("ExcellentCrates/config.yml"))["Rewards"]["Rarities"].items()}
    kasalar = {}
    for ad in OD["kasalar"]:
        goreli = f"ExcellentCrates/crates/{ad}.yml"
        metin = canli_oku(goreli)
        veri = yaml.safe_load(metin)
        ogeler = _kasa_ogeleri(veri)
        for o in ogeler.values():
            c = _kasa_cagi(o)
            canli_izin = list(o["r"].get("Required_Permissions") or [])
            if canli_izin:
                raise SystemExit(f"HATA: {goreli}: canlıda Required_Permissions dolu; üretici üzerine yazmaz.")
            o["izin"] = [f"hs.cag.{c}"] if c > 1 else []
        kasalar[ad] = dict(goreli=goreli, metin=metin, ogeler=ogeler)
    hedef = {ad: kasa_hedefi(ad) for ad in kasalar}
    ak = OD["altin_degeri"]
    # Altın değeri, canlı Altın dükkânındaki 1'lik anahtar fiyatına dayanır; tutarsızsa dur.
    dukkan = yaml.safe_load(canli_oku("DeluxeMenus/gui_menus/coinshop/keys.yml"))["items"]
    fiyatlar = {int(m2.group(1)) for it in dukkan.values()
                for c in [" ".join(it.get("left_click_commands") or it.get("click_commands") or [])]
                if re.search(rf"key give \S+ {ak['kasa']} 1\b", c) and (m2 := re.search(r"coins take \S+ (\d+)", c))}
    if fiyatlar != {ak["fiyat"]}:
        raise SystemExit(f"HATA: Altın dükkânında {ak['kasa']} anahtarı fiyatı {fiyatlar} ≠ denge.yml {ak['fiyat']}.")
    # Eski beklenen değerler (canlı, izin koşulu yok) — rapor için
    eski_ev = {ad: 0.0 for ad in kasalar}
    for _ in range(60):
        altin_eski = eski_ev[ak["kasa"]] / ak["fiyat"]
        eski_ev = {ad: _kasa_ev({k: dict(o, izin=[]) for k, o in d["ogeler"].items()},
                                nadirlik, 6, 1.0, eski_ev, altin_eski) for ad, d in kasalar.items()}
    # Ölçek: Çakıl oyuncusu için EV ≤ hedef. Anahtar ve altın değerleri sabit nokta yinelemesiyle.
    anahtar_ev, olcek = dict(hedef), {}
    for _ in range(4):
        altin = anahtar_ev[ak["kasa"]] / ak["fiyat"]
        for ad, d in kasalar.items():
            olcek[ad] = ikili_arama(lambda f: _kasa_ev(d["ogeler"], nadirlik, 1, f, anahtar_ev, altin), hedef[ad])
        yeni_ev = {ad: 0.0 for ad in kasalar}
        for _ in range(60):
            alt_ = yeni_ev[ak["kasa"]] / ak["fiyat"]
            yeni_ev = {ad: _kasa_ev(d["ogeler"], nadirlik, 1, olcek[ad], yeni_ev, alt_) for ad, d in kasalar.items()}
        anahtar_ev = yeni_ev
    altin = anahtar_ev[ak["kasa"]] / ak["fiyat"]
    # Çağa göre beklenen değer (izinli eşyalar üst çağlarda havuza girer)
    cag_ev = {}
    for e in range(1, 7):
        ev = {ad: 0.0 for ad in kasalar}
        for _ in range(60):
            a_ = ev[ak["kasa"]] / ak["fiyat"]
            ev = {ad: _kasa_ev(d["ogeler"], nadirlik, e, olcek[ad], ev, a_) for ad, d in kasalar.items()}
        cag_ev[e] = ev
    # Dosyaları yaz
    for ad, d in kasalar.items():
        f = olcek[ad]
        degisiklik = {"Rewards": {"List": {}}}
        for k, o in d["ogeler"].items():
            r, dg = o["r"], {}
            adet, komutlar = _olcekli(o, f)
            if o["izin"]:
                dg["Required_Permissions"] = o["izin"]
                degisiklik_kaydet("ExcellentCrates", d["goreli"], f"{k}.Required_Permissions", "[]",
                                  o["izin"][0], "çağ atlatan eşya → çağ izni")
            for idx, m, n in o["esyalar"]:
                if adet[idx] != n:
                    v = r["ItemsData"][idx]["Data"]["Value"]
                    dg.setdefault("ItemsData", {})[idx] = {"Data": {"Value": re.sub(
                        r"count:\d+", f"count:{adet[idx]}", v, count=1)}}
                    pv = ((r.get("PreviewData") or {}).get("Data") or {}).get("Value")
                    if pv:
                        pv2 = re.sub(r"count:\d+", f"count:{adet[idx]}", pv, count=1)
                        pv2 = re.sub(r'"text":"\d+x "', f'"text":"{adet[idx]}x "', pv2, count=1)
                        dg["PreviewData"] = {"Data": {"Value": pv2}}
                    degisiklik_kaydet("ExcellentCrates", d["goreli"], f"{k} ({m.lower()} adet)", n, adet[idx])
            if komutlar != o["komutlar"]:
                dg["Commands"] = komutlar
                ad_, acik = r.get("Name"), list(r.get("Description") or [])
                for eski_c, yeni_c in zip(o["komutlar"], komutlar):
                    if eski_c == yeni_c:
                        continue
                    me, my = (re.search(r"(\d+)\D*$", eski_c), re.search(r"(\d+)\D*$", yeni_c))
                    if me and my and me.group(1) != my.group(1):
                        ev_, yv_ = int(me.group(1)), int(my.group(1))
                        if isinstance(ad_, str):
                            ad_ = sayi_degistir(ad_, ev_, yv_)
                        acik = [sayi_degistir(x, ev_, yv_) for x in acik]
                    degisiklik_kaydet("ExcellentCrates", d["goreli"], f"{k}.Commands", eski_c, yeni_c)
                if isinstance(ad_, str) and ad_ != r.get("Name"):
                    dg["Name"] = ad_
                if acik != list(r.get("Description") or []):
                    dg["Description"] = acik
            if dg:
                degisiklik["Rewards"]["List"][k] = dg
        metin = yorumlu_yama(d["metin"], degisiklik, d["goreli"]) if degisiklik["Rewards"]["List"] else d["metin"]
        yaz(f"plugins/{d['goreli']}", metin,
            baslik(f"KASA · {ad.upper()}",
                   f"Canlıdan türetildi. Beklenen değer (Çakıl) {round(eski_ev[ad])} → "
                   f"{round(cag_ev[1][ad])} ⛃ (hedef {round(hedef[ad])}); ölçek {f:.3f}."))
    ODUL_DURUM.update(kasa_eski=eski_ev, kasa_cag=cag_ev, kasa_hedef=hedef, kasa_olcek=olcek,
                      altin=altin, anahtar_ev=anahtar_ev)


# ── DeluxeMenus: giriş ödülleri ve battlepass (para satırları) ─
DM_PARA = re.compile(r"(eco give %player_name% )(\d+)")
DM_LORE = re.compile(r"(&#FF77FF)([\d.]+)( &#FFC94D⛃)")


def menu_para_olcekle(goreli, eslem, baslik_metni, eslem_fn=None):
    """Para komutlarını ve ⛃ lore satırlarını eşlemeyle değiştirir. eslem_fn verilirse komutu
    olmayan lore miktarı (canlıda lore/komut uyuşmazlığı) da aynı ölçekle çevrilir ve kaydedilir."""
    metin = canli_oku(goreli)
    eslem = dict(eslem)
    for m in DM_LORE.finditer(metin):
        n = int(m.group(2).replace(".", ""))
        if n not in eslem and eslem_fn:
            eslem[n] = eslem_fn(n)
            degisiklik_kaydet("DeluxeMenus", goreli, "lore ⛃ (komutu yok)", n, eslem[n],
                              "canlıda lore/komut uyuşmazlığı: bu miktarı veren komut yok")
    bulunan = {int(b) for _, b in DM_PARA.findall(metin)}
    if bulunan - set(eslem):
        raise SystemExit(f"HATA: {goreli}: eşlemesiz para miktarı {sorted(bulunan - set(eslem))}")

    def donustur(s):
        s = DM_PARA.sub(lambda m: m.group(1) + str(eslem[int(m.group(2))]), s)

        def lore(m):
            n = int(m.group(2).replace(".", ""))
            if n not in eslem:
                raise SystemExit(f"HATA: {goreli}: lore'da eşlemesiz ⛃ miktarı {m.group(2)}")
            return m.group(1) + nokta(eslem[n]) + m.group(3)
        return DM_LORE.sub(lore, s)
    yeni = "\n".join(donustur(s) for s in metin.split("\n"))
    _yaml_esit(metin, yeni, donustur, goreli)
    yaz(f"plugins/{goreli}", yeni, baslik_metni)
    for e_, y_ in sorted(eslem.items()):
        degisiklik_kaydet("DeluxeMenus", goreli, "eco give", e_, y_)


def giris_odulu_uret():
    go, altin, aev = OD["giris_odulu"], ODUL_DURUM["altin"], ODUL_DURUM["anahtar_ev"]
    donem_orani = {"daily": go["gunluk"], "weekly": go["haftalik"], "monthly": go["aylik"]}
    ozet = {}
    for dosya, carpan in (("rewards.yml", 1.0), ("ranked_rewards.yml", go["rutbe_carpani"])):
        goreli = f"DeluxeMenus/gui_menus/rewards/{dosya}"
        items = yaml.safe_load(canli_oku(goreli))["items"]
        eslem = {}
        for ad, it in items.items():
            komutlar = it.get("left_click_commands") or []
            donem = next((m.group(1) for c in komutlar
                          if (m := re.search(r"rewards\.cooldown\.r?(daily|weekly|monthly) true", c))), None)
            paralar = [int(m.group(2)) for c in komutlar if (m := DM_PARA.search(c))]
            if not paralar:
                continue
            if donem is None or len(paralar) != 1:
                raise SystemExit(f"HATA: {goreli} → {ad}: dönem/para komutu çözülemedi.")
            ek = sum(komut_degeri(c, aev, altin)[1] for c in komutlar
                     if K_ANAHTAR.search(c) or K_ALTIN.search(c))
            kev, ak = ODUL_DURUM["kasa_eski"], OD["altin_degeri"]       # canlı kasa değerleriyle eski toplam
            ek_eski = sum(komut_degeri(c, kev, kev[ak["kasa"]] / ak["fiyat"])[1] for c in komutlar
                          if K_ANAHTAR.search(c) or K_ALTIN.search(c))
            hedef = odul(donem_orani[donem]) * carpan
            yeni = yuvarla_odul(max(0.0, hedef - ek))
            if eslem.get(paralar[0], yeni) != yeni:
                raise SystemExit(f"HATA: {goreli}: {paralar[0]} ⛃ iki farklı döneme ait.")
            eslem[paralar[0]] = yeni
            ozet[(dosya, donem)] = dict(eski=paralar[0] + ek_eski, yeni=yeni + ek, para=yeni, ek=ek)
        menu_para_olcekle(goreli, eslem, f"# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca "
                                         f"akçe miktarları değişti (anahtar ve altın dahil hedef: denge.yml → "
                                         f"oduller.giris_odulu, çarpan {carpan}).\n")
    ODUL_DURUM["giris"] = ozet


def battlepass_uret():
    toplam = [0, 0]
    for i in (1, 2, 3):
        goreli = f"DeluxeMenus/gui_menus/battlepass/rewards_{i}.yml"
        metin = canli_oku(goreli)
        eslem = {int(x): basarim_odulu(int(x)) for x in set(m.group(2) for m in DM_PARA.finditer(metin))}
        for m in DM_PARA.finditer(metin):
            toplam[0] += int(m.group(2))
            toplam[1] += eslem[int(m.group(2))]
        menu_para_olcekle(goreli, eslem, "# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca akçe "
                                         "miktarları değişti (tek seferlik başarım ölçeği, denge.yml → "
                                         "oduller.basarim).\n", eslem_fn=basarim_odulu)
    ODUL_DURUM["battlepass"] = toplam


# ── EvenMoreFish: balık satışı ───────────────────────────────
def balik_uret():
    import glob
    kok = os.path.join(SUNUCU_PLUGINS, "EvenMoreFish", "rarities")
    toplam_w = toplam = 0.0
    for yol in sorted(glob.glob(os.path.join(kok, "*.yml"))):
        if os.path.basename(yol).startswith("_"):
            continue
        r = yaml.safe_load(canli_oku(f"EvenMoreFish/rarities/{os.path.basename(yol)}")) or {}
        if r.get("disabled"):
            continue
        balik = r.get("fish") or {}
        if not balik:
            continue
        rw, rs = float(r.get("worth-multiplier", 0)), r.get("size") or {}
        degerler = []
        for _, f_ in balik.items():
            f_ = f_ if isinstance(f_, dict) else {}
            s = f_.get("size") or rs
            degerler.append(float(f_.get("worth-multiplier", rw)) * (s.get("minSize", 0) + s.get("maxSize", 0)) / 2)
        toplam_w += r["weight"]
        toplam += r["weight"] * sum(degerler) / len(degerler)
    ev_av = toplam / toplam_w                     # SoldFish/WorthNBT: worth-multiplier × uzunluk
    goreli = "EvenMoreFish/config.yml"
    metin = canli_oku(goreli)
    canli = yaml.safe_load(metin)
    eski_c = float(canli["economy"]["vault"]["multiplier"])
    bk = OD["balik"]
    hedef = bk["av_emegi_sn"] * CAPA / 3600 * EK["satis_orani"]
    yeni_c = round(hedef / ev_av, 3)
    # S31: AFK/otomatik balık çiftliği koruması (jar: MainConfig exploits.afk-fishing.*, ExploitListener.onFish).
    afk = {"enabled": bool(bk["afk_koruma"]), "max-caught": int(bk["afk_azami_av"]), "range": int(bk["afk_menzil"])}
    degisiklik = {"economy": {"vault": {"multiplier": yeni_c}}, "exploits": {"afk-fishing": afk}}
    canli_anahtar_denetle(canli, degisiklik, goreli)
    degisen = {"economy": {"vault": {"multiplier": yeni_c}}}

    def _y(x):
        return str(x).lower() if isinstance(x, bool) else x
    for k, v in afk.items():
        e = canli["exploits"]["afk-fishing"][k]
        if e != v or type(e) is not type(v):
            degisen.setdefault("exploits", {}).setdefault("afk-fishing", {})[k] = v
            degisiklik_kaydet("EvenMoreFish", goreli, f"exploits.afk-fishing.{k}", _y(e), _y(v),
                              "AFK/otomatik balık çiftliği koruması (S31)")
    yazilan = ", ".join(f"exploits.afk-fishing.{k} ({_y(canli['exploits']['afk-fishing'][k])} → {_y(v)})"
                        for k, v in degisen.get("exploits", {}).get("afk-fishing", {}).items())
    yaz(f"plugins/{goreli}", yorumlu_yama(metin, degisen, goreli),
        baslik("EVENMOREFISH · BALIK SATIŞI",
               f"Canlıdan türetildi; yalnızca economy.vault.multiplier ({eski_c} → {yeni_c})"
               + (f" ve {yazilan}" if yazilan else "") + ". "
               f"Av başına {ev_av * eski_c:.1f} → {ev_av * yeni_c:.2f} ⛃ (S0, {bk['av_emegi_sn']} sn emek)."))
    degisiklik_kaydet("EvenMoreFish", goreli, "economy.vault.multiplier", eski_c, yeni_c,
                      f"av başına {ev_av * eski_c:.1f} → {ev_av * yeni_c:.2f} ⛃")
    ODUL_DURUM["balik"] = dict(ev_av=ev_av, eski=eski_c, yeni=yeni_c)


# ── AT-PinataParty ───────────────────────────────────────────
def pinata_uret():
    goreli = "AT-PinataParty/config.yml"
    metin = canli_oku(goreli)
    veri = yaml.safe_load(metin)
    altin, aev = ODUL_DURUM["altin"], ODUL_DURUM["anahtar_ev"]
    gruplar, degisiklik = {}, {"rewards": {}}
    for grup in ("hit", "death", "last-hit"):
        lst = []
        for k, r in veri["rewards"][grup].items():
            if not isinstance(r, dict):
                continue
            yeni = []
            for c in r["commands"]:
                m = K_ESYA.search(c)
                if m and esya_cagi(m.group(2)) > 1:       # piñata izin koşulu desteklemiyor → Akçe
                    c2 = f"eco give {m.group(1)} {yuvarla_odul(int(m.group(3)) * esya_degeri(m.group(2)))}"
                    degisiklik_kaydet("AT-PinataParty", goreli, f"rewards.{grup}.{k}", c, c2,
                                      "çağ atlatan eşya → değer eşdeğeri Akçe")
                    c = "#SABIT#" + c2                     # değer eşdeğeri: ölçeklenmez
                yeni.append(c)
            lst.append([k, float(r["chance"]), yeni, list(r["commands"])])
        gruplar[grup] = lst

    def ev(grup, f):
        lst = gruplar[grup]
        tw = sum(x[1] for x in lst)
        top = 0.0
        for _, w, cmds, _ in lst:
            for c in cmds:
                if not c.startswith("#SABIT#") and (m := K_PARA.search(c)):
                    top += w * yuvarla_odul(int(m.group(2)) * f)
                else:
                    top += w * komut_degeri(c.removeprefix("#SABIT#"), aev, altin)[1]
        return top / tw
    p = veri["pinata"]
    carpan, eski_sans = int(p["hits-multiplier"]), float(p["hit-chance"])
    hedef = odul(KR["S30_pinata_oran"])      # S30: kararlar.S30_pinata_oran
    # PinataManager: can = çevrimiçi × hits-multiplier → katılımcı başına ~hits-multiplier vuruş;
    # her vuruş hit-chance ile 1 "hit" ödülü; parti sonunda her katılımcıya 1 "death" ödülü.
    kisi = lambda f, sans: carpan * sans / 100 * ev("hit", f) + ev("death", f)
    # Kaldıraç sırası: (1) vuruş ödülü şansı (en az %1), (2) yetmezse özgün para miktarları.
    f, sans = 1.0, eski_sans
    if kisi(f, sans) > hedef:
        sans = max(1.0, min(eski_sans, int((hedef - ev("death", f)) / (carpan * ev("hit", f)) * 100 * 2) / 2))
    if kisi(f, sans) > hedef:
        f = ikili_arama(lambda f: kisi(f, sans), hedef)
    for grup, lst in gruplar.items():
        for k, w, cmds, canli_cmds in lst:
            yeni = [c.removeprefix("#SABIT#") if c.startswith("#SABIT#") else
                    K_PARA.sub(lambda m: f"eco give {m.group(1)} {yuvarla_odul(int(m.group(2)) * f)}", c)
                    for c in cmds]
            if yeni != canli_cmds:
                degisiklik["rewards"].setdefault(grup, {})[k] = {"commands": yeni}
                for a, b in zip(canli_cmds, yeni):
                    if K_PARA.search(a):
                        degisiklik_kaydet("AT-PinataParty", goreli, f"rewards.{grup}.{k}", a, b)
    if sans != eski_sans:
        degisiklik["pinata"] = {"hit-chance": sans}
        degisiklik_kaydet("AT-PinataParty", goreli, "pinata.hit-chance", eski_sans, sans)
    yaz(f"plugins/{goreli}", yorumlu_yama(metin, degisiklik, goreli),
        baslik("PİÑATA · ÖDÜLLER", f"Canlıdan türetildi; katılımcı başına beklenen değer "
                                   f"{kisi(1.0, eski_sans):.0f} → {kisi(f, sans):.0f} ⛃ (hedef {hedef:.0f})."))
    ODUL_DURUM["pinata"] = dict(eski=kisi(1.0, eski_sans), yeni=kisi(f, sans), son_vurus=ev("last-hit", f))


# ── ChatGames ────────────────────────────────────────────────
def chatgames_uret():
    goreli = "ChatGames/rewards.yml"
    metin = canli_oku(goreli)
    veri = yaml.safe_load(metin)
    kasalar = set(OD["kasalar"])
    yeni_odul = yuvarla_odul(odul(OD["chatgames"]["oran"]))
    degisiklik = {}
    for oyun, v in veri.items():
        for rk, r in (v.get("rewards") or {}).items():
            data = list(r.get("data") or [])
            yeni = []
            for c in data:
                m = K_ANAHTAR.search(c)
                if m and m.group(2) not in kasalar:   # canlıda olmayan kasa → ödül boşa düşüyor
                    c = f"[consolecmd] eco give {m.group(1)} {yeni_odul}"
                yeni.append(c)
            if yeni != data:
                degisiklik.setdefault(oyun, {}).setdefault("rewards", {})[rk] = {"data": yeni}
                degisiklik_kaydet("ChatGames", goreli, f"{oyun}.rewards.{rk}", data[0], yeni[0],
                                  "olmayan 'common' kasası → Akçe")
    yaz(f"plugins/{goreli}", yorumlu_yama(metin, degisiklik, goreli),
        baslik("SOHBET OYUNLARI · ÖDÜLLER", f"Canlıdan türetildi; kazanana {yeni_odul} ⛃ "
                                            f"(oduller.chatgames × W(1))."))
    ODUL_DURUM["chatgames"] = yeni_odul


# ── AxAFKZone ────────────────────────────────────────────────
def afk_uret():
    goreli = "AxAFKZone/zones/afk.yml"
    metin = canli_oku(goreli)
    veri = yaml.safe_load(metin)
    altin, aev = ODUL_DURUM["altin"], ODUL_DURUM["anahtar_ev"]
    canli_liste, eski_sure = veri["rewards"], int(veri["reward-time-seconds"])
    liste = []
    for r in canli_liste:
        if any(K_ANAHTAR.search(c) for c in r.get("commands") or []):
            degisiklik_kaydet("AxAFKZone", goreli, f"rewards ({r.get('display', '')})",
                              "; ".join(r["commands"]), "kaldırıldı", "AFK'dan kasa anahtarı çıkmaz")
            continue
        r2 = dict(r)
        c = max([esya_cagi(i["material"]) for i in r.get("items") or []] + [1])
        if c > 1 and not r2.get("permission"):
            r2["permission"] = f"hs.cag.{c}"
            degisiklik_kaydet("AxAFKZone", goreli, f"rewards ({r.get('display', '')}).permission", "''",
                              r2["permission"], "çağ atlatan eşya → çağ izni")
        liste.append(r2)

    def ev_tur(lst, f, e=1):
        uygun = [r for r in lst if not r.get("permission") or int(r["permission"][7:]) <= e]
        tw = sum(r["chance"] for r in uygun)
        top = 0.0
        for r in uygun:
            v = sum(max(1, int(i["amount"] * f + 0.5)) * esya_degeri(i["material"]) for i in r.get("items") or [])
            v += sum(komut_degeri(c, aev, altin)[1] for c in r.get("commands") or [])
            top += r["chance"] * v
        return top / tw
    hedef_saat = odul(OD["afk"]["saatlik_oran"])
    f = ikili_arama(lambda f: ev_tur(liste, f) * 3600 / eski_sure, hedef_saat)
    sure, adim = eski_sure, OD["afk"]["sure_adimi_sn"]
    if ev_tur(liste, f) * 3600 / sure > hedef_saat:
        sure = int(math.ceil(ev_tur(liste, f) * 3600 / hedef_saat / adim) * adim)
    yeni_liste = []
    for r in liste:
        r2 = dict(r)
        if r.get("items"):
            r2["items"] = [dict(i, amount=max(1, int(i["amount"] * f + 0.5))) for i in r["items"]]
            for a, b in zip(r["items"], r2["items"]):
                if a["amount"] != b["amount"]:
                    degisiklik_kaydet("AxAFKZone", goreli, f"rewards ({a['material'].lower()} adet)",
                                      a["amount"], b["amount"])
                    if len(r["items"]) == 1 and isinstance(r2.get("display"), str):   # "4 ᴀᴅᴇᴛ …" metni
                        r2["display"] = re.sub(rf"(?<![\w#]){a['amount']}(?= ᴀᴅᴇᴛ)", str(b["amount"]),
                                               r2["display"])
        yeni_liste.append(r2)
    degisiklik = {"rewards": yeni_liste}
    if sure != eski_sure:
        degisiklik["reward-time-seconds"] = sure
        degisiklik_kaydet("AxAFKZone", goreli, "reward-time-seconds", eski_sure, sure)
    eski_saat = ev_tur(canli_liste, 1.0) * 3600 / eski_sure
    yeni_saat = ev_tur(yeni_liste, 1.0) * 3600 / sure
    yaz(f"plugins/{goreli}", yorumlu_yama(metin, degisiklik, goreli),
        baslik("AFK HAVUZU · ÖDÜLLER", f"Canlıdan türetildi; AFK saati başına {eski_saat:.0f} → "
                                       f"{yeni_saat:.1f} ⛃ (hedef ≤ {hedef_saat:.1f})."))
    ODUL_DURUM["afk"] = dict(eski=eski_saat, yeni=yeni_saat)


# ── CrazyVouchers başlangıç kodu ─────────────────────────────
def kupon_kodu_uret():
    goreli = "CrazyVouchers/codes/Starter-Money.yml"
    metin = canli_oku(goreli)
    vc = yaml.safe_load(metin)["voucher-code"]
    bk = OD["baslangic_kodu"]
    sabit = yuvarla_odul(odul(bk["sabit_oran"]))
    eski_sabit = sum(int(m.group(2)) for c in vc["commands"] if (m := K_PARA.search(c)))
    rc = vc["random-commands"]
    # Ağırlığı olmayan girdi (canlıda "6": give diamond 5) beklenen değere katılmaz; eşyası Akçe'ye çevrilir.
    agirlikli = {k: v for k, v in rc.items() if "weight" in v}
    tw = sum(v["weight"] for v in agirlikli.values())

    def deger(c):
        return komut_degeri(c, {}, 0.0)[1]
    eski_ev = sum(v["weight"] * sum(deger(c) for c in v["commands"]) for v in agirlikli.values()) / tw
    f = odul(bk["rastgele_oran"]) / eski_ev
    degisiklik = {"voucher-code": {"commands": [f"eco give {{player}} {sabit}"], "random-commands": {}}}
    degisiklik_kaydet("CrazyVouchers", goreli, "commands", eski_sabit, sabit, "sabit başlangıç kodu ödülü")
    for k, v in rc.items():
        yeni = []
        for c in v["commands"]:
            if m := K_PARA.search(c):
                c2 = c[:m.start(2)] + str(yuvarla_odul(int(m.group(2)) * f)) + c[m.end(2):]
            elif (m := K_ESYA.search(c)) and esya_cagi(m.group(2)) > 1:
                c2 = f"eco give {m.group(1)} {yuvarla_odul(int(m.group(3)) * esya_degeri(m.group(2)))}"
            else:
                c2 = c
            yeni.append(c2)
            degisiklik_kaydet("CrazyVouchers", goreli, f"random-commands.{k}", c, c2)
        if yeni != v["commands"]:
            degisiklik["voucher-code"]["random-commands"][k] = {"commands": yeni}
    yeni_ev = sum(v["weight"] * sum(deger(c) for c in (degisiklik["voucher-code"]["random-commands"]
                                                           .get(k, v)["commands"])) for k, v in agirlikli.items()) / tw
    mesaj = vc["options"]["message"]
    yeni_mesaj = mesaj.replace(f"${eski_sabit:,}", f"{nokta(sabit)} ⛃")
    if yeni_mesaj != mesaj:
        degisiklik["voucher-code"]["options"] = {"message": yeni_mesaj}
    # S26: kod kapatılır (kararlar.S26_baslangic_kodu_acik). Anahtar canlıda olmalı.
    if "enabled" not in vc["options"]:
        raise SystemExit(f"HATA: {goreli}: voucher-code.options.enabled canlıda yok (S26).")
    acik = bool(KR["S26_baslangic_kodu_acik"])
    if vc["options"]["enabled"] != acik:
        degisiklik["voucher-code"].setdefault("options", {})["enabled"] = acik
        degisiklik_kaydet("CrazyVouchers", goreli, "options.enabled", vc["options"]["enabled"], acik,
                          "S26: kod kapatıldı (online-mode=false, alt hesapla tekrar)")
    yaz(f"plugins/{goreli}", yorumlu_yama(metin, degisiklik, goreli),
        baslik("KUPON KODU · BAŞLANGIÇ", f"Canlıdan türetildi; beklenen değer {eski_sabit + eski_ev:.0f} → "
                                         f"{sabit + yeni_ev:.0f} ⛃. Kod {'açık' if acik else 'kapalı'} "
                                         f"(kararlar.S26_baslangic_kodu_acik, S26)."))
    ODUL_DURUM["kupon"] = dict(eski=eski_sabit + eski_ev, yeni=sabit + yeni_ev, acik=acik)


# ── Bütçe: ödüllerin medyan saatlik gelire katkısı ───────────
def odul_butcesi():
    b, w1 = OD["butce"], ucret(1)
    od, gi = ODUL_DURUM, ODUL_DURUM["giris"]
    # (kalem, yeni günlük ⛃, eski günlük ⛃ (canlı), açıklama)
    kalemler = [
        ("Oy (vote kasası)", b["oy_sitesi"] * od["kasa_cag"][1]["vote"], b["oy_sitesi"] * od["kasa_eski"]["vote"],
         f"{b['oy_sitesi']} site × kasa beklenen değeri"),
        ("Günlük görevler", sum(y for _, y in od["gunluk_gorev"].values()),
         sum(e for e, _ in od["gunluk_gorev"].values()), "kolay + orta + zor ortalaması (günde 1'er)"),
        ("Giriş ödülü (günlük/haftalık/aylık)",
         gi[("rewards.yml", "daily")]["yeni"] + gi[("rewards.yml", "weekly")]["yeni"] / 7
         + gi[("rewards.yml", "monthly")]["yeni"] / 30,
         gi[("rewards.yml", "daily")]["eski"] + gi[("rewards.yml", "weekly")]["eski"] / 7
         + gi[("rewards.yml", "monthly")]["eski"] / 30, "anahtar + altın dahil"),
        ("Sohbet oyunları", b["chatgames_gunluk_kazanma"] * od["chatgames"], 0.0,
         f"günde {b['chatgames_gunluk_kazanma']} kazanma (canlıda ödül boşa düşüyordu)"),
        ("Piñata", b["pinata_gunluk"] * od["pinata"]["yeni"], b["pinata_gunluk"] * od["pinata"]["eski"],
         f"günde {b['pinata_gunluk']} parti"),
        ("AFK havuzu", b["afk_gunluk_saat"] * od["afk"]["yeni"], b["afk_gunluk_saat"] * od["afk"]["eski"],
         f"günde {b['afk_gunluk_saat']} sa AFK"),
    ]
    toplam = sum(k[1] for k in kalemler)
    toplam_eski = sum(k[2] for k in kalemler)
    # Tek seferlik ödüller: Kadim'e kadarki birikimli kazancın payı (çağda en az süre × W)
    liste = CG["liste"]
    birikimli = sum(ucret(liste[i]["sira"]) * liste[i + 1]["sure"] for i in range(len(liste) - 1))
    tek = ODUL_DURUM["quests"]["yeni"] + ODUL_DURUM["battlepass"][1]
    tek_eski = ODUL_DURUM["quests"]["eski"] + ODUL_DURUM["battlepass"][0]
    tek_pay = tek / birikimli
    pay = {e: toplam / (b["medyan_gunluk_saat"] * ucret(e)) + tek_pay for e in range(1, 7)}
    pay_eski = {e: toplam_eski / (b["medyan_gunluk_saat"] * ucret(e)) + tek_eski / birikimli for e in range(1, 7)}
    ODUL_BUTCE.extend(kalemler)
    ODUL_DURUM["butce"] = dict(toplam=toplam, toplam_eski=toplam_eski, pay=pay, pay_eski=pay_eski, tek=tek, tek_eski=tek_eski, tek_pay=tek_pay,
                               tek_pay_eski=tek_eski / birikimli, birikimli=birikimli)
    if pay[1] > b["pay_tavan"]:
        raise SystemExit(f"HATA: Ödüllerin Çakıl Çağı gelir payı {pay[1]:.3f} > tavan {b['pay_tavan']} "
                         f"(denge.yml → oduller oranlarını düşürün).")
    with open(os.path.join(VERI, "odul_butcesi.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kalem", "Yeni günlük ⛃ (medyan oyuncu)", "Yeni W(1) payı / gün", "Eski günlük ⛃ (canlı)",
                    "Açıklama"])
        for ad, v, e_, ac in kalemler:
            w.writerow([ad, round(v, 1), round(v / w1, 4), round(e_, 1), ac])
        w.writerow(["TOPLAM (yinelenen)", round(toplam, 1), round(toplam / w1, 4), round(toplam_eski, 1), ""])
        w.writerow(["Tek seferlik (Quests + battlepass)", tek, round(tek_pay, 4), tek_eski,
                    f"Kadim'e kadarki birikimli kazancın payı (Σ W·süre = {round(birikimli)} ⛃)"])
        for e in range(1, 7):
            w.writerow([f"Saatlik gelire katkı · çağ {e}", "", round(pay[e], 4), round(pay_eski[e], 4),
                        f"W({e}) = {round(ucret(e))} ⛃/sa, {b['medyan_gunluk_saat']} sa/gün; yinelenen + tek seferlik"])
    with open(os.path.join(VERI, "odul_degisiklikleri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Eklenti", "Dosya", "Öğe", "Eski", "Yeni", "Not"])
        w.writerows(ODUL_DEGISIKLIK)
    with open(os.path.join(VERI, "kasa_degerleri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Kasa", "Hedef ⛃ (Çakıl)", "Eski EV ⛃ (izinsiz)", "Ölçek"] + [f"Yeni EV çağ {e}" for e in range(1, 7)])
        for ad in OD["kasalar"]:
            w.writerow([ad, round(ODUL_DURUM["kasa_hedef"][ad]), round(ODUL_DURUM["kasa_eski"][ad]),
                        round(ODUL_DURUM["kasa_olcek"][ad], 4)]
                       + [round(ODUL_DURUM["kasa_cag"][e][ad]) for e in range(1, 7)])


def oduller_uret():
    boss_ruh_uret()
    quests_uret()
    odailyquests_uret()
    kasa_uret()
    giris_odulu_uret()
    battlepass_uret()
    balik_uret()
    pinata_uret()
    chatgames_uret()
    afk_uret()
    kupon_kodu_uret()
    os.makedirs(VERI, exist_ok=True)
    odul_butcesi()


# ══════════════════════════════════════════════════════════════
# 7) YUTAKLAR (GİDER KAPILARI) — Gün 4
#    Canlı dosyalar okunur; yalnızca değeri değişen yaprak anahtarlar yazılır. Canlı dosyada
#    olmayan bir anahtar yazılmak istenirse üretim durur. Değerler: denge.yml → yutaklar.
#    gider (⛃) = oran × W(e); çağı bilmeyen eklentilerde e = referans_cag.
# ══════════════════════════════════════════════════════════════
ER = YK["referans_cag"]
YUTAK_DEGISIKLIK = []   # (eklenti, dosya, öğe, eski, yeni, not) → veri/yutak_degisiklikleri.csv
YUTAK_DURUM = {}        # bütçe için hesaplanan fiyatlar

CANLI_GEREKLI += [
    "Essentials/config.yml",
    "PlayerAuctions/config.yml",
    "AxTrade/currencies.yml",
    "NotBounties/settings/money.yml", "NotBounties/config.yml",
    "PlayerWarps/config.yml",
    "BetterRTP/economy.yml", "BetterRTP/config.yml",
    "UltimateClaims/config.yml", "UltimateClaims/items.yml",
    # Kararlar (S27, S39, S57)
    "MythicMobs/mobs/bosses.yml", "UltraCosmetics/config.yml",
    "NotBounties/language.yml", "PlayerAuctions/lang/tr_TR.yml",
]

# EssentialsX 2.22.1 plugin.yml → commands (jar'dan doğrulandı). command-costs anahtarı komut adıdır;
# "repair-all" Commandrepair'in alt maliyetidir (Trade("repair-all")). Her komut EssentialsCommand.run
# sonunda Trade(getName()).charge ile ücretlendirilir; muafiyet: essentials.nocommandcost.<komut>.
ESS_KOMUTLAR = {"home", "tpa", "tpahere", "back", "warp", "pay", "repair", "repair-all", "feed", "heal",
                "hat", "enderchest", "ptime"}


def yutak(oran, e=None):
    """oran × W(e); e verilmezse referans çağ."""
    return oran * ucret(ER if e is None else e)


def yutak_kaydet(eklenti, dosya, oge, eski, yeni, not_=""):
    if str(eski) != str(yeni):
        YUTAK_DEGISIKLIK.append((eklenti, dosya, oge, eski, yeni, not_))


def _iceri_yaz(d, yol, deger):
    for k in yol[:-1]:
        d = d.setdefault(k, {})
    d[yol[-1]] = deger


def canli_anahtar_denetle(canli, degisiklik, ad):
    """degisiklik'teki her yaprak anahtar canlıda var olmalı ve bir bölümü düz değerle ezmemeli."""
    for yol, _ in _yapraklar(degisiklik):
        d = canli
        for k in yol:
            if not isinstance(d, dict) or k not in d:
                raise SystemExit(f"HATA: {ad}: temel (düzeltme/canlı) dosyada olmayan anahtar yazılmak istendi: "
                                 f"{'.'.join(map(str, yol))}")
            d = d[k]
        if isinstance(d, dict) and d:
            raise SystemExit(f"HATA: {ad}: {'.'.join(map(str, yol))} bölümü düz değerle eziliyor.")


def canli_turet(goreli, degisiklik, eklenti, aciklama, notlar=None):
    """Canlı dosyadan türetir: yalnızca değeri değişen yapraklar yorumlu_yama ile yazılır.
    notlar: {yol_str: not} → değişiklik tablosuna."""
    metin = canli_oku(goreli)
    canli = yaml.safe_load(metin) or {}
    canli_anahtar_denetle(canli, degisiklik, goreli)
    degisen = {}
    for yol, deger in _yapraklar(degisiklik):
        d = canli
        for k in yol:
            d = d[k]
        if d != deger or type(d) is not type(deger):
            _iceri_yaz(degisen, yol, deger)
            oge = ".".join(map(str, yol))
            yutak_kaydet(eklenti, goreli, oge, d, deger, (notlar or {}).get(oge, ""))
    yeni = yorumlu_yama(metin, degisen, goreli) if degisen else metin
    yaz(f"plugins/{goreli}", yeni, f"# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; {aciklama}\n")
    return degisen


# ── Essentials: command-costs ve ev sınırları (YAMA) ──────────
def essentials_yama_uret():
    """Essentials/config.YAMA.yml. Essentials config.yml canlıda sık düzenlenir ve 1 000+ satırdır;
    tam kopya yerine yalnızca eklenecek/değişecek anahtarlar yazılır. command-costs grup bazlı
    değildir → referans çağ. Canlı sethome-multiple kayıtları (default, rütbeler) korunur."""
    canli = yaml.safe_load(canli_oku("Essentials/config.yml"))
    for k in ("sethome-multiple", "command-costs"):
        if k not in canli:
            raise SystemExit(f"HATA: Canlı Essentials/config.yml içinde '{k}' yok.")
    ko = YK["essentials"]["komut_oran"]
    bilinmeyen = set(ko) - ESS_KOMUTLAR
    if bilinmeyen:
        raise SystemExit(f"HATA: Essentials command-costs bilinmeyen komut: {sorted(bilinmeyen)}")
    eski_ev = canli["sethome-multiple"] or {}
    eski_cc = canli["command-costs"] or {}
    ev_vars, min_para = KR["S40_ev_varsayilan"], KR["S44_essentials_min_para"]
    if min_para is not None and "min-money" not in canli:
        raise SystemExit("HATA: Canlı Essentials/config.yml içinde 'min-money' yok (S44).")
    if ev_vars is not None and "default" not in eski_ev:
        raise SystemExit("HATA: Canlı Essentials sethome-multiple içinde 'default' yok (S40).")
    cc = {k: yuvarla_odul(yutak(o)) for k, o in ko.items()}
    YUTAK_DURUM["essentials"] = cc
    for n, a in EV_SINIRI.items():
        yutak_kaydet("Essentials", "Essentials/config.yml (YAMA)", f"sethome-multiple.cag{n}", eski_ev.get(f"cag{n}", "—"), a,
                     "ekle (izin: essentials.sethome.multiple.cag" + str(n) + ")")
    for k, v in cc.items():
        yutak_kaydet("Essentials", "Essentials/config.yml (YAMA)", f"command-costs.{k}", eski_cc.get(k, "—"), v,
                     f"{ko[k]} × W({ER})")
    w = round(ucret(ER))
    s = baslik("ESSENTIALS config.yml YAMASI", "Ev sınırları ve komut bedelleri (para yutakları).")
    if ev_vars is not None:
        yutak_kaydet("Essentials", "Essentials/config.yml (YAMA)", "sethome-multiple.default", eski_ev.get("default"),
                     ev_vars, "S40 (a): değiştir; kararlar.S40_ev_varsayilan")
    if min_para is not None:
        yutak_kaydet("Essentials", "Essentials/config.yml (YAMA)", "min-money", canli["min-money"], min_para,
                     "S44: değiştir; borçlanma (essentials.eco.loan) kapanır")
    korunan = {k: v for k, v in eski_ev.items() if not (k == "default" and ev_vars is not None)}
    s += ("#  Canlı config.yml'deki AYNI bölümlere ekleyin; diğer kayıtlar olduğu gibi kalır.\n"
          f"#  Canlı sethome-multiple: {', '.join(f'{k}: {v}' for k, v in eski_ev.items())} "
          f"({', '.join(korunan)} korunur).\n")
    if ev_vars is not None:
        s += (f"#  S40: default: {eski_ev.get('default')} → {ev_vars} (DEĞİŞTİRİN). essentials.sethome.multiple izni olan\n"
              f"#  herkes için taban budur; Çakıl sınırı ({EV_SINIRI[1]}) ancak böyle etkili olur. Mevcut fazla ev\n"
              "#  silinmez, yalnızca yenisi kurulamaz. Geri almak: kararlar.S40_ev_varsayilan: null.\n"
              "sethome-multiple:\n" + f"  default: {ev_vars}\n")
    else:
        s += (f"#  DİKKAT: default: {eski_ev.get('default')} — essentials.sethome.multiple izni olan herkes için\n"
              f"#  taban; Çakıl sınırı ({EV_SINIRI[1]}) bundan küçükse etkisizdir (SORUNLAR S40).\n"
              "sethome-multiple:\n")
    s += "".join(f"  cag{n}: {a}\n" for n, a in EV_SINIRI.items())
    s += (f"\n# Komut bedelleri: oran × W({ER}) = oran × {w} ⛃ (denge.yml → yutaklar.essentials.komut_oran).\n"
          "# Essentials command-costs grup bazlı değildir; tek fiyat referans çağa göre ayarlandı.\n"
          "# Muafiyet: essentials.nocommandcost.<komut>. Canlıda command-costs boş.\n"
          "command-costs:\n" + "".join(f"  {k}: {v}\n" for k, v in cc.items()))
    if min_para is not None:
        s += (f"\n# S44: min-money: {canli['min-money']} → {min_para} (DEĞİŞTİRİN). essentials.eco.loan izni olan oyuncu\n"
              "# eksi bakiyeye inerek para basabiliyordu; 0 borçlanmayı tümüyle kapatır. Geri almak:\n"
              "# kararlar.S44_essentials_min_para: null (canlı değer kalır).\n"
              f"min-money: {min_para}\n")
    yaz("plugins/Essentials/config.YAMA.yml", s)


# ── PlayerAuctions (mezat) ────────────────────────────────────
def mezat_uret():
    v, m = YK["devir_vergisi_yuzde"], YK["mezat"]
    asgari = yuvarla_odul(yutak(m["ilan_ucreti_asgari_oran"]))
    YUTAK_DURUM["mezat"] = dict(vergi=v, ilan=m["ilan_ucreti_yuzde"], asgari=asgari)
    canli_turet("PlayerAuctions/config.yml", {"settings": {
        "auction": {"percentage-cut": v,
                    "economy": {"sell-price": m["ilan_ucreti_yuzde"], "sell-price-rate": True,
                                "min-sell-price-rate": asgari}},
        "bidding": {"percentage-cut": v}}},
        "PlayerAuctions", "yalnızca satış/teklif kesintisi ve ilan ücreti değişti (denge.yml → yutaklar.mezat).",
        {"settings.auction.percentage-cut": "satış vergisi %; percentage-cut-holder boş → para yakılır",
         "settings.bidding.percentage-cut": "teklifli satış vergisi %",
         "settings.auction.economy.sell-price": "ilan ücreti (sell-price-rate ile fiyatın %'si)",
         "settings.auction.economy.min-sell-price-rate": f"asgari ilan ücreti = {m['ilan_ucreti_asgari_oran']} × W({ER})"})


# ── AxTrade (takas) ───────────────────────────────────────────
def takas_uret():
    canli_turet("AxTrade/currencies.yml", {"currencies": {"Vault": {"tax": YK["devir_vergisi_yuzde"]}}},
                "AxTrade", "yalnızca para takası vergisi değişti (denge.yml → yutaklar.devir_vergisi_yuzde).",
                {"currencies.Vault.tax": "takas edilen paradan %; TaxUtils alıcıya kalanı verir, fark yakılır"})


# ── NotBounties (ödül koyma) ──────────────────────────────────
def odul_koyma_uret():
    canli_turet("NotBounties/settings/money.yml", {"bounty-tax": YK["devir_vergisi_yuzde"] / 100},
                "NotBounties", "yalnızca ödül koyma vergisi değişti (denge.yml → yutaklar.devir_vergisi_yuzde).",
                {"bounty-tax": "ondalık; 100'lük ödül 105'e konur, fark yakılır"})
    canli_turet("NotBounties/config.yml",
                {"bounty-whitelist": {"cost": yuvarla_odul(yutak(YK["odul_koyma"]["beyaz_liste_oran"]))}},
                "NotBounties", "yalnızca ödül beyaz listesi ücreti değişti (denge.yml → yutaklar.odul_koyma).",
                {"bounty-whitelist.cost": f"{YK['odul_koyma']['beyaz_liste_oran']} × W({ER}); izin cag-2 (S37)"})


# ── PlayerWarps ───────────────────────────────────────────────
def warp_uret():
    w = YK["warp"]
    olustur = yuvarla_odul(yutak(w["olusturma_oran"]))
    YUTAK_DURUM["warp"] = olustur
    canli_turet("PlayerWarps/config.yml", {"config": {
        "free-warps": 0, "warp-pricing": "FIXED", "warp-fixed-price": olustur,
        "rename-warp-fee": yuvarla_odul(yutak(w["ad_degistirme_oran"])),
        "relocate-warp-fee": yuvarla_odul(yutak(w["tasima_oran"])),
        "feature-warp-fee": yuvarla_odul(yutak(w["one_cikarma_oran"])),
        "max-warp-admission": yuvarla_odul(yutak(w["giris_ucreti_tavan_oran"]))}},
        "PlayerWarps", "yalnızca warp ücretleri değişti (denge.yml → yutaklar.warp).",
        {"config.warp-pricing": "PlayerWarps 5.0.0'da CUSTOM her zaman 0 döndürür → FIXED",
         "config.warp-fixed-price": f"{w['olusturma_oran']} × W({ER})",
         "config.max-warp-admission": "giriş ücreti ziyaretçiden sahibe vergisiz aktarılır → düşük tavan"})


# ── BetterRTP: economy.yml (varsayılan) + PermissionGroup yaması (çağ başına) ──
def rtp_uret():
    oran = YK["rtp"]["dunya_oran"]
    canli = yaml.safe_load(canli_oku("BetterRTP/economy.yml"))
    liste = []
    for d in canli["CustomWorlds"]["Prices"]:
        (dunya, _), = d.items()
        if dunya not in oran:
            raise SystemExit(f"HATA: BetterRTP economy.yml dünyası denge.yml'de yok: {dunya}")
        liste.append({dunya: yuvarla_odul(yutak(oran[dunya]))})
    canli_turet("BetterRTP/economy.yml", {"Economy": {"Price": yuvarla_odul(yutak(oran[DN["hayatta_kalma"]]))},
                                          "CustomWorlds": {"Prices": liste}},
                "BetterRTP", f"varsayılan fiyatlar W({ER}) cinsinden (grup izni olmayanlar için); çağ "
                             "fiyatları config.YAMA.yml'de.",
                {"CustomWorlds.Prices": "dünya başına oran × W(ref)"})
    cfg = yaml.safe_load(canli_oku("BetterRTP/config.yml"))
    pg = cfg.get("PermissionGroup") or {}
    if not isinstance(pg.get("Groups"), list):
        raise SystemExit("HATA: Canlı BetterRTP/config.yml içinde PermissionGroup.Groups listesi yok.")
    mevcut = [next(iter(g)) for g in pg["Groups"]]
    gruplar, fiyat = [], {}
    for e in range(1, 7):
        fiyat[e] = {d: yuvarla_odul(yutak(o, e)) for d, o in oran.items()}
        # Liste öğesi = {dünya: ayarlar}; Priority ve Price dünya ayarının içindedir (WorldPermissionGroup).
        gruplar.append({f"cag{e}": [{d: {"Priority": e, "Price": p}} for d, p in fiyat[e].items()]})
        for d, p in fiyat[e].items():
            yutak_kaydet("BetterRTP", "BetterRTP/config.yml (YAMA)", f"PermissionGroup.Groups.cag{e}.{d}.Price", "—", p,
                         f"{oran[d]} × W({e}); izin betterrtp.group.cag{e}")
    YUTAK_DURUM["rtp"] = fiyat
    # S43: rütbe grupları (canlı) Priority + Price alır; Cooldown vb. canlı ayarları korunur. Yalnızca canlıda olan
    # dünya girdileri değişir ve yalnızca denge.yml'de oranı olan dünyalar fiyatlanır.
    rutbe = KR["S43_rtp_rutbe_oncelik"] or {}
    rutbe_e = KR["S43_rtp_rutbe_fiyat_cagi"]
    rutbe_gruplari, atlanan_dunya = [], []
    canli_grup = {next(iter(g)): g[next(iter(g))] for g in pg["Groups"]}
    for ad_, onc in rutbe.items():
        if ad_ not in canli_grup:
            raise SystemExit(f"HATA: BetterRTP rütbe grubu canlıda yok: {ad_} (kararlar.S43_rtp_rutbe_oncelik)")
        if onc <= max(fiyat):
            raise SystemExit(f"HATA: BetterRTP {ad_} Priority {onc} çağ gruplarından (1–{max(fiyat)}) büyük olmalı.")
        dunyalar = []
        for girdi in canli_grup[ad_]:
            (dunya, ayar), = girdi.items()
            ayar = dict(ayar or {})
            if dunya in oran:
                ayar["Priority"], ayar["Price"] = onc, fiyat[rutbe_e][dunya]
                yutak_kaydet("BetterRTP", "BetterRTP/config.yml (YAMA)", f"PermissionGroup.Groups.{ad_}.{dunya}",
                             "—", f"Priority {onc}, Price {ayar['Price']}",
                             f"S43: rütbe grubu; fiyat W({rutbe_e}), bekleme süresi canlıdan")
            else:
                atlanan_dunya.append(f"{ad_}.{dunya}")
            dunyalar.append({dunya: ayar})
        rutbe_gruplari.append({ad_: dunyalar})
    s = baslik("BetterRTP config.yml YAMASI", "Çağ başına rastgele ışınlanma fiyatı (PermissionGroup).")
    s += (f"#  Aşağıdaki 6 grubu canlı config.yml → PermissionGroup.Groups listesinin SONUNA ekleyin.\n"
          f"#  Canlıdaki gruplar ({', '.join(mevcut)}) {'S43 dışında ' if rutbe_gruplari else ''}korunur. BetterRTP, oyuncunun izni olan gruplardan\n"
          f"#  (dünya başına) Priority değeri en yüksek olanı seçer (HelperRTP); cag-N, cag-1..N izinlerini miras aldığı için\n"
          f"#  kendi çağının grubu seçilir. İzinler: kurulum/luckperms_komutlari.txt\n"
          f"#  Anahtarlar (Priority, Price) BetterRTP 3.6.13 WorldPermissionGroup'tan doğrulandı.\n")
    if rutbe_gruplari:
        s += (f"#  S43: canlıdaki rütbe gruplarını ({', '.join(rutbe)}) aşağıdaki RÜTBE bölümündeki hâlleriyle DEĞİŞTİRİN:\n"
              f"#  Priority çağ gruplarından büyük olduğu için rütbeli oyuncuda rütbe grubu seçilir ve bekleme süresi\n"
              f"#  (Cooldown, canlıdan) korunur. Grup oyuncunun çağını bilemez: fiyat referans çağın (W({rutbe_e})) fiyatıdır\n"
              f"#  (economy.yml varsayılanıyla aynı). Geri almak: kararlar.S43_rtp_rutbe_oncelik: {{}}.\n"
              + (f"#  Fiyatı olmayan canlı dünya girdileri olduğu gibi kaldı: {', '.join(atlanan_dunya)}.\n" if atlanan_dunya else ""))
    else:
        s += ("#  DİKKAT: rütbe grubu (guardian/champion) olan oyuncuda da cag grubu seçilir ve rütbenin bekleme süresi\n"
              "#  (Cooldown) uygulanmaz (S43; kararlar.S43_rtp_rutbe_oncelik ile rütbe gruplarına Priority verilir).\n")
    if rutbe_gruplari:
        s += (f"#  Liste sırası: önce 6 çağ grubu (sona EKLEYİN), sonra {len(rutbe_gruplari)} rütbe grubu (canlıdakinin YERİNE).\n")
    s += yaml.dump({"PermissionGroup": {"Groups": gruplar + rutbe_gruplari}}, Dumper=Yaz, allow_unicode=True,
                   sort_keys=False, width=200)
    yaz("plugins/BetterRTP/config.YAMA.yml", s)


# ── UltimateClaims: güç hücresi bakımı ────────────────────────
def claim_uret():
    c = YK["claim"]
    dakika = yutak(c["chunk_haftalik_oran"]) / (7 * 24 * 60)    # chunk başına dakikalık ücret
    dakika = float(f"{dakika:.4f}")
    YUTAK_DURUM["claim_dakika"] = dakika
    canli = yaml.safe_load(canli_oku("UltimateClaims/config.yml"))
    degisiklik = {"Main": {"PowerCell Economy Value": dakika, "Cost Equation": c["maliyet_denklemi"]}}
    if canli["Main"]["Max Chunks"] != c["chunk_siniri"][1]:
        degisiklik["Main"]["Max Chunks"] = c["chunk_siniri"][1]
    canli_turet("UltimateClaims/config.yml", degisiklik, "UltimateClaims",
                "yalnızca güç hücresi para değeri ve maliyet denklemi değişti (denge.yml → yutaklar.claim).",
                {"Main.PowerCell Economy Value": f"chunk başına dakikalık ücret = {c['chunk_haftalik_oran']} × W({ER}) / 10 080",
                 "Main.Cost Equation": "DEFAULT: dakikalık ücret × claim chunk sayısı"})
    items = yaml.safe_load(canli_oku("UltimateClaims/items.yml"))["items"]
    yeni = {}
    for k, it in items.items():
        if it.get("type") != "vanilla":
            continue
        yeni[k] = {"value": max(1, int(esya_degeri(it["item"]) / dakika + 0.5))}
    canli_turet("UltimateClaims/items.yml", {"items": yeni}, "UltimateClaims",
                "yakıt eşyalarının dakika değeri = S0(eşya) / dakikalık chunk ücreti.",
                {f"items.{k}.value": f"{items[k]['item']}: S0 {esya_degeri(items[k]['item']):.2f} ⛃ / {dakika}"
                 for k in yeni})


# ── Kozmetikler (DeluxeMenus satın alma menüleri) ─────────────
DM_AL = re.compile(r"(eco take %player_name% )(\d+)")
DM_KOSUL = re.compile(r"(%vault_eco_balance% >= )(\d+)")


def yuvarla_kozmetik(x):
    adim = 5 if x < 1000 else 10 if x < 10000 else 100
    return max(adim, int(x / adim + 0.5) * adim)


def kozmetik_uret():
    """Kozmetik menülerinde eco take, bakiye koşulu ve lore fiyatı aynı eşlemeyle değişir.
    Kategori ortalaması (satın alma başına) = saat × W(kozmetik.cag); kategori içi oranlar korunur."""
    kz = YK["kozmetik"]
    kok = os.path.join(SUNUCU_PLUGINS, "DeluxeMenus", "gui_menus")
    dosyalar = {}
    for klasor in sorted(os.listdir(kok)):
        yol = os.path.join(kok, klasor)
        if not os.path.isdir(yol):
            continue
        for ad in sorted(os.listdir(yol)):
            if not ad.endswith(".yml"):
                continue
            goreli = f"DeluxeMenus/gui_menus/{klasor}/{ad}"
            metin = canli_oku(goreli)
            if DM_AL.search(metin):
                dosyalar[goreli] = (re.sub(r"_\d+$", "", ad[:-4]), metin)
    kategoriler = {}
    for goreli, (kat, metin) in dosyalar.items():
        kategoriler.setdefault(kat, []).extend(int(m.group(2)) for m in DM_AL.finditer(metin))
    islevsel = sorted(set(kategoriler) - set(kz["saat"]))
    YUTAK_DURUM["kozmetik_islevsel"] = islevsel
    ozet = {}
    for goreli, (kat, metin) in dosyalar.items():
        if kat not in kz["saat"]:
            continue                                   # işlevsel (çanta, yem): dokunulmaz
        eski_ort = sum(kategoriler[kat]) / len(kategoriler[kat])
        f = kz["saat"][kat] * ucret(kz["cag"]) / eski_ort
        o = ozet.setdefault(kat, dict(eski=0, yeni=0, f=f, dosya=0))
        if abs(f - 1) < kz["tolerans"]:
            # Çapada: canlı fiyatlar korunur; önceki bir çalışmadan kalan çıktı varsa silinir.
            tam = os.path.join(PLG, goreli)
            if os.path.exists(tam):
                os.remove(tam)
            toplam = sum(int(m.group(2)) for m in DM_AL.finditer(metin))
            o["eski"] += toplam
            o["yeni"] += toplam
            continue
        o["dosya"] += 1
        eslem = {}

        def es(n):
            if n not in eslem:
                eslem[n] = yuvarla_kozmetik(n * f)
            return eslem[n]
        for m in DM_AL.finditer(metin):
            es(int(m.group(2)))
        alinan = set(eslem)

        def donustur(s):
            s = DM_AL.sub(lambda m: m.group(1) + str(eslem[int(m.group(2))]), s)

            def kosul(m):
                n = int(m.group(2))
                if n not in eslem:
                    raise SystemExit(f"HATA: {goreli}: bakiye koşulunda eşlemesiz miktar {n}")
                return m.group(1) + str(eslem[n])
            s = DM_KOSUL.sub(kosul, s)

            def lore(m):
                n = int(m.group(2).replace(".", ""))
                if n not in eslem:
                    raise SystemExit(f"HATA: {goreli}: lore'da eşlemesiz ⛃ miktarı {m.group(2)}")
                return m.group(1) + nokta(eslem[n]) + m.group(3)
            return DM_LORE.sub(lore, s)
        yeni = "\n".join(donustur(s) for s in metin.split("\n"))
        if set(eslem) != alinan:
            raise SystemExit(f"HATA: {goreli}: satın alma komutu olmayan fiyat bulundu.")
        _yaml_esit(metin, yeni, donustur, goreli)
        yaz(f"plugins/{goreli}", yeni, f"# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca kozmetik "
                                       f"fiyatları değişti (kategori {kat}: ortalama {kz['saat'][kat]} × "
                                       f"W({kz['cag']}), denge.yml → yutaklar.kozmetik).\n")
        for e_, y_ in sorted(eslem.items()):
            yutak_kaydet("DeluxeMenus", goreli, "eco take / bakiye koşulu / lore", e_, y_, f"kategori {kat}")
        for m in DM_AL.finditer(metin):
            o["eski"] += int(m.group(2))
            o["yeni"] += eslem[int(m.group(2))]
    YUTAK_DURUM["kozmetik"] = ozet
    with open(os.path.join(VERI, "kozmetik_fiyatlari.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["Kategori", "Hedef ortalama (saat × W)", "Ölçek f", "Durum", "Katalog toplamı eski ⛃",
                     "Katalog toplamı yeni ⛃"])
        for kat, o in sorted(ozet.items()):
            wr.writerow([kat, f"{kz['saat'][kat]} × W({kz['cag']})", round(o["f"], 4),
                         "çapada (korundu)" if o["dosya"] == 0 else "yeniden ölçeklendi", o["eski"], o["yeni"]])
        for kat in islevsel:
            wr.writerow([kat, "işlevsel (kozmetik değil)", "", "dokunulmadı", sum(kategoriler[kat]),
                         sum(kategoriler[kat])])


# ── Bütçe: çağ başına saatlik yutak / kaynak ─────────────────
# ── Kararlar (S39, S57): kozmetik zırh bonusu ve eklenti dil dosyalarındaki kilit metni ──
def kozmetik_zirh_uret():
    """S39: UltraCosmetics Attribute-Bonus.<kategori>.GENERIC_ARMOR → kararlar.S39_kozmetik_zirh.
    'Attribute-Bonus: {}' yazılamaz: UltraCosmetics 3.16 her açılışta jar'daki config.yml'yi getKeys(true) ile gezip
    CustomConfiguration.addDefault ile (contains değilse set) eksik yolları geri yazar; boş bölümde EMOTES/HATS
    GENERIC_ARMOR 2 geri gelir. Var olan anahtara 0 yazmak bonusu kaldırır (ArmorCosmetic.loadAttributes 0 ekler)."""
    zirh = KR["S39_kozmetik_zirh"] or {}
    canli_turet("UltraCosmetics/config.yml",
                {"Attribute-Bonus": {kat: {"GENERIC_ARMOR": v} for kat, v in zirh.items()}},
                "UltraCosmetics", "yalnızca kozmetik zırh bonusu değişti (kararlar.S39_kozmetik_zirh, S39).",
                {f"Attribute-Bonus.{kat}.GENERIC_ARMOR": "S39: para ile güç kaldırıldı (§1 ilke 3)" for kat in zirh})


# PlayerAuctions 1.34.2 (jar com.olziedev.playerauctions.b.d): izin reddinde önce "lang.no-permission.<izin>" okunur,
# yoksa "lang.errors.no-permission". Bu bölüm eklentinin belgelediği isteğe bağlı bölümdür (en_US.yml yorumu) ve
# canlıda yoktur: canlıda olmayan anahtar yazma yasağının tek istisnası (yalnızca bu yol, yalnızca bu izinler).
PA_IZIN_METNI = {"pa.purchase": "Mezattan satın almak", "pa.bid": "Mezatta teklif vermek"}


def _pa_renk(metin):
    """&#RRGGBB → PlayerAuctions biçimi {#RRGGBB} (dil dosyasındaki diğer satırlarla aynı)."""
    return re.sub(r"&#([0-9A-Fa-f]{6})", r"{#\1}", metin)


def dil_kilit_uret():
    """S57 (b): ticaret kilidinin alt komutları (pa.purchase, pa.bid, notbounties.set/whitelist) için eklentinin kendi
    izin metni Bakır Çağı'na yönlendirir. kararlar.S57_dil_kilit_mesaji false ise canlı metin aynen kalır."""
    tk = YK["ticaret_kilidi"]
    n, acik = tk["cag"], KR["S57_dil_kilit_mesaji"]
    kilit = f"&8({SB.K['kilit']}{SB.DURUM_SEMBOL['kilit']}&8)"
    # NotBounties 1.22.37: Commands yalnızca genel "no-permission" anahtarını kullanır (izne özel metin yok).
    goreli = "NotBounties/language.yml"
    nb = yaml.safe_load(canli_oku(goreli)) or {}
    if not isinstance(nb.get("no-permission"), str):
        raise SystemExit(f"HATA: {goreli}: no-permission canlıda yok.")
    if not {"notbounties.set", "notbounties.whitelist"} <= set(tk["izinler"]):
        raise SystemExit("HATA: S57: notbounties.set/whitelist ticaret kilidinde değil; NotBounties metni yanlış olur.")
    # Metinden önceki kısım (renk kodları ve kaynak paketi simgesi, ör. U+E00F) korunur: ilk harfe kadar.
    t = nb["no-permission"]
    onek = t[:next(k for k, ch in enumerate(t) if ch.isalpha() and (k == 0 or t[k - 1] != "&"))]
    nb_metin = (f"{onek}Yetkiniz yok; kelle ödülü koymak {_cag_adi(n)} &file açılır. {kilit}"
                if acik else nb["no-permission"])
    _sohbet_siniri_denetle(nb.get("prefix", "") + nb_metin, "NotBounties no-permission")
    canli_turet(goreli, {"no-permission": nb_metin}, "NotBounties",
                "yalnızca izin reddi metni değişti (kararlar.S57_dil_kilit_mesaji, S57).",
                {"no-permission": "S57 (b): genel izin metni; kelle ödülü Bakır Çağı'nda açılır"})
    # PlayerAuctions: izne özel metin (yeni bölüm, yalnızca PA_IZIN_METNI)
    goreli = "PlayerAuctions/lang/tr_TR.yml"
    metin = canli_oku(goreli)
    pa = yaml.safe_load(metin) or {}
    lang = pa.get("lang")
    if not isinstance(lang, dict) or not isinstance((lang.get("errors") or {}).get("no-permission"), str):
        raise SystemExit(f"HATA: {goreli}: lang.errors.no-permission canlıda yok.")
    if "no-permission" in lang:
        raise SystemExit(f"HATA: {goreli}: lang.no-permission canlıda zaten var; üretici üzerine yazmaz (elle bakın).")
    if not set(PA_IZIN_METNI) <= set(tk["izinler"]):
        raise SystemExit("HATA: S57: pa.purchase/pa.bid ticaret kilidinde değil; PlayerAuctions metni yanlış olur.")
    bas = re.match(r"^(%prefix%)?", lang["errors"]["no-permission"]).group(1) or ""
    degisiklik = {}
    if acik:
        ic = {}
        for izin, ifade in PA_IZIN_METNI.items():
            m = f"{bas}&f{ifade}, {_cag_adi(n)} &file açılır. {kilit}"
            _sohbet_siniri_denetle(m.replace("%prefix%", lang.get("prefix", "")), f"PlayerAuctions {izin}")
            m = _pa_renk(m)
            a, b = izin.split(".", 1)
            ic.setdefault(a, {})[b] = m
            yutak_kaydet("PlayerAuctions", goreli, f"lang.no-permission.{izin}", "—", m, "S57 (b): yeni (jar: izne özel metin)")
        degisiklik = {"lang": {"no-permission": ic}}
    yeni = yorumlu_yama(metin, degisiklik, goreli) if degisiklik else metin
    yaz(f"plugins/{goreli}", yeni, "# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca lang.no-permission "
                                   "(pa.purchase, pa.bid) eklendi (kararlar.S57_dil_kilit_mesaji, S57).\n")


# ── S27: zindan bossları (MythicMobs mobs/bosses.yml) ──────────
_BOSS_RUH = re.compile(r'(cmd\{cmd="souls give <trigger\.name> )(\d+)("\})')


def boss_ruh_uret():
    """S27: boss Ruh ödülü kararlar.S27_boss_ruh (son vuruşa, <trigger.name>). Temel canli_yol ile okunur; her bossta
    tam olarak bir 'souls give' komutu olmalı, yalnızca sayısı değişir; sonuç YAML olarak doğrulanır."""
    goreli = "MythicMobs/mobs/bosses.yml"
    metin = canli_oku(goreli)
    canli = yaml.safe_load(metin) or {}
    hedef = KR["S27_boss_ruh"]
    bilinmeyen = set(hedef) - set(canli)
    if bilinmeyen:
        raise SystemExit(f"HATA: {goreli}: boss canlıda yok: {sorted(bilinmeyen)}")
    bloklar = re.split(r"^(?=\S)", metin, flags=re.M)
    beklenen = yaml.safe_load(metin)
    for i, blok in enumerate(bloklar):
        m = re.match(r"([A-Za-z0-9_]+):", blok)
        if not m or m.group(1) not in hedef:
            continue
        ad_ = m.group(1)
        bul = _BOSS_RUH.findall(blok)
        if len(bul) != 1:
            raise SystemExit(f"HATA: {goreli}: {ad_} içinde tek 'souls give <trigger.name> N' yok ({len(bul)}).")
        eski = int(bul[0][1])
        bloklar[i] = _BOSS_RUH.sub(lambda x: f"{x.group(1)}{hedef[ad_]}{x.group(3)}", blok)
        if eski != hedef[ad_]:
            degisiklik_kaydet("MythicMobs", goreli, f"{ad_}.Drops (souls)", eski, hedef[ad_], "S27: son vuruşa")
        beklenen[ad_]["Drops"] = [d.replace(f"souls give <trigger.name> {eski}\"",
                                            f"souls give <trigger.name> {hedef[ad_]}\"") for d in beklenen[ad_]["Drops"]]
    yeni = "".join(bloklar)
    if yaml.safe_load(yeni) != beklenen:
        raise SystemExit(f"HATA: {goreli}: boss Ruh yaması doğrulanamadı.")
    yaz(f"plugins/{goreli}", yeni, "# HARD SURVIVAL ◆ generator.py: canlıdan türetildi; yalnızca boss Ruh ödülü "
                                   "(kararlar.S27_boss_ruh, S27) değişti.\n")
    ODUL_DURUM["boss"] = dict(hedef)


def yutak_butcesi():
    """Tasarım §13. Kaynak S(e) = W(e) × (1 + ödül payı). Yutak = çağ bedeli + yinelenen giderler.
    Çağda geçen süre T(e) = (sure(e+1) − sure(e)) × zaman_carpani; bedel ve giderler bu sürede
    kazanılandan büyükse bedel bağlayıcıdır: süre uzar, oran 1 olur. Kadim: mühür, kadim_sure_sa'da bir.
    Ömür boyu oran (Σ yutak / Σ kaynak) oran_alt–oran_ust dışındaysa üretim durur."""
    b, kul = YK["butce"], YK["butce"]["kullanim_saatlik"]
    gs = OD["butce"]["medyan_gunluk_saat"]
    pay = ODUL_DURUM["butce"]["pay"]
    cc = YUTAK_DURUM["essentials"]
    mz = YUTAK_DURUM["mezat"]
    liste = CG["liste"]
    sure = {c["sira"]: c["sure"] for c in liste}
    bedel = {c["sira"]: c["maliyet"] for c in CAGLAR}
    muhur = MUHURLER[0][1]
    satirlar, top_k, top_y = [], 0.0, 0.0
    for e in range(1, 7):
        w = ucret(e)
        S = w * (1 + pay[e])
        Y = {
            "Ulaşım (Essentials /home /tpa /back /warp /pay)":
                sum(kul[k] * cc[k] for k in ("home", "tpa", "back", "warp"))
                + (0 if KR["S38_pay_kaldir"] else kul["pay"] * cc["pay"]),     # S38 (b): /pay oyuncuda yok
            "Tamir (/repair)": kul["repair"] * cc["repair"],
            "Rastgele ışınlanma (BetterRTP)": kul["rtp"] * YUTAK_DURUM["rtp"][e][DN["hayatta_kalma"]],
            "Claim bakımı (UltimateClaims, çevrimdışı dahil)":
                b["claim_sahip_orani"] * b["claim_chunk"][e] * YUTAK_DURUM["claim_dakika"] * 60 * 24 / gs,
            "Devir vergisi (mezat %vergi+ilan, takas)":
                S * (b["mezat_ciro_payi"] * (mz["vergi"] + mz["ilan"]) + b["takas_ciro_payi"] * mz["vergi"]) / 100,
            "Dükkân alışı (UltimateShop)": S * b["dukkan_alis_payi"],
            "Kozmetik (saf yutak)": S * b["kozmetik_payi"][e],
            "Meslek vergisi (Jobs %8)": w * MS["gelir_payi"] * MS["vergi_yuzde"] / 100,
        }
        bakiye = bedel[e + 1] / 2 if e < 6 else muhur / 2       # çağ bedeli biriktirilirken ortalama bakiye
        Y["Ölüm cezası (%3, tavan)"] = (b["olum_saatlik"] * min(bakiye * OL["yuzde"] / 100, OL["tavan"])
                                        if bakiye >= OL["muafiyet_alti"] else 0.0)
        y = sum(Y.values())
        if e < 6:
            c, T = bedel[e + 1], (sure[e + 1] - sure[e]) * b["zaman_carpani"]
            bagli = (y * T + c) > S * T
            if bagli:
                T = c / (S - y)
            ad_c = f"Çağ bedeli C({e + 1})"
        else:
            c, T, bagli, ad_c = muhur, b["kadim_sure_sa"], False, "Kadim Mühür I"
        r = (y * T + c) / (S * T)
        top_k += S * T
        top_y += y * T + c
        satirlar.append(dict(e=e, w=w, S=S, Y=Y, y=y, c=c, ad_c=ad_c, T=T, bagli=bagli, r=r))
    omur = top_y / top_k
    YUTAK_DURUM["butce"] = dict(satirlar=satirlar, omur=omur)
    with open(os.path.join(VERI, "yutak_butcesi.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["Çağ", "W(e) ⛃/sa", "Kaynak S ⛃/sa (W + ödül)", "Ödül payı"]
                    + list(satirlar[0]["Y"]) + ["Yinelenen yutak ⛃/sa", "Yinelenen / S", "Bedel kalemi",
                                                "Bedel ⛃", "Çağda süre (sa)", "Bedel bağlayıcı", "Yutak / kaynak"])
        for s in satirlar:
            wr.writerow([s["e"], round(s["w"]), round(s["S"]), round(pay[s["e"]], 4)]
                        + [round(v, 1) for v in s["Y"].values()]
                        + [round(s["y"], 1), round(s["y"] / s["S"], 4), s["ad_c"], s["c"], round(s["T"], 1),
                           "evet" if s["bagli"] else "hayır", round(s["r"], 3)])
        wr.writerow(["Ömür boyu", "", round(top_k), "", *[""] * len(satirlar[0]["Y"]), "", "", "", "", "", "",
                     round(omur, 3)])
    with open(os.path.join(VERI, "yutak_degisiklikleri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f, delimiter=";")
        wr.writerow(["Eklenti", "Dosya", "Öğe", "Eski", "Yeni", "Not"])
        wr.writerows(YUTAK_DEGISIKLIK)
    if not b["oran_alt"] <= omur <= b["oran_ust"]:
        raise SystemExit(f"HATA: Ömür boyu yutak/kaynak {omur:.3f}, hedef {b['oran_alt']}–{b['oran_ust']} "
                         f"(denge.yml → yutaklar oranlarını ayarlayın).")


def yutaklar_uret():
    essentials_yama_uret()
    mezat_uret()
    takas_uret()
    odul_koyma_uret()
    warp_uret()
    rtp_uret()
    claim_uret()
    kozmetik_uret()
    kozmetik_zirh_uret()
    dil_kilit_uret()
    yutak_butcesi()


# ══════════════════════════════════════════════════════════════
# 5) VERİ TABLOLARI
# ══════════════════════════════════════════════════════════════
def tablolar():
    os.makedirs(VERI, exist_ok=True)
    with open(os.path.join(VERI, "esya_fiyatlari.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Eşya", "Material", "Kategori", "Emek(sn)", "Yarı ömür", "Değer V",
                    "Satış S0", "Satış taban", "Alış B0", "Alış tavan", "Alım çağı"])
        for e in ESYALAR:
            w.writerow([e["ad"], e["mat"], e["kat"], e["T"], e["H"], e["V"],
                        e["S0"] if e["sat"] else "-", e["taban"] if e["sat"] else "-",
                        e["B0"] if e["al"] else "-", e["Bmax"] if e["al"] else "-", e["al"] or "-"])
    with open(os.path.join(VERI, "caglar.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Çağ", "Ad", "Hedef ⛃/saat", "Bedel ⛃", "Ruh", "Kadim Parça", "Süre(sa)", "Güç", "Meslek"])
        for c in CAGLAR:
            w.writerow([c["sira"], c["ad"], c["ucret"], c["maliyet"], c["ruh"], c["parca"], c["sure"], c["guc"], c["meslek"]])
    with open(os.path.join(VERI, "meslek_seviyeleri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Seviye", "Gereken XP", "Kümülatif XP", "Kümülatif saat", "Gelir çarpanı (1 meslek)",
                    "Saatlik para limiti (tek meslek)"])
        kum = 0
        for L in range(1, MS["max_seviye"] + 1):
            x = xp_seviye(L)
            w.writerow([L, round(x), round(kum), round(kum / XP_SN / 3600, 1),
                        round(1 + MS["seviye_A"] * L / (L + MS["seviye_K"]), 3),
                        MS["limit_taban"] + MS["limit_egim"] * L])
            kum += x
    with open(os.path.join(VERI, "yetenek_seviyeleri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Seviye", "Gereken XP", "Kümülatif XP"])
        kum = 0
        for L in range(2, 101):
            x = YT["carpan"] * (L - 1) ** YT["us"] + YT["taban"]
            kum += x
            w.writerow([L, round(x), round(kum)])


def koylu_arbitraji():
    """S32: köylü takası → zümrüt → dükkân arbitrajı. Her takas için zümrüdün S0 ve taban fiyatı, takas girdisinin
    doğrudan satış değeriyle (adet × S0, adet × taban) karşılaştırılır. Zümrüt satılabilirken (deger_kayit.yml →
    EMERALD sat) herhangi bir takasta zümrüt girdisinden pahalıysa üretim durur. Sonuç: veri/koylu_arbitraji.csv."""
    kt = D["koylu_takasi"]
    kayit = {mat: e for dk, esyalar in R.items() if dk not in ("yaratik_emek", "kirma_emek")
             for mat, e in esyalar.items()}
    em = next(e for e in ESYALAR if e["mat"] == "EMERALD")
    S0_em = em["T"] * CAPA / 3600 * EK["satis_orani"]
    taban_em = S0_em * EK["taban_orani"]
    satirlar, en_kotu = [], None
    for mat, adet in kt["takaslar"].items():
        if mat in kayit:
            T = kayit[mat]["T"]
        elif mat in kt["girdi_emek"]:
            T = kt["girdi_emek"][mat]
        else:
            raise SystemExit(f"HATA: koylu_takasi: {mat} için emek yok (deger_kayit.yml veya girdi_emek).")
        SB.malzeme_dogrula(mat, "koylu_takasi")
        girdi_S0 = adet * T * CAPA / 3600 * EK["satis_orani"]
        oran = S0_em / girdi_S0
        satirlar.append([mat, adet, T, r2(adet * T), r2(girdi_S0), r2(girdi_S0 * EK["taban_orani"]),
                         r2(S0_em), r2(taban_em), round(oran, 2), "evet" if oran > 1 else "hayır"])
        if en_kotu is None or oran > en_kotu[1]:
            en_kotu = (mat, oran)
    with open(os.path.join(VERI, "koylu_arbitraji.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Girdi", "Adet / zümrüt", "Girdi emeği (sn/adet)", "Zümrüt başına emek (sn)",
                    "Girdi satış değeri (adet × S0)", "Girdi taban değeri", "Zümrüt S0 (kayıt T)", "Zümrüt taban",
                    "Zümrüt S0 / girdi S0", "Arbitraj"])
        w.writerows(satirlar)
    if em["sat"] and en_kotu[1] > 1:
        raise SystemExit(f"HATA: köylü arbitrajı (S32): zümrüt satılabilir ve {en_kotu[0]} takasında S0 girdinin "
                         f"{en_kotu[1]:.1f} katı. deger_kayit.yml → EMERALD sat: false yapın ya da T'yi düşürün.")
    KOYLU_DURUM.update(en_kotu=en_kotu, S0=S0_em, sat=em["sat"])


KOYLU_DURUM = {}


def menu_simetri_yaz():
    """Menü lore bloklarının piksel simetrisi (veri/menu_simetri.csv). Uyarı varsa üretim durur: lore metinleri
    kaynak/generator.py içindeki aday cümlelerle ayarlanır, çıktı elle düzeltilmez."""
    with open(os.path.join(VERI, "menu_simetri.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Menü", "Öğe", "Blok genişliği (px)", "Dolu satır", "Uyarılar"])
        for menu, kimlik, wb, dolu, u in SB.SIMETRI:
            w.writerow([menu, kimlik, wb, dolu, " | ".join(u)])
    kotu = [(m, k, u) for m, k, wb, dolu, u in SB.SIMETRI if u]
    if kotu:
        raise SystemExit("HATA: menü simetri uyarıları: " + "; ".join(f"{m}:{k} {u}" for m, k, u in kotu[:5]))


def muhur_tablosu():
    with open(os.path.join(VERI, "kadim_muhur.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Mühür", "Bedel ⛃", "Ruh", "Kümülatif ⛃"])
        kum = 0
        for k, b, r in MUHURLER:
            kum += b
            w.writerow([k, b, r, kum])


def main():
    print(f"  Canlı config klasörü (salt okunur): {SUNUCU_PLUGINS}")
    for goreli in CANLI_GEREKLI:   # eksik varsa hiçbir dosya yazılmadan dur
        canli_yol(goreli)
    temel_denetle()
    eski_ciktilari_sil()
    sayfalar = dukkan_uret()
    sablon_uret(sayfalar)
    sellwand_uret()
    meslek_uret()
    aura_uret()
    mm_config_uret()
    mm_elit_uret()
    cag_menu_uret()
    kadim_tezgah_uret()
    rehber_menu_uret()
    deluxemenus_yama_uret()
    luckperms_uret()
    ce_uret()
    para_birimi_uret()
    tablolar()
    koylu_arbitraji()
    muhur_tablosu()
    menu_simetri_yaz()
    oduller_uret()
    yutaklar_uret()
    print(f"✓ {len(ESYALAR)} eşya, {len(sayfalar)} dükkân sayfası, {len(CAGLAR)} çağ üretildi.")
    print(f"  Meslek XP/emek-sn = {XP_SN:.3f}  (100. seviye ≈ {HEDEF_SAAT_MAX} saat)")
    km, kn = MESLEK_DURUM["_kalibrasyon"]
    kural = {}
    for satir in MESLEK_KAYIT:
        kural[satir[3]] = kural.get(satir[3], 0) + 1
    print(f"  Meslekler (J6): {sum(not k.startswith('_') for k in MESLEK_DURUM)} dosya ve {MESLEK_DURUM['_menu']} bilgi menüsü satırı canlıdan türetildi (+{MESLEK_DURUM.get('_menu_yeni', 0)} tasarım girdisi eklendi); girdi kuralı "
          + ", ".join(f"{k} {v}" for k, v in sorted(kural.items()))
          + f"; canlı kalibrasyon {MS['canli_kalibrasyon']} ⛃/emek-sn (canlı medyan {km:.3f}, {kn} girdi)")
    for c in CAGLAR:
        print(f"  Çağ {c['sira']}: hedef {c['ucret']} ⛃/sa, bedel {c['maliyet']} ⛃")
    od = ODUL_DURUM
    print(f"  Ödüller: {len(ODUL_DEGISIKLIK)} değişiklik; Quests {od['quests']['eski']} → {od['quests']['yeni']} ⛃ "
          f"(tek seferlik toplam), kasalar (Çakıl EV) "
          + ", ".join(f"{k} {round(od['kasa_eski'][k])}→{round(od['kasa_cag'][1][k])}" for k in OD["kasalar"]))
    print(f"  Ödül bütçesi: günde {od['butce']['toplam']:.0f} ⛃ → saatlik gelire katkı "
          + ", ".join(f"çağ {e} %{od['butce']['pay'][e] * 100:.1f}" for e in (1, 3, 6)))
    yb = YUTAK_DURUM["butce"]
    print(f"  Yutaklar: {len(YUTAK_DEGISIKLIK)} değişiklik; yutak/kaynak "
          + ", ".join(f"çağ {s['e']} {s['r']:.2f}{'*' if s['bagli'] else ''}" for s in yb["satirlar"])
          + f"; ömür boyu {yb['omur']:.3f}  (* bedel bağlayıcı)")
    ka = KOYLU_DURUM
    print(f"  Köylü arbitrajı (S32): zümrüt S0 {ka['S0']:.2f} ⛃ en ucuz takasın ({ka['en_kotu'][0]}) "
          f"{ka['en_kotu'][1]:.1f} katı → zümrüt {'satılabilir' if ka['sat'] else 'satılamaz'}")


if __name__ == "__main__":
    main()
