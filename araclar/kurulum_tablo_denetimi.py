#!/usr/bin/env python3
"""00_KURULUM.md kopyalama tablosunu paketteki gerçek dosyalarla karşılaştırır.

Kullanım:
  python3 araclar/kurulum_tablo_denetimi.py [--paket DIZIN] [--canli DIZIN]   denetim (varsayılan)
  python3 araclar/kurulum_tablo_denetimi.py --geri-alma                       dosya geri alma betiğini yazdırır
  python3 araclar/kurulum_tablo_denetimi.py --lp-geri-alma                    LuckPerms geri alma satırlarını yazdırır
Yalnızca okur; hiçbir dosyayı değiştirmez. Bulgu varsa çıkış kodu 1.

Tablo biçimi (00_KURULUM.md, "Kopyalama tablosu" bölümü), satır başı `| ` + ters tırnaklı kaynak:
    | `kaynak deseni` | adet | `hedef` | tür | not |
Kaynak deseni paket köküne göredir (`plugins/…`, `duzeltmeler/…`, `kurulum/…`); `{a,b}` ve `*` kullanılabilir.
Tür: `yeni`, `üzerine yaz`, `yama` (elle birleştirme), `konsol` (LuckPerms komut dosyası).

Denetimler:
  1. Pakette olup tabloda olmayan dosya (yalnızca plugins/, duzeltmeler/, kurulum/ altı).
  2. Tabloda olup pakette olmayan desen; deseni karşılayan dosya sayısı `adet` ile aynı olmalı.
  3. Aynı dosya iki satırda geçmemeli.
  4. `yeni` / `üzerine yaz` türleri canlı dosyayla tutarlı olmalı (hedef canlıda var mı?). `yama` hedefi canlıda olmalı.
  5. Tek dosyalık satırlarda hedef, kaynağın göreli yolu olmalı.
  6. Geri alma betiği ve LuckPerms geri alma satırları, belgedeki işaretli bloklarla (<!-- GERI-ALMA-BASLA --> …,
     <!-- LP-GERI-ALMA-BASLA --> …) birebir aynı olmalı (tablodan ve LuckPerms dosyalarından üretilir).
  7. Kurulum, değişiklik ve sonraki adımlar belgelerindeki her SORUNLAR başvurusu (S12 …) SORUNLAR.md'de bulunmalı.
"""
import argparse
import glob
import os
import re
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--paket", default="/home/user/Bruilsioz/sunucu/plugins/_HardSurvival-Paket")
ap.add_argument("--canli", default=None, help="canlı plugins klasörü (varsayılan: paketin üst klasörü)")
ap.add_argument("--geri-alma", action="store_true")
ap.add_argument("--lp-geri-alma", action="store_true")
ARG = ap.parse_args()
PAKET = ARG.paket
CANLI = ARG.canli or os.path.dirname(os.path.abspath(PAKET))
DEPO = os.path.abspath(os.path.join(PAKET, "..", "..", ".."))
KURULUM = os.path.join(PAKET, "00_KURULUM.md")
KOKLER = ("plugins", "duzeltmeler", "kurulum")
# Kopyalanmayan, yalnızca açıklama olan dosyalar (tabloda bulunmaları gerekmez)
KOPYALANMAZ = {"duzeltmeler/BENIOKU.md"}
TURLER = {"yeni", "üzerine yaz", "yama", "konsol"}
# Sunucu kökü dosyaları (plugins/ klasörünün bir üstü): hedefleri plugins/'e göre "../<yol>" yazılır.
KOK_ONEK = "duzeltmeler/_sunucu_koku/"
LP_DOSYALARI = ("kurulum/luckperms_komutlari.txt", "duzeltmeler/luckperms_portal_izinleri.txt")
BASVURU_BELGELERI = (KURULUM, os.path.join(PAKET, "DEGISIKLIKLER.md"), os.path.join(DEPO, "docs", "SONRAKI_ADIMLAR.md"))


def ic_yolu(f):
    """Paket dosyasının canlıdaki karşılığı, plugins/ klasörüne göre (sunucu kökü dosyaları "../<yol>")."""
    return "../" + f[len(KOK_ONEK):] if f.startswith(KOK_ONEK) else f.split("/", 1)[1]


