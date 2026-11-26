#!/usr/bin/env python3
"""YAML denetimi: söz dizimi, yinelenen anahtar, sekme girintisi, kodlama/BOM, '&' renk kodu.

Kullanım: python3 araclar/yaml_denetimi.py [kök] [--rapor yol.md]
Yalnızca okur; hiçbir dosyayı değiştirmez.
"""
import argparse
import os
import re
import sys
from collections import Counter, defaultdict

import yaml

VARSAYILAN_KOK = "/home/user/Bruilsioz/sunucu"
ATLANAN = {"_yedek", "_duzenleme-yedekleri"}

T_SOZDIZIMI = "Söz dizimi hatası"
T_YINELENEN = "Yinelenen anahtar"
T_SEKME = "Sekme girintisi"
T_KODLAMA = "UTF-8 dışı kodlama"
T_BOM = "BOM"
T_RENK = "Bozuk '&' renk kodu"
TURLER = [T_SOZDIZIMI, T_YINELENEN, T_SEKME, T_KODLAMA, T_BOM, T_RENK]

# Geçerli: &0-9a-fk-or, &#RRGGBB, &x&R&R&G&G&B&B
GECERLI_RENK = re.compile(r"&(?:[0-9a-fk-orA-FK-OR]|#[0-9a-fA-F]{6}|x(?:&[0-9a-fA-F]){6})")
URL = re.compile(r"\S*(?:://|www\.)\S*")


def renk_sorunlari(metin):
    """Bir string değerdeki bozuk '&' konumlarını döndürür (açıklama listesi)."""
    # URL'leri (sorgu dizesindeki & dahil) yoksay
    temiz = URL.sub(lambda m: " " * len(m.group(0)), metin)
    sorunlar = []
    i, n = 0, len(temiz)
    while i < n:
        if temiz[i] != "&":
            i += 1
            continue
        m = GECERLI_RENK.match(temiz, i)
        if m:
            i = m.end()
            continue
        sonraki = temiz[i + 1] if i + 1 < n else ""
        # bariz durumlar: '&&', '& ', satır sonu, HTML varlığı (&amp;), sözcük içi (R&D, Tom&Jerry)
        # '{' '%' '[' ardından gelenler yer tutucu/gradyan sözdizimidir (&{x}, &%x%, &u[..]).
        if sonraki in ("", "&", " ", "\t", "\n", "{", "%", "[") or (sonraki in "ug" and temiz[i + 2:i + 3] == "["):
            i += 1
            continue
        onceki = temiz[i - 1] if i > 0 else ""
        if re.match(r"&[A-Za-z]+;", temiz[i:]) or re.match(r"&#\d+;", temiz[i:]):
            i += 1
            continue
        if onceki.isalnum() and sonraki.isalpha():
            # 'R&D', 'Tom&Jerry' gibi: renk kodu değil, sözcük birleştirmesi
            i += 1
            continue
        parca = temiz[i:i + 8]
        sorunlar.append(f"'{parca}'")
        i += 1
    return sorunlar


class DenetimYukleyici(yaml.SafeLoader):
    """Yinelenen anahtar ve renk kodu yakalayan SafeLoader."""

    def __init__(self, stream):
        super().__init__(stream)
        self.bulgular = []  # (tür, satır, sütun, mesaj)
        self._anahtarda = 0

    def construct_mapping(self, node, deep=False):
        if isinstance(node, yaml.MappingNode):
            self.flatten_mapping(node)
            gorulen = {}
            for kn, _ in node.value:
                self._anahtarda += 1
                try:
                    anahtar = self.construct_object(kn, deep=True)
                finally:
                    self._anahtarda -= 1
                try:
                    hash(anahtar)
                except TypeError:
                    continue
                if anahtar in gorulen:
                    self.bulgular.append((
                        T_YINELENEN, kn.start_mark.line + 1, kn.start_mark.column + 1,
                        f"'{anahtar}' anahtarı yinelendi (ilk: satır {gorulen[anahtar]})"))
                else:
                    gorulen[anahtar] = kn.start_mark.line + 1
        return super().construct_mapping(node, deep=deep)

    def construct_yaml_str_denetle(self, node):
        deger = self.construct_scalar(node)
        if not self._anahtarda and "&" in deger:
            for s in renk_sorunlari(deger):
                self.bulgular.append((
                    T_RENK, node.start_mark.line + 1, node.start_mark.column + 1,
                    f"geçersiz renk dizisi {s}"))
        return deger


DenetimYukleyici.add_constructor("tag:yaml.org,2002:str", DenetimYukleyici.construct_yaml_str_denetle)


