# -*- coding: utf-8 -*-
"""
HARD SURVIVAL ◆ MENÜ / LORE / MESAJ ŞABLONLARI (Gün 6)

generator.py'nin menü, lore ve sohbet metni üreten bölümleri bu modülü kullanır. Metin kuralları
sunucu skill'lerindendir (renk paleti, sembol sözlüğü, ses sözlüğü, menü düzeni, sohbet simetrisi,
piksel ölçümü); burada kod olarak tutulur ki her çıktı aynı kuraldan geçsin ve elle düzenleme gerekmesin.

Her işlev deterministiktir: aynı girdi, aynı çıktı. Rastgelelik, zaman ve dosya sırası kullanılmaz.
"""
import os
import re
from itertools import combinations, product

BURASI = os.path.dirname(os.path.abspath(__file__))

# ── Palet (sunucu-renk-paleti; araclar/metin_kontrol.py PALET ile aynı) ─────────────────────
_HEX = {
    "vurgu": "33EEBB", "sayi": "FF77FF", "sol_tik": "FFD84D", "sag_tik": "FF5C5C",
    "olumlu": "5CFF8A", "olumsuz": "FF5C5C", "sure": "FFD84D", "uyari": "FFA94D", "bilgi": "5CC8FF",
    "akce": "FFC94D", "ruh": "7FDBFF", "kadim": "E8C46A", "tehdit": "FF6B6B",
    "ozel": "FFAA00", "cag_2": "E8834A", "cag_3": "D8D8D8", "cag_4": "5CE6E6", "cag_5": "B08FA0", "cag_6": "E8C46A",
}
_VAN = {"metin": "&f", "ikincil": "&7", "yapi": "&8", "kilit": "&7", "cag_1": "&7"}
K = {r: "&#" + h for r, h in _HEX.items()}
K.update(_VAN)

DURUM_SEMBOL = {"olumlu": "✔", "olumsuz": "✘", "sure": "⌛", "uyari": "⚠", "bilgi": "ℹ", "kilit": "⛓"}
PARA_SEMBOL = {"akce": "⛃", "ruh": "✧", "kadim": "⚜"}
TEHDIT_SEMBOL = {"gece_avcisi": "☠", "kemik_okcu": "➶", "magara_dokumacisi": "✺", "kul_muhafiz": "♨",
                 "hiclik_gezgini": "◎", "curuk_lord": "♛"}
# Çağ sembolleri (sembol sözlüğü, katman 6)
CAG_SEMBOL = {1: "◇", 2: "◈", 3: "◆", 4: "⬥", 5: "⬢", 6: "⚜"}
# JSON başlıkları (title komutu) vanilla koda değil HEX'e ihtiyaç duyar; Çakıl için &7 = AAAAAA
CAG_JSON_RENK = {1: "#AAAAAA", 2: "#E8834A", 3: "#D8D8D8", 4: "#5CE6E6", 5: "#B08FA0", 6: "#E8C46A"}

# ── Ses sözlüğü (sunucu-ses-sozlugu): olay → Bukkit adı ───────────────────────────────────
SES = {
    "acilis": "BLOCK_ENDER_CHEST_OPEN", "gecis": "UI_BUTTON_CLICK", "sayfa": "ITEM_BOOK_PAGE_TURN",
    "onay": "ENTITY_EXPERIENCE_ORB_PICKUP", "odul": "ENTITY_PLAYER_LEVELUP", "red": "ENTITY_VILLAGER_NO",
    "bekleme": "BLOCK_NOTE_BLOCK_BASS", "uyari": "BLOCK_BELL_USE", "bilgi": "BLOCK_NOTE_BLOCK_PLING",
    "isinlanma": "ENTITY_ENDERMAN_TELEPORT", "satis": "BLOCK_AMETHYST_BLOCK_CHIME",
}
# UltimateShop eylemleri Minecraft anahtarını (küçük harf, noktalı) ister
SES_ANAHTAR = {
    "acilis": "block.ender_chest.open", "gecis": "ui.button.click", "sayfa": "item.book.page_turn",
    "onay": "entity.experience_orb.pickup", "odul": "entity.player.levelup", "red": "entity.villager.no",
    "bekleme": "block.note_block.bass", "uyari": "block.bell.use", "bilgi": "block.note_block.pling",
    "satis": "block.amethyst_block.chime",
}