def genislet(desen):
    """{a,b} kümelerini açar (iç içe değil)."""
    m = re.search(r"\{([^{}]*)\}", desen)
    if not m:
        return [desen]
    sonuc = []
    for secenek in m.group(1).split(","):
        sonuc += genislet(desen[:m.start()] + secenek + desen[m.end():])
    return sonuc


def paket_dosyalari():
    d = set()
    for kok in KOKLER:
        for yol, _, dosyalar in os.walk(os.path.join(PAKET, kok)):
            for f in dosyalar:
                d.add(os.path.relpath(os.path.join(yol, f), PAKET).replace(os.sep, "/"))
    return d - KOPYALANMAZ


def satirlari_oku():
    satirlar = []
    for no, s in enumerate(open(KURULUM, encoding="utf8"), 1):
        if not s.startswith("| `"):
            continue
        h = [x.strip() for x in s.strip().strip("|").split("|")]
        if len(h) < 4:
            continue
        kaynak = re.fullmatch(r"`([^`]+)`", h[0])
        if not kaynak or not kaynak.group(1).startswith(tuple(k + "/" for k in KOKLER)):
            continue
        satirlar.append((no, kaynak.group(1), h[1], h[2].strip("`"), h[3]))
    return satirlar


def geri_alma_betigi(satirlar):
    """Tablodan dosya geri alma betiği üretir (işaretli blokla karşılaştırılır)."""
    yeni, geri = [], []
    for _, desen, _, hedef, tur in satirlar:
        if tur == "konsol":
            continue
        for d in genislet(desen):
            ic = ic_yolu(d)
            if tur == "yeni":
                yeni.append(f"rm -f plugins/{ic}")
            elif tur == "üzerine yaz":
                geri.append(f"cp -a $YEDEK/{ic} plugins/{os.path.dirname(ic)}/")
        if tur == "yama":
            geri.append(f"cp -a $YEDEK/{hedef} plugins/{os.path.dirname(hedef)}/")
    cikti = ["cd <sunucu klasörü>   # plugins/ klasörünün bulunduğu yer",
             "YEDEK=_duzenleme-yedekleri/hs-oncesi-<TARIH>/plugins   # <TARIH>: yedeği aldığınız gün",
             "", "# A) Yeni eklenen dosyaları sil"] + yeni
    cikti += ["", "# B) Üzerine yazılan dosyaları ve elle yama yaptığınız config'leri yedekten geri yükle"] + geri
    return cikti


def lp_komutlari():
    """İki LuckPerms dosyasındaki etkin (yorum olmayan) satırlar."""
    satir = []
    for g in LP_DOSYALARI:
        for s in open(os.path.join(PAKET, g), encoding="utf8"):
            s = s.strip()
            if s and not s.startswith("#"):
                satir.append(s)
    return satir


def lp_geri_alma():
    """default gruba yazılan her izin için unset; çağ track'i ve grupları siler."""
    komut = lp_komutlari()
    unset, gruplar = [], []
    for s in komut:
        m = re.fullmatch(r"lp group (\S+) permission set (\S+) (true|false)", s)
        if m and m.group(1) == "default":
            unset.append(f"lp group default permission unset {m.group(2)}")
        m = re.fullmatch(r"lp creategroup (\S+)", s)
        if m:
            gruplar.append(m.group(1))
    return (["# 1) default gruba yazılan izinleri kaldır (Multiverse enforce-access ÖNCE kapatılmış olmalı)"] + unset +
            ["", "# 2) çağ track'i ve grupları sil (gruplara yazılan izinler onlarla birlikte gider)", "lp deletetrack cag"] +
            [f"lp deletegroup {g}" for g in reversed(gruplar)])


def isaretli_blok(metin, ad):
    m = re.search(rf"<!-- {ad}-BASLA -->\s*```[a-z]*\n(.*?)```\s*<!-- {ad}-BITIS -->", metin, re.S)
    return None if not m else [s.rstrip() for s in m.group(1).rstrip("\n").split("\n")]


