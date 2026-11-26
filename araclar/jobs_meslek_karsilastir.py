#!/usr/bin/env python3
"""Jobs meslek dosyalarını (canlı ↔ paket) karşılaştırır (SORUNLAR S23 / rapor J6).

Kullanım:
  python3 araclar/jobs_meslek_karsilastir.py [--paket DIZIN] [--canli DIZIN] [--ayrinti]
Yalnızca okur. Çıkış kodu: bulgu (kaybolan ayar/eylem, ekonomi dışı değişiklik, paketin üretmediği para veren meslek)
varsa 1, yoksa 0.

Ekonomi anahtarları (değişmesi beklenir): eylem girdilerinin income / points / experience değerleri,
`materials` listesindeki `ad;gelir;puan;xp` sayıları, `*-progression-equation`, `max-level`.
Bunların dışındaki her yaprak (ad, kısa ad, açıklama, renk, GUI, rejoinCooldown, izinler, komutlar, görevler,
limitli eşyalar, …) canlıyla aynı kalmalıdır. Canlıdaki her bölüm ve eylem girdisi pakette de bulunmalıdır.
İzin verilen tek yeniden adlandırma: olgunluk soneki eklenmesi (`nether_wart` → `nether_wart-3`, S11).
"""
import argparse
import glob
import os
import sys

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("--paket", default="/home/user/Bruilsioz/sunucu/plugins/_HardSurvival-Paket")
ap.add_argument("--canli", default=None, help="canlı plugins klasörü (varsayılan: paketin üst klasörü)")
ap.add_argument("--ayrinti", action="store_true", help="her bulguyu tek tek yaz")
ARG = ap.parse_args()
CANLI = ARG.canli or os.path.dirname(os.path.abspath(ARG.paket))

EYLEM_DEGER = {"income", "points", "experience"}
DENKLEM = {"leveling-progression-equation", "income-progression-equation",
           "points-progression-equation", "experience-progression-equation", "max-level"}
# Jobs 5.2.6.6 ActionType adları (jar: com.gamingmesh.jobs.container.ActionType) — eylem bölümü sayılır
EYLEMLER = {"Break", "StripLogs", "TNTBreak", "Place", "Kill", "MMKill", "ForceKill", "Fish", "PyroFishingPro",
            "CustomFishing", "Craft", "VTrade", "Smelt", "Brew", "Enchant", "Repair", "Breed", "Tame", "Dye", "Shear",
            "Milk", "Explore", "Eat", "custom-kill", "Collect", "Bake", "Bucket", "Brush", "Wax", "Scrape",
            "EvenMoreFish"}


