#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""HARD SURVIVAL ◆ Denge eğrileri ve 60 günlük ajan tabanlı para arzı simülasyonu (Gün 5).

Kullanım:  python generator.py && python egriler.py
Girdi:     kaynak/denge.yml (tüm parametreler; model varsayımları → simulasyon bölümü),
           generator.py (formüller içe aktarılır: W(e), çağ bedeli, yuvarlama, eşya S0/H, elitler),
           veri/odul_butcesi.csv, veri/kasa_degerleri.csv (üreticinin gerçekleşen ödül değerleri),
           canlı config'ler (yalnızca okunur: denge.yml'deki "canlı" değerler doğrulanır).
Çıktı:     egriler/*.png, egriler/simulasyon_ozeti.yml
Rastgelelik tek tohumdan gelir; aynı denge.yml iki çalıştırmada aynı sonucu verir. Senaryolar ve
duyarlılık koşuları aynı rastgele sayıları kullanır (ortak rastgele sayılar): farklar gürültü değil.
"""
import copy
import csv
import math
import os
import re
import sys

import numpy as np
import yaml
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

B = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, B)
import generator as G  # noqa: E402  (içe aktarma dosya yazmaz; yalnızca main() yazar)

OUT = os.path.join(G.KOK, "egriler")
os.makedirs(OUT, exist_ok=True)
D = G.D
EK, CG, MS, YT, YR, OL = D["ekonomi"], D["caglar"], D["meslek"], D["yetenek"], D["yaratik"], D["olum"]
OD, YK, SM = D["oduller"], D["yutaklar"], D["simulasyon"]
KR = D["kararlar"]          # S26, S27, S30, S38 … (generator.py ile aynı kaynak)

BG, PANEL, INK, MUTED, GRID = "#14171A", "#1B1F23", "#E8E8E8", "#8A9399", "#2A3036"
PAL = ["#4FE3E0", "#E8C46A", "#D9824B", "#7FD48A", "#B07A6A", "#9B6BD6", "#E06C6C"]
plt.rcParams.update({
    "figure.facecolor": BG, "axes.facecolor": PANEL, "axes.edgecolor": GRID, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "font.size": 10, "axes.titleweight": "bold",
    "axes.titlesize": 12, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
    "svg.hashsalt": "hs", "path.simplify": True, "axes.axisbelow": True,
})
PNG_META = {"Software": None}   # PNG'ye sürüm/zaman damgası yazılmaz → çıktı deterministik


def kaydet(fig, ad):
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, ad), dpi=150, metadata=PNG_META)
    plt.close(fig)


def nk(x, b=0):
    """Türkçe sayı biçimi: binlik nokta, ondalık virgül."""
    s = f"{x:,.{b}f}"
    return s.replace(",", "_").replace(".", ",").replace("_", ".")


# ══════════════════════════════════════════════════════════════
# 1–5) Denge eğrileri
# ══════════════════════════════════════════════════════════════
def egriler_ciz():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    n = np.linspace(0, 4000, 800)
    for (kat, H), c in zip(EK["yari_omur"].items(), PAL):
        if kat == "efsane":
            continue
        ax.plot(n, np.maximum(0.5 ** (n / H), EK["taban_orani"]), color=c, lw=2, label=f"{kat}  (H={H})")
    ax.axhline(EK["taban_orani"], color=MUTED, ls="--", lw=1)
    ax.text(3990, EK["taban_orani"] + 0.02, f"taban %{EK['taban_orani'] * 100:.0f} = satış asası fiyatı",
            ha="right", color=MUTED, fontsize=9)
    ax.set(title="Günlük satış fiyatı çürümesi   P(n) = S0 · 0.5^(n/H)", xlabel="Bugün satılan adet (oyuncu başına)",
           ylabel="Fiyat / S0", ylim=(0, 1.05))
    ax.legend(fontsize=8.5, loc="upper right")
    kaydet(fig, "1_satis_curumesi.png")

    W = [G.ucret(e) for e in range(1, 7)]
    cost = [c["maliyet"] for c in G.CAGLAR]
    fig, ax = plt.subplots(figsize=(9, 4.6))
    x = np.arange(6)
    ax.bar(x, W, color=[c["renk"] for c in CG["liste"]], width=0.55)
    for i, w in enumerate(W):
        ax.text(i, w + 250, nk(w), ha="center", fontsize=9)
    ax.set_ylabel("Akçe / saat")
    ax2 = ax.twinx()
    ax2.plot(x, cost, color=INK, marker="o", lw=2)
    ax2.set_ylabel("Yükselme bedeli (Akçe)", color=INK)
    ax2.grid(False)
    ax2.spines["right"].set_visible(True)
    ax.set_xticks(x, [c["ad"] for c in CG["liste"]], fontsize=9)
    ax.set_title(f"Çağ eğrisi   W(e) = {CG['ucret_taban']} · {CG['ucret_carpan']}^(e−1)   ·   Bedel = W(e−1) · saat yükü")
    kaydet(fig, "2_cag_egrisi.png")

    L = np.arange(1, MS["max_seviye"] + 1)
    xp = MS["xp_a"] * L + MS["xp_b"] * L ** 2 + MS["xp_c"] * L ** 3
    kum = np.concatenate([[0], np.cumsum(xp[:-1])])
    saat = kum / G.XP_SN / 3600
    carp = 1 + MS["seviye_A"] * L / (L + MS["seviye_K"])
    eski = 1 + (L - 1) * 0.01
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.4))
    ax[0].plot(L, saat, color=PAL[0], lw=2.2)
    for lv in (10, 25, 50, 75, 100):
        ax[0].annotate(f"{saat[lv - 1]:.0f} sa", (lv, saat[lv - 1]), textcoords="offset points", xytext=(-8, 8),
                       fontsize=8.5, color=MUTED)
    ax[0].set(title="Seviyeye ulaşma süresi (tek meslek)", xlabel="Meslek seviyesi", ylabel="Kümülatif oyun saati")
    ax[1].plot(L, carp, color=PAL[1], lw=2.2,
               label=f"Yeni: 1 + {MS['seviye_A']}·L/(L+{MS['seviye_K']})  (tavan ×{1 + MS['seviye_A']:.1f})")
    ax[1].plot(L, np.minimum(eski, 3), color=PAL[6], lw=1.6, ls="--", label="Eski: 1 + 0.01·(L−1) (200'de ×3)")
    ax[1].set(title="Gelir çarpanı", xlabel="Meslek seviyesi", ylabel="×")
    ax[1].legend(fontsize=8.5)
    kaydet(fig, "3_meslek_egrisi.png")

    lv = np.arange(2, 101)
    yeni = YT["carpan"] * (lv - 1) ** YT["us"] + YT["taban"]
    eski = 100 * (lv - 2) ** 2 + 100
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.plot(lv, np.cumsum(yeni) / 1e6, color=PAL[0], lw=2.2, label=f"Yeni: {YT['carpan']}·(L−1)^{YT['us']} + {YT['taban']}")
    ax.plot(lv, np.cumsum(eski) / 1e6, color=PAL[6], lw=1.6, ls="--", label="Eski: 100·(L−2)² + 100")
    ax.set(title="AuraSkills kümülatif XP", xlabel="Yetenek seviyesi", ylabel="Milyon XP")
    ax.legend(fontsize=9)
    kaydet(fig, "4_yetenek_egrisi.png")

    d = np.linspace(0, 10000, 400)
    Lm = 1 + np.floor(d / YR["blok_basina_seviye"])
    Le = 1 + np.floor(d / 250)
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.plot(d, 1 + YR["can_egim"] * (Lm - 1), color=PAL[0], lw=2.2,
            label=f"Yeni can: 1 + {YR['can_egim']}(L−1), {YR['blok_basina_seviye']} blok/sv")
    ax.plot(d, 1 + YR["hasar_egim"] * (Lm - 1), color=PAL[1], lw=2.2, label=f"Yeni hasar: 1 + {YR['hasar_egim']}(L−1)")
    ax.plot(d, 1.05 ** (Le - 1), color=PAL[6], lw=1.6, ls="--", label="Eski can & hasar: 1.05^(L−1), 250 blok/sv")
    ax.set(title="Yaratık gücü – spawn noktasına uzaklık", xlabel="Uzaklık (blok)", ylabel="Taban değerin katı")
    ax.legend(fontsize=9)
    kaydet(fig, "5_yaratik_olcek.png")


# ══════════════════════════════════════════════════════════════
# 6) Simülasyon girdileri (denge.yml + üretici çıktıları + canlı doğrulama)
# ══════════════════════════════════════════════════════════════
def csv_oku(ad):
    yol = os.path.join(G.VERI, ad)
    if not os.path.isfile(yol):
        raise SystemExit(f"HATA: {yol} yok. Önce generator.py'yi çalıştırın.")
    with open(yol, encoding="utf-8-sig") as f:
        return list(csv.reader(f, delimiter=";"))


def canli_dogrula():
    """denge.yml → simulasyon içindeki 'canlı' değerler canlı config ile aynı olmalı (sapma = durdur). Boss Ruh'u
    (kararlar.S27_boss_ruh) üreticinin paket çıktısıyla karşılaştırılır."""
    sp = yaml.safe_load(G.canli_oku("VotingPlugin/SpecialRewards.yml"))["VoteParty"]
    cg = yaml.safe_load(G.canli_oku("ChatGames/config.yml"))
    bos = open(os.path.join(G.PLG, "MythicMobs/mobs/bosses.yml"), encoding="utf-8").read()
    boss_ruh = {}
    for blok in re.split(r"^(?=\S)", bos, flags=re.M):
        m, r = re.match(r"(\w+):", blok), re.search(r'souls give <trigger\.name> (\d+)', blok)
        if m and r:
            boss_ruh[m.group(1)] = int(r.group(1))
    bekle = {}
    for ad in KR["S27_boss_ruh"]:
        spw = yaml.safe_load(G.canli_oku(f"MythicMobs/spawners/{ad.replace('_', '')}.yml"))
        bekle[ad] = next(iter(spw.values()))["Warmup"]
    sorun = []
    if sp["VotesRequired"] != SM["odul"]["voteparty_esik"]:
        sorun.append(f"VoteParty.VotesRequired canlı {sp['VotesRequired']} ≠ {SM['odul']['voteparty_esik']}")
    if cg["game-interval"] != SM["odul"]["chatgames_aralik_sn"]:
        sorun.append(f"ChatGames game-interval canlı {cg['game-interval']} ≠ {SM['odul']['chatgames_aralik_sn']}")
    for ad, v in KR["S27_boss_ruh"].items():
        if boss_ruh.get(ad) != v:
            sorun.append(f"{ad} Ruh paket {boss_ruh.get(ad)} ≠ {v} (önce generator.py)")
        if bekle[ad] != SM["boss"]["yeniden_dogma_sn"]:
            sorun.append(f"{ad} Warmup canlı {bekle[ad]} ≠ {SM['boss']['yeniden_dogma_sn']}")
    if sorun:
        raise SystemExit("HATA: denge.yml → simulasyon canlı değerleri güncel değil:\n  " + "\n  ".join(sorun))


def sabitler():
    """Senaryoların değiştirmediği türetilmiş değerler (formüller generator.py'den)."""
    ob = OD["butce"]
    rb = {r[0]: r for r in csv_oku("odul_butcesi.csv")[1:]}
    kasa = {r[0]: r for r in csv_oku("kasa_degerleri.csv")[1:]}
    k_bas = csv_oku("kasa_degerleri.csv")[0].index("Yeni EV çağ 1")
    # Piñata: katılımcı başına = çarpan × şans/100 × vuruş EV + ölüm EV. Canlı (eski) ve paket (yeni)
    # değerlerinden iki bilinmeyen çözülür (üretici para miktarlarını ölçeklemediyse kesin).
    pc = yaml.safe_load(G.canli_oku("AT-PinataParty/config.yml"))["pinata"]
    pp = yaml.safe_load(open(os.path.join(G.PLG, "AT-PinataParty/config.yml"), encoding="utf-8"))["pinata"]
    carpan, s_eski, s_yeni = int(pc["hits-multiplier"]), float(pc["hit-chance"]), float(pp["hit-chance"])
    p_eski = float(rb["Piñata"][3]) / ob["pinata_gunluk"]
    p_yeni = float(rb["Piñata"][1]) / ob["pinata_gunluk"]
    vurus = (p_eski - p_yeni) / (carpan * (s_eski - s_yeni) / 100)
    olum_ev = p_yeni - carpan * s_yeni / 100 * vurus
    # Elit karışımı: dünya başına spawn_sans ağırlıklı Ruh ve parça (Çürük Lord yalnızca uzakta)
    rs = SM["ruh"]
    dunya_ruh, dunya_parca = {}, {}
    for dn in rs["ortalama_seviye"]:
        top_w = top_r = top_p = 0.0
        for ad, e in D["elitler"].items():
            if G.ELIT_GORUNUM[ad]["spawn"]["dunya"] != dn:
                continue
            w = e["spawn_sans"] * (rs["lord_uzak_payi"] if e.get("parca_garanti") else 1)
            top_w += w
            top_r += w * (e["ruh_taban"] + rs["ortalama_seviye"][dn])
            top_p += w * (e.get("parca_garanti", 0) + e["parca_sans"])
        dunya_ruh[dn], dunya_parca[dn] = top_r / top_w, top_p / top_w
    ruh_birim = np.zeros(7)
    parca_birim = np.zeros(7)
    for e, pay in rs["dunya_payi"].items():
        ruh_birim[e] = sum(p * dunya_ruh[d] for d, p in pay.items())
        parca_birim[e] = sum(p * dunya_parca[d] for d, p in pay.items())
    esya = {e["mat"]: e for e in G.ESYALAR}
    ko = YK["essentials"]["komut_oran"]
    cc = {k: G.yuvarla_odul(G.yutak(o)) for k, o in ko.items()}
    rtp = np.zeros(7)
    for e in range(1, 7):
        rtp[e] = G.yuvarla_odul(G.yutak(YK["rtp"]["dunya_oran"][G.DN["hayatta_kalma"]], e))
    liste = CG["liste"]
    lvl_x = [c["sure"] for c in liste]
    lvl_y = [c["meslek"] for c in liste]
    return dict(
        W=np.array([0] + [G.ucret(e) for e in range(1, 7)]),
        vote_ev=np.array([0] + [float(kasa["vote"][k_bas + e - 1]) for e in range(1, 7)]),
        gorev=float(rb["Günlük görevler"][1]),
        giris=float(rb["Giriş ödülü (günlük/haftalık/aylık)"][1]),
        chat_kazanc=float(rb["Sohbet oyunları"][1]) / ob["chatgames_gunluk_kazanma"],
        afk_saatlik=float(rb["AFK havuzu"][1]) / ob["afk_gunluk_saat"],
        tek_toplam=float(rb["Tek seferlik (Quests + battlepass)"][1]),
        tek_pay=float(rb["Tek seferlik (Quests + battlepass)"][2]),
        baslangic=G.odul(OD["baslangic_kodu"]["sabit_oran"]) + G.odul(OD["baslangic_kodu"]["rastgele_oran"]),
        pinata=dict(carpan=carpan, vurus=vurus, olum=olum_ev, eski_sans=s_eski, yeni_sans=s_yeni,
                    eski=p_eski, yeni=p_yeni),
        ruh_birim=ruh_birim, parca_birim=parca_birim, dunya_ruh=dunya_ruh, dunya_parca=dunya_parca,
        urunler=[(esya[m]["S0"], esya[m]["H"], adet) for m, adet in SM["otomasyon"]["urunler"].items()],
        # S31/S32: kapatılan istismar kanallarının birim değerleri (yalnızca senaryolarda kullanılır)
        balik_av=OD["balik"]["av_emegi_sn"] * EK["capa_saatlik_emek"] / 3600 * EK["satis_orani"],
        zumrut=(esya["EMERALD"]["S0"], esya["EMERALD"]["H"]),
        cc=cc, rtp=rtp, claim_dk=float(f"{G.yutak(YK['claim']['chunk_haftalik_oran']) / (7 * 24 * 60):.4f}"),
        kesinti=(YK["devir_vergisi_yuzde"] + YK["mezat"]["ilan_ucreti_yuzde"]) / 100,
        takas_vergi=YK["devir_vergisi_yuzde"] / 100,
        kilit_cag=YK["ticaret_kilidi"]["cag"],
        lvl_x=lvl_x, lvl_y=lvl_y, lvl_egim=(lvl_y[-1] - lvl_y[-2]) / (lvl_x[-1] - lvl_x[-2]),
        sure=np.array([0] + [c["sure"] for c in liste]),
        ruh_g=np.array([0] + [c["ruh"] for c in liste] + [0]),
        parca_g=np.array([0] + [c["parca"] for c in liste] + [0]),
        muhur=[(G.yuvarla_guzel(D["muhur"]["taban"] * D["muhur"]["carpan"] ** (k - 1)),
                G.yuvarla_guzel(D["muhur"]["ruh_taban"] * D["muhur"]["carpan"] ** (k - 1)))
               for k in range(1, D["muhur"]["kademe"] + 1)],
        tezgah=sorted(((v["bedel"], v["ruh"], v["parca"]) for v in D["kadim_tezgah"].values())),
    )


def parametreler():
    """Senaryo ve duyarlılığın değiştirebildiği parametreler (hepsi denge.yml'den)."""
    ob, yb = OD["butce"], YK["butce"]
    return dict(
        oy_sitesi=ob["oy_sitesi"], afk_saat=ob["afk_gunluk_saat"], pinata_carpan=1.0,
        kullanim=dict(yb["kullanim_saatlik"]), olum_saatlik=yb["olum_saatlik"], zaman_carpani=yb["zaman_carpani"],
        chatgames_carpan=1.0, claim_sahip=yb["claim_sahip_orani"], claim_chunk=dict(yb["claim_chunk"]),
        mezat_ciro=yb["mezat_ciro_payi"], takas_ciro=yb["takas_ciro_payi"], dukkan=yb["dukkan_alis_payi"],
        kozmetik_payi=dict(yb["kozmetik_payi"]), elit_saatlik=SM["ruh"]["elit_saatlik"], otomasyon_carpan=1.0,
        rutbe_carpani=OD["giris_odulu"]["rutbe_carpani"], rutbe_orani=SM["odul"]["rutbe_orani"],
        baslangic_kodu_acik=bool(KR["S26_baslangic_kodu_acik"]),
        boss_ruh=dict(KR["S27_boss_ruh"]), boss_bolusum=SM["boss"]["bolusum"],
        pay_kaldir=bool(KR["S38_pay_kaldir"]),   # S38 (b): /pay ücreti (sabit yutak) yok; aktarım takas cirosunda
        pinata_vurus_sansi=None,   # None → paketteki değer
        fazla_harcama=SM["fazla_harcama"],
        saat_yuku={c["sira"]: c["saat_yuku"] for c in CG["liste"]},
        **{k: SM["istismar"][k] for k in ("balik_afk_oran", "zumrut_saatlik", "cubuk_orani", "cubuk_carpani")},
    )


DUYARLILIK = {
    "oy_sitesi": ("Oy sitesi sayısı (gerçek / varsayım)", lambda P, f: P.__setitem__("oy_sitesi", P["oy_sitesi"] * f)),
    "afk_saat": ("AFK havuzu saati", lambda P, f: P.__setitem__("afk_saat", P["afk_saat"] * f)),
    "pinata": ("Piñata sıklığı (VoteParty)", lambda P, f: P.__setitem__("pinata_carpan", P["pinata_carpan"] * f)),
    "home": ("/home sıklığı", lambda P, f: P["kullanim"].__setitem__("home", P["kullanim"]["home"] * f)),
    "olum": ("PvE ölüm sıklığı", lambda P, f: P.__setitem__("olum_saatlik", P["olum_saatlik"] * f)),
    "zaman_carpani": ("Zaman çarpanı (meslek/güç kapısı)", lambda P, f: P.__setitem__("zaman_carpani", P["zaman_carpani"] * f)),
    "chatgames": ("Sohbet oyunu sıklığı", lambda P, f: P.__setitem__("chatgames_carpan", P["chatgames_carpan"] * f)),
    "claim_sahip": ("Claim sahibi payı", lambda P, f: P.__setitem__("claim_sahip", min(1.0, P["claim_sahip"] * f))),
    "mezat_ciro": ("Mezat cirosu payı", lambda P, f: P.__setitem__("mezat_ciro", P["mezat_ciro"] * f)),
    "kozmetik": ("Kozmetik harcama payı", lambda P, f: P.__setitem__("kozmetik_payi", {k: v * f for k, v in P["kozmetik_payi"].items()})),
    "dukkan": ("Dükkân alış payı", lambda P, f: P.__setitem__("dukkan", P["dukkan"] * f)),
    "elit_saatlik": ("Elit öldürme hızı (Ruh/parça)", lambda P, f: P.__setitem__("elit_saatlik", P["elit_saatlik"] * f)),
    "fazla_harcama": ("İhtiyaç fazlası harcama", lambda P, f: P.__setitem__("fazla_harcama", P["fazla_harcama"] * f)),
    "otomasyon": ("Otomatik çiftlik üretimi", lambda P, f: P.__setitem__("otomasyon_carpan", P["otomasyon_carpan"] * f)),
}

_RASTGELE = {}


def rastgele(K):
    """Tüm rastgele sayılar burada, tek tohumdan çekilir; parametreden bağımsızdır."""
    if "r" in _RASTGELE:
        return _RASTGELE["r"]
    N, GUN = SM["oyuncu"], SM["gun"]
    rng = np.random.default_rng(SM["tohum"])
    tipler = list(SM["tipler"])
    pay = np.array([SM["tipler"][t]["pay"] for t in tipler], float)
    adet = np.floor(pay / pay.sum() * N).astype(int)
    adet[np.argmax(pay)] += N - adet.sum()
    spawn = int(86400 // SM["boss"]["yeniden_dogma_sn"])
    r = dict(
        katilim=rng.integers(0, SM["katilim_gun"], N),
        tip=rng.permutation(np.repeat(np.arange(len(tipler)), adet)),
        z_saat=rng.standard_normal(N), z_verim=rng.standard_normal(N), z_kapi=rng.standard_normal(N),
        u_claim=rng.random(N), u_rutbe=rng.random(N),
        u_oyna=rng.random((GUN, N)), u_h=rng.random((GUN, N)), u_afk=rng.random((GUN, N)),
        u_ciftlik=rng.random((GUN, N)), u_olum=rng.random((GUN, N)),
        u_boss=rng.random((GUN, spawn, len(KR["S27_boss_ruh"]))),
        u_eski=rng.random((GUN, N)),
        u_cubuk=rng.random(N),   # S66 (en sona eklendi: önceki çekilişler değişmez)
    )
    _RASTGELE["r"] = r
    return r


def poisson_ters(lam, u, kmax=12):
    """Ters dağılım ile Poisson örneği (ortak rastgele sayı: aynı u, yakın λ → yakın sonuç)."""
    k = np.zeros(lam.shape, int)
    p = np.exp(-lam)
    F = p.copy()
    for i in range(1, kmax):
        k += (u > F)
        p = p * lam / i
        F = F + p
    return k


def F_curume(x):
    """∫0^x max(0,5^u, taban) du  (satış çürümesi; taban sonrası doğrusal)."""
    t = EK["taban_orani"]
    xb = math.log(t) / math.log(0.5)
    ust = (1 - 0.5 ** np.minimum(x, xb)) / math.log(2)
    return ust + t * np.maximum(x - xb, 0)


KAYNAK_AD = {"meslek": "Meslek (Jobs)", "satis": "Satış (emek)", "otomasyon": "Otomatik çiftlik satışı",
             "oy": "Oy kasası", "gorev": "Günlük görev", "giris": "Giriş ödülü", "rutbe": "Rütbe ödülü",
             "chat": "Sohbet oyunu", "pinata": "Piñata", "afk": "AFK havuzu", "tek": "Quests + battlepass",
             "baslangic": "Başlangıç kodu", "balik": "AFK balık çiftliği (EvenMoreFish)",
             "zumrut": "Köylü zümrüdü satışı", "cubuk": "Satış çubuğu çarpanı (> 1)"}
YUTAK_AD = {"cag": "Çağ bedeli", "tezgah": "Kadim Tezgâh", "muhur": "Kadim Mühür", "olum": "Ölüm cezası",
            "ulasim": "Ulaşım (/home /tpa /back /warp /pay)", "tamir": "Tamir", "rtp": "RTP", "claim": "Claim bakımı",
            "vergi": "Meslek vergisi", "devir": "Devir vergisi (mezat, takas)", "dukkan": "Dükkân alışı",
            "kozmetik": "Kozmetik", "fazla": "İhtiyaç fazlası kozmetik", "cubuk": "Satış çubuğu kesintisi (< 1)"}
# Kapatılan istismar kanalları (S31, S32, S66): yalnızca parametre açıkken kalem olarak eklenir; taban koşunun
# çıktısı (grafikler, özet) bu yüzden kanallar eklenmeden önceki hâliyle aynı kalır.
ISTEGE_BAGLI_KAYNAK = {"balik": lambda P: P["balik_afk_oran"] > 0, "zumrut": lambda P: P["zumrut_saatlik"] > 0,
                       "cubuk": lambda P: P["cubuk_orani"] > 0 and P["cubuk_carpani"] > 1}
ISTEGE_BAGLI_YUTAK = {"cubuk": lambda P: P["cubuk_orani"] > 0 and P["cubuk_carpani"] < 1}
KAPILAR = ["para", "ruh", "parca", "sure", "kapi"]
KAPI_AD = {"para": "akçe (bedel)", "ruh": "Ruh", "parca": "Kadim Parça", "sure": "oyun süresi", "kapi": "meslek/güç"}


def simule(P, K):
    R = rastgele(K)
    N, GUN = SM["oyuncu"], SM["gun"]
    tipler = list(SM["tipler"])
    T = SM["tipler"]
    tip = R["tip"]

    def tv(k):
        return np.array([float(T[a][k]) for a in tipler])[tip]

    saat_c, oyn_p, afk_c, savas, olum_c = tv("saat"), tv("oynama"), tv("afk"), tv("savas"), tv("olum")
    mz_c, koz_c, oy_p, gorev_p = tv("mezat_satis"), tv("kozmetik"), tv("oy"), tv("gorev")
    otom = np.array([bool(T[a]["otomasyon"]) for a in tipler])[tip]
    boss_k = np.array([bool(T[a]["boss"]) for a in tipler])[tip]
    med = OD["butce"]["medyan_gunluk_saat"]
    gs = med * np.exp(SM["gunluk_saat_sigma"] * R["z_saat"]) * saat_c
    gs *= med / np.median(gs)
    verim = np.exp(SM["verim_sigma"] * R["z_verim"])
    kapi_u = np.exp(SM["kapi_sigma"] * R["z_kapi"])
    claim_sahibi = R["u_claim"] < P["claim_sahip"]
    rutbeli = R["u_rutbe"] < P["rutbe_orani"]
    katilim = R["katilim"]
    dlg = SM["gunluk_dalgalanma"]
    tampon = SM["tampon"]

    W = K["W"]
    bedel = np.array([0, 0] + [G.yuvarla_guzel(G.ucret(e - 1) * P["saat_yuku"][e]) for e in range(2, 7)] + [0], float)
    chunk = np.array([0] + [P["claim_chunk"][e] for e in range(1, 7)], float)
    koz = np.array([0] + [P["kozmetik_payi"][e] for e in range(1, 7)], float)
    pin = K["pinata"]
    sans = pin["yeni_sans"] if P["pinata_vurus_sansi"] is None else P["pinata_vurus_sansi"]
    pinata_kisi = pin["carpan"] * sans / 100 * pin["vurus"] + pin["olum"]
    kul, cc = P["kullanim"], K["cc"]
    ulasim_saat_temel = sum(kul[k] * cc[k] for k in ("home", "tpa", "back", "warp"))
    bs = SM["boss"]
    boss_liste = sorted(P["boss_ruh"].items())
    spawn = R["u_boss"].shape[1]
    ot = SM["otomasyon"]

    bakiye = np.zeros(N)
    cag = np.ones(N, int)
    oynanan = np.zeros(N)
    cag_saat = np.zeros(N)
    ruh = np.zeros(N)
    parca = np.zeros(N)
    tezgah_n = np.zeros(N, int)
    muhur_n = np.zeros(N, int)
    tek_alinan = np.zeros(N)
    t_kapi = {k: np.full(N, np.nan) for k in KAPILAR}
    gecisler = []
    kay = {k: np.zeros(GUN) for k in KAYNAK_AD if k not in ISTEGE_BAGLI_KAYNAK or ISTEGE_BAGLI_KAYNAK[k](P)}
    yut = {k: np.zeros(GUN) for k in YUTAK_AD if k not in ISTEGE_BAGLI_YUTAK or ISTEGE_BAGLI_YUTAK[k](P)}
    ist = SM["istismar"]
    cubuk_kul = R["u_cubuk"] < P["cubuk_orani"]
    M = np.zeros(GUN)
    M_med = np.zeros(GUN)
    ayrilan, serbest, reel = np.zeros(GUN), np.zeros(GUN), np.zeros(GUN)
    dagilim = np.zeros((GUN, 7), int)
    olc = dict(oyuncu_gun=0.0, saat=0.0, oy=0.0, pinata=0.0, chat=0.0, afk=0.0, olum=0.0, boss=0, boss_ruh=0.0,
               elit_ruh=0.0, voteparty=0.0, jobs_kesinti=0.0, jobs_ham=0.0,
               jobs_kesinti_cag=np.zeros(7), jobs_ham_cag=np.zeros(7))

    for g in range(GUN):
        aktif = katilim <= g
        oyn = aktif & (R["u_oyna"][g] < oyn_p)
        h = np.where(oyn, gs * (1 - dlg + 2 * dlg * R["u_h"][g]), 0.0)
        afk = np.where(oyn, P["afk_saat"] * afk_c * (1 - dlg + 2 * dlg * R["u_afk"][g]), 0.0)
        w = W[cag]
        emek = w * verim * h
        meslek = MS["gelir_payi"] * emek
        if SM["jobs_limiti"]:
            ort = oynanan + h / 2
            lvl = np.interp(ort, K["lvl_x"], K["lvl_y"]) + K["lvl_egim"] * np.maximum(ort - K["lvl_x"][-1], 0)
            sinirli = np.minimum(meslek, (MS["limit_taban"] + MS["limit_egim"] * lvl) * h)
            olc["jobs_kesinti"] += (meslek - sinirli).sum()
            olc["jobs_ham"] += meslek.sum()
            olc["jobs_kesinti_cag"] += np.bincount(cag, weights=meslek - sinirli, minlength=7)   # S49: çağ başına
            olc["jobs_ham_cag"] += np.bincount(cag, weights=meslek, minlength=7)
            meslek = sinirli
        satis = (1 - MS["gelir_payi"]) * emek
        oto = np.zeros(N)
        m = oyn & otom
        if m.any():
            online = h[m] + ot["ciftlik_afk_saat"] * (1 - dlg + 2 * dlg * R["u_ciftlik"][g][m])
            ramp = np.minimum(1.0, oynanan[m] / ot["tam_kapasite_saat"])
            for S0, H, adet in K["urunler"]:
                n = adet * P["otomasyon_carpan"] * online * ramp
                oto[m] += S0 * H * F_curume(n / H)
        ek = {}
        if "zumrut" in kay:   # S32: köylü takas salonu → zümrüt, UltimateShop'ta çürüyen satış (taban sonrası doğrusal)
            zum = np.zeros(N)
            if m.any():
                S0z, Hz = K["zumrut"]
                zum[m] = S0z * Hz * F_curume(P["zumrut_saatlik"] * online * ramp / Hz)
            ek["zumrut"] = zum
        afk_havuz = afk
        if "balik" in kay:    # S31: AFK saatinin bir payı balık çiftliğinde (çürümesiz EvenMoreFish satışı)
            afk_b = afk * P["balik_afk_oran"]
            afk_havuz = afk - afk_b
            ek["balik"] = afk_b * ist["balik_av_saatlik"] * K["balik_av"]
        cubuk_fark = np.where(cubuk_kul, (P["cubuk_carpani"] - 1) * (satis + oto + ek.get("zumrut", 0.0)), 0.0)
        if "cubuk" in kay:    # S66: çarpan > 1 → satış çubuğu para basar
            ek["cubuk"] = cubuk_fark
        oy_n = np.where(oyn, P["oy_sitesi"] * oy_p, 0.0)
        oy = oy_n * K["vote_ev"][cag]
        gorev = np.where(oyn, K["gorev"] * gorev_p, 0.0)
        giris = np.where(oyn, K["giris"], 0.0)
        rutbe = np.where(oyn & rutbeli, K["giris"] * P["rutbe_carpani"], 0.0)
        top_h = h.sum()
        oyun = 86400 / SM["odul"]["chatgames_aralik_sn"] * (1 - math.exp(-top_h / 24)) * P["chatgames_carpan"]
        chat_n = oyun * h / top_h if top_h > 0 else np.zeros(N)
        vp = oy_n.sum() / SM["odul"]["voteparty_esik"] * P["pinata_carpan"]
        pin_n = vp * h / 24
        tek = np.minimum(K["tek_pay"] * w * h, K["tek_toplam"] - tek_alinan)
        tek_alinan += tek
        bas = np.where(katilim == g, K["baslangic"] if P["baslangic_kodu_acik"] else 0.0, 0.0)
        gelirler = dict(meslek=meslek, satis=satis, otomasyon=oto, oy=oy, gorev=gorev, giris=giris, rutbe=rutbe,
                        chat=chat_n * K["chat_kazanc"], pinata=pin_n * pinata_kisi, afk=afk_havuz * K["afk_saatlik"],
                        tek=tek, baslangic=bas, **ek)
        gelir = sum(gelirler.values())
        isle = gelir - bas
        bakiye += gelir
        for k, v in gelirler.items():
            kay[k][g] = v.sum()
        if "cubuk" in yut:    # S66: çarpan < 1 → kolaylık bedeli satış anında yakılır
            kes = -cubuk_fark
            bakiye -= kes
            yut["cubuk"][g] = kes.sum()

        # Yinelenen giderler (bakiye yetmezse orantılı kesilir)
        ticaret = cag >= K["kilit_cag"]
        istek = dict(
            ulasim=h * (ulasim_saat_temel + np.where(ticaret & (not P["pay_kaldir"]), kul["pay"] * cc["pay"], 0.0)),
            tamir=h * kul["repair"] * cc["repair"],
            rtp=h * kul["rtp"] * K["rtp"][cag],
            claim=np.where(aktif & claim_sahibi, chunk[cag] * K["claim_dk"] * 1440, 0.0),
            vergi=meslek * MS["vergi_yuzde"] / 100,
            dukkan=isle * P["dukkan"],
            kozmetik=isle * koz[cag] * koz_c,
        )
        top = sum(istek.values())
        oran = np.where(top > 0, np.minimum(1.0, np.maximum(bakiye, 0) / np.maximum(top, 1e-9)), 0.0)
        for k, v in istek.items():
            yut[k][g] = (v * oran).sum()
        bakiye -= top * oran

        # Mezat ve takas: alıcıdan satıcıya aktarım; yalnızca kesinti yakılır. Çakıl Çağı kilitli.
        alici = oyn & ticaret
        devir = 0.0
        for ciro, agirlik, kes in ((P["mezat_ciro"], mz_c, K["kesinti"]), (P["takas_ciro"], np.ones(N), K["takas_vergi"])):
            harc = np.where(alici, np.minimum(ciro * isle, np.maximum(bakiye, 0)), 0.0)
            havuz = harc.sum()
            ag = np.where(alici, agirlik * isle, 0.0)
            if havuz > 0 and ag.sum() > 0:
                bakiye -= harc
                bakiye += havuz * (1 - kes) * ag / ag.sum()
                devir += havuz * kes
        yut["devir"][g] = devir

        # PvE ölümü
        k_olum = poisson_ters(P["olum_saatlik"] * olum_c * h, R["u_olum"][g])
        ceza_top = 0.0
        for j in range(int(k_olum.max(initial=0))):
            mm = (k_olum > j) & (bakiye >= OL["muafiyet_alti"])
            ceza = np.minimum(bakiye * OL["yuzde"] / 100, OL["tavan"]) * mm
            bakiye -= ceza
            ceza_top += ceza.sum()
        yut["olum"][g] = ceza_top

        # Ruh ve parça
        oldurme = P["elit_saatlik"] * savas * h
        ruh += oldurme * K["ruh_birim"][cag]
        parca += oldurme * K["parca_birim"][cag]
        olc["elit_ruh"] += (oldurme * K["ruh_birim"][cag]).sum()
        for bi, (ad, ruh_b) in enumerate(boss_liste):
            uygun = oyn & boss_k & (cag >= bs["cag"][ad])
            if not uygun.any():
                continue
            lam = h[uygun].sum() / 24
            p_kes = 1 - sum(math.exp(-lam) * lam ** k / math.factorial(k) for k in range(bs["grup_min"]))
            idx = np.where(uygun)[0]
            ag = h[idx] / h[idx].sum()
            for s in range(spawn):
                if R["u_boss"][g, s, bi] >= p_kes:
                    continue
                rr = np.random.default_rng([SM["tohum"], g, s, bi])
                if P["boss_bolusum"]:
                    n = min(bs["grup_boyutu"], len(idx))
                    sec = rr.choice(idx, n, replace=False, p=ag)
                    ruh[sec] += ruh_b / n
                else:
                    ruh[rr.choice(idx, p=ag)] += ruh_b
                olc["boss"] += 1
                olc["boss_ruh"] += ruh_b

        oynanan += h
        cag_saat += h
        olc["oyuncu_gun"] += oyn.sum()
        olc["saat"] += h.sum()
        olc["oy"] += oy_n.sum()
        olc["pinata"] += pin_n.sum()
        olc["chat"] += chat_n.sum()
        olc["afk"] += afk.sum()
        olc["olum"] += k_olum.sum()
        olc["voteparty"] += vp

        # Çağ yükseltme: her kapının en son sağlandığı an tutulur; en son sağlanan = bağlayıcı kapı
        alt = aktif & (cag < 6)
        c1 = np.minimum(cag + 1, 6)
        kosul = dict(para=bakiye >= bedel[c1] * tampon, ruh=ruh >= K["ruh_g"][c1], parca=parca >= K["parca_g"][c1],
                     sure=oynanan >= K["sure"][c1],
                     kapi=cag_saat >= (K["sure"][c1] - K["sure"][cag]) * P["zaman_carpani"] * kapi_u)
        for k, c in kosul.items():
            t = t_kapi[k]
            t[alt & c & np.isnan(t)] = cag_saat[alt & c & np.isnan(t)]
            t[alt & ~c] = np.nan
        hepsi = alt & np.logical_and.reduce(list(kosul.values()))
        cag_top = 0.0
        for i in np.where(hepsi)[0]:
            tt = {k: t_kapi[k][i] for k in KAPILAR}
            gecisler.append(dict(oyuncu=int(i), tip=tipler[tip[i]], eski=int(cag[i]), saat=float(cag_saat[i]),
                                 bagli=max(tt, key=lambda k: tt[k]), gun=g))
            b = bedel[cag[i] + 1]
            bakiye[i] -= b
            cag_top += b
            ruh[i] -= K["ruh_g"][cag[i] + 1]
            parca[i] -= K["parca_g"][cag[i] + 1]
            cag[i] += 1
            cag_saat[i] = 0.0
            for k in KAPILAR:
                t_kapi[k][i] = np.nan
        yut["cag"][g] = cag_top

        # Kadim: Tezgâh eşyaları (ucuzdan pahalıya), sonra Mühür
        tz_top = mh_top = 0.0
        for i in np.where(aktif & (cag == 6))[0]:
            for _ in range(4):
                if tezgah_n[i] < len(K["tezgah"]):
                    b, r, p = K["tezgah"][tezgah_n[i]]
                    if bakiye[i] >= b * tampon and ruh[i] >= r and parca[i] >= p:
                        bakiye[i] -= b; ruh[i] -= r; parca[i] -= p; tezgah_n[i] += 1; tz_top += b
                        continue
                if muhur_n[i] < len(K["muhur"]):
                    b, r = K["muhur"][muhur_n[i]]
                    if bakiye[i] >= b * tampon and ruh[i] >= r:
                        bakiye[i] -= b; ruh[i] -= r; muhur_n[i] += 1; mh_top += b
                        continue
                break
        yut["tezgah"][g], yut["muhur"][g] = tz_top, mh_top

        # İhtiyaç fazlası harcama: bir sonraki hedefin (çağ bedeli, Tezgâh, Mühür) üstündeki bakiyenin
        # günlük payı kozmetiğe gider (para kapısını geçmiş ama Ruh/parça/süre bekleyen oyuncu).
        hedef = bedel[np.minimum(cag + 1, 7)] * tampon
        k6 = cag == 6
        if k6.any():
            tz = np.array([K["tezgah"][min(n, len(K["tezgah"]) - 1)][0] for n in tezgah_n[k6]])
            mh = np.array([K["muhur"][min(n, len(K["muhur"]) - 1)][0] for n in muhur_n[k6]])
            hedef[k6] = np.where(tezgah_n[k6] < len(K["tezgah"]), tz, np.where(muhur_n[k6] < len(K["muhur"]), mh, 0)) * tampon
        if P["fazla_harcama"] > 0:
            fazla = np.where(aktif, np.maximum(bakiye - hedef, 0) * P["fazla_harcama"], 0.0)
            bakiye -= fazla
            yut["fazla"][g] = fazla.sum()

        ayrilan[g] = np.minimum(np.maximum(bakiye, 0), hedef)[aktif].sum()
        serbest[g] = np.maximum(bakiye - hedef, 0)[aktif].sum()
        reel[g] = (bakiye / W[cag])[aktif].mean() if aktif.any() else 0.0
        M[g] = bakiye[aktif].mean() if aktif.any() else 0.0
        M_med[g] = np.median(bakiye[aktif]) if aktif.any() else 0.0
        dagilim[g] = np.bincount(np.where(aktif, cag, 0), minlength=7)

    return dict(kay=kay, yut=yut, M=M, M_med=M_med, ayrilan=ayrilan, serbest=serbest, reel=reel, dagilim=dagilim, cag=cag, gecisler=gecisler, olc=olc,
                bakiye=bakiye, tip=tip, tipler=tipler, muhur=muhur_n, tezgah=tezgah_n, ruh=ruh, parca=parca,
                pinata_kisi=pinata_kisi, gs=gs, katilim=katilim)


def eski_sistem(K):
    """Karşılaştırma: sabit fiyat + sınırsız otomasyon (varsayım, denge.yml → simulasyon.eski_sistem)."""
    R = rastgele(K)
    es = SM["eski_sistem"]
    N, GUN = SM["oyuncu"], SM["gun"]
    med = OD["butce"]["medyan_gunluk_saat"]
    gs = med * np.exp(SM["gunluk_saat_sigma"] * R["z_saat"])
    verim = np.exp(SM["verim_sigma"] * R["z_verim"])
    bakiye = np.zeros(N)
    M, k, y = np.zeros(GUN), np.zeros(GUN), np.zeros(GUN)
    dlg = SM["gunluk_dalgalanma"]
    for g in range(GUN):
        aktif = R["katilim"] <= g
        h = np.where(aktif, gs * (1 - dlg + 2 * dlg * R["u_eski"][g]), 0.0)
        gelir = es["saatlik"] * verim * h * (1 + es["gunluk_buyume"] * np.maximum(g - R["katilim"], 0))
        bakiye += gelir * (1 - es["harcama"])
        k[g], y[g] = gelir.sum(), (gelir * es["harcama"]).sum()
        M[g] = bakiye[aktif].mean()
    return dict(M=M, k=k, y=y)


def metrikler(s):
    GUN, N = SM["gun"], SM["oyuncu"]
    kaynak = sum(s["kay"].values())
    yutak = sum(s["yut"].values())
    oran10 = float(yutak[-10:].sum() / kaynak[-10:].sum())
    M = s["M"]
    hafta = [float(M[d] / M[d - 7] - 1) for d in range(GUN - 22, GUN, 7)]   # son 4 hafta (gün 32→60)
    buyume = float((M[-1] / M[GUN - 29]) ** (1 / 4) - 1)
    dag = {e: int((s["cag"] == e).sum()) for e in range(1, 7)}
    kadim = dag[6] / N
    mod = max(dag, key=lambda e: dag[e])
    piramit = all(dag[e] >= dag[e + 1] for e in range(mod, 6)) and kadim <= SM["hedef"]["kadim_tavan"]
    net = [x for x in s["gecisler"] if x["eski"] == 5]
    net_sa = float(np.median([x["saat"] for x in net])) if net else None
    bagli = {}
    for x in net:
        bagli[KAPI_AD[x["bagli"]]] = bagli.get(KAPI_AD[x["bagli"]], 0) + 1
    zc = {}
    for e in range(1, 6):
        xs = [x["saat"] for x in s["gecisler"] if x["eski"] == e]
        d = SM_SURE[e + 1] - SM_SURE[e]
        if xs:
            zc[e] = round(float(np.median(xs)) / d, 2)
    a, sv, re_ = s["ayrilan"], s["serbest"], s["reel"]
    k10 = kaynak[-10:].sum()
    oran10_ayrilan = float((yutak[-10:].sum() + a[-1] - a[-11]) / k10)    # hedefe ayrılan birikim artışı yutak sayılır
    serbest_pay = float((sv[-1] - sv[-11]) / k10)                          # serbest fazlanın kaynağa oranı
    reel_buyume = float((re_[-1] / re_[GUN - 29]) ** (1 / 4) - 1)           # bakiye / W(çağ): kazanç saati cinsinden
    return dict(oran10=oran10, oran10_ayrilan=oran10_ayrilan, serbest_pay=serbest_pay, reel_buyume=reel_buyume,
                reel_hafta=[float(re_[d] / re_[d - 7] - 1) for d in range(GUN - 22, GUN, 7)],
                hafta=hafta, buyume=buyume, dag=dag, kadim=kadim, piramit=piramit, net_sa=net_sa,
                net_n=len(net), bagli=bagli, zc=zc, kaynak=kaynak, yutak=yutak,
                omur=float(yutak.sum() / kaynak.sum()))


SM_SURE = {c["sira"]: c["sure"] for c in CG["liste"]}


def r3(x):
    return round(float(x), 3)


def calistir():
    canli_dogrula()
    K = sabitler()
    P0 = parametreler()
    s = simule(P0, K)
    m = metrikler(s)
    es = eski_sistem(K)

    # Duyarlılık (± degisim)
    dv = SM["duyarlilik"]["degisim"]
    duy = []
    for ad in SM["duyarlilik"]["parametreler"]:
        etiket, fn = DUYARLILIK[ad]
        sat = dict(kod=ad, ad=etiket)
        for yon, f in (("eksi", 1 - dv), ("arti", 1 + dv)):
            P = copy.deepcopy(P0)
            fn(P, f)
            mm = metrikler(simule(P, K))
            sat[yon] = dict(oran10=r3(mm["oran10"]), oran10_ayrilan=r3(mm["oran10_ayrilan"]), kadim=r3(mm["kadim"]), buyume=r3(mm["buyume"]),
                            net_sa=None if mm["net_sa"] is None else round(mm["net_sa"], 1))
        sat["etki"] = r3(max(abs(sat["eksi"]["oran10"] - m["oran10"]), abs(sat["arti"]["oran10"] - m["oran10"])))
        duy.append(sat)
    duy.sort(key=lambda x: -x["etki"])

    # Senaryolar
    sen = []
    for sc in SM["senaryolar"]:
        P = copy.deepcopy(P0)
        P.update(copy.deepcopy(sc["degisim"]))
        ss = simule(P, K)
        mm = metrikler(ss)
        top_k = sum(v.sum() for v in ss["kay"].values())
        sen.append(dict(
            kod=sc["kod"], ad=sc["ad"], oran10=r3(mm["oran10"]), oran10_ayrilan=r3(mm["oran10_ayrilan"]), buyume=r3(mm["buyume"]), kadim=r3(mm["kadim"]),
            netherit_ve_ustu=r3((mm["dag"][5] + mm["dag"][6]) / SM["oyuncu"]),
            net_sa=None if mm["net_sa"] is None else round(mm["net_sa"], 1),
            gun60_bakiye=int(ss["M"][-1]),
            ilgili_kaynak_payi=r3((ss["kay"]["baslangic"].sum() if sc["kod"] == "S26" else
                                   ss["kay"]["rutbe"].sum() if sc["kod"] == "S25" else
                                   ss["kay"]["pinata"].sum() if sc["kod"] == "S30" else
                                   ss["kay"].get("balik", np.zeros(1)).sum() if sc["kod"] == "S31" else
                                   ss["kay"].get("zumrut", np.zeros(1)).sum() if sc["kod"] == "S32" else
                                   ss["kay"].get("cubuk", np.zeros(1)).sum() - ss["yut"].get("cubuk", np.zeros(1)).sum()
                                   if sc["kod"] == "S66" else 0) / top_k),
            boss_ruh_payi=r3(ss["olc"]["boss_ruh"] / max(ss["olc"]["boss_ruh"] + ss["olc"]["elit_ruh"], 1)),
            ruh_ilk10_payi=r3(np.sort(ss["ruh"])[-10:].sum() / max(ss["ruh"].sum(), 1)),
            muhur=int(ss["muhur"].sum()),
            piramit=bool(mm["piramit"])))
    return K, P0, s, m, es, duy, sen


# ══════════════════════════════════════════════════════════════
# Grafikler 6–9
# ══════════════════════════════════════════════════════════════
def grafikler(s, m, es, duy):
    GUN = SM["gun"]
    gun = np.arange(1, GUN + 1)
    alt, ust = YK["butce"]["oran_alt"], YK["butce"]["oran_ust"]

    def kayan(y, k, n=7):
        return np.array([y[max(0, i - n + 1):i + 1].sum() / max(k[max(0, i - n + 1):i + 1].sum(), 1) for i in range(len(y))])

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    ax[0].plot(gun, es["M"] / 1e3, color=PAL[6], lw=2, ls="--", label="Eski sistem (varsayım)")
    ax[0].plot(gun, s["M"] / 1e3, color=PAL[0], lw=2.4, label="Hard Survival · ortalama")
    ax[0].plot(gun, s["M_med"] / 1e3, color=PAL[1], lw=1.6, label="Hard Survival · medyan")
    ax[0].set(title="Aktif oyuncu başına bakiye", xlabel="Gün", ylabel="Bin Akçe")
    ax[0].legend()
    ax[1].axhspan(alt, ust, color=PAL[3], alpha=0.10, lw=0)
    ax[1].plot(gun, kayan(m["yutak"], m["kaynak"]), color=PAL[0], lw=2.4, label="Hard Survival (7 gün kayan)")
    ayr = m["yutak"] + np.diff(s["ayrilan"], prepend=0.0)
    ax[1].plot(gun, kayan(ayr, m["kaynak"]), color=PAL[1], lw=1.6, ls="-.", label="+ hedefe ayrılan birikim artışı")
    ax[1].plot(gun, kayan(es["y"], es["k"]), color=PAL[6], lw=2, ls="--", label="Eski sistem")
    ax[1].axhline(1, color=MUTED, lw=1, ls=":")
    ax[1].set(title=f"Yutak / Kaynak (bant {alt}–{ust})", xlabel="Gün", ylabel="Oran", ylim=(0, 1.3))
    ax[1].legend(loc="upper left", fontsize=8.5)
    kaydet(fig, "6_para_arzi_simulasyonu.png")

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6), gridspec_kw={"width_ratios": [1.6, 1]})
    renk = [c["renk"] for c in CG["liste"]]
    ax[0].stackplot(gun, s["dagilim"][:, 1:].T, colors=renk, labels=[c["ad"] for c in CG["liste"]], alpha=0.9)
    ax[0].set(title="Çağ dağılımı (katılmış oyuncular)", xlabel="Gün", ylabel="Oyuncu")
    ax[0].legend(fontsize=8, loc="upper left")
    dag = [m["dag"][e] / SM["oyuncu"] * 100 for e in range(1, 7)]
    ax[1].barh(np.arange(6), dag, color=renk)
    for i, v in enumerate(dag):
        ax[1].text(v + 0.5, i, f"%{nk(v, 1)}", va="center", fontsize=9)
    ax[1].set_yticks(np.arange(6), [c["ad"] for c in CG["liste"]], fontsize=9)
    ax[1].axvline(SM["hedef"]["kadim_tavan"] * 100, color=MUTED, ls=":", lw=1)
    ax[1].set(title=f"{GUN}. gün piramidi", xlabel="% oyuncu")
    kaydet(fig, "7_cag_piramidi.png")

    fig, ax = plt.subplots(1, 2, figsize=(12, 5))
    for a, d, adlar, c, bas in ((ax[0], s["kay"], KAYNAK_AD, PAL[0], "Kaynaklar"), (ax[1], s["yut"], YUTAK_AD, PAL[2], "Yutaklar")):
        top = {k: v.sum() for k, v in d.items()}
        sira = sorted(top, key=lambda k: top[k])
        tt = sum(v.sum() for v in s["kay"].values())       # iki panelde de payda: toplam kaynak
        a.barh([adlar[k] for k in sira], [top[k] / 1e6 for k in sira], color=c)
        for i, k in enumerate(sira):
            a.text(top[k] / 1e6, i, f"  %{nk(top[k] / tt * 100, 1)}", va="center", fontsize=8.5)
        a.set(title=f"{bas} · {GUN} gün (% = toplam kaynağa oran)", xlabel="Milyon Akçe")
        a.tick_params(axis="y", labelsize=8.5)
    kaydet(fig, "8_kaynak_yutak_kalemleri.png")

    fig, ax = plt.subplots(figsize=(10, 5.4))
    sira = duy[::-1]
    y = np.arange(len(sira))
    for i, d in enumerate(sira):
        ax.barh(i, d["eksi"]["oran10"] - m["oran10"], color=PAL[6], height=0.6)
        ax.barh(i, d["arti"]["oran10"] - m["oran10"], color=PAL[0], height=0.6)
    ax.set_yticks(y, [d["ad"] for d in sira], fontsize=8.5)
    ax.axvline(0, color=MUTED, lw=1)
    dv = SM["duyarlilik"]["degisim"]
    ax.set(title=f"Duyarlılık: son 10 gün yutak/kaynak (taban {nk(m['oran10'], 3)}),  parametre ×{1 - dv} / ×{1 + dv}",
           xlabel="Orandaki değişim")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=PAL[6], label=f"parametre ×{1 - dv}"), Patch(color=PAL[0], label=f"parametre ×{1 + dv}")],
              loc="lower right")
    kaydet(fig, "9_duyarlilik.png")


def sade(x):
    """numpy türlerini YAML'ın yazabileceği yerleşik türlere çevirir."""
    if isinstance(x, dict):
        return {sade(k): sade(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [sade(v) for v in x]
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, np.floating):
        return float(x)
    if isinstance(x, np.bool_):
        return bool(x)
    return x


def ozet_yaz(K, s, m, es, duy, sen):
    GUN, N = SM["gun"], SM["oyuncu"]
    o = s["olc"]
    og = max(o["oyuncu_gun"], 1)
    top_k = sum(v.sum() for v in s["kay"].values())
    top_y = sum(v.sum() for v in s["yut"].values())
    tipler = {}
    for ti, ad in enumerate(s["tipler"]):
        mm = s["tip"] == ti
        tipler[ad] = dict(oyuncu=int(mm.sum()), gun60_bakiye_ort=int(s["bakiye"][mm].mean()),
                          cag_ort=round(float(s["cag"][mm].mean()), 2),
                          kadim=int((s["cag"][mm] == 6).sum()), muhur=int(s["muhur"][mm].sum()))
    statik = {r[0]: r for r in csv_oku("yutak_butcesi.csv")}
    hd = SM["hedef"]
    ozet = {
        "aciklama": ("Gün 5 ajan tabanlı simülasyon (kaynak/egriler.py). Parametreler denge.yml → simulasyon, "
                     "oduller, yutaklar; ödül değerleri üreticinin çıktısı. Tohum sabit (deterministik)."),
        "model": {"oyuncu": N, "gun": GUN, "tohum": SM["tohum"], "katilim_gun": SM["katilim_gun"],
                  "medyan_gunluk_saat": OD["butce"]["medyan_gunluk_saat"], "verim_sigma": SM["verim_sigma"],
                  "tipler": {k: v["pay"] for k, v in SM["tipler"].items()}},
        "hedefler": {
            "yutak_kaynak_son10": {"deger": r3(m["oran10"]), "bant": [YK["butce"]["oran_alt"], YK["butce"]["oran_ust"]],
                                   "tamam": bool(YK["butce"]["oran_alt"] <= m["oran10"] <= YK["butce"]["oran_ust"])},
            "haftalik_buyume_son4": {"deger": r3(m["buyume"]), "haftalar": [r3(x) for x in m["hafta"]],
                                     "tavan": hd["haftalik_buyume_tavan"],
                                     "tamam": bool(m["buyume"] < hd["haftalik_buyume_tavan"])},
            "ayrilan_birikim_duzeltmeli_oran_son10": r3(m["oran10_ayrilan"]),
            "serbest_fazla_payi_son10": r3(m["serbest_pay"]),
            "reel_haftalik_buyume_son4": {"deger": r3(m["reel_buyume"]), "haftalar": [r3(x) for x in m["reel_hafta"]]},
            "kadim_payi_gun60": {"deger": r3(m["kadim"]), "tavan": hd["kadim_tavan"], "tamam": bool(m["kadim"] <= hd["kadim_tavan"])},
            "piramit_saglikli": bool(m["piramit"]),
            "netherit_kadim_medyan_sa": {"deger": None if m["net_sa"] is None else round(m["net_sa"], 1),
                                         "gecis_sayisi": m["net_n"], "hedef": hd["netherit_kadim_sa"],
                                         "baglayici_kapi": m["bagli"]},
        },
        "gun60_bakiye": {"ortalama": int(s["M"][-1]), "medyan": int(s["M_med"][-1]),
                         "toplam_para_arzi": int(s["bakiye"].sum())},
        "cag_dagilimi_gun60": m["dag"],
        "omur_boyu_yutak_kaynak_60gun": r3(m["omur"]),
        "statik_butce_omur_boyu": float(statik["Ömür boyu"][-1]),
        "efektif_zaman_carpani": {f"{e}→{e + 1}": v for e, v in m["zc"].items()},
        "kaynak_kalemleri_pay": {KAYNAK_AD[k]: r3(v.sum() / top_k) for k, v in s["kay"].items()},
        "yutak_kalemleri_pay_kaynaga": {YUTAK_AD[k]: r3(v.sum() / top_k) for k, v in s["yut"].items()},
        "olcumler_S36": {
            "oy_kisi_gun": round(o["oy"] / og, 2), "varsayim_oy_kisi_gun": OD["butce"]["oy_sitesi"],
            "pinata_kisi_gun": round(o["pinata"] / og, 3), "varsayim_pinata_kisi_gun": OD["butce"]["pinata_gunluk"],
            "voteparty_gunluk": round(o["voteparty"] / GUN, 2),
            "chatgames_kazanma_kisi_gun": round(o["chat"] / og, 3),
            "varsayim_chatgames_kisi_gun": OD["butce"]["chatgames_gunluk_kazanma"],
            "afk_saat_kisi_gun": round(o["afk"] / og, 2), "varsayim_afk_saat": OD["butce"]["afk_gunluk_saat"],
            "oyun_saati_kisi_gun": round(o["saat"] / og, 2), "olum_saatlik": round(o["olum"] / max(o["saat"], 1), 3),
            "pinata_katilimci_basina": round(s["pinata_kisi"], 1),
            "jobs_limiti_kesinti_payi": r3(o["jobs_kesinti"] / max(o["jobs_ham"], 1)),
            "jobs_limiti_kesinti_payi_cag": {e: r3(o["jobs_kesinti_cag"][e] / max(o["jobs_ham_cag"][e], 1))
                                             for e in range(1, 7)},
            "boss_oldurme": o["boss"], "boss_ruh_payi": r3(o["boss_ruh"] / max(o["boss_ruh"] + o["elit_ruh"], 1)),
            "ruh_ilk10_payi": r3(np.sort(s["ruh"])[-10:].sum() / max(s["ruh"].sum(), 1)),
        },
        "tipler_gun60": tipler,
        "eski_sistem": {"gun60_bakiye": int(es["M"][-1]),
                        "yutak_kaynak_son10": r3(es["y"][-10:].sum() / es["k"][-10:].sum())},
        "duyarlilik": {"degisim": SM["duyarlilik"]["degisim"], "taban_oran10": r3(m["oran10"]), "parametreler": duy},
        "senaryolar": sen,
    }
    with open(os.path.join(OUT, "simulasyon_ozeti.yml"), "w", encoding="utf-8") as f:
        f.write("# HARD SURVIVAL ◆ Simülasyon özeti — kaynak/egriler.py üretti, elle düzenlemeyin.\n")
        yaml.safe_dump(sade(ozet), f, allow_unicode=True, sort_keys=False, width=120)
    return ozet


def main():
    egriler_ciz()
    K, P0, s, m, es, duy, sen = calistir()
    grafikler(s, m, es, duy)
    oz = ozet_yaz(K, s, m, es, duy, sen)
    h = oz["hedefler"]
    print(f"Son 10 gün yutak/kaynak {h['yutak_kaynak_son10']['deger']}  ·  haftalık büyüme "
          f"{h['haftalik_buyume_son4']['deger']}  ·  Kadim {h['kadim_payi_gun60']['deger']}  ·  piramit "
          f"{'sağlıklı' if h['piramit_saglikli'] else 'BOZUK'}  ·  Netherit→Kadim {h['netherit_kadim_medyan_sa']['deger']} sa")
    print("Çağ dağılımı:", oz["cag_dagilimi_gun60"], " ömür boyu", oz["omur_boyu_yutak_kaynak_60gun"])
    print("En hassas:", ", ".join(f"{d['kod']} {d['etki']}" for d in duy[:5]))


if __name__ == "__main__":
    main()