def dosya_denetle(yol):
    bulgular = []
    with open(yol, "rb") as f:
        ham = f.read()
    if ham.startswith(b"\xef\xbb\xbf"):
        bulgular.append((T_BOM, 1, 1, "UTF-8 BOM var"))
        ham_metin = ham[3:]
    elif ham.startswith((b"\xff\xfe", b"\xfe\xff")):
        bulgular.append((T_BOM, 1, 1, "UTF-16 BOM var"))
        bulgular.append((T_KODLAMA, 1, 1, "UTF-16 kodlama"))
        return bulgular
    else:
        ham_metin = ham
    try:
        metin = ham_metin.decode("utf-8")
    except UnicodeDecodeError as e:
        satir = ham_metin.count(b"\n", 0, e.start) + 1
        sutun = e.start - (ham_metin.rfind(b"\n", 0, e.start) + 1) + 1
        bulgular.append((T_KODLAMA, satir, sutun, f"UTF-8 değil: {e.reason}"))
        metin = ham_metin.decode("utf-8", errors="replace")

    for no, satir in enumerate(metin.splitlines(), 1):
        m = re.match(r"[ ]*\t", satir)
        if m:
            bulgular.append((T_SEKME, no, m.end(), "girintide sekme karakteri"))

    yukleyici = DenetimYukleyici(metin)
    try:
        while yukleyici.check_data():
            yukleyici.get_data()
    except yaml.YAMLError as e:
        mark = getattr(e, "problem_mark", None)
        problem = getattr(e, "problem", None) or str(e)
        satir, sutun = (mark.line + 1, mark.column + 1) if mark else (0, 0)
        bulgular.append((T_SOZDIZIMI, satir, sutun, str(problem).replace("\n", " ")))
    finally:
        yukleyici.dispose()
    bulgular.extend(yukleyici.bulgular)
    return bulgular


def dosyalari_bul(kok):
    for dizin, altlar, dosyalar in os.walk(kok):
        altlar[:] = sorted(a for a in altlar if a not in ATLANAN)
        for d in sorted(dosyalar):
            if d.lower().endswith((".yml", ".yaml")):
                yield os.path.join(dizin, d)


def md_kacis(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def rapor_yaz(yol, kok, sayi, tumu):
    grup = defaultdict(list)
    for dosya, tur, satir, sutun, mesaj in tumu:
        grup[tur].append((dosya, satir, sutun, mesaj))
    s = ["# YAML Denetimi", "", f"- Kök: `{kok}`", f"- Denetlenen dosya: {sayi}",
         f"- Toplam bulgu: {len(tumu)}", f"- Hatalı dosya: {len({t[0] for t in tumu})}", "",
         "## Özet", "", "| Tür | Sayı |", "|---|---|"]
    for t in TURLER:
        s.append(f"| {t} | {len(grup[t])} |")
    for t in TURLER:
        if not grup[t]:
            continue
        s += ["", f"## {t} ({len(grup[t])})", "", "| Dosya | Satır | Sütun | Mesaj |", "|---|---|---|---|"]
        for dosya, satir, sutun, mesaj in grup[t]:
            gorece = os.path.relpath(dosya, kok)
            s.append(f"| `{md_kacis(gorece)}` | {satir} | {sutun} | {md_kacis(mesaj)} |")
    os.makedirs(os.path.dirname(os.path.abspath(yol)), exist_ok=True)
    with open(yol, "w", encoding="utf-8") as f:
        f.write("\n".join(s) + "\n")


def main():
    ap = argparse.ArgumentParser(description="Sunucu YAML dosyalarını denetler.")
    ap.add_argument("kok", nargs="?", default=VARSAYILAN_KOK)
    ap.add_argument("--rapor", help="Markdown rapor yolu")
    a = ap.parse_args()
    kok = os.path.abspath(a.kok)
    if not os.path.isdir(kok):
        print(f"Klasör yok: {kok}", file=sys.stderr)
        return 2
    sayi, tumu = 0, []
    for yol in dosyalari_bul(kok):
        sayi += 1
        for tur, satir, sutun, mesaj in dosya_denetle(yol):
            tumu.append((yol, tur, satir, sutun, mesaj))
    sayac = Counter(t[1] for t in tumu)
    print(f"Denetlenen dosya: {sayi}")
    print(f"Hatalı dosya: {len({t[0] for t in tumu})}")
    for t in TURLER:
        print(f"  {t}: {sayac[t]}")
    print(f"Toplam bulgu: {len(tumu)}")
    if a.rapor:
        rapor_yaz(a.rapor, kok, sayi, tumu)
        print(f"Rapor: {a.rapor}")
    return 1 if tumu else 0


if __name__ == "__main__":
    sys.exit(main())