# ── Küçük harfli başlık (small caps) ──────────────────────────────────────────────────────
_SC = {"a": "ᴀ", "b": "ʙ", "c": "ᴄ", "ç": "ç", "d": "ᴅ", "e": "ᴇ", "f": "ғ", "g": "ɢ", "h": "ʜ", "ı": "ı",
       "i": "ɪ", "j": "ᴊ", "k": "ᴋ", "l": "ʟ", "m": "ᴍ", "n": "ɴ", "o": "ᴏ", "ö": "ö", "p": "ᴘ", "r": "ʀ",
       "s": "s", "ş": "ş", "t": "ᴛ", "u": "ᴜ", "ü": "ü", "v": "ᴠ", "y": "ʏ", "z": "ᴢ", " ": " ",
       "â": "â"}  # â yalnızca menü başlığında (live: ᴅüᴋᴋâɴ); ❖ başlıklarında kullanılmaz


def kucuk_harf(metin):
    """'Gereksinimler' → 'ɢᴇʀᴇᴋsɪɴɪᴍʟᴇʀ'. İzinli kümede olmayan harf (ğ, q, w, x) başlıkta kullanılamaz."""
    ts = metin.replace("I", "ı").replace("İ", "i").lower()
    out = []
    for c in ts:
        if c not in _SC:
            raise SystemExit(f"HATA: başlıkta small caps karşılığı olmayan harf '{c}' ({metin}). "
                             "ğ, q, w, x kullanmayan bir başlık seçin.")
        out.append(_SC[c])
    return "".join(out)


# ── Piksel genişliği (minecraft-piksel-ortalama; vanilla yazı tipi) ───────────────────────
_W = {**{c: 5 for c in "ABCDEFGHJKLMNOPQRSTUVWXYZabcdeghjmnopqrsuvwxyz0123456789#$%^&*-_+=?/~"},
      "\\": 5, "I": 3, "f": 4, "k": 4, "t": 4, "i": 1, "l": 1, "!": 1, ":": 1, ";": 1, "'": 1, "|": 1,
      ".": 1, ",": 1, "`": 2, '"': 3, "[": 3, "]": 3, "(": 4, ")": 4, "{": 4, "}": 4, "<": 4, ">": 4,
      "@": 6, " ": 3, "ç": 5, "Ç": 5, "ş": 5, "Ş": 5, "ğ": 5, "Ğ": 5, "ö": 5, "Ö": 5, "ü": 5, "Ü": 5,
      "ı": 1, "İ": 3}
_SMALLCAPS = set("ᴀʙᴄçᴅᴇғɢʜıɪᴊᴋʟᴍɴᴏöᴘʀsşᴛᴜüᴠʏᴢ")
_TOKEN = re.compile(r"&#([0-9A-Fa-f]{6})|&x((?:&[0-9A-Fa-f]){6})|<[^>]+>|[&§]([0-9a-fk-orA-FK-OR])"
                    r"|(%[^%\s]+%|\{[A-Za-z0-9_.-]+\})|(.)", re.S)


def genislik(s):
    """Görünen piksel genişliği (+1 aralık, kalın +1; small caps ve bilinmeyen glif 6; yer tutucu 30)."""
    w, bold = 0, False
    for m in _TOKEN.finditer(s):
        if m.group(1) or m.group(2):
            bold = False
            continue
        if m.group(3):
            c = m.group(3).lower()
            if c == "l":
                bold = True
            elif c in "0123456789abcdefr":
                bold = False
            continue
        if m.group(4):
            w += 30
            continue
        ch = m.group(5)
        if ch is None:
            continue
        taban = _W.get(ch, 6)
        w += taban + 1 + (1 if bold and ch != " " else 0)
    return w


def gorunen(s):
    return re.sub(r"&#[0-9A-Fa-f]{6}|&x(?:&[0-9A-Fa-f]){6}|<[^>]+>|[&§][0-9a-fk-orA-FK-OR]", "", s)