def main():
    satirlar = satirlari_oku()
    if ARG.geri_alma:
        print("\n".join(geri_alma_betigi(satirlar)))
        return 0
    if ARG.lp_geri_alma:
        print("\n".join(lp_geri_alma()))
        return 0
    bulgu = []
    var = paket_dosyalari()
    gorulen = {}
    if not satirlar:
        sys.exit("Tabloda hiç satır bulunamadı (biçim: | `kaynak` | adet | `hedef` | tür | not |)")
    for no, desen, adet, hedef, tur in satirlar:
        if tur not in TURLER:
            bulgu.append(f"satır {no}: bilinmeyen tür {tur!r} ({desen})")
            continue
        eslesen = set()
        for d in genislet(desen):
            eslesen |= {os.path.relpath(p, PAKET).replace(os.sep, "/")
                        for p in glob.glob(os.path.join(PAKET, d)) if os.path.isfile(p)}
        if not eslesen:
            bulgu.append(f"satır {no}: tabloda olup pakette olmayan: {desen}")
            continue
        if not adet.isdigit() or int(adet) != len(eslesen):
            bulgu.append(f"satır {no}: adet {adet!r} ama pakette {len(eslesen)} dosya var: {desen}")
        for f in sorted(eslesen):
            if f in gorulen:
                bulgu.append(f"satır {no}: {f} zaten satır {gorulen[f]} içinde")
            gorulen[f] = no
        if tur == "konsol":
            continue
        if tur == "yama":
            if not os.path.exists(os.path.join(CANLI, hedef)):
                bulgu.append(f"satır {no}: yama hedefi canlıda yok: {hedef}")
            continue
        for f in sorted(eslesen):
            ic = ic_yolu(f)
            if len(eslesen) == 1 and hedef != ic:
                bulgu.append(f"satır {no}: hedef {hedef!r}, kaynak göreli yolu {ic!r}")
            canlida = os.path.exists(os.path.join(CANLI, ic))
            if tur == "yeni" and canlida:
                bulgu.append(f"satır {no}: 'yeni' denmiş ama canlıda var: {ic}")
            if tur == "üzerine yaz" and not canlida:
                bulgu.append(f"satır {no}: 'üzerine yaz' denmiş ama canlıda yok: {ic}")
    for f in sorted(var - set(gorulen)):
        bulgu.append(f"pakette olup tabloda olmayan: {f}")

    # 6) işaretli bloklar
    metin = open(KURULUM, encoding="utf8").read()
    for ad, uretilen in (("GERI-ALMA", geri_alma_betigi(satirlar)), ("LP-GERI-ALMA", lp_geri_alma())):
        blok = isaretli_blok(metin, ad)
        if blok is None:
            bulgu.append(f"belgede <!-- {ad}-BASLA --> bloğu yok")
        elif blok != uretilen:
            fark = [s for s in uretilen if s not in blok] + ["(belgede fazla) " + s for s in blok if s not in uretilen]
            bulgu.append(f"{ad} bloğu üretilenle farklı ({len(blok)} / {len(uretilen)} satır): {fark[:3]}")

    # 7) SORUNLAR başvuruları
    sorunlar = open(os.path.join(DEPO, "SORUNLAR.md"), encoding="utf8").read()
    mevcut = set(re.findall(r"^\| (S\d+) ", sorunlar, re.M))
    for a, b in re.findall(r"^\| S(\d+)–S(\d+) ", sorunlar, re.M):
        mevcut |= {f"S{i}" for i in range(int(a), int(b) + 1)}
    for b in BASVURU_BELGELERI:
        if not os.path.exists(b):
            bulgu.append(f"belge yok: {os.path.relpath(b, DEPO)}")
            continue
        for s in sorted(set(re.findall(r"\bS(\d+)\b", open(b, encoding="utf8").read())), key=int):
            if f"S{s}" not in mevcut:
                bulgu.append(f"{os.path.basename(b)}: S{s} SORUNLAR.md'de yok")

    print(f"paket dosyası: {len(var)} | tablo satırı: {len(satirlar)} | tabloyla eşleşen dosya: {len(gorulen)}")
    for b in bulgu:
        print("BULGU:", b)
    print("bulgu:", len(bulgu))
    return 1 if bulgu else 0


if __name__ == "__main__":
    sys.exit(main())