def oku(yol):
    with open(yol, encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def materials_sozluk(liste):
    """['oak_log;1.0;1.0;1.0', …] → {'oak_log': (1.0, 1.0, 1.0)}"""
    s = {}
    for satir in liste or []:
        p = str(satir).split(";")
        s[p[0]] = tuple(p[1:])
    return s


def taban(ad):
    """olgunluk sonekini at: 'wheat-7' → 'wheat'"""
    a, _, son = str(ad).rpartition("-")
    return a if a and son.isdigit() else str(ad)


def para_veriyor(j):
    for bolum, icerik in j.items():
        if bolum in EYLEMLER and isinstance(icerik, dict):
            for ad, v in icerik.items():
                if ad == "materials":
                    if any(float(t[0]) > 0 for t in materials_sozluk(v).values() if t):
                        return True
                elif isinstance(v, dict) and float(v.get("income", 0) or 0) > 0:
                    return True
    return False


def bolum_girdileri(icerik):
    """Eylem bölümünü {küçük harf ad: (görünen ad, {alan: değer})} biçimine getirir; sözlük ve `materials`
    listesi biçimleri birlikte okunur (Jobs ConfigManager ikisini de okur)."""
    s = {}
    for ad, v in (icerik or {}).items():
        if ad == "materials":
            for m, t in materials_sozluk(v).items():
                s[m.lower()] = (m, dict(zip(("income", "points", "experience"), map(float, t))))
        else:
            s[str(ad).lower()] = (str(ad), v if isinstance(v, dict) else {})
    return s


def karsilastir(canli, paket, bulgu, ozet):
    for job, cj in canli.items():
        pj = paket.get(job)
        if not isinstance(pj, dict):
            bulgu.append(("meslek kayboldu", job, ""))
            continue
        for k, cv in cj.items():
            if k not in pj:
                tur = "eylem bölümü kayboldu" if k in EYLEMLER else "ayar kayboldu"
                bulgu.append((tur, f"{job}.{k}", f"{len(cv)} girdi" if isinstance(cv, dict) else repr(cv)[:60]))
                continue
            pv = pj[k]
            if k in DENKLEM:
                if cv != pv:
                    ozet["ekonomi"] += 1
                continue
            if k in EYLEMLER and isinstance(cv, dict):
                cg, pg = bolum_girdileri(cv), bolum_girdileri(pv)
                if ("materials" in cv) != ("materials" in pv):
                    bulgu.append(("ekonomi dışı değişti", f"{job}.{k}", "materials listesi biçimi değişti"))
                p_taban = {}
                for ad in pg:
                    p_taban.setdefault(taban(ad), []).append(ad)
                for ad, (gorunen, ev) in cg.items():
                    if ad not in pg:
                        yeni = [a for a in p_taban.get(taban(ad), []) if a != ad and taban(a) == ad]
                        if yeni:
                            ozet["sonek"].append(f"{job}.{k}: {gorunen} → {pg[yeni[0]][0]}")
                        else:
                            bulgu.append(("eylem kayboldu", f"{job}.{k}", gorunen))
                        continue
                    if pg[ad][0] != gorunen:
                        ozet["harf"] += 1
                    pe = pg[ad][1]
                    for alan, deger in ev.items():
                        if alan in EYLEM_DEGER:
                            if deger != pe.get(alan):
                                ozet["ekonomi"] += 1
                        elif pe.get(alan) != deger:
                            bulgu.append(("ekonomi dışı değişti", f"{job}.{k}.{gorunen}.{alan}",
                                          f"{deger!r} → {pe.get(alan)!r}"))
                    for alan in pe:
                        if alan not in ev:
                            bulgu.append(("canlıda olmayan alan eklendi", f"{job}.{k}.{gorunen}.{alan}", repr(pe[alan])))
                for ad in pg:
                    if ad not in cg and taban(ad) not in cg:
                        ozet["eklenen"].append(f"{job}.{k}.{pg[ad][0]}")
                continue
            if cv != pv:
                bulgu.append(("ekonomi dışı değişti", f"{job}.{k}", f"{repr(cv)[:50]} → {repr(pv)[:50]}"))
        for k in pj:
            if k not in cj:
                if k in EYLEMLER:
                    ozet["eklenen"] += [f"{job}.{k}.{g[0]}" for g in bolum_girdileri(pj[k]).values()]
                else:
                    bulgu.append(("ayar eklendi", f"{job}.{k}", repr(pj[k])[:60]))


def main():
    bulgu, ozet = [], {"ekonomi": 0, "sonek": [], "eklenen": [], "harf": 0}
    canli_dosyalar = sorted(glob.glob(os.path.join(CANLI, "Jobs", "jobs", "*.yml")))
    for yol in canli_dosyalar:
        ad = os.path.basename(yol)
        canli = oku(yol)
        pyol = os.path.join(ARG.paket, "plugins", "Jobs", "jobs", ad)
        if not os.path.isfile(pyol):
            para = [j for j, v in canli.items() if isinstance(v, dict) and para_veriyor(v)]
            if para:
                bulgu.append(("paket üretmiyor, canlı değerlerle para veriyor", ad, ", ".join(para)))
            continue
        karsilastir(canli, oku(pyol), bulgu, ozet)
    turler = {}
    for b in bulgu:
        turler.setdefault(b[0], []).append(b)
    print(f"Jobs meslek karşılaştırması: canlı {len(canli_dosyalar)} dosya, paket "
          f"{len(glob.glob(os.path.join(ARG.paket, 'plugins', 'Jobs', 'jobs', '*.yml')))} dosya")
    for tur, liste in turler.items():
        print(f"  ✘ {tur}: {len(liste)}")
        for b in (liste if ARG.ayrinti else liste[:8]):
            print(f"      {b[1]}  {b[2]}")
        if not ARG.ayrinti and len(liste) > 8:
            print(f"      … (+{len(liste) - 8}; --ayrinti)")
    print(f"  · değişen ekonomi değeri (beklenen): {ozet['ekonomi']}")
    print(f"  · olgunluk soneki eklenen (S11): {len(ozet['sonek'])}  " + "; ".join(ozet["sonek"]))
    print(f"  · tasarımdan eklenen eylem girdisi: {len(ozet['eklenen'])}")
    print(f"  · yalnızca harf durumu farklı eylem adı: {ozet['harf']}")
    print(f"Toplam bulgu: {len(bulgu)}")
    return 1 if bulgu else 0


if __name__ == "__main__":
    sys.exit(main())