def bosluk(px):
    """Boşluk 4 px; 0-3 px kapatılamaz."""
    return " " * (max(px, 0) // 4)


def _son_renk(s):
    m = list(re.finditer(r"&#[0-9A-Fa-f]{6}|&x(?:&[0-9A-Fa-f]){6}|&[0-9a-fA-Fr]", s))
    return m[-1].group() if m else ""


def dengele(metin, onek="&r&8· &7", satir=2):
    """Metni kelime sınırından `satir` satıra böler; en geniş ile en dar satır farkı en küçük olur
    (eşitlikte en geniş satır küçük olan), son satır tek kelime kalmaz. Deterministik."""
    kelimeler = metin.split()
    n = len(kelimeler)
    if satir > n:
        raise SystemExit(f"HATA: '{metin}' {satir} satıra bölünemez.")
    en_iyi = None
    for kesim in combinations(range(1, n), satir - 1):
        idx = (0,) + kesim + (n,)
        satirlar, renk = [], ""
        for a, b in zip(idx, idx[1:]):
            govde = " ".join(kelimeler[a:b])
            satirlar.append(onek + renk + govde)
            renk = _son_renk(renk + govde) or renk
        if satir > 1 and idx[-1] - idx[-2] == 1 and n > satir:
            continue
        ws = [genislik(x) for x in satirlar]
        anahtar = (max(ws) - min(ws), max(ws))
        if en_iyi is None or anahtar < en_iyi[0]:
            en_iyi = (anahtar, satirlar)
    return en_iyi[1]


def cizgi(px, renk="&8"):
    """px genişliğinde üstü çizili ayırıcı (&8&m + boşluk)."""
    return f"{renk}&m{bosluk(px)}"


# ── Sayı biçimi ──────────────────────────────────────────────────────────────────────────
def nokta(x):
    """570000 → '570.000' (Türkçe binlik ayırıcı)."""
    return f"{x:,}".replace(",", ".")


def para(miktar, rol="akce"):
    """'570.000 ⛃' kendi renginde (sayı ve sembol aynı renk); arkasından &f'ye dönülür."""
    return f"{K[rol]}{nokta(miktar)} {PARA_SEMBOL[rol]}&f"


def bedel_listesi(akce, ruh=0, parca=0):
    """'570.000 ⛃, 8.000 ✧ ve 48 ⚜' (sonunda nokta yok), her birim kendi renginde."""
    parcalar = [para(akce, "akce")]
    if ruh:
        parcalar.append(para(ruh, "ruh"))
    if parca:
        parcalar.append(para(parca, "kadim"))
    if len(parcalar) == 1:
        return parcalar[0]
    return ", ".join(parcalar[:-1]) + " ve " + parcalar[-1]


def bedel_cumlesi(akce, ruh=0, parca=0):
    """'570.000 ⛃, 8.000 ✧ ve 48 ⚜.' biçiminde, her birim kendi renginde."""
    return bedel_listesi(akce, ruh, parca) + "."


# ── Lore parçaları (sunucu-lore-tasarimi) ─────────────────────────────────────────────────
def ad(metin, rol="vurgu", durum=None, kalin=True):
    """Menü/öğe adı: renk + kalın; durum varsa sonunda parantezli sembol, adda nokta yok."""
    s = K[rol] + ("&l" if kalin else "") + metin
    if durum:
        s += f" &8({K[durum]}{DURUM_SEMBOL[durum]}&8)"
    return s


def giris(metin, satir=2):
    """Giriş paragrafı: `·` önekli, dengeli satırlar. Liste verilirse aynen kullanılır."""
    if isinstance(metin, (list, tuple)):
        return [f"&r&8· &7{x}" for x in metin]
    return dengele(metin, "&r&8· &7", satir)


def baslik(ad_, rol="vurgu"):
    """Bölüm başlığı: ❖ + small caps. Başlık rengi tema rolüdür (palet: çerçeve ve bölüm teması)."""
    return f"&r&8❖ {K[rol]}&l{kucuk_harf(ad_)}"


def madde(etiket, deger=None):
    """Etiket-değer (`▸ Etiket › değer`) ya da tam cümle (`▸ cümle.`) maddesi."""
    if deger is None:
        return f"&r&8▸ &f{etiket}"
    return f"&r&8▸ &7{etiket} &8› &f{deger}"


def durum_satiri(cumle, rol, etiket="Durum"):
    """`▸ Durum › cümle. (sembol)`; sembol satırın sonunda, cümle noktayla biter."""
    return f"&r&8▸ &7{etiket} &8› &f{cumle} &8({K[rol]}{DURUM_SEMBOL[rol]}&8)"


_TIK = {"sol": (K["olumlu"], K["sol_tik"] + "sol tıklayın"),
        "sag": (K["vurgu"], K["sag_tik"] + "sağ tıklayın"),
        "shift": (K["bilgi"], K["sol_tik"] + "shift + sol tıklayın")}


def tik(eylem, metin):
    """`➥ <metin> için sol tıklayın.`"""
    ok, son = _TIK[eylem]
    return f"&r{ok}➥ &f{metin} için {son}&7."


def lore(giris_, bolumler, alt=()):
    """giris_: giriş satırları; bolumler: [(başlık_satırı, [madde satırları])]; alt: durum/tıklama satırları.
    Bölümler ve alt blok arasına ` ` (tek boşluk) konur."""
    out = list(giris_)
    for b_baslik, satirlar in bolumler:
        out.append(" ")
        out.append(b_baslik)
        out.extend(satirlar)
    if alt:
        out.append(" ")
        out.extend(alt)
    return out


# ── Sohbet bloğu (sunucu-sohbet-simetri): 154 px merkeze göre ortalı duyuru ────────────────
CHAT_MERKEZ = 154
CHAT_SINIR = 320


def sohbet_satiri(satir, onek="&r"):
    """Satırı sohbet merkezine (154 px) göre ortalar. Boşluklar bir renk koduyla BAŞLAR: DeluxeMenus
    `[message]` / `[broadcast]` komut metnini trim() eder (DeluxeMenusConfig, jar'da doğrulandı); renk
    kodundan önce yazılan boşluk silinir. `&r` genişlik kaplamaz."""
    g = genislik(satir)
    return onek + bosluk(CHAT_MERKEZ - g // 2) + satir


def sohbet_blok(baslik_rol, baslik_metni, cumle1, cumle2):
    """5 satırlık ortalı duyuru: ayırıcı · başlık · iki cümle · ayırıcı.
    Gövde satırları arasındaki fark 16 px'i aşarsa üretim durur (eş anlamlı biçimle dengeleyin)."""
    b = f"{K[baslik_rol]}&l{kucuk_harf(baslik_metni)}"
    s1, s2 = f"&7{cumle1}", f"&7{cumle2}"
    w1, w2 = genislik(s1), genislik(s2)
    if abs(w1 - w2) > 16:
        raise SystemExit(f"HATA: sohbet cümleleri dengesiz ({w1} px / {w2} px): '{cumle1}' / '{cumle2}'")
    if max(w1, w2, genislik(b)) > CHAT_SINIR:
        raise SystemExit(f"HATA: sohbet satırı {CHAT_SINIR} px'i aşıyor: '{cumle1}' / '{cumle2}'")
    ayirac = cizgi(max(w1, w2) + 20)
    return [sohbet_satiri(ayirac), sohbet_satiri(b), sohbet_satiri(s1), sohbet_satiri(s2),
            sohbet_satiri(ayirac)]


def mesaj(tur, cumle, rol=None, onek=True):
    """Kişisel bildirim (sola hizalı, prefix'li): `[ᴇᴋᴏɴᴏᴍɪ] › cümle. (sembol)`. tur: basari/hata/uyari/bilgi.
    rol verilmezse türden durum sembolü seçilir; 'yok' ise sembol konmaz. onek=False: prefix yerine `▸`
    (oyuncu adı içeren herkese açık bildirimlerde 320 px sınırı için; ad en uzun 16 karakterle ölçülür)."""
    rol_tur = {"basari": "olumlu", "hata": "olumsuz", "uyari": "uyari", "bilgi": "bilgi"}[tur]
    rol = rol or rol_tur
    bas = f"&8[{K[rol_tur]}&l{kucuk_harf('Ekonomi')}&8] &8›" if onek else "&r&8▸"
    s = f"{bas} &f{cumle}"
    if rol != "yok":
        s += f" &8({K[rol]}{DURUM_SEMBOL[rol]}&8)"
    return s


# ── Genişlik ayarı: aday cümleler arasından seçim (sunucu-lore-tasarimi, genişlik ayarlama) ──
GIRIS_TOL, GIRIS_HEDEF, WB_UST = 12, 232, 250
SATIR_ALT, SATIR_UST, TOLERANS_MADDE = 190, 250, 20


def giris_sec(adaylar, baglam=""):
    """Aday giriş cümlelerinden dengeli iki satıra bölünen en iyisini seçer: satırlar arası fark ≤ 12 px,
    en geniş satır ≤ 250 px; birden fazla uygunsa hedefe (232 px) en yakın olan. Uygun aday yoksa üretim durur."""
    en_iyi = None
    for a in adaylar:
        try:
            satirlar = dengele(a, "&r&8· &7", 2)
        except SystemExit:
            continue
        ws = [genislik(x) for x in satirlar]
        fark, mx = max(ws) - min(ws), max(ws)
        if fark > GIRIS_TOL or mx > WB_UST:
            continue
        anahtar = abs(mx - GIRIS_HEDEF)
        if en_iyi is None or anahtar < en_iyi[0]:
            en_iyi = (anahtar, satirlar)
    if en_iyi is None:
        raise SystemExit(f"HATA: giriş cümlelerinin hiçbiri dengeli iki satıra bölünmedi ({baglam}): {adaylar[0]!r}")
    return en_iyi[1]


def satir_sec(onek, adaylar, baglam="", alt=SATIR_ALT, ust=SATIR_UST):
    """Aday cümlelerden satır genişliği [alt, üst] aralığında olanı seçer (aralığın ortasına en yakını);
    aralıkta aday yoksa üretim durur. `onek` satırın biçim önekidir (örn. madde öneki)."""
    orta = (alt + ust) / 2
    en_iyi = None
    for a in adaylar:
        satir = onek(a) if callable(onek) else onek + a
        w = genislik(satir)
        if alt <= w <= ust and (en_iyi is None or abs(w - orta) < en_iyi[0]):
            en_iyi = (abs(w - orta), satir)
    if en_iyi is None:
        olc = ", ".join(str(genislik(onek(a) if callable(onek) else onek + a)) for a in adaylar)
        raise SystemExit(f"HATA: {baglam}: hiçbir aday {alt}-{ust} px aralığında değil ({olc}).")
    return en_iyi[1]


def _liste(a):
    return [a] if isinstance(a, str) else list(a)


def madde_sec(etiket, adaylar, baglam=""):
    """Etiket-değer maddesi (etiket None ise tam cümle maddesi); genişliği banda oturan aday seçilir."""
    onek = (lambda a: madde(etiket, a)) if etiket else madde
    return satir_sec(onek, _liste(adaylar), baglam or str(etiket))


def grup_sec(tanimlar, baglam="", alt=SATIR_ALT, ust=SATIR_UST, tol=TOLERANS_MADDE):
    """Bir madde grubunu birlikte seçer: tanimlar = [(etiket | None, adaylar), ...]. Her satır [alt, üst] px
    aralığında kalır ve gruptaki en geniş ile en dar satır farkı en küçük olan birleşim seçilir. Fark `tol` px'i
    (20) aşarsa üretim durur: aday cümleleri çoğaltın."""
    secenekler = []
    for etiket, adaylar in tanimlar:
        def onek(a, e=etiket):
            return madde(e, a) if e else madde(a)
        uygun = [(onek(a), genislik(onek(a))) for a in _liste(adaylar)]
        uygun = [(sat, w) for sat, w in uygun if alt <= w <= ust]
        if not uygun:
            olc = ", ".join(str(genislik(onek(a))) for a in _liste(adaylar))
            raise SystemExit(f"HATA: {baglam}: '{etiket}' için hiçbir aday {alt}-{ust} px aralığında değil ({olc}).")
        secenekler.append(uygun)
    orta = (alt + ust) / 2
    en_iyi = None
    for kombo in product(*secenekler):
        ws = [w for _, w in kombo]
        anahtar = (max(ws) - min(ws), sum(abs(w - orta) for w in ws))
        if en_iyi is None or anahtar < en_iyi[0]:
            en_iyi = (anahtar, [sat for sat, _ in kombo], ws)
    if en_iyi[0][0] > tol:
        raise SystemExit(f"HATA: {baglam}: madde grubu dengelenemedi, fark {en_iyi[0][0]} px > {tol} ({en_iyi[2]}).")
    return en_iyi[1]


def durum_sec(adaylar, rol, etiket="Durum", baglam="", alt=SATIR_ALT):
    return satir_sec(lambda a: durum_satiri(a, rol, etiket), _liste(adaylar), baglam or etiket, alt=alt)


def tik_sec(eylem, adaylar, baglam=""):
    return satir_sec(lambda a: tik(eylem, a), _liste(adaylar), baglam or "tık")


# ── Simetri denetimi (minecraft-piksel-ortalama: blok_rapor ile aynı kurallar) ───────────────
TOLERANS = {"giris": 12, "madde": 20, "tik": 20}
BANT, KARDES, WB_HEDEF = 48, 20, 250
SIMETRI = []          # (menü, öğe, Wb, dolu satır, [uyarılar]) — generator sonunda CSV'ye yazılır


def _tur(satir):
    v = gorunen(satir).strip()
    if "&m" in satir and not v:
        return "cizgi"
    if not v:
        return "bos"
    for ilk, ad_ in (("❖", "baslik"), ("·", "giris"), ("▸", "madde"), ("➥", "tik")):
        if v.startswith(ilk):
            return ad_
    return "diger"


def _gruplar(lore_):
    out, cur = [], []
    for i, l in enumerate(lore_):
        t = _tur(l)
        if cur and (t != cur[-1][1] or t in ("bos", "baslik")):
            out.append(cur)
            cur = []
        cur.append((i, t, l))
    if cur:
        out.append(cur)
    return [g for g in out if g[0][1] != "bos"]


def blok_uyarilari(ad_, lore_):
    """Bir lore bloğunun simetri uyarıları (boş liste = temiz). Başlık ve boş satırlar muaf."""
    ws = [genislik(l) for l in lore_]
    wb = max(ws) if ws else 0
    u = []
    if wb > WB_HEDEF:
        u.append(f"Wb {wb} px > {WB_HEDEF}")
    nw = genislik(ad_) if ad_ else 0
    if lore_ and nw > wb:
        u.append(f"ad {nw} px bloktan geniş")
    for i, l in enumerate(lore_):
        if _tur(l) in ("giris", "madde", "tik") and wb >= 180 and genislik(l) < wb - BANT:
            u.append(f"[{i}] {genislik(l)} px bandın ({wb - BANT}-{wb}) altında")
    for g in _gruplar(lore_):
        t = g[0][1]
        gw = [genislik(l) for _, _, l in g]
        if t in TOLERANS and len(g) > 1 and max(gw) - min(gw) > TOLERANS[t]:
            u.append(f"{t} grubu dengesiz: fark {max(gw) - min(gw)} px (tolerans {TOLERANS[t]})")
        if t == "giris" and len(g) > 1 and gw[-1] < 0.6 * max(gw):
            u.append("giriş son satırı kısa (yetim kelime)")
    return u


def simetri_denetle(menu, items):
    """Menüdeki lore bloklarını denetler; sonuçları SIMETRI listesine ekler (CSV ve özet için).
    Ana öğeler (6+ dolu satır) arasındaki blok genişliği farkı da hesaplanır."""
    ana = []
    for kimlik, o in items.items():
        lore_ = [x for x in o.get("lore", []) if isinstance(x, str)]
        if not lore_:
            continue
        dolu = sum(1 for x in lore_ if gorunen(x).strip())
        u = blok_uyarilari(o.get("display_name"), lore_)
        wb = max(genislik(x) for x in lore_)
        SIMETRI.append((menu, kimlik, wb, dolu, u))
        if dolu >= 6:
            ana.append(wb)
    if len(ana) > 1 and max(ana) - min(ana) > KARDES:
        SIMETRI.append((menu, "(ana öğeler)", max(ana), 0,
                        [f"ana öğe blok genişliği {min(ana)}-{max(ana)} px, fark {max(ana) - min(ana)} > {KARDES}"]))


# ── Menü iskeleti (sunucu-menu-duzeni) ─────────────────────────────────────────────────────
STD = {27: dict(geri=18, kapat=22, onceki=None, sonraki=None, bilgi=4),
       45: dict(geri=36, kapat=40, onceki=39, sonraki=41, bilgi=4),
       54: dict(geri=45, kapat=49, onceki=48, sonraki=50, bilgi=4)}
# İçerik yuvaları (çerçeve ve butonlar hariç)
ICERIK = {27: list(range(10, 17)),
          45: list(range(10, 17)) + list(range(19, 26)) + list(range(28, 35)),
          54: list(range(10, 17)) + list(range(19, 26)) + list(range(28, 35)) + list(range(37, 44))}


def cerceve_yuvalari(boyut, kullanilan):
    """Çerçeve = içerik yuvaları dışındaki bütün yuvalar − düzende kullanılan sabit butonlar.
    (Sabit butonu olmayan yuva çerçeveye katılır: ana menüde geri, tek sayfada sayfa okları.)"""
    ic = set(ICERIK[boyut])
    return [s for s in range(boyut) if s not in ic and s not in set(kullanilan)]


def cerceve_ogeleri(boyut, kullanilan):
    """Çerçeve (GRAY, priority 100) ve zemin (BLACK, priority 100) öğeleri. Adı ' ', ses yok, komut yok."""
    return {
        "cerceve": {"material": "GRAY_STAINED_GLASS_PANE", "slots": cerceve_yuvalari(boyut, kullanilan),
                    "priority": 100, "display_name": " "},
        "zemin": {"material": "BLACK_STAINED_GLASS_PANE", "slots": list(ICERIK[boyut]),
                  "priority": 100, "display_name": " "},
    }


def kapat_ogesi(boyut):
    return {"material": "BARRIER", "slot": STD[boyut]["kapat"], "priority": 1,
            "display_name": ad("Kapat", "olumsuz"),
            "lore": [f"&r&8· &7Menüyü kapatırsınız."],
            "left_click_commands": [f"[sound] {SES['gecis']}", "[close]"]}


# ── Malzeme ve ses doğrulaması (Paper 26.2 kayıtları) ──────────────────────────────────────
_LISTE = {}


def _oku(ad_):
    if ad_ not in _LISTE:
        yol = os.path.join(BURASI, ad_)
        with open(yol, encoding="utf-8") as f:
            _LISTE[ad_] = {s.strip() for s in f if s.strip()}
    return _LISTE[ad_]


def malzeme_dogrula(materyal, baglam=""):
    """Menü ve dükkân öğelerinin materyali 26.2 öğe kaydında olmalı (yoksa üretim durur)."""
    m = str(materyal)
    if m.startswith(("head-", "basehead-", "hdb-")):
        return
    if m.lower() not in _oku("mc_26_2_esya.txt"):
        raise SystemExit(f"HATA: '{materyal}' Paper 26.2 öğe kaydında yok ({baglam}).")


def ses_dogrula(ses, baglam=""):
    """Bukkit adı (BLOCK_ENDER_CHEST_OPEN) ya da anahtar (block.ender_chest.open) 26.2 ses kaydında olmalı.
    Bukkit adı = anahtarın büyük harfli, noktaları alt çizgiye çevrilmiş hâli."""
    s = str(ses).split(";")[0].split()[0].replace("minecraft:", "")
    normal = {k.replace(".", "_").upper() for k in _oku("mc_26_2_ses.txt")}
    if s.replace(".", "_").upper() not in normal:
        raise SystemExit(f"HATA: '{ses}' Paper 26.2 ses kaydında yok ({baglam}).")


def ogeleri_dogrula(items, baglam):
    """Menü öğelerinin materyal ve [sound] komutlarını doğrular; lore simetrisini kaydeder."""
    simetri_denetle(baglam, items)
    for kimlik, o in items.items():
        if "material" in o:
            malzeme_dogrula(o["material"], f"{baglam}:{kimlik}")
        for alan, v in o.items():
            if alan.endswith("commands") and isinstance(v, list):
                for c in v:
                    if isinstance(c, str) and c.startswith("[sound]"):
                        ses_dogrula(c[len("[sound]"):].strip(), f"{baglam}:{kimlik}")
            if isinstance(v, dict) and "deny_commands" in v:
                for c in v["deny_commands"]:
                    if isinstance(c, str) and c.startswith("[sound]"):
                        ses_dogrula(c[len("[sound]"):].strip(), f"{baglam}:{kimlik}")
