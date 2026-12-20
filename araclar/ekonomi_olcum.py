#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Haftalık ekonomi ölçümü (tasarım §10, docs/SONRAKI_ADIMLAR.md §2, docs/OLCUM.md).

Canlı sunucu klasöründe, sunucu açıkken ya da kapalıyken çalışır; hiçbir dosyayı değiştirmez
(SQLite dosyalarını geçici klasöre kopyalayıp oradan okur). Rapora ad ve UUID yazılmaz, yalnızca toplu sayılar.

Kullanım:
  python ekonomi_olcum.py --sunucu C:\\sunucu [--csv gecmis.csv] [--cikti rapor.md]
                          [--gun 7] [--aktif-gun 30] [--lp-export cag.json.gz]
                          [--meslek-payi 0.37] [--kaynak-elle 120000]

Her kaynak yoksa ya da okunamazsa atlanır ve raporda "veri yok" yazılır. Yalnızca Python 3 standart kitaplığı.
Kaynak biçimleri ve doğrulama sınırları docs/OLCUM.md §3'te açıklanmıştır.
"""
import argparse
import csv
import datetime as dt
import glob
import gzip
import importlib.util
import json
import math
import os
import re
import shutil
import sqlite3
import statistics
import sys
import tempfile

# Windows haftalık görevi -I kullanır. Arama yolunu genişletmeden yalnızca
# betiğin yanındaki modülü yükle (çalışma klasörü farklı olabilir).
if __package__:
    from . import sans_spawner_olcum as spawner
else:
    _yol = os.path.join(os.path.dirname(os.path.realpath(__file__)), "sans_spawner_olcum.py")
    _spec = importlib.util.spec_from_file_location("sans_spawner_olcum", _yol)
    spawner = importlib.util.module_from_spec(_spec)
    _spec.loader.exec_module(spawner)

SURUM = 2

# --------------------------------------------------------------------------------------------------
# Tasarım hedefleri (01_TASARIM_BELGESI.md §4 ve §10)
# --------------------------------------------------------------------------------------------------
H = {
    "oran_alt": 0.70, "oran_ust": 0.95,          # yutak / kaynak bandı
    "oran_ayar_alt": 0.60, "oran_ayar_ust": 1.00,  # ayar eşikleri (§10 "sapma olursa")
    "buyume": 12.0,                               # kişi başı büyüme, % / hafta
    "w_taban": 1500.0, "w_carpan": 1.55, "w_tol": 0.20,  # W(e) = 1500 · 1,55^(e-1), ± %20
    "kadim": 8.0,                                 # Kadim payı tavanı, %
    "ruh_ilk10_model": 40.0,                      # SONRAKI_ADIMLAR §2: model değeri (bilgi)
}
CAG_AD = {1: "Çakıl", 2: "Bakır", 3: "Demir", 4: "Elmas", 5: "Netherit", 6: "Kadim"}
RUH_KOVA = [(0, 0, "0"), (1, 149, "1–149"), (150, 599, "150–599 (Demir bedeli ve üstü)"),
            (600, 2499, "600–2 499 (Elmas bedeli ve üstü)"), (2500, 7999, "2 500–7 999 (Netherit bedeli ve üstü)"),
            (8000, math.inf, "8 000+ (Kadim bedeli ve üstü)")]
SEVIYE_KOVA = [(1, 9, "1–9"), (10, 34, "10–34 (Bakır kapısı)"), (35, 79, "35–79 (Demir kapısı)"),
               (80, 139, "80–139 (Elmas kapısı)"), (140, 219, "140–219 (Netherit kapısı)"),
               (220, math.inf, "220+ (Kadim kapısı)")]


def w_hedef(e):
    return H["w_taban"] * H["w_carpan"] ** (e - 1)


# --------------------------------------------------------------------------------------------------
# Yardımcılar
# --------------------------------------------------------------------------------------------------
def n0(x):
    return "{:,.0f}".format(x).replace(",", " ")


def n1(x):
    return "{:,.1f}".format(x).replace(",", " ").replace(".", ",")


def n2(x):
    return "{:,.2f}".format(x).replace(",", " ").replace(".", ",")


def yz(x, ondalik=1):
    return ("−" if x < 0 else "") + "%" + (n1(abs(x)) if ondalik == 1 else n0(abs(x)) if ondalik == 0 else n2(abs(x)))


def oku_metin(yol):
    with open(yol, encoding="utf-8", errors="replace") as f:
        return f.read()


def yuzdelik(sirali, p):
    """GECIS.md betik 1 ile aynı: sirali[min(n-1, int(p*n))]."""
    return sirali[min(len(sirali) - 1, int(p * len(sirali)))]


def sayi_coz(s):
    """'1,250', '1.5k', '2 500', '⛃5' gibi biçimlendirilmiş miktarı sayıya çevirir; olmazsa None."""
    if s is None:
        return None
    m = re.search(r"(-?\d[\d.,\s]*)\s*([kKmMbB])?(?![A-Za-z])", str(s))
    if not m:
        return None
    t = re.sub(r"\s", "", m.group(1)).rstrip(".,")
    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif "," in t:
        t = t.replace(",", "") if re.fullmatch(r"-?\d{1,3}(,\d{3})+", t) else t.replace(",", ".")
    elif t.count(".") > 1:
        t = t.replace(".", "")
    try:
        v = float(t)
    except ValueError:
        return None
    return v * {"k": 1e3, "m": 1e6, "b": 1e9}.get((m.group(2) or "").lower(), 1.0)


def uuid_norm(s):
    s = str(s).strip().lower()
    if re.fullmatch(r"[0-9a-f]{32}", s):
        s = "%s-%s-%s-%s-%s" % (s[:8], s[8:12], s[12:16], s[16:20], s[20:])
    return s


def dagilim(degerler, kovalar):
    """[(etiket, adet)] döndürür."""
    out = []
    for lo, hi, ad in kovalar:
        out.append((ad, sum(1 for v in degerler if lo <= v <= hi)))
    return out


def ozet(degerler):
    """Bakiye özeti; boşsa None."""
    if not degerler:
        return None
    s = sorted(degerler)
    n = len(s)
    return {"n": n, "toplam": sum(s), "ort": sum(s) / n, "medyan": statistics.median(s),
            "p10": yuzdelik(s, .10), "p25": yuzdelik(s, .25), "p75": yuzdelik(s, .75),
            "p90": yuzdelik(s, .90), "p99": yuzdelik(s, .99), "maks": s[-1],
            "alti1500": sum(1 for v in s if v < 1500), "ustu1e5": sum(1 for v in s if v > 1e5),
            "ustu1e6": sum(1 for v in s if v > 1e6)}


class GeciciKopya(object):
    """SQLite dosyasını (+ -wal/-shm) geçici klasöre kopyalayıp bağlantı verir; sunucu açıkken de güvenlidir."""

    def __init__(self, yol):
        self.yol = yol
        self.dizin = None
        self.con = None

    def __enter__(self):
        self.dizin = tempfile.mkdtemp(prefix="ekolcum_")
        hedef = os.path.join(self.dizin, "kopya.db")
        shutil.copyfile(self.yol, hedef)
        for ek in ("-wal", "-shm"):
            if os.path.exists(self.yol + ek):
                try:
                    shutil.copyfile(self.yol + ek, hedef + ek)
                except OSError:
                    pass
        self.con = sqlite3.connect(hedef)
        self.con.text_factory = lambda b: b.decode("utf-8", "replace")
        return self.con

    def __exit__(self, *a):
        try:
            if self.con:
                self.con.close()
        finally:
            shutil.rmtree(self.dizin, ignore_errors=True)


def tablolar(con):
    return [r[0] for r in con.execute("select name from sqlite_master where type='table'")]


def sutunlar(con, tablo):
    return [r[1] for r in con.execute('pragma table_info("%s")' % tablo.replace('"', '""'))]


def tablo_bul(con, onek, sonek, gerekli):
    """Önek+sonek adlı tabloyu, yoksa adı sonekle biten ve gerekli sütunları taşıyan tabloyu bulur."""
    adlar = tablolar(con)
    aday = [a for a in adlar if a.lower() == (onek + sonek).lower()]
    aday += [a for a in sorted(adlar, key=len) if a.lower().endswith(sonek.lower()) and a not in aday]
    for a in aday:
        s = [c.lower() for c in sutunlar(con, a)]
        if all(g.lower() in s for g in gerekli):
            return a
    return None


def sutun_adi(con, tablo, ad):
    for c in sutunlar(con, tablo):
        if c.lower() == ad.lower():
            return c
    return None


def yaml_deger(metin, anahtar, bolum=None):
    """Girintisiz/iç içe basit YAML değerini regex ile okur (PyYAML gerekmez)."""
    govde = metin
    if bolum:
        m = re.search(r"^%s:[ \t]*\r?\n((?:[ \t]+[^\r\n]*\r?\n?|[ \t]*\r?\n)+)" % re.escape(bolum), metin, re.M)
        if not m:
            return None
        govde = m.group(1)
    m = re.search(r"^[ \t]*%s:[ \t]*['\"]?([^'\"#\r\n]*?)['\"]?[ \t]*(?:#.*)?$" % re.escape(anahtar), govde, re.M)
    return m.group(1).strip() if m else None


def tarih_cozucu(java_kalip):
    """Java DateTimeFormatter kalıbını strptime biçimine çevirir (yalnızca yaygın harfler)."""
    pat = java_kalip or "dd/MM/yyyy HH:mm:ss"
    for a, b in (("yyyy", "%Y"), ("yy", "%y"), ("MM", "%m"), ("dd", "%d"), ("HH", "%H"), ("mm", "%M"), ("ss", "%S")):
        pat = pat.replace(a, b)
    return pat


# --------------------------------------------------------------------------------------------------
# Kaynak okuyucular. Her biri (veri | None, not) döndürür; not = durum açıklaması.
# --------------------------------------------------------------------------------------------------
RE_PARA = re.compile(r"^money:[ \t]*['\"]?(-?[0-9][0-9.]*(?:[eE][+-]?[0-9]+)?)", re.M)
RE_NPC = re.compile(r"^npc:[ \t]*true", re.M)
RE_ZAMAN = re.compile(r"^timestamps:[ \t]*\r?\n((?:[ \t]+[^\r\n]*\r?\n?)+)", re.M)


def essentials_oku(plugins):
    d = os.path.join(plugins, "Essentials", "userdata")
    if not os.path.isdir(d):
        return None, "Essentials/userdata klasörü yok"
    kayit, okunamayan, npc, parasiz = [], 0, 0, 0
    with os.scandir(d) as it:
        for e in it:
            if not e.name.lower().endswith(".yml"):
                continue
            try:
                t = oku_metin(e.path)
            except OSError:
                okunamayan += 1
                continue
            if RE_NPC.search(t):
                npc += 1
                continue
            m = RE_PARA.search(t)
            if not m:
                parasiz += 1
                continue
            gorulme = None
            z = RE_ZAMAN.search(t)
            if z:
                ts = [int(x) for x in re.findall(r"^[ \t]+(?:login|logout):[ \t]*['\"]?(\d+)", z.group(1), re.M)]
                if ts:
                    gorulme = max(ts)
            kayit.append({"uuid": uuid_norm(e.name[:-4]), "para": float(m.group(1)), "gorulme": gorulme})
    if not kayit:
        return None, "userdata var ama money alanı olan dosya yok (%d dosya atlandı)" % (npc + parasiz + okunamayan)
    return {"kayit": kayit, "npc": npc, "parasiz": parasiz, "okunamayan": okunamayan}, \
        "%d hesap okundu (%d NPC, %d parasız, %d okunamayan atlandı)" % (len(kayit), npc, parasiz, okunamayan)


def ee_ayar(plugins):
    kok = os.path.join(plugins, "ExcellentEconomy")
    eng = oku_metin(os.path.join(kok, "engine.yml")) if os.path.exists(os.path.join(kok, "engine.yml")) else ""
    cfg = oku_metin(os.path.join(kok, "config.yml")) if os.path.exists(os.path.join(kok, "config.yml")) else ""
    sutun = {}  # para birimi dosya adı -> sütun adı
    for y in glob.glob(os.path.join(kok, "currencies", "*.yml")):
        c = yaml_deger(oku_metin(y), "Column_Name")
        sutun[os.path.splitext(os.path.basename(y))[0]] = c or os.path.splitext(os.path.basename(y))[0]
    return {
        "kok": kok,
        "tip": (yaml_deger(eng, "Type", "Database") or "SQLITE").upper(),
        "onek": yaml_deger(eng, "Table_Prefix", "Database") or "coinsengine",
        "dosya": yaml_deger(eng, "FileName", "SQLite") or "data.db",
        "tarih": yaml_deger(cfg, "DateFormat", "Logs") or "dd/MM/yyyy HH:mm:ss",
        "sutun": sutun,
    }


RE_GUNLUK = re.compile(r"^\[(?P<t>[^\]]+)\]\s+\[(?P<para>[^\]]+)\]\s+(?P<govde>.*?)\s*$")
RE_VER_HEPSI = re.compile(r"^(?P<kim>\S+) gave (?P<a>.+?) to all online players\. Affected players \((?P<n>\d+)\)")
RE_VER = re.compile(r"^(?P<kim>\S+) gave (?P<a>.+?) to (?P<kime>\S+)\. New balance: (?P<b>.+?)\.?$")
RE_AL = re.compile(r"^(?P<kim>\S+) took (?P<a>.+?) from (?P<kime>\S+?)'s balance\. New balance: (?P<b>.+?)\.?$")
RE_AYAR = re.compile(r"^(?P<kim>\S+) set (?P<kime>\S+?)'s balance to (?P<a>.+?)\. New balance: (?P<b>.+?)\.?$")
RE_SIFIR = re.compile(r"^(?P<kim>\S+) reset (?P<kime>\S+?)'s balance of (?P<p>.+?) to (?P<a>.+?)\.$")
RE_ODE = re.compile(r"^(?P<kim>\S+) paid (?P<a>.+?) to (?P<kime>\S+)\. New balances: ")
RE_TAKAS = re.compile(r"^(?P<kim>\S+) exchanged (?P<a>.+?) for (?P<b>.+?) \[(?P<p>[^\]]+)\]\. New balances: ")


def gunluk_oku(plugins, ayar, simdi, gun):
    """operations.log: pencere içi akışlar + para birimi başına son bakiye (yalnızca bellekte, ada göre)."""
    yol = None
    for aday in (os.path.join(ayar["kok"], "operations.log"),
                 os.path.join(ayar["kok"], "veritabanı", "operations.log"),
                 os.path.join(ayar["kok"], "database", "operations.log")):
        if os.path.exists(aday):
            yol = aday
            break
    if not yol:
        return None, "ExcellentEconomy/operations.log yok"
    bicim = tarih_cozucu(ayar["tarih"])
    bas = simdi - dt.timedelta(days=gun)
    akis = {}   # para -> sayaçlar
    son = {}    # (para, ad) -> bakiye
    ilk = sonz = None
    satir = taninmayan = tarihsiz = 0

    def a(p):
        return akis.setdefault(p, {"verilen": 0.0, "alinan": 0.0, "odenen": 0.0, "islem": 0, "konsol_verilen": 0.0,
                                   "ayar": 0, "sifirla": 0, "takas": 0, "oyuncu_verilen": 0.0})

    with open(yol, encoding="utf-8", errors="replace") as f:
        for ham in f:
            m = RE_GUNLUK.match(ham)
            if not m:
                if ham.strip():
                    taninmayan += 1
                continue
            satir += 1
            try:
                zaman = dt.datetime.strptime(m.group("t"), bicim)
            except ValueError:
                zaman = None
                tarihsiz += 1
            para, g = m.group("para"), m.group("govde")
            ilk = zaman if zaman and (ilk is None or zaman < ilk) else ilk
            sonz = zaman if zaman and (sonz is None or zaman > sonz) else sonz
            pencere = zaman is not None and zaman >= bas
            x = None
            for rx, ad in ((RE_VER_HEPSI, "hepsi"), (RE_VER, "ver"), (RE_AL, "al"), (RE_AYAR, "ayar"),
                           (RE_SIFIR, "sifir"), (RE_ODE, "ode"), (RE_TAKAS, "takas")):
                x = rx.match(g)
                if x:
                    break
            if not x:
                taninmayan += 1
                continue
            d = x.groupdict()
            if ad in ("ver", "al", "ayar"):
                b = sayi_coz(d.get("b"))
                if b is not None:
                    son[(para, d["kime"])] = b
            elif ad == "sifir":
                son[(para, d["kime"])] = sayi_coz(d.get("a")) or 0.0
            if not pencere:
                continue
            s = a(para)
            s["islem"] += 1
            miktar = sayi_coz(d.get("a")) or 0.0
            if ad == "hepsi":
                tut = miktar * int(d["n"])
                s["verilen"] += tut
                if d["kim"].upper() == "CONSOLE":
                    s["konsol_verilen"] += tut
                else:
                    s["oyuncu_verilen"] += tut
            elif ad == "ver":
                s["verilen"] += miktar
                if d["kim"].upper() == "CONSOLE":
                    s["konsol_verilen"] += miktar
                else:
                    s["oyuncu_verilen"] += miktar
            elif ad == "al":
                s["alinan"] += miktar
            elif ad == "ayar":
                s["ayar"] += 1
            elif ad == "sifir":
                s["sifirla"] += 1
            elif ad == "ode":
                s["odenen"] += miktar
            elif ad == "takas":
                s["takas"] += 1
    notu = "%d satır (%s – %s)" % (satir, ilk.strftime("%Y-%m-%d") if ilk else "?", sonz.strftime("%Y-%m-%d") if sonz else "?")
    if taninmayan:
        notu += ", %d satır tanınmadı" % taninmayan
    if tarihsiz:
        notu += ", %d satırda tarih çözülemedi (Logs.DateFormat: %s)" % (tarihsiz, ayar["tarih"])
    return {"akis": akis, "son": son, "ilk": ilk, "son_z": sonz, "satir": satir}, notu


def bakiye_veritabani(plugins, ayar):
    """data.db: <önek>_users tablosu; sütunlar uuid, last_seen ve para birimi sütunları (jar: DataColumns)."""
    if ayar["tip"] != "SQLITE":
        return None, "veritabanı türü %s (Python yalnızca SQLite okur)" % ayar["tip"]
    yol = os.path.join(ayar["kok"], ayar["dosya"])
    if not os.path.exists(yol):
        return None, "%s yok" % ayar["dosya"]
    try:
        with GeciciKopya(yol) as con:
            t = tablo_bul(con, ayar["onek"] + "_", "users", ["uuid"])
            if not t:
                return None, "kullanıcı tablosu bulunamadı (tablolar: %s)" % ", ".join(tablolar(con)[:6])
            cols = sutunlar(con, t)
            sec = [c for c in cols if c.lower() in ("last_seen",)]
            birimler = {}
            for dosya, col in ayar["sutun"].items():
                real = sutun_adi(con, t, col)
                if real:
                    birimler[col] = real
            if not birimler:
                return None, "para birimi sütunu yok (sütunlar: %s)" % ", ".join(cols)
            secim = list(birimler.values()) + sec
            q = 'select %s from "%s"' % (", ".join('"%s"' % c for c in secim), t)
            satirlar = con.execute(q).fetchall()
    except (sqlite3.Error, OSError) as e:
        return None, "okunamadı (%s)" % e
    adlar = list(birimler.keys()) + (["__last_seen"] if sec else [])
    kay = []
    for r in satirlar:
        d = dict(zip(adlar, r))
        kay.append({"deger": {k: float(d[k] or 0) for k in birimler}, "gorulme": d.get("__last_seen")})
    return {"kayit": kay, "birimler": list(birimler)}, "%s: %d kullanıcı satırı, sütunlar %s" % (
        os.path.basename(yol), len(kay), ", ".join(birimler))


def cag_oku(plugins, lp_export, simdi_s):
    """uuid -> en yüksek çağ (1-6). LuckPerms yaml-storage / sqlite / dışa aktarım (json, json.gz)."""
    kok = os.path.join(plugins, "LuckPerms")
    if not os.path.isdir(kok) and not lp_export:
        return None, "LuckPerms klasörü yok"
    yontem = ""
    if os.path.exists(os.path.join(kok, "config.yml")):
        yontem = (yaml_deger(oku_metin(os.path.join(kok, "config.yml")), "storage-method") or "").lower()
        onek = yaml_deger(oku_metin(os.path.join(kok, "config.yml")), "table-prefix", "data") or "luckperms_"
    else:
        onek = "luckperms_"
    harita = {}

    def ekle(u, n):
        u = uuid_norm(u)
        if n and n > harita.get(u, 0):
            harita[u] = n
        else:
            harita.setdefault(u, 0)

    if lp_export:
        return _lp_export(lp_export, ekle, harita, simdi_s)
    # 1) dosya tabanlı (yaml-storage/users/<uuid>.yml)
    dizinler = glob.glob(os.path.join(kok, "*-storage", "users"))
    if dizinler and (yontem.startswith(("yaml", "json", "hocon", "toml")) or not yontem):
        if yontem.endswith("combined"):
            return None, "LuckPerms storage-method %s (birleşik dosya) desteklenmiyor; /lp export kullanın" % yontem
        rx = re.compile(r"group[\"']?[.:][ \t]*[\"']?cag-([1-6])\b|primary-?[gG]roup[\"']?:[ \t]*[\"']?cag-([1-6])\b")
        for e in os.scandir(dizinler[0]):
            try:
                t = oku_metin(e.path)
            except OSError:
                continue
            tier = [int(a or b) for a, b in rx.findall(t)]
            ekle(os.path.splitext(e.name)[0], max(tier) if tier else 0)
        return harita, "%s: %d kullanıcı dosyası" % (os.path.basename(os.path.dirname(dizinler[0])), len(harita))
    # 2) SQLite
    sqlite_dosyalari = sorted(set(glob.glob(os.path.join(kok, "*.sqlite")) + glob.glob(os.path.join(kok, "*sqlite*.db"))))
    if yontem in ("sqlite", "") or sqlite_dosyalari:
        dosyalar = sqlite_dosyalari
        if dosyalar:
            try:
                with GeciciKopya(dosyalar[0]) as con:
                    tp = tablo_bul(con, onek, "user_permissions", ["uuid", "permission", "value", "expiry"])
                    tk = tablo_bul(con, onek, "players", ["uuid", "primary_group"])
                    if not tp:
                        return None, "SQLite'ta user_permissions tablosu yok"
                    for u, perm, deger, exp in con.execute(
                            'select uuid, permission, value, expiry from "%s" where permission like ?' % tp,
                            ("group.cag-%",)):
                        m = re.fullmatch(r"group\.cag-([1-6])", perm or "")
                        if m and deger and (not exp or exp > simdi_s):
                            ekle(u, int(m.group(1)))
                    if tk:
                        for u, pg in con.execute('select uuid, primary_group from "%s"' % tk):
                            m = re.fullmatch(r"cag-([1-6])", pg or "")
                            ekle(u, int(m.group(1)) if m else 0)
                return harita, "%s: %d kullanıcı" % (os.path.basename(dosyalar[0]), len(harita))
            except (sqlite3.Error, OSError) as e:
                return None, "SQLite okunamadı (%s)" % e
    # 3) H2 / MySQL: doğrudan okunamaz. Elde bir dışa aktarım varsa onu kullan.
    adaylar = []
    for p in glob.glob(os.path.join(kok, "*.json.gz")) + glob.glob(os.path.join(kok, "*.json")):
        adaylar.append((os.path.getmtime(p), p))
    for _, p in sorted(adaylar, reverse=True):
        v, n = _lp_export(p, ekle, harita, simdi_s, sessiz=True)
        if v is not None:
            gun = (simdi_s - os.path.getmtime(p)) / 86400.0
            return v, n + " (dışa aktarım %.0f gün önceki; güncel değilse /lp export yenileyin)" % max(gun, 0)
    return None, ("LuckPerms storage-method '%s': H2/MySQL Python ile okunamaz. Konsolda `lp export cag` çalıştırıp "
                  "--lp-export plugins/LuckPerms/cag.json.gz verin (ya da yaml/sqlite'a geçin)" % (yontem or "?"))


def _lp_export(yol, ekle, harita, simdi_s, sessiz=False):
    try:
        ac = gzip.open if yol.endswith(".gz") else open
        with ac(yol, "rt", encoding="utf-8", errors="replace") as f:
            veri = json.load(f)
    except (OSError, ValueError) as e:
        return None, "dışa aktarım okunamadı (%s)" % e
    kul = veri.get("users") if isinstance(veri, dict) else None
    if not isinstance(kul, dict) or not kul:
        return None, "dışa aktarımda 'users' yok (/lp export ... --without-users kullanılmış olabilir)"
    for u, d in kul.items():
        n = 0
        for nd in d.get("nodes", []):
            m = re.fullmatch(r"group\.cag-([1-6])", str(nd.get("key", "")))
            exp = nd.get("expiry")
            if m and nd.get("value", True) and (not exp or exp > simdi_s):
                n = max(n, int(m.group(1)))
        m = re.fullmatch(r"cag-([1-6])", str(d.get("primaryGroup", "")))
        if m:
            n = max(n, int(m.group(1)))
        ekle(u, n)
    return harita, "LuckPerms dışa aktarımı: %d kullanıcı" % len(harita)


def jobs_oku(plugins, simdi, aktif_gun, gun):
    kok = os.path.join(plugins, "Jobs")
    gen = os.path.join(kok, "generalConfig.yml")
    metin = oku_metin(gen) if os.path.exists(gen) else ""
    yontem = (yaml_deger(metin, "method", "storage") or "sqlite").lower()
    onek = yaml_deger(metin, "table-prefix", "mysql") or "jobs_"
    log_acik = (yaml_deger(metin, "Use", "Logging") or "false").lower() == "true"
    if yontem != "sqlite":
        return None, "Jobs depolama yöntemi %s (Python yalnızca SQLite okur)" % yontem
    yol = os.path.join(kok, "jobs.sqlite.db")
    if not os.path.exists(yol):
        return None, "Jobs/jobs.sqlite.db yok"
    try:
        with GeciciKopya(yol) as con:
            tu = tablo_bul(con, onek, "users", ["id", "player_uuid"])
            tj = tablo_bul(con, onek, "jobs", ["userid", "level"])
            tn = tablo_bul(con, onek, "jobNames", ["id", "name"])
            tl = tablo_bul(con, onek, "log", ["userid", "time", "money"])
            if not tu or not tj:
                return None, "users/jobs tabloları yok (tablolar: %s)" % ", ".join(tablolar(con)[:8])
            seen_c = sutun_adi(con, tu, "seen")
            kul = {}
            for r in con.execute('select id, %s from "%s"' % ('"%s"' % seen_c if seen_c else "NULL", tu)):
                kul[r[0]] = r[1]
            adlar = {}
            if tn:
                for i, n in con.execute('select id, name from "%s"' % tn):
                    adlar[i] = n
            job_c, jobid_c = sutun_adi(con, tj, "job"), sutun_adi(con, tj, "jobid")
            sel = 'select userid, level%s%s from "%s"' % (', "%s"' % job_c if job_c else ", NULL",
                                                          ', "%s"' % jobid_c if jobid_c else ", NULL", tj)
            satirlar = []
            for uid, lv, job, jid in con.execute(sel):
                ad = job if job else adlar.get(jid, "?")
                satirlar.append((uid, int(lv or 0), ad))
            log = None
            if tl:
                log = _jobs_log(con, tl, simdi, gun, kul, aktif_gun)
    except (sqlite3.Error, OSError) as e:
        return None, "okunamadı (%s)" % e
    esik = (simdi - dt.timedelta(days=aktif_gun)).timestamp() * 1000
    kayit = []
    for uid, lv, ad in satirlar:
        seen = kul.get(uid)
        kayit.append({"uid": uid, "seviye": lv, "meslek": ad, "aktif": (seen is not None and seen >= esik) if seen else None})
    return {"kayit": kayit, "oyuncu": len(kul), "log": log, "log_acik": log_acik, "seen_var": bool(seen_c)}, \
        "%d meslek satırı, %d oyuncu; ödeme günlüğü: %s" % (
            len(kayit), len(kul), ("var (%s)" % ("Logging.Use açık" if log_acik else "Logging.Use kapalı, tablo eski")) if tl else "tablo yok")


def _jobs_log(con, tl, simdi, gun, kul, aktif_gun):
    bas = (simdi - dt.timedelta(days=gun)).date()
    toplam, kisi, satir = 0.0, {}, 0
    for uid, zaman, para in con.execute('select userid, time, money from "%s"' % tl):
        g = _jobs_gun(zaman)
        if g is None or g < bas:
            continue
        satir += 1
        toplam += float(para or 0)
        kisi[uid] = kisi.get(uid, 0.0) + float(para or 0)
    return {"toplam": toplam, "kazanan": len(kisi), "medyan": statistics.median(kisi.values()) if kisi else 0.0,
            "satir": satir, "gun": gun}


def _jobs_gun(v):
    """Jobs günlüğü `time` sütunu: CMILib timeInInt (YYMMdd); ayrıca yyyymmdd ve epoch (s/ms) tanınır."""
    try:
        v = int(v)
        if v >= 1e11:
            return dt.datetime.fromtimestamp(v / 1000.0).date()
        if v >= 1e9:
            return dt.datetime.fromtimestamp(v).date()
        if 19000101 <= v <= 21001231:
            return dt.date(v // 10000, v // 100 % 100, v % 100)
        if 0 < v < 1000000:
            return dt.date(2000 + v // 10000, v // 100 % 100, v % 100)
    except (ValueError, OverflowError, OSError):
        pass
    return None


def oyun_suresi_oku(sunucu):
    """world/stats/*.json toplam oyun süresi (saat). Anahtar: minecraft:play_time (eski sürümlerde play_one_minute)."""
    dunya = "world"
    sp = os.path.join(sunucu, "server.properties")
    if os.path.exists(sp):
        m = re.search(r"^level-name=(.*)$", oku_metin(sp), re.M)
        if m and m.group(1).strip():
            dunya = m.group(1).strip()
    adaylar = [os.path.join(sunucu, dunya, "stats"), os.path.join(sunucu, dunya, "players", "stats")]
    d = next((a for a in adaylar if os.path.isdir(a)), None)
    if not d:
        return None, "%s/stats klasörü yok" % dunya
    toplam, adet = 0, 0
    for p in glob.glob(os.path.join(d, "*.json")):
        try:
            with open(p, encoding="utf-8", errors="replace") as f:
                c = json.load(f).get("stats", {}).get("minecraft:custom", {})
        except (OSError, ValueError):
            continue
        tick = c.get("minecraft:play_time", c.get("minecraft:play_one_minute"))
        if tick is not None:
            toplam += int(tick)
            adet += 1
    if not adet:
        return None, "stats dosyalarında play_time yok"
    return {"saat": toplam / 72000.0, "oyuncu": adet}, "%d oyuncu istatistiği" % adet


def axtrade_oku(plugins, simdi, gun):
    d = os.path.join(plugins, "AxTrade", "logs")
    if not os.path.isdir(d):
        return None, "AxTrade/logs yok"
    bas = (simdi - dt.timedelta(days=gun)).date()
    s = {"basladi": 0, "iptal": 0, "tamam": 0, "vergi": {}, "dosya": 0}
    rx_vergi = re.compile(r"([^,\[\]|:]+?):[ \t]*([^\s(,\]]+)[ \t]*\(\+ tax:[ \t]*([^)]+)\)")
    for p in glob.glob(os.path.join(d, "*.log")):
        try:
            g = dt.datetime.strptime(os.path.basename(p)[:-4], "%Y-%m-%d").date()
        except ValueError:
            continue
        if g < bas:
            continue
        s["dosya"] += 1
        for ham in oku_metin(p).splitlines():
            govde = re.sub(r"^\[[0-9:]+\]\s*", "", ham)
            if govde.startswith("Started:"):
                s["basladi"] += 1
            elif govde.startswith("Aborted:"):
                s["iptal"] += 1
            elif "[Currencies:" in govde:
                s["tamam"] += 1
                for etiket, tutar, vergi in rx_vergi.findall(govde):
                    v = sayi_coz(vergi)
                    if v is not None:
                        k = etiket.strip()
                        s["vergi"][k] = s["vergi"].get(k, 0.0) + v
    return s, "%d günlük dosyası" % s["dosya"]


def essentials_ticaret_logu(plugins):
    p = os.path.join(plugins, "Essentials", "trade.log")
    if not os.path.exists(p):
        return None, "Essentials/trade.log yok (economy-log-enabled kapalı olabilir)"
    with open(p, encoding="utf-8", errors="replace") as f:
        n = sum(1 for _ in f)
    return {"satir": n}, "%d satır; sütun biçimi doğrulanamadığı için yalnızca sayıldı" % n


def pa_oku(plugins):
    kok = os.path.join(plugins, "PlayerAuctions")
    if not os.path.isdir(kok):
        return None, "PlayerAuctions klasörü yok"
    dosyalar = []
    for kok_, _, fs in os.walk(kok):
        for f in fs:
            if f.lower().endswith((".db", ".sqlite")) and "backup" not in kok_.lower():
                dosyalar.append(os.path.join(kok_, f))
    if not dosyalar:
        return None, "SQLite dosyası yok (MySQL ya da veri henüz yok)"
    sonuc = {}
    try:
        with GeciciKopya(sorted(dosyalar)[0]) as con:
            for t in tablolar(con):
                if t.lower().startswith("sqlite_"):
                    continue
                sonuc[t] = con.execute('select count(*) from "%s"' % t.replace('"', '""')).fetchone()[0]
    except (sqlite3.Error, OSError) as e:
        return None, "okunamadı (%s)" % e
    return {"tablolar": sonuc}, "%d tablo; tablo/sütun adları jar'dan doğrulanamadığı için yalnızca satır sayısı" % len(sonuc)


# --------------------------------------------------------------------------------------------------
# Geçmiş CSV
# --------------------------------------------------------------------------------------------------
def csv_oku(yol):
    if not yol or not os.path.exists(yol):
        return []
    with open(yol, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def csv_yaz(yol, eski, satir):
    """Aynı tarihli satırı değiştirir (günde birden çok çalıştırma tekrar satır eklemez); yeni sütunları birleştirir."""
    satirlar = [r for r in eski if r.get("tarih") != satir["tarih"]] + [satir]
    alanlar = []
    for r in satirlar:
        for k in r:
            if k not in alanlar:
                alanlar.append(k)
    tmp = yol + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=alanlar, extrasaction="ignore", restval="")
        w.writeheader()
        w.writerows(satirlar)
    os.replace(tmp, yol)


def sayi_al(satir, anahtar):
    try:
        v = satir.get(anahtar, "")
        return float(v) if v not in ("", None) else None
    except ValueError:
        return None


# --------------------------------------------------------------------------------------------------
# Hesap
# --------------------------------------------------------------------------------------------------
def hesapla(a):
    V = {"kaynaklar": [], "notlar": [], "onerler": []}
    simdi = a.simdi
    sunucu = a.sunucu
    plugins = os.path.join(sunucu, "plugins")
    if not os.path.isdir(plugins):
        plugins = sunucu  # --sunucu doğrudan plugins klasörünü göstermiş olabilir
    V["simdi"] = simdi
    simdi_ms, simdi_s = simdi.timestamp() * 1000, simdi.timestamp()
    aktif_esik = simdi_ms - a.aktif_gun * 86400000.0

    def kayit(ad, not_, veri):
        V["kaynaklar"].append((ad, "okundu" if veri is not None else "veri yok", not_))

    # --- Essentials ---
    ess, n = essentials_oku(plugins)
    kayit("Essentials userdata (⛃ bakiye)", n, ess)
    V["ess"] = ess
    tum = aktif7 = aktif = None
    if ess:
        k = ess["kayit"]
        gor = [r for r in k if r["gorulme"]]
        tum = [r["para"] for r in k]
        if gor:
            aktif = [r for r in k if r["gorulme"] and r["gorulme"] >= aktif_esik]
            aktif7 = sum(1 for r in k if r["gorulme"] and r["gorulme"] >= simdi_ms - 7 * 86400000.0)
        V["hesap"] = len(k)
        V["aktif30"] = len(aktif) if aktif is not None else None
        V["aktif7"] = aktif7
        V["ozet_tum"] = ozet(tum)
        V["ozet_aktif"] = ozet([r["para"] for r in aktif]) if aktif else None
    # --- LuckPerms ---
    lp, n = cag_oku(plugins, a.lp_export, simdi_s)
    kayit("LuckPerms (çağ grubu)", n, lp)
    V["cag_haritasi"] = lp
    V["cag_tum"] = V["cag_aktif"] = None
    if lp is not None:
        def say(uuidler):
            c = {i: 0 for i in range(0, 7)}
            for u in uuidler:
                c[lp.get(u, 0)] += 1
            return c
        if ess:
            V["cag_tum"] = say([r["uuid"] for r in ess["kayit"]])
            if aktif:
                V["cag_aktif"] = say([r["uuid"] for r in aktif])
            V["cag_taban"] = "Essentials hesapları"
        else:
            V["cag_tum"] = say(lp.keys())
            V["cag_taban"] = "LuckPerms kullanıcıları (Essentials yok)"
    # --- ExcellentEconomy ---
    ayar = ee_ayar(plugins) if os.path.isdir(os.path.join(plugins, "ExcellentEconomy")) else None
    V["ee"] = {"akis": None, "bakiye": None, "bakiye_kaynak": None}
    if ayar is None:
        kayit("ExcellentEconomy veritabanı (Ruh, Parça)", "ExcellentEconomy klasörü yok", None)
        kayit("ExcellentEconomy operations.log", "ExcellentEconomy klasörü yok", None)
    else:
        db, n = bakiye_veritabani(plugins, ayar)
        kayit("ExcellentEconomy veritabanı (Ruh, Parça)", n, db)
        gl, n2_ = gunluk_oku(plugins, ayar, simdi, a.gun)
        kayit("ExcellentEconomy operations.log", n2_, gl)
        V["ee"]["akis"] = gl["akis"] if gl else None
        V["ee"]["gunluk_aralik"] = (gl["ilk"], gl["son_z"]) if gl else None
        if db:
            V["ee"]["bakiye"] = db["kayit"]
            V["ee"]["bakiye_kaynak"] = "veritabanı"
        elif gl and gl["son"]:
            kul = {}
            for (para, ad), b in gl["son"].items():
                kul.setdefault(ad, {})[para] = b
            V["ee"]["bakiye"] = [{"deger": d, "gorulme": None} for d in kul.values()]
            V["ee"]["bakiye_kaynak"] = "günlük (yalnızca günlükte işlemi olan oyuncular, son 'New balance' değeri)"
        V["ee"]["ayar"] = ayar
    # --- Şans Spawner (Akçe harcaması, ayrı doğrudan ölçüm) ---
    sp, n = spawner.sans_spawner_oku(plugins, simdi, a.gun)
    kayit("SansSpawner işlem günlüğü (⛃ harcama)", n, sp)
    V["sans_spawner"] = sp
    # --- Jobs ---
    jb, n = jobs_oku(plugins, simdi, a.aktif_gun, a.gun)
    kayit("Jobs SQLite (seviyeler, ödeme günlüğü)", n, jb)
    V["jobs"] = jb
    # --- Oyun süresi ---
    st, n = oyun_suresi_oku(sunucu)
    kayit("world/stats (oyun süresi)", n, st)
    V["stats"] = st
    # --- Ticaret günlükleri ---
    ax, n = axtrade_oku(plugins, simdi, a.gun)
    kayit("AxTrade günlükleri", n, ax)
    V["axtrade"] = ax
    tl, n = essentials_ticaret_logu(plugins)
    kayit("Essentials trade.log", n, tl)
    V["trade_log"] = tl
    pa, n = pa_oku(plugins)
    kayit("PlayerAuctions veritabanı", n, pa)
    V["pa"] = pa
    return V


def gosterge(V, a, onceki):
    """Hedef karşılaştırması: kişi başı büyüme, para arzı değişimi, yutak/kaynak, saatlik kazanç, Kadim payı."""
    G = {}
    simdi = V["simdi"]
    os_a = V.get("ozet_aktif") or V.get("ozet_tum")
    G["taban_aktif"] = "aktif, son %d gün" % a.aktif_gun if V.get("ozet_aktif") else "tüm hesaplar"
    G["kisi_basi"] = os_a["ort"] if os_a else None
    G["medyan"] = os_a["medyan"] if os_a else None
    G["arz"] = V["ozet_tum"]["toplam"] if V.get("ozet_tum") else None
    # önceki satır
    G["onceki"] = None
    G["gun_farki"] = None
    if onceki:
        try:
            z = dt.datetime.fromisoformat(onceki["zaman"])
            G["gun_farki"] = max((simdi - z).total_seconds() / 86400.0, 0.5)
            G["onceki"] = onceki
        except (KeyError, ValueError):
            pass
    G["arz_degisim"] = G["arz_degisim_yuzde"] = G["buyume"] = G["medyan_buyume"] = G["arz_degisim7"] = None
    if G["onceki"]:
        k = 7.0 / G["gun_farki"]
        pa_ = sayi_al(onceki, "arz_toplam")
        if G["arz"] is not None and pa_ is not None:
            G["arz_degisim"] = G["arz"] - pa_
            G["arz_degisim7"] = G["arz_degisim"] * k
            G["arz_degisim_yuzde"] = (G["arz"] / pa_ - 1) * 100 * k if pa_ else None
        pk = sayi_al(onceki, "kisi_basi_ort_aktif")
        if G["kisi_basi"] is not None and pk:
            G["buyume"] = (G["kisi_basi"] / pk - 1) * 100 * k
        pm = sayi_al(onceki, "bakiye_medyan_aktif")
        if G["medyan"] is not None and pm:
            G["medyan_buyume"] = (G["medyan"] / pm - 1) * 100 * k
    # Kadim payı (aktif tabanlı; yoksa tümü)
    cag = V.get("cag_aktif") or V.get("cag_tum")
    G["kadim"] = None
    G["w_agirlikli"] = None
    if cag:
        top = sum(cag.values())
        if top:
            G["kadim"] = cag[6] / top * 100
            # atanmamış (0) oyuncular Çakıl sayılır
            G["w_agirlikli"] = sum((cag[e] + (cag[0] if e == 1 else 0)) * w_hedef(e) for e in range(1, 7)) / top
    # kaynak (⛃/hafta)
    jb = V.get("jobs")
    meslek7 = None
    if jb and jb.get("log") and jb["log"]["satir"]:
        meslek7 = jb["log"]["toplam"] * 7.0 / jb["log"]["gun"]
    G["meslek7"] = meslek7
    kaynak7, kaynak_not = None, None
    if a.kaynak_elle is not None:
        kaynak7, kaynak_not = a.kaynak_elle * 7.0 / a.gun, "elle verilen (--kaynak-elle)"
    elif meslek7:
        kaynak7 = meslek7 / a.meslek_payi
        kaynak_not = "Jobs ödeme günlüğü ÷ meslek payı %s" % n2(a.meslek_payi)
    G["kaynak7"], G["kaynak_not"] = kaynak7, kaynak_not
    G["yutak7"] = G["oran"] = None
    if kaynak7 and G["arz_degisim7"] is not None:
        G["yutak7"] = kaynak7 - G["arz_degisim7"]
        G["oran"] = G["yutak7"] / kaynak7
    # Şans Spawner çekimleri Essentials arz değişimine zaten yansır.
    # Ayrı gözlem kalemi: kaynak7/yutak7/oran hesaplarına eklenmez.
    sp = V.get("sans_spawner")
    G["sans_spawner_harcama7"] = sp["harcama7"] if sp is not None else None
    G["sans_spawner_yutak_payi"] = None
    if (sp and G["gun_farki"] == sp["gun"] and G["yutak7"] is not None
            and math.isfinite(G["yutak7"]) and G["yutak7"] > 0
            and not sp["bozuk_satir"] and not sp["bilinmeyen_sonuc"]):
        # Yuvarlanmış haftalık tutar yerine ham pencere değerini kullan.
        G["sans_spawner_yutak_payi"] = 100 * float(sp["harcama"]) * 7 / sp["gun"] / G["yutak7"]
    # saatlik kazanç (ortalama tahmini)
    G["saat7"] = G["saatlik"] = G["saatlik_oran"] = None
    st = V.get("stats")
    if st and G["onceki"]:
        ps = sayi_al(onceki, "oyun_saati_toplam")
        if ps is not None:
            G["saat7"] = (st["saat"] - ps) * 7.0 / G["gun_farki"]
    if G["saat7"] and G["saat7"] > 0 and kaynak7 and G["w_agirlikli"]:
        G["saatlik"] = kaynak7 / G["saat7"]
        G["saatlik_oran"] = G["saatlik"] / G["w_agirlikli"]
    # Ruh akışı
    G["ruh_oran"] = None
    ak = V["ee"].get("akis")
    if ak and "souls" in ak and ak["souls"]["verilen"] > 0:
        G["ruh_oran"] = ak["souls"]["alinan"] / ak["souls"]["verilen"]
    return G


def durum_ve_oneri(V, G, a, denge):
    """(satırlar, öneriler). satır = (gösterge, ölçülen, hedef, durum)."""
    S, O = [], []
    capa = denge.get("capa_saatlik_emek")
    satis = denge.get("satis_orani")
    # 1) yutak / kaynak
    r = G["oran"]
    if r is None:
        gerekce = "önceki CSV satırı yok" if not G["onceki"] else "kaynak ölçülemedi (Jobs ödeme günlüğü kapalı; --kaynak-elle verin)"
        S.append(("Yutak / kaynak (⛃, tahmini)", "veri yok (%s)" % gerekce, "0,70–0,95", "VERİ YOK"))
    else:
        if H["oran_alt"] <= r <= H["oran_ust"]:
            d = "TAMAM"
        elif H["oran_ayar_alt"] <= r < H["oran_alt"] or H["oran_ust"] < r <= H["oran_ayar_ust"]:
            d = "İZLE"
        else:
            d = "SAPMA"
        S.append(("Yutak / kaynak (⛃, tahmini)", n2(r), "0,70–0,95", d))
        if r < H["oran_ayar_alt"]:
            O.append("Yutak / kaynak %s < 0,60: `denge.yml → yari_omur` değerlerini %%15 düşürün (§10). Not: `yari_omur` ve `capa` "
                     "yalnızca otomasyon gelirini etkiler (SONRAKI_ADIMLAR §2); önce kaynağın ölçümünü (meslek payı varsayımı) doğrulayın." % n2(r))
        elif r > H["oran_ayar_ust"]:
            O.append("Yutak / kaynak %s > 1,0: `denge.yml → satis_orani` +0,05 (%s → %s) (§10)." % (
                n2(r), n2(satis) if satis else "şu anki değer", n2(satis + 0.05) if satis else "+0,05"))
        elif d == "İZLE":
            O.append("Yutak / kaynak %s hedef bandının dışında ama ayar eşiğinde (0,60 / 1,0) değil: ayar yapmayın, bir hafta daha izleyin." % n2(r))
    # 2) kişi başı büyüme
    g = G["buyume"]
    if g is None:
        S.append(("Kişi başı para büyümesi (haftalık)", "veri yok (önceki CSV satırı yok)", "< %12", "VERİ YOK"))
    else:
        d = "SAPMA" if g >= H["buyume"] else ("İZLE" if g >= 0.8 * H["buyume"] else "TAMAM")
        S.append(("Kişi başı para büyümesi (haftalık)", yz(g), "< %12", d))
        if d == "SAPMA":
            yeni = ""
            if capa:
                yeni = " (%s → %s)" % (n0(capa), n0(capa * 0.9))
            O.append("Kişi başı büyüme %s ≥ %%12: `denge.yml → capa_saatlik_emek` −%%10%s (§10); sonra `python kaynak/generator.py && python kaynak/egriler.py`. "
                     "Açılışın ilk haftalarında büyüme model gereği yüksektir (S47: %%37 → hedef %%12'ye yaklaşır); en az iki hafta üst üste ise ayarlayın." % (yz(g), yeni))
        elif d == "İZLE":
            O.append("Kişi başı büyüme %s hedefe yakın (< %%12): izleyin." % yz(g))
    # 3) saatlik kazanç
    sr = G["saatlik_oran"]
    if sr is None:
        S.append(("Saatlik kazanç / W(e) (ortalama tahmini)", "veri yok (Jobs günlüğü, world/stats ve önceki satır gerekir)", "W(e) ± %20", "VERİ YOK"))
    else:
        fark = (sr - 1) * 100
        d = "TAMAM" if abs(fark) <= 20 else "SAPMA"
        S.append(("Saatlik kazanç / W(e) (ortalama tahmini)", "%s ⛃/sa, W ağırlıklı %s (%s)" % (n0(G["saatlik"]), n0(G["w_agirlikli"]), ("+" if fark >= 0 else "−") + yz(abs(fark), 0)),
                  "W(e) ± %20", d))
        if d == "SAPMA":
            O.append("Saatlik kazanç W(e)'nin %s %s: ilgili kategorinin T değerlerini güncelleyin (§10). Kazanç yüksekse emek çapasını/T'yi aşağı, "
                     "düşükse yukarı çekin. Bu ölçüm ortalama ve meslek payı varsayımına bağlıdır; medyanı oyun içinde `/baltop` ile doğrulayın." % (
                         ("üstünde" if fark > 0 else "altında"), yz(abs(fark), 0)))
    # 4) Kadim
    k = G["kadim"]
    if k is None:
        S.append(("Çağ piramidi: Kadim payı", "veri yok (LuckPerms çağ grupları okunamadı)", "≤ %8", "VERİ YOK"))
    else:
        d = "TAMAM" if k <= H["kadim"] else "SAPMA"
        S.append(("Çağ piramidi: Kadim payı", yz(k), "≤ %8", d))
        if d == "SAPMA":
            O.append("Kadim payı %s > %%8: `denge.yml → çağlar → saat_yuku` değerlerini artırın (§10; Kadim 66, önce S42 notuna bakın) ve Mühür bedelini gözden geçirin." % yz(k))
    # bilgi göstergeleri
    ee = V["ee"]
    if ee.get("bakiye"):
        souls = sorted([r["deger"]["souls"] for r in ee["bakiye"] if "souls" in r["deger"]], reverse=True)
        if len(souls) > 10 and sum(souls) > 0:
            p10 = sum(souls[:10]) / sum(souls) * 100
            d = "İZLE" if p10 > 50 else "BİLGİ"
            S.append(("Ruh: en zengin 10'un payı", yz(p10, 0), "model %40 (bilgi; §10'da hedef yok)", d))
            if p10 > 50:
                O.append("En zengin 10 oyuncu Ruh'un %s'ini tutuyor (model %%40): boss Ruh değerini düşürmeyi (S27: 300 / 500 son vuruşa) ve Mühür bedelini değerlendirin.")
                O[-1] = O[-1] % yz(p10, 0)
    if G["ruh_oran"] is not None:
        S.append(("Ruh: alınan / verilen (hafta)", n2(G["ruh_oran"]), "bilgi (hedef yok)", "BİLGİ"))
    if not O:
        O.append("Ölçülebilen göstergelerde ayar eşiğini aşan sapma yok; ayar önerilmiyor." if any(s[3] != "VERİ YOK" for s in S)
                 else "Hiçbir hedef göstergesi ölçülemedi; önce veri kaynaklarını tamamlayın (aşağıdaki 'Veri kaynakları' tablosu).")
    return S, O


# --------------------------------------------------------------------------------------------------
# Rapor
# --------------------------------------------------------------------------------------------------
def tablo(basliklar, satirlar):
    t = ["| " + " | ".join(basliklar) + " |", "|" + "|".join("---" for _ in basliklar) + "|"]
    for s in satirlar:
        t.append("| " + " | ".join(str(x) for x in s) + " |")
    return "\n".join(t)


def bakiye_tablosu(V):
    """Tüm hesaplar | aktif sütunları."""
    t, ak = V.get("ozet_tum"), V.get("ozet_aktif")
    if not t:
        return "_veri yok_"
    satir = [("Hesap sayısı", n0(t["n"]), n0(ak["n"]) if ak else "—"),
             ("Toplam ⛃", n0(t["toplam"]), n0(ak["toplam"]) if ak else "—"),
             ("Ortalama", n0(t["ort"]), n0(ak["ort"]) if ak else "—"),
             ("**Medyan**", "**%s**" % n0(t["medyan"]), "**%s**" % n0(ak["medyan"]) if ak else "—"),
             ("P10", n0(t["p10"]), n0(ak["p10"]) if ak else "—"),
             ("P25", n0(t["p25"]), n0(ak["p25"]) if ak else "—"),
             ("P75", n0(t["p75"]), n0(ak["p75"]) if ak else "—"),
             ("**P90**", "**%s**" % n0(t["p90"]), "**%s**" % n0(ak["p90"]) if ak else "—"),
             ("**P99**", "**%s**" % n0(t["p99"]), "**%s**" % n0(ak["p99"]) if ak else "—"),
             ("En yüksek", n0(t["maks"]), n0(ak["maks"]) if ak else "—"),
             ("1 500 ⛃ altı", n0(t["alti1500"]), n0(ak["alti1500"]) if ak else "—"),
             ("100 000 ⛃ üstü", n0(t["ustu1e5"]), n0(ak["ustu1e5"]) if ak else "—"),
             ("1 000 000 ⛃ üstü", n0(t["ustu1e6"]), n0(ak["ustu1e6"]) if ak else "—")]
    return tablo(["Gösterge", "Tüm hesaplar", "Aktif"], satir)


def rapor(V, G, S, O, a, denge):
    L = []
    ek = L.append
    ek("# Haftalık ekonomi ölçümü · %s" % V["simdi"].strftime("%Y-%m-%d"))
    ek("")
    ek("> Üretim: `araclar/ekonomi_olcum.py` (sürüm %d) · %s · pencere: son %d gün, aktif oyuncu: son %d gün içinde giriş yapan. "
       "Rapora ad ve UUID yazılmaz, yalnızca toplu sayılar." % (SURUM, V["simdi"].strftime("%Y-%m-%d %H:%M"), a.gun, a.aktif_gun))
    ek("")
    ek("## Özet: göstergeler ve tasarım hedefi (§10)")
    ek("")
    ek(tablo(["Gösterge", "Ölçülen", "Hedef", "Durum"], S))
    ek("")
    ek("## Ayar önerileri")
    ek("")
    for o in O:
        ek("- " + o)
    ek("")
    # --- 1 ---
    ek("## 1 · Oyuncular ve ⛃ bakiye")
    ek("")
    if V.get("ess"):
        ek("Hesap: **%s** · son 7 günde görülen: %s · son %d günde görülen: %s." % (
            n0(V["hesap"]), n0(V["aktif7"]) if V["aktif7"] is not None else "veri yok (zaman damgası yok)",
            a.aktif_gun, n0(V["aktif30"]) if V["aktif30"] is not None else "veri yok"))
        ek("")
        ek(bakiye_tablosu(V))
        if V.get("aktif30") is None:
            ek("")
            ek("_Userdata'da `timestamps` bulunamadı: aktif sütunu ve aktif tabanlı göstergeler tüm hesaplarla hesaplandı._")
    else:
        ek("_veri yok (Essentials userdata okunamadı)_")
    ek("")
    # --- 2 ---
    ek("## 2 · Para arzı ve haftalık değişim")
    ek("")
    if G["arz"] is None:
        ek("_veri yok_")
    else:
        satir = [("Toplam para arzı (tüm hesaplar)", n0(G["arz"]) + " ⛃"),
                 ("Kişi başı ortalama (%s)" % G["taban_aktif"], n0(G["kisi_basi"]) + " ⛃"),
                 ("Medyan (%s)" % G["taban_aktif"], n0(G["medyan"]) + " ⛃")]
        if G["onceki"]:
            satir += [("Önceki ölçüm", "%s (%s gün önce)" % (G["onceki"].get("tarih", "?"), n1(G["gun_farki"]))),
                      ("Arz değişimi (ham)", ("+" if G["arz_degisim"] >= 0 else "") + n0(G["arz_degisim"]) + " ⛃" if G["arz_degisim"] is not None else "veri yok"),
                      ("Arz değişimi (haftaya çevrilmiş)", (("+" if G["arz_degisim_yuzde"] >= 0 else "") + yz(G["arz_degisim_yuzde"])) if G["arz_degisim_yuzde"] is not None else "veri yok"),
                      ("**Kişi başı büyüme (haftalık)**", "**%s**" % ((("+" if G["buyume"] >= 0 else "") + yz(G["buyume"])) if G["buyume"] is not None else "veri yok")),
                      ("Medyan büyümesi (haftalık)", (("+" if G["medyan_buyume"] >= 0 else "") + yz(G["medyan_buyume"])) if G["medyan_buyume"] is not None else "veri yok")]
        else:
            satir.append(("Önceki ölçüm", "yok (ilk satır; `--csv` ile geçmiş tutun)"))
        ek(tablo(["Gösterge", "Değer"], satir))
        ek("")
        ek("_Arz değişimi yeni hesapların başlangıç parasını ve pasif hesapları da içerir. 'Haftaya çevrilmiş' değerler `7 / gün farkı` ile ölçeklenir._")
    ek("")
    # --- 3 ---
    ek("## 3 · Çağ dağılımı")
    ek("")
    cag = V.get("cag_aktif") or V.get("cag_tum")
    if cag is None:
        ek("_veri yok (LuckPerms okunamadı; bkz. Veri kaynakları)_")
    else:
        taban = "aktif" if V.get("cag_aktif") else "tüm"
        ek("Taban: %s (%s). `cag-1…6` grubu olmayan oyuncular Çakıl sayılır (ilk girişte `parent add cag-1` verilir; atanmamışlar ayrıca gösterilir)." % (V["cag_taban"], taban))
        ek("")
        top = sum(cag.values()) or 1
        tum = V.get("cag_tum")
        satir = []
        for e in range(1, 7):
            sayi = cag[e] + (cag[0] if e == 1 else 0)
            satir.append(("%s (cag-%d)" % (CAG_AD[e], e), n0(sayi), yz(sayi / top * 100),
                          (n0(tum[e] + (tum[0] if e == 1 else 0)) if tum else "—"), n0(w_hedef(e)) + " ⛃/sa"))
        ek(tablo(["Çağ", "Oyuncu (%s)" % taban, "Pay", "Oyuncu (tüm)", "Hedef W(e)"], satir))
        if cag[0]:
            ek("")
            ek("Çakıl'a eklenen, çağ grubu olmayan oyuncu: %s." % n0(cag[0]))
    ek("")
    # --- 4 ---
    ek("## 4 · Ruh ✧ ve Kadim Parça ⚜")
    ek("")
    bk = V["ee"].get("bakiye")
    if bk:
        ek("Bakiye kaynağı: %s." % V["ee"]["bakiye_kaynak"])
        ek("")
        satir = []
        for bir, ad in (("souls", "Ruh ✧"), ("parca", "Kadim Parça ⚜"), ("coins", "Altın")):
            v = [r["deger"][bir] for r in bk if bir in r["deger"]]
            if not v:
                continue
            o = ozet(v)
            s = sorted(v, reverse=True)
            toplam = sum(s)
            ilk10 = "%s (%s)" % (n0(sum(s[:10])), yz(sum(s[:10]) / toplam * 100, 0)) if toplam > 0 else "—"
            satir.append((ad, n0(o["n"]), n0(o["toplam"]), n0(o["medyan"]), n0(o["p90"]), n0(o["p99"]), n0(o["maks"]), ilk10,
                          n0(sum(1 for x in v if x > 0))))
        ek(tablo(["Birim", "Kayıt", "Toplam", "Medyan", "P90", "P99", "En yüksek", "En zengin 10", "Bakiyesi > 0"], satir))
        souls = [r["deger"]["souls"] for r in bk if "souls" in r["deger"]]
        if souls:
            ek("")
            ek("**Ruh dağılımı** (çağ bedellerine göre):")
            ek("")
            ek(tablo(["Aralık", "Oyuncu"], [(a_, n0(b_)) for a_, b_ in dagilim(souls, RUH_KOVA)]))
    else:
        ek("_veri yok (ExcellentEconomy veritabanı ve günlük okunamadı)_")
    ak = V["ee"].get("akis")
    ek("")
    ek("**Son %d günün işlemleri** (`operations.log`):" % a.gun)
    ek("")
    if ak is None:
        ek("_veri yok_")
    elif not ak:
        ek("_Pencerede işlem yok._")
    else:
        satir = []
        for p, s in sorted(ak.items()):
            oran = n2(s["alinan"] / s["verilen"]) if s["verilen"] else "—"
            satir.append((p, n0(s["islem"]), n0(s["verilen"]), n0(s["alinan"]), oran, n0(s["konsol_verilen"]),
                          n0(s["ayar"] + s["sifirla"]), n0(s["odenen"])))
        ek(tablo(["Birim", "İşlem", "Verilen", "Alınan", "Alınan/verilen", "Konsol/olay ile verilen", "set+reset", "Oyuncular arası ödeme"], satir))
        ek("")
        ek("_Verilen: `gave` (tümüne verme × etkilenen oyuncu dahil), alınan: `took`. Ruh'ta alınan/verilen yutak/kaynak göstergesidir; çağ yükseltme bedeli `took` olarak görünür. `set`/`reset` yönetici müdahalesidir._")
    ek("")
    # --- 5 ---
    ek("## 5 · Jobs")
    ek("")
    jb = V.get("jobs")
    if not jb:
        ek("_veri yok (Jobs veritabanı okunamadı)_")
    else:
        kay = jb["kayit"]
        aktif_var = any(r["aktif"] for r in kay)
        gruplar = [("Tüm", kay)] + ([("Aktif", [r for r in kay if r["aktif"]])] if aktif_var else [])
        ek("Oyuncu: %s · meslek satırı: %s." % (n0(jb["oyuncu"]), n0(len(kay))))
        ek("")
        satir = []
        for ad, g in gruplar:
            lv = [r["seviye"] for r in g]
            en = {}
            for r in g:
                en[r["uid"]] = max(en.get(r["uid"], 0), r["seviye"])
            satir.append((ad, n0(len(g)), n0(len(en)), n0(statistics.median(lv)) if lv else "—",
                          n0(statistics.median(en.values())) if en else "—", n0(max(lv)) if lv else "—"))
        ek(tablo(["Küme", "Meslek satırı", "Oyuncu", "Medyan seviye", "Oyuncu başına en yüksek meslek (medyan)", "En yüksek"], satir))
        ek("")
        g0 = gruplar[-1][1]
        ek("**Seviye dağılımı** (%s meslek satırı; kovalar çağların meslek kapılarına göre):" % gruplar[-1][0].lower())
        ek("")
        ek(tablo(["Seviye", "Satır"], [(a_, n0(b_)) for a_, b_ in dagilim([r["seviye"] for r in g0], SEVIYE_KOVA)]))
        mes = {}
        for r in g0:
            mes.setdefault(r["meslek"], []).append(r["seviye"])
        if mes:
            ek("")
            ek(tablo(["Meslek", "Oyuncu", "Medyan seviye", "En yüksek"],
                     [(m, n0(len(v)), n0(statistics.median(v)), n0(max(v))) for m, v in sorted(mes.items(), key=lambda x: -len(x[1]))]))
        ek("")
        lg = jb.get("log")
        if lg and lg["satir"]:
            ek("Ödeme günlüğü (son %d gün): **%s ⛃** meslek geliri, %s kazanan oyuncu, kazanan başına medyan %s ⛃." % (
                lg["gun"], n0(lg["toplam"]), n0(lg["kazanan"]), n0(lg["medyan"])))
        else:
            ek("Ödeme günlüğü: yok. Meslek gelirini ölçmek için `Jobs/generalConfig.yml → Logging.Use: true` açın (tablo `log`; ek yük küçüktür), "
               "ya da `--kaynak-elle` verin.")
    ek("")
    # --- 6 ---
    ek("## 6 · Yutak / kaynak (⛃)")
    ek("")
    if G["kaynak7"] is None:
        ek("_veri yok: kaynak ölçülemedi. Jobs ödeme günlüğünü açın (`Logging.Use: true`) ya da haftalık ⛃ kaynağını `--kaynak-elle` ile verin._")
    else:
        satir = [("Kaynak (haftalık, tahmini)", n0(G["kaynak7"]) + " ⛃"), ("Kaynak yöntemi", G["kaynak_not"])]
        if G["oran"] is not None:
            satir += [("Arz değişimi (haftalık)", ("+" if G["arz_degisim7"] >= 0 else "") + n0(G["arz_degisim7"]) + " ⛃"),
                      ("Yutak = kaynak − arz değişimi", n0(G["yutak7"]) + " ⛃"),
                      ("**Yutak / kaynak**", "**%s**" % n2(G["oran"]))]
        elif G["kaynak7"] == 0:
            satir.append(("Yutak / kaynak", "veri yok (kaynak sıfır)"))
        else:
            satir.append(("Yutak / kaynak", "veri yok (arz değişimi hesaplanamadı)"))
        ek(tablo(["Gösterge", "Değer"], satir))
    ek("")
    ek("_Toplam ⛃ yutağı, bütün Vault işlemlerini kapsayan doğrudan bir günlük olmadığından türetilir: Vault ⛃ işlemleri `operations.log`'a yazılmaz. "
       "Meslek payı varsayımı §12.4'e göre 0,35–0,39 arasıdır; çağ dağılımına göre `--meslek-payi` ile ayarlanır. Ruh için yutak/kaynak §4'te doğrudan ölçülür._")
    ek("")
    if G["saatlik"] is not None:
        ek("**Saatlik kazanç (ortalama tahmini):** haftalık kaynak ÷ haftalık oyun saati (%s sa, `world/stats` farkı) = **%s ⛃/sa**; "
           "çağ dağılımıyla ağırlıklı W(e) = %s ⛃/sa (oran %s). Tasarım hedefi medyan olduğundan bu yalnızca yön göstergesidir." % (
               n0(G["saat7"]), n0(G["saatlik"]), n0(G["w_agirlikli"]), n2(G["saatlik_oran"])))
        ek("")
    ek("### Şans Spawner · doğrudan gözlenen Akçe harcaması")
    ek("")
    sp = V.get("sans_spawner")
    if sp is None:
        ek("_veri yok (bkz. Veri kaynakları)_")
    else:
        ek("Son %d günde **%s ⛃**; 7 güne ölçeklenmiş **%s ⛃/hafta**." %
           (sp["gun"], n2(sp["harcama"]), n2(G["sans_spawner_harcama7"])))
        ek("")
        ek(tablo(["Sonuç", "Pencere içi kayıt", "Gerçekleşen harcama (⛃)"],
                 [(s, n0(sp["sonuclar"][s]["adet"]), n2(sp["sonuclar"][s]["harcama"]))
                  for s in spawner.SONUCLAR]))
        ek("")
        ek(tablo(["Gösterge", "Değer"], [
            ("Ücretli deneme", n0(sp["ucretli_islem"])),
            ("Sıfır bedelli deneme (bypass hariç)", n0(sp["sifir_bedelli_islem"])),
            ("Ücretli denemelerde başarı", yz(sp["basari_yuzde"], 2) if sp["basari_yuzde"] is not None else "—"),
            ("Başarısız denemelere harcanan", n2(sp["basarisiz_harcama"]) + " ⛃"),
            ("Ödeme girişimlerinde yetersiz bakiye",
             yz(sp["yetersiz_bakiye_yuzde"], 2) if sp["yetersiz_bakiye_yuzde"] is not None else "—"),
            ("Tahmini yutak içindeki pay",
             yz(G["sans_spawner_yutak_payi"], 2) if G["sans_spawner_yutak_payi"] is not None else "—"),
        ]))
        ek("")
        if sp["bozuk_satir"] or sp["bilinmeyen_sonuc"]:
            ek("**Eksik ölçüm olabilir.** Atlanan kayıt sayılarını Veri kaynakları bölümünde kontrol edin.")
            ek("")
        ek("_Yalnızca işlem günlüğünde görülen harcama ölçülür. Çekimler zaten arz değişimine "
           "yansıdığından toplam yutağa veya kaynağa eklenmez. Pay için ölçüm aralıkları aynı, "
           "tahmini yutak pozitif ve günlükteki kayıtlar geçerli olmalıdır._")
    ek("")
    # --- 7 ---
    ek("## 7 · Ticaret günlükleri")
    ek("")
    ax = V.get("axtrade")
    satir = []
    if ax:
        satir.append(("AxTrade (son %d gün)" % a.gun, "%s takas başladı, %s iptal, %s para içeren tamamlanan" % (n0(ax["basladi"]), n0(ax["iptal"]), n0(ax["tamam"]))))
        if ax["vergi"]:
            satir.append(("AxTrade vergisi (para birimi etiketiyle)", "; ".join("%s: %s" % (k, n0(v)) for k, v in sorted(ax["vergi"].items()))))
    else:
        satir.append(("AxTrade", "veri yok"))
    tl = V.get("trade_log")
    satir.append(("Essentials trade.log", "%s satır" % n0(tl["satir"]) if tl else "veri yok"))
    pa = V.get("pa")
    if pa:
        satir.append(("PlayerAuctions tabloları", "; ".join("%s: %s" % (k, n0(v)) for k, v in sorted(pa["tablolar"].items())) or "tablo yok"))
    else:
        satir.append(("PlayerAuctions", "veri yok"))
    ek(tablo(["Kaynak", "Değer"], satir))
    ek("")
    # --- 8 ---
    ek("## 8 · Geçiş yardımcıları (`docs/GECIS.md` §1.2)")
    ek("")
    o = V.get("ozet_aktif") or V.get("ozet_tum")
    if o and o["medyan"] > 0:
        ek("Medyan bakiye %s ⛃ → B seçeneğinde bölen **K = medyan / 15 000 = %s**. Aktif oyuncu < 10 ise A (tam sıfırlama) önerilir; şu an %s." % (
            n0(o["medyan"]), n2(o["medyan"] / 15000.0), n0(V["aktif30"]) if V.get("aktif30") is not None else n0(V["hesap"]) + " hesap"))
    else:
        ek("_veri yok_")
    ek("")
    # --- kaynaklar ---
    ek("## Veri kaynakları")
    ek("")
    ek(tablo(["Kaynak", "Durum", "Not"], V["kaynaklar"]))
    ek("")
    ek("Hedefler: `01_TASARIM_BELGESI.md` §10 (yutak/kaynak 0,70–0,95 · kişi başı büyüme < %12/hafta · medyan saatlik kazanç W(e) ± %20 · Kadim ≤ %8), "
       "W(e) = 1 500 · 1,55^(e−1). Açılış dönemi (ilk 4–8 hafta) için S47'ye bakın: ham yutak/kaynak 0,56 ve büyüme %37 model gereği beklenir.")
    return "\n".join(L) + "\n"


def csv_satiri(V, G):
    o_t, o_a = V.get("ozet_tum"), V.get("ozet_aktif")
    r = {"surum": SURUM, "tarih": V["simdi"].strftime("%Y-%m-%d"), "zaman": V["simdi"].strftime("%Y-%m-%dT%H:%M:%S")}

    def put(k, v, f="{:.2f}"):
        r[k] = "" if v is None else (f.format(v) if isinstance(v, float) else v)

    put("hesap", V.get("hesap"))
    put("aktif7", V.get("aktif7"))
    put("aktif30", V.get("aktif30"))
    put("bakiye_medyan_tum", o_t["medyan"] if o_t else None)
    put("bakiye_medyan_aktif", (o_a or o_t)["medyan"] if (o_a or o_t) else None)
    put("bakiye_p90_aktif", (o_a or o_t)["p90"] if (o_a or o_t) else None)
    put("bakiye_p99_aktif", (o_a or o_t)["p99"] if (o_a or o_t) else None)
    put("arz_toplam", o_t["toplam"] if o_t else None)
    put("kisi_basi_ort_aktif", G["kisi_basi"])
    put("arz_degisim_yuzde_haftalik", G["arz_degisim_yuzde"])
    put("buyume_kisi_basi_yuzde_haftalik", G["buyume"])
    cag = V.get("cag_aktif") or V.get("cag_tum")
    for e in range(1, 7):
        put("cag_%d" % e, (cag[e] + (cag[0] if e == 1 else 0)) if cag else None)
    put("kadim_yuzde", G["kadim"])
    bk = V["ee"].get("bakiye")
    souls = sorted([x["deger"]["souls"] for x in bk if "souls" in x["deger"]], reverse=True) if bk else []
    parca = [x["deger"]["parca"] for x in bk if "parca" in x["deger"]] if bk else []
    put("ruh_kayit", len(souls) if souls else None)
    put("ruh_toplam", sum(souls) if souls else None)
    put("ruh_medyan", statistics.median(souls) if souls else None)
    put("ruh_ilk10_yuzde", sum(souls[:10]) / sum(souls) * 100 if souls and sum(souls) > 0 else None)
    put("parca_toplam", sum(parca) if parca else None)
    ak = V["ee"].get("akis") or {}
    put("ruh_verilen_pencere", ak["souls"]["verilen"] if "souls" in ak else None)
    put("ruh_alinan_pencere", ak["souls"]["alinan"] if "souls" in ak else None)
    put("ruh_alinan_verilen", G["ruh_oran"])
    jb = V.get("jobs")
    if jb:
        en = {}
        for x in jb["kayit"]:
            en[x["uid"]] = max(en.get(x["uid"], 0), x["seviye"])
        put("jobs_medyan_en_yuksek_seviye", float(statistics.median(en.values())) if en else None)
    else:
        put("jobs_medyan_en_yuksek_seviye", None)
    put("meslek_geliri_haftalik", G["meslek7"])
    put("kaynak_haftalik", G["kaynak7"])
    put("yutak_kaynak", G["oran"])
    # Tarihsel sütunlar korunur; günlük yoksa ölçüm alanları boş kalır.
    sp = V.get("sans_spawner")
    put("sans_spawner_yutak_payi_yuzde", G.get("sans_spawner_yutak_payi"))
    for alan in ("gun", "harcama", "ucretli_islem", "sifir_bedelli_islem",
                 "ucretli_basari", "basari_yuzde", "basarisiz_harcama", "yetersiz_bakiye_yuzde",
                 "bozuk_satir", "bilinmeyen_sonuc", "pencere_disi"):
        put("sans_spawner_" + alan, sp[alan] if sp is not None else None)
    put("sans_spawner_harcama_haftalik", G.get("sans_spawner_harcama7"))
    for sonuc in spawner.SONUCLAR:
        onek = "sans_spawner_" + sonuc.lower()
        put(onek + "_adet", sp["sonuclar"][sonuc]["adet"] if sp is not None else None)
        if sonuc in spawner.UCRET_SONUCLARI:
            put(onek + "_harcama", sp["sonuclar"][sonuc]["harcama"] if sp is not None else None)
    put("oyun_saati_toplam", V["stats"]["saat"] if V.get("stats") else None)
    put("saatlik_kazanc_tahmin", G["saatlik"])
    put("w_agirlikli", G["w_agirlikli"])
    return r


def denge_oku(yol):
    d = {}
    if yol and os.path.exists(yol):
        t = oku_metin(yol)
        for k in ("capa_saatlik_emek", "satis_orani"):
            m = re.search(r"^[ \t]*%s:[ \t]*([0-9.]+)" % k, t, re.M)
            if m:
                d[k] = float(m.group(1))
    return d


def main(argv=None):
    ap = argparse.ArgumentParser(description="Haftalık ekonomi ölçümü (tasarım §10).")
    ap.add_argument("--sunucu", required=True, help="sunucu kök yolu (içinde plugins/ olan klasör)")
    ap.add_argument("--csv", help="geçmiş CSV'si: önceki satırı okur, bu haftanın satırını ekler")
    ap.add_argument("--cikti", help="Markdown raporun yazılacağı dosya (yoksa ekrana)")
    ap.add_argument("--gun", type=int, default=7, help="işlem günlüğü penceresi, gün (varsayılan 7)")
    ap.add_argument("--aktif-gun", type=int, default=30, help="aktif oyuncu: son N günde giriş (varsayılan 30)")
    ap.add_argument("--lp-export", help="LuckPerms dışa aktarımı (.json/.json.gz); H2/MySQL'de çağ için gerekir")
    ap.add_argument("--meslek-payi", type=float, default=0.37,
                    help="toplam kazançta meslek payı (§12.4: 0,35–0,39; varsayılan 0,37)")
    ap.add_argument("--kaynak-elle", type=float, help="pencere içindeki toplam ⛃ kaynağı (Jobs günlüğü yoksa)")
    ap.add_argument("--denge", help="kaynak/denge.yml yolu (önerilerde güncel değerleri yazmak için, isteğe bağlı)")
    ap.add_argument("--simdi", help="şimdiki zamanı geçersiz kıl (YYYY-MM-DD[THH:MM]); test içindir")
    a = ap.parse_args(argv)
    if not os.path.isdir(a.sunucu):
        ap.error("sunucu klasörü yok: %s" % a.sunucu)
    if a.gun < 1 or a.aktif_gun < 1:
        ap.error("--gun ve --aktif-gun en az 1 olmalı")
    a.simdi = dt.datetime.fromisoformat(a.simdi) if a.simdi else dt.datetime.now().replace(microsecond=0)
    if a.simdi.utcoffset() is not None:
        ap.error("--simdi sunucunun saat dilimsiz yerel zamanı olmalı")
    for akis in (sys.stdout, sys.stderr):
        try:
            akis.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    denge_yolu = a.denge
    if not denge_yolu:
        aday = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sunucu", "plugins", "_HardSurvival-Paket", "kaynak", "denge.yml")
        denge_yolu = aday if os.path.exists(aday) else os.path.join(a.sunucu, "plugins", "_HardSurvival-Paket", "kaynak", "denge.yml")
    denge = denge_oku(denge_yolu)

    eski = csv_oku(a.csv)
    # önceki satır: bugünden farklı tarihli son satır (aynı gün yeniden çalıştırma karşılaştırmayı bozmasın)
    bugun = a.simdi.strftime("%Y-%m-%d")
    onceki = None
    for r in reversed(eski):
        try:
            once = dt.datetime.fromisoformat(r.get("zaman", "")) < a.simdi
        except ValueError:
            once = False
        if r.get("tarih") != bugun and once:
            onceki = r
            break
    V = hesapla(a)
    G = gosterge(V, a, onceki)
    S, O = durum_ve_oneri(V, G, a, denge)
    metin = rapor(V, G, S, O, a, denge)
    if a.cikti:
        with open(a.cikti, "w", encoding="utf-8", newline="\n") as f:
            f.write(metin)
    else:
        sys.stdout.write(metin)
    if a.csv:
        csv_yaz(a.csv, eski, csv_satiri(V, G))
    return 0


if __name__ == "__main__":
    sys.exit(main())
