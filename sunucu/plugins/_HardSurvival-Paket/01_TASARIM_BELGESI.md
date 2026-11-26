# HARD SURVIVAL ◆ Oyun Tasarım Belgesi

**Sürüm** 1.0 · **Sunucu** CrazySurvival v4.2 (Paper, 1.21.x) · **Dil** Türkçe

---

## 1 · Tasarım felsefesi

Üç ilke her kararı belirler:

1. **Emek çapası.** Her eşyanın değeri, medyan oyuncunun onu elde etmek için harcadığı süreden türetilir. Fiyatlar keyfî değil, tek bir formülün çıktısıdır.
2. **Kapalı devre para.** Sisteme giren her akçe için bir çıkış kapısı vardır. Hedef: yutak / kaynak oranı 0,70–0,95.
3. **Kazanılmış ilerleme.** Güç satın alınamaz; zaman, beceri ve risk ile kazanılır. Para, ilerlemenin *bedelidir*, kendisi değil.

---

## 2 · Para birimleri

| Birim | Sembol | Kaynak | Devredilebilir | Görevi |
|---|---|---|---|---|
| Akçe (Vault) | ⛃ | Meslek, satış, görev | Evet (Bakır Çağı+) | Günlük ekonomi |
| Ruh | ✧ | Elit / zindan yaratıkları | **Hayır** | Çağ ve prestij bedeli |
| Kadim Parça | ⚜ | Elit yaratık (nadir) | **Hayır** | Üst çağ anahtarı |

Ruh ve Kadim Parça'nın devredilemez olması, alt hesap çiftliğini ve gerçek para ticaretini (RMT) yapısal olarak keser: üst çağların bedeli *başkasına ödetilemez*.

---

## 3 · Değer motoru

### 3.1 Temel değer
```
V = T × 2000 / 3600          T: medyan emek (sn/adet)
S0 = 0,50 · V                 satış tabanı
B0 = 1,60 · V                 alış tabanı
```
`B0 / S0 = 3,2` olduğundan, bir eşyayı alıp satarak kâr etmek matematiksel olarak imkânsızdır. Üretici her eşya için bunu doğrular (`assert B0 > 1,5·S0`).

### 3.2 Çürüyen satış (enflasyon kalkanının çekirdeği)
```
P(n) = S0 · 0,5^(n / H)       n: bugün o eşyadan satılan adet (oyuncu başına)
P ≥ 0,30 · S0                 taban
sıfırlama: her gün 00:00
```
Yarı ömür `H`, kategoriye göre:

| Kategori | H (adet/gün) | Örnek |
|---|---|---|
| toplu_blok | 2 304 | kırıktaş, toprak |
| ciftlik | 1 728 | buğday, havuç |
| odun | 1 152 | kütükler |
| ganimet | 640 | kemik, inci |
| maden | 512 | demir, kömür |
| nadir | 64 | elmas, shulker kabuğu |
| efsane | 8 | netherit, nether yıldızı |

**Neden işe yarar:** Otomatik çiftlik sahibi 50 000 buğday da üretse, günlük gelirinin büyük bölümü ilk ~3 000 adette oluşur; sonrası tabanda kalır. Üretim kapasitesi sınırsız büyüse bile **gelir log-doğrusal** büyür. Sürekli değişen fiyat değil, *günlük kota* mantığı olduğu için oyuncu her sabah tam fiyatla başlar.

### 3.3 Talep duyarlı alış
```
B(n) = B0 · (1 + 0,5 · n / D)     D = 10·H,  n: sunucu genelinde bugün alınan adet
B ≤ 2 · B0
```
Kıtlık anında fiyat kendiliğinden yükselir; stokçuluk cezalandırılır.

### 3.4 Örnek fiyatlar

| Eşya | Emek | S0 | Taban | B0 |
|---|---|---|---|---|
| Kırıktaş | 0,8 sn | 0,22 | 0,07 | 0,71 |
| Buğday | 2 sn | 0,56 | 0,17 | 1,78 |
| Meşe kütüğü | 2,4 sn | 0,67 | 0,20 | 2,13 |
| Demir külçe | 11 sn | 3,06 | 0,92 | 9,78 |
| Ender incisi | 20 sn | 5,56 | 1,67 | 17,78 |
| Elmas | 110 sn | 30,56 | 9,17 | — |
| Netherit külçe | 4 200 sn | 1 166,67 | 350 | — |

Tam liste: `veri/esya_fiyatlari.csv` (104 eşya).

### 3.5 İstismar kapıları ve kapatılması

| Kapı | Kapatma |
|---|---|
| Sayaç bölme (ham cevher + külçe ayrı sayılır) | Ham cevher ve sıkıştırılmış bloklar **satılamaz** |
| Satış asası çürümeyi atlar (AxSellwands builtin) | Asa fiyatı = **taban** (%30) |
| Satış çubuğu çarpanı 1,2 / 1,3 / 1,5 (UltimateShop `sell_sticks` A / B / C) | Üçü de `sellstick_carpani` 0,9 (üretici; kullanım sayısı canlıdan). Çubuk dükkânın çürüyen fiyatını × çarpan öder (`SellProductMethod.startSell`), kesinti yutaktır. Free sürümde çubuk hiç çalışmaz (S55, S66) |
| Mevcut bakır al 12 / sat 11 (arbitraj) | Tüm fiyatlar formülden; marj ≥ 3,2× |
| Yerleştir-kır meslek parası | Jobs PlaceAndBreak + blok zamanlayıcı (yerleştirme 900 sn, kırma 60 sn: Jobs'un üst sınırları) |
| Spawner tarlası | Jobs ödemesi %15 (LuckPerms `jobs.nearspawner.-0.85`) |
| Olgunlaşmamış ekini kırıp yeniden ekmek | Çiftçi anahtarları olgunluk sonekli (`wheat-7`, `beetroots-3`, `cocoa-2` …): yalnızca olgun ekin öder |
| Köylü takası → zümrüt → dükkân (24 kâğıt, 32 çubuk, 20 buğday = 1 zümrüt) | Zümrüt **satılamaz** (dükkân ve asa); alış kalır. Üretici arbitrajı `koylu_takasi` ile denetler (§3.6, S32) |
| AFK / otomatik balık çiftliği (EvenMoreFish satışı çürümez) | `exploits.afk-fishing` açık: iğne aynı bölgede kaldıkça 10. avdan sonra her av iptal (S31, §12.5) |

### 3.6 Köylü takası ve zümrüt (S32)
Köylüler bazı ucuz eşyaları zümrütle **satın alır**. Zümrüt dükkânda satılabilseydi her takas bir para kapısı olurdu:
```
arbitraj oranı = S0(zümrüt) / (adet × S0(girdi))        S0(zümrüt) = 140 sn × 2000/3600 × 0,50 = 38,89 ⛃
```
| Takas (vanilla, indirimsiz) | Zümrüt başına emek | Girdinin satış değeri | Oran | Taban fiyatta (11,67 ⛃) |
|---|---|---|---|---|
| Kütüphaneci: 24 kâğıt | 7,2 sn | 2,00 ⛃ | **19,4** | 5,8 |
| Okçu: 32 çubuk | 9,6 sn | 2,67 ⛃ | 14,6 | 4,4 |
| Çiftçi: 4 karpuz / kasap: 10 tatlı meyve | 10 sn | 2,78 ⛃ | 14,0 | 4,2 |
| Çiftçi: 20 buğday | 40 sn | 11,11 ⛃ | 3,5 | 1,05 |
| En pahalı girdi: kasap 14 çiğ tavuk | 126 sn | 35,00 ⛃ | 1,1 | 0,33 |

Tablonun tamamı (21 takas): `veri/koylu_arbitraji.csv`. Hepsinde oran 1'in üstünde: zümrüdün emek çapası (140 sn,
cevher kazma) köylü yolunda 7–126 sn'ye iner. Taban fiyat da bunu kapatmaz: kâğıt yolunda tabandaki zümrüt bile girdinin
5,8 katı ve taban satışta sınır yok (S50). Takas başına 12–16 kullanım, köylü iş bloğunda Minecraft gününde 2 kez
yenilenir; 10 köylülük bir takas salonu gerçek saatte birkaç yüz zümrüt verir. Kür ve Köyün Kahramanı indirimi
girdi adedini daha da düşürür, yani tablo alt sınırdır.

**Karar: zümrüt satılamaz** (`deger_kayit.yml → EMERALD sat: false`). Dükkânda satış fiyatı ve AxSellwands fiyatı
kalkar; Elmas Çağı alışı (B0 124,44 ⛃) kalır, çünkü dükkândan zümrüt almak yutaktır.
- **Neden çiftlik kategorisi değil:** zümrüt T'si en ucuz yola (kâğıt, 7,2 sn) çekilip `ciftlik` (H 1 728) yapılırsa
  S0 2,00 ⛃ olur ve arbitraj S0 düzeyinde kapanır. Ama zümrüdün ayrı bir satış sayacı olur: bir şeker kamışı çiftliği,
  kendi 1 728 adetlik yarı ömrüne ek olarak 1 728 zümrütlük ikinci bir tam fiyat kotası kazanır (§3.5 sayaç bölme).
  Kür indirimiyle girdi 7,2 sn'nin de altına iner. Satılamaz yapmak iki sorunu birden kapatır.
- **Bedeli:** zümrüt cevheri bulan madenci zümrüdü dükkâna satamaz; zümrüdün değeri köylü takasında (büyülü kitap,
  elmas donanım) kalır. Jobs'ta köylü takası (`VTrade`) ödeyen meslek yok.
- **Denetim:** `denge.yml → koylu_takasi` en ucuz takasları listeler. Zümrüt yeniden satılabilir yapılırsa üretici,
  zümrüdün S0'ı herhangi bir takasın girdi değerini aştığında durur.

---

## 4 · Çağ sistemi (ilerleme omurgası)

```
Hedef saatlik kazanç   W(e) = 1500 · 1,55^(e−1)
Yükselme bedeli        C(e) = W(e−1) · saat_yükü(e)
```

| Çağ | Hedef ⛃/sa | Bedel ⛃ | Ruh | Parça | Süre | Güç | Meslek | Açtığı |
|---|---|---|---|---|---|---|---|---|
| ◇ Çakıl | 1 500 | — | — | — | — | — | — | 2 ev, temel dükkân |
| ◈ Bakır | 2 325 | 7 500 | — | — | 4 sa | 20 | 10 | Takas, mezat, kelle ödülü (/pay kapalı, S38) |
| ◆ Demir | 3 604 | 28 000 | 150 | — | 15 sa | 60 | 35 | **Nether**, 3. meslek |
| ⬥ Elmas | 5 586 | 86 000 | 600 | 4 | 40 sa | 130 | 80 | **Zindan I** |
| ⬢ Netherit | 8 658 | 250 000 | 2 500 | 16 | 80 sa | 230 | 140 | **End**, Zindan II |
| ⚜ Kadim | 13 420 | 570 000 | 8 000 | 48 | 140 sa | 380 | 220 | Kadim Tezgâh, Mühür |

- Yükselme `/cag` menüsünden yapılır; para, ruh ve parça **yakılır**.
- Kadim saat yükü Gün 5'te 80 → 66 (bedel 690 000 → 570 000 ⛃): Netherit'te bedel artık bağlayıcı değil, Kadim'e
  geçiş süre kapısıyla ~90 saat (S42, §13.5).
- LuckPerms `promote cag` sıralı çalışır: çağ atlanamaz.
- Ticaret Bakır Çağı'nda açılır → yeni hesaplar ilk saatte para aktaramaz (alt hesap kalkanı).

### 4.1 Kadim Mühür (sonsuz prestij)
```
Bedel(k) = 750 000 · 1,35^(k−1)        k = 1…10
```
I. mühür 750 000 ⛃, X. mühür 11 milyon ⛃; toplam ~40,7 milyon. Zengin oyuncunun fazla parası için **en üst yutak**: kalıcı unvan verir, güç vermez.

---

## 5 · Meslekler (Jobs Reborn)

```
Gelir/eylem   = V(eylem) · 0,40/0,60 · 0,50       (toplam kazancın %40'ı meslekten)
Seviye çarpanı = 1 + 0,6 · L / (L + 40)            tavan ×1,6 (eski: ×3)
Çoklu meslek   × (1 − 0,10 · (meslek − 1))
XP(L)         = 60L + 6L² + 0,05L³                 max 100
Saatlik tavan = 800 + 21 · toplam_seviye      (S49: eğim 15 → 21)
Vergi         = %8, hiçbir hesaba aktarılmaz (saf yutak)
```

| Seviye | Kümülatif süre | Gelir çarpanı | Saatlik tavan |
|---|---|---|---|
| 10 | 0,4 sa | ×1,12 | 1 010 |
| 25 | 4,8 sa | ×1,23 | 1 325 |
| 50 | 36 sa | ×1,33 | 1 850 |
| 75 | 126 sa | ×1,39 | 2 375 |
| 100 | 320 sa | ×1,43 | 2 900 |

Doygun (rasyonel) çarpan, Jobs'un ayrıştırıcısında güvenle çalışan yalnızca `+ − × ÷` işlemleriyle yazıldı.

**Saatlik tavan ve çağ hedefi (S49).** Tavan Jobs'ta `Economy.Limit.Money.MoneyLimit: 800+21*totallevel`; `totallevel`
oyuncunun mevcut mesleklerinin seviye toplamıdır (jar: `JobsPlayer.getTotalLevels`, `TimeLimit` 3 600 sn). Kural: çağ
kapısındaki toplam seviyede (§4 "Meslek" sütunu) tavan, hedef meslek gelirinden (0,40 × W(e)) küçük olmamalı. Eğim
15'te Demir–Kadim girişinde tavan hedefin %76–92'siydi (Kadim 4 100 < 5 368 ⛃/sa); kuralı sağlayan en küçük tam eğim
21'dir. Çağ girişinde tavan / hedef: Çakıl 1,33 · Bakır 1,09 · Demir 1,06 · Elmas 1,11 · Netherit 1,08 · Kadim 1,01;
çağ ortasında 1,17–1,51. Simülasyonda tavanın kestiği meslek geliri %5,1'den %2,0'a indi (çağ başına %1,6–3,7, yalnızca
verimi medyanın üstünde olanlar).

**Meslek dosyaları canlıdan türetilir (J6).** Üretici canlı `Jobs/jobs/*.yml` dosyalarını okur ve yalnızca ödeme/XP
değerlerini yazar (eylem girdilerinin `income`/`points`/`experience` değerleri, dört ilerleme denklemi, `max-level` 100);
ad, açıklama, renk, GUI, `rejoinCooldown` ve canlıdaki bütün eylem bölümleri (Tame, Breed, Shear, Place, Collect,
TNTBreak …) korunur. Girdi kuralları:

| Kural | Girdi | Emek T |
|---|---|---|
| A | Tasarım tablosunda (`deger_kayit.yml → kirma_emek`, `yaratik_emek`; elitler) | medyan emek |
| B | Canlıda olup tasarımda olmayan (tasarım dışı meslekler dâhil) | canlı gelir / 0,50 (`meslek.canli_kalibrasyon`: 67 eşleşen girdide canlı ⛃ / emek-sn medyanı) |
| B1 | Aynı malzeme meslekte tasarım bölümünde de var (yerleştirme cezası, TNT kırma) | T_tasarım × canlı gelir / canlı kırma geliri |
| C | `meslek.odemesiz`: ekim (hasat emeğinde zaten sayılı), çiçek (kemik tozuyla emeksiz), demir ve kar golemi (otomatik çiftlik) | ödeme 0 |

J7: 26.x yaratıkları (`creaking`, `parched`, `camel_husk`, `zombie_nautilus`, `sulfur_cube`) `yaratik_emek`te; tasarımla eklenen girdiler (A+) DeluxeMenus bilgi menülerinde canlı satırların yanında gösterilir.

Tasarım dışı yedi meslek (Builder, Crafter, Enchanter, Brewer, Weaponsmith, Fisherman, Explorer) canlıda eski
denklemle (seviye 200'de ×3) ve emek çapasının 2,7 katı tabanla para veriyordu; artık aynı gelir payı, seviye çarpanı
ve XP eğrisiyle öder. Balıkçının çapası ödül bütçesindeki balık emeği (20 sn/av). Kalan risk: yerleştir-kır ve
elitra keşfi döngüleri (Builder, Explorer) emekten hızlı ödeme üretebilir; saatlik tavan bunları sınırlar (§13.6).
Canlı DeluxeMenus meslek bilgi menüleri (`gui_menus/jobs/info/`) aynı değerlerle yeniden hesaplanır. Ayrıntı:
`docs/ACIK_SORUNLAR_3.md`, girdi listesi `veri/meslek_eylemleri.csv`.

---

## 6 · Yetenekler (AuraSkills)
```
XP(L) = 70 · (L−1)^2,25 + 200
```
Eski eğriye göre erken seviyeler daha hızlı (ilk saatte tatmin), 50+ seviyeler belirgin şekilde yavaş. Tablo: `veri/yetenek_seviyeleri.csv`.

---

## 7 · Tehlike katmanı

### 7.1 Dünya ölçeklemesi (MythicMobs)
```
L      = 1 + ⌊mesafe / 400⌋        (Nether: /100, End: /800)
Can    = V · (1 + 0,15 · (L−1))
Hasar  = V · (1 + 0,08 · (L−1))
```
Eski üstel `1,05^L` eğrisi 10 000 blokta ×7'ye çıkıyordu; yeni doğrusal eğri ×4,75 can / ×3,0 hasar ile **öngörülebilir** kalır. Uzağa gitmek risklidir ama imkânsız değildir.

### 7.2 Elit yaratıklar

| Yaratık | Dünya | Koşul | Taban ödül | Parça şansı |
|---|---|---|---|---|
| ☠ Gece Avcısı | world | gece, açık alan | 3 + L ✧ | %3 |
| ➶ Kemik Okçu | world | gece, açık alan | 3 + L ✧ | %3 |
| ✺ Mağara Dokumacısı | world | y < 40 | 2 + L ✧ | %2,5 |
| 🔥 Kül Muhafız | nether | — | 6 + L ✧ | %6 |
| ◈ Hiçlik Gezgini | end | adalar (>800) | 8 + L ✧ | %8 |
| ⚜ Çürük Lord | world | gece, >1500 blok | 120 + L ✧ | 2–3 garanti |

**Teknik tercih:** Tüm spawnlar `Action: REPLACE`. Vanilla doğal spawn olayını devralır; ek spawn noktası üretmez ve vanilla mob sınırına uyar. `ADD` yöntemine göre TPS maliyeti fiilen sıfırdır.

Her yetenek önce görsel/işitsel uyarı verir, sonra 0,5–1,25 sn gecikmeyle etki eder: zorluk *ölçülebilir tepki* ile aşılır, şansla değil.

### 7.3 Ölüm bedeli
```
PvE ölümünde: bakiye ≥ 1 000 ise %3 yakılır, tavan 30 000 ⛃
PvP ölümünde: ceza yok (NotBounties ekonomisine dokunulmaz)
```
Servet büyüdükçe risk büyür; ama tek ölüm kimseyi sıfırlamaz.

---

## 8 · Para arzı simülasyonu (60 gün · 400 oyuncu · ajan tabanlı)

`kaynak/egriler.py` (Gün 5). Bütün parametreler `denge.yml`'den gelir: model varsayımları `simulasyon:`, ödül ve gider
oranları `oduller:` / `yutaklar:`; ödüllerin gerçekleşen değerleri üreticinin çıktısından (`veri/odul_butcesi.csv`,
`veri/kasa_degerleri.csv`). Formüller (W(e), çağ bedeli, yuvarlama, eşya S0/H, elitler) `generator.py`'den içe aktarılır.
Canlıdan alınan üç değer (VoteParty eşiği 200, ChatGames aralığı 600 sn, boss yeniden doğma 14 400 sn) her çalışmada canlı
dosyayla, boss Ruh'u (`kararlar.S27_boss_ruh`, 300/500) paket çıktısıyla karşılaştırılır; sapma varsa simülasyon durur. Tek tohum, ortak rastgele
sayılar: iki çalıştırma aynı sonucu verir, senaryo farkları gürültü değildir. Ayrıntı: `docs/GUN5_SIMULASYON.md`.

### 8.1 Model
- **Oyuncular:** ilk 30 günde katılım; oynanan günde süre lognormal (medyan 2,2 sa, σ 0,55); verim lognormal (σ 0,35).
- **Tipler:** çiftçi/otomasyoncu %25, savaşçı %20, tüccar %10, AFK'cı %15, gündelik %30. Tip; oyun süresini, oynama
  olasılığını, AFK, avlanma, ölüm, mezat, kozmetik, oy ve görev davranışını değiştirir.
- **Kaynak:** emek W(e) × verim (meslek %40, Jobs saatlik limitiyle; satış %60), otomatik çiftlik (çürüyen satış
  `S0·H·F(n/H)`, taban sonrası doğrusal), ödüller (oy, görev, giriş, rütbe, sohbet oyunu, piñata, AFK, Quests,
  başlangıç kodu). Sohbet oyunu ve piñata sunucu düzeyindedir: 10 dakikada 1 oyun, 200 oyda 1 VoteParty, katılım
  çevrimiçi süreyle orantılı.
- **Yutak:** çağ bedeli, Kadim Tezgâh, Mühür, ölüm cezası (%3, tavan 30 000, Poisson), komut ücretleri, RTP, claim
  (çevrimdışı dahil), meslek vergisi, dükkân alışı, kozmetik, mezat/takas kesintisi. **Ticaret kilidi:** Çakıl Çağı
  mezatta alıp satamaz, takas ve `/pay` yapamaz.
- **İlerleme kapıları:** akçe (bedel × 1,15 yedek), Ruh ve Kadim Parça (elit avı, spawn_sans ağırlıklı karışım; boss
  Ruh'u son vuruşa), oyun süresi ve meslek/güç kapısı ((süre(e+1) − süre(e)) × zaman_carpani, bireysel σ 0,2).

### 8.2 Sonuçlar (taban: paketin şu anki hâli)

| Gösterge | Hedef | Sonuç |
|---|---|---|
| Son 10 gün yutak / kaynak (ham) | 0,70–0,95 | **0,563** ✘ |
| Aynı, hedefe ayrılan birikimin artışı yutak sayılırsa | — | 0,860 |
| Kişi başı bakiye büyümesi (son 4 hafta, haftalık) | < %12 | **%37,8** ✘ (kazanç saati cinsinden %24,7) |
| 60. günde Kadim | ≤ %8 | **%1,0** ✔ |
| Çağ piramidi (60. gün) | sağlıklı | ✔ Bakır %10,8 · Demir %35,2 · Elmas %40,0 · Netherit %13,0 · Kadim %1,0 |
| Netherit → Kadim (statik bütçe, S42) | ~90 sa | **90,0 sa** ✔ (bedel bağlayıcı değil) |
| Netherit → Kadim (simülasyon, 4 geçiş) | — | medyan 108,5 sa; bağlayıcı kapı 3'ünde meslek/güç |
| 60. gün bakiye (ortalama / medyan) | — | 237 823 / 148 065 ⛃ (eski model: 639 775) |

Kaynakların %90'ı emek (satış %55, meslek %36), %5,6'sı otomatik çiftlik, %4'ü ödüller. Yutakların kaynağa oranı:
çağ bedeli 0,228, ölüm 0,135, dükkân 0,050, kozmetik 0,036, meslek vergisi 0,029, claim 0,019, RTP 0,013, Mühür
0,012, ulaşım 0,010, devir 0,007, Tezgâh 0,004, tamir 0,003.

**Ham oran neden bandın altında?** 60 günlük bir açılışta herkes bir sonraki, daha büyük bedele biriktirir (bedeller çağ
başına ×2,9 büyür). Pencerede ödenen bedeller, biriktirilenlerden küçük kalır. Hedefe ayrılan birikimin artışı yutak
sayıldığında oran 0,86 (bantta). Kalan %14 serbest fazla: çoğu Ruh ve parça bekleyen çiftçi ve tüccarda (60. gün ortalama
bakiye 362 000 ve 490 000 ⛃). Ufuk 120 güne uzatılınca haftalık büyüme %10,4'e iner (hedefin altında), ama Kadim
%12'ye çıkar. Makul hiçbir `denge.yml` ayarı ham oranı 60 günde 0,70'e çıkarmıyor (§8.3); bu yüzden bu iki hedef için
katsayı değiştirilmedi (S47).

### 8.3 Duyarlılık ve senaryolar
Parametreler ×0,5 / ×1,5. Son 10 gün oranını en çok değiştiren beş parametre: PvE ölüm sıklığı (±0,06), zaman
çarpanı (0,03), dükkân alış payı (0,03), kozmetik payı (0,02), elit öldürme hızı (0,02). S36'nın ödül varsayımları
(oy sitesi, AFK saati, piñata, sohbet oyunu) oranı 0,005'ten az değiştirir: ödüller kaynağın %4'ü.
Karar seçeneklerinin (S25, S26, S27, S30; S26, S27, S30 26.11.2026'da uygulandı) hiçbiri oranı 0,003'ten fazla değiştirmiyor. Kapatılan istismarlar
açık olsaydı (senaryo, `simulasyon.istismar`): AFK balık çiftliği (AFK saatinin yarısı) oranı 0,565 → 0,546, köylü
zümrüdü (otomasyoncu saatte 30 / 100 zümrüt) 0,550 / 0,531, satış çubuğu ×1,5 (oyuncuların %10'u) 0,557 olurdu.
Paketteki ×0,9 çubuk 0,570 verir. S27 boss Ruh'u parayı
etkilemiyor, ama Ruh'un %47'sini üretiyor ve en zengin 10 oyuncunun Ruh payını %23'ten %40'a çıkarıyor.
Tablolar: `docs/GUN5_SIMULASYON.md`.

### 8.4 Ölçülen varsayımlar (model içi; canlı veri değil)
Medyan oyuncu günde 1,32 oy verir (varsayım 2), 0,22 piñataya katılır (1), 0,61 sohbet oyunu kazanır (1), 3,35 saat AFK
kalır (4). Ödül bütçesi (§12.4) bu yüzden üst sınır olarak kalır. Çağda geçen süre kapı süresinin 1,65–2,2 katı
(`zaman_carpani` varsayımı 1,5). Jobs saatlik para limiti meslek gelirinin %2,0'ını keser (S49 öncesi %5,1).

Grafikler: `egriler/` (9 adet: 1–5 denge eğrileri, 6 para arzı, 7 çağ piramidi, 8 kaynak/yutak kalemleri,
9 duyarlılık). Yeniden üretmek için `python kaynak/generator.py && python kaynak/egriler.py`.

---

## 9 · Teknik mimari

```
kaynak/denge.yml ─┐
kaynak/deger_kayit.yml ─┼─► generator.py ─► plugins/**  (UltimateShop, Jobs, AxSellwands,
kaynak/tr_isimler.py ─┘                       AuraSkills, MythicMobs, DeluxeMenus, CE, LP,
                                              ödüller §12: Quests, ODailyQuests, ExcellentCrates,
                                              EvenMoreFish, piñata, ChatGames, AxAFKZone, CrazyVouchers;
                                              yutaklar §13: PlayerAuctions, AxTrade, NotBounties, PlayerWarps,
                                              BetterRTP, UltimateClaims, Essentials yaması, kozmetik menüleri)
                                         └─► veri/*.csv  (denge tabloları)
```
- **Menü, lore ve mesaj kuralları** `kaynak/menu_sablon.py` içindedir (§14); `generator.py` bu modülü kullanır.
- **Canlı config'ler salt okunur girdi:** `souls.yml` ve `config-mobs.yml` canlı dosyadan yorumlar korunarak türetilir; DeluxeMenus `config.yml` ve Jobs `generalConfig.yml` için yalnızca yama üretilir. Temel dosya yoksa üretici hata verir.
- **Tek doğruluk kaynağı:** fiyat veya çağ bedeli değiştirmek için config'lere dokunulmaz; `denge.yml` değişir, üretici çalışır. Tutarsızlık imkânsız hâle gelir.
- **Sıfır yeni eklenti:** her mekanik mevcut 60+ eklentiden biriyle kurulur.
- **Performans:** REPLACE spawn, olay tabanlı ConditionalEvents (zamanlayıcı yok), UltimateShop fiyatları yalnızca işlem anında hesaplanır.
- **Veri modelleri:** `veri_modelleri/modeller.json` (JSON Schema 2020-12).

---

## 10 · Canlı izleme ve ayar

Haftalık bakın:

| Gösterge | Hedef | Sapma olursa |
|---|---|---|
| Yutak / kaynak | 0,70–0,95 | < 0,6 → `yari_omur` %15 düşür · > 1,0 → `satis_orani` +0,05 |
| Kişi başı para büyümesi | < %12 / hafta | `capa_saatlik_emek` −%10 |
| Medyan saatlik kazanç | W(e) ± %20 | ilgili kategorinin T değerlerini güncelle |
| Çağ piramidi | Kadim ≤ %8 | `saat_yuku` artır |

Kaynak verisi: `ExcellentEconomy/operations.log`, Jobs SQLite, UltimateShop işlem sayaçları.

---

## 11 · Doğrulanması gereken noktalar

Aşağıdaki anahtarlar eklenti dokümantasyonuna göre yazıldı ancak bu sunucu sürümünde canlı test edilmedi:

1. **UltimateShop `buy-conditions`** ürün düzeyinde — çalışmazsa çağ kilidini `apply-conditions` ile taşıyın.
2. **ConditionalEvents `player_teleport` + `cancel_event`** — portal kapıları buna dayanıyor.
3. **ExcellentEconomy placeholder adı** (`balance_raw_<birim>`) — 2.5 sürümünde değişmiş olabilir.
4. **MythicMobs `arrowvolley` / `distanceFromSpawn`** parametre adları.

Kurulum rehberindeki 5 dakikalık duman testi bu dördünü de yakalar.

---

## 12 · Ödüller: gelir kapıları (Gün 3)

### 12.1 Sorun
Oy, görev, kasa, kupon, AFK ve piñata ödülleri değer motoruna bağlı değildi. Canlı ayarlarla medyan bir Çakıl Çağı
oyuncusu, emeğinden kazandığının **%174'ü** kadar ödül alıyordu. Bunun %148'i yinelenen ödüllerden, %26'sı tek seferlik
ödüllerden geliyordu. Ayrıca kasalardan Çakıl Çağı'nda netherit donanım, elitra ve 64 elmas çıkabiliyordu; bir başlangıç
kodu da oyuncu başına ortalama 71 795 ⛃ veriyordu. Envanter: `docs/ODUL_ENVANTERI.md`.

### 12.2 Çapa
```
ödül (⛃)        = oran × W(e)               W(e) = 1500 · 1,55^(e−1)
eşya ödülü (⛃)  = Σ adet × S0               S0 = T × 2000/3600 × 0,50
kasa (⛃)        = Σ_nadirlik  Wr/ΣWr · Σ_ödül  w·değer / Σw      (ExcellentCrates rollReward)
```
- **Çağı bilinmeyen eklentiler** (ODailyQuests, VotingPlugin, ChatGames, piñata, AFK, kupon) **e = 1** kullanır. Sabit
  ödül, üst çağlarda kazancın daha küçük bir payına denk gelir. Bu bilinçli bir tercih: ödül, yeni oyuncuyu çeker ama
  ilerlemeyi taşımaz.
- **Tek seferlik başarımlar** (Quests) hedefin bulunduğu dünyanın çağını kullanır: Nether görevleri e = 3, End görevleri
  e = 5. Portal kilidi zaten bu çağı zorunlu kılıyor, o yüzden izin koşulu gerekmez. İstenirse Quests
  `options.permission-required: true` ve `quests.quest.<id>` izni ile çağa bağlanabilir (jar'da doğrulandı).
- **Çağı atlatan eşyalar** (`denge.yml → oduller.esya_cagi`: elmas 4, netherit/elitra/Nether yıldızı 5, büyülü altın elma,
  totem, yaba 4) için iki yol var:
  - İzin koşulu destekleyen eklentilerde çağ izni eklenir. ExcellentCrates'te `Required_Permissions: [hs.cag.N]`
    kullanılır (`AbstractReward.hasRequiredPermissions` en az bir izni arar, jar'da doğrulandı); AxAFKZone'da ödülün
    `permission` alanı kullanılır.
  - İzin koşulu desteklemeyen eklentilerde (piñata, kupon kodu) eşya, S0 değeri kadar Akçe'ye çevrilir.
- **Ruh ve Kadim Parça** hiçbir ödül eklentisinden verilmiyor. Tek istisna MythicMobs boss/zindan Ruh'u: 300 / 500 ✧
  son vuruşa (S27, `kararlar.S27_boss_ruh`; önce 4 000 / 5 000, tek boss Netherit'in Ruh bedelini karşılıyordu).

### 12.3 Oranlar (`denge.yml → oduller`)

| Kapı | Oran | Çakıl karşılığı | Eski (canlı) | Sıklık |
|---|---|---|---|---|
| Oy (vote kasası EV) | 0,05 / gün ÷ 2 site = 0,025 | 37 ⛃ | 174 ⛃ | Site başına günde 1 |
| Günlük görev: kolay / orta / zor | 0,02 / 0,03 / 0,04 | 30 / 45 / 60 ⛃ (ortalama) | 198 / 560 / 2 340 | Günde 1'er |
| Giriş ödülü: günlük / haftalık / aylık (anahtar + Altın dahil) | 0,01 / 0,20 / 0,60 | 14 / 301 / 895 ⛃ | 106 / 1 870 / 5 566 | 1 / 7 / 30 gün |
| Kasa: sunshine / blaze / oceanic / amethyst | 0,15 / 0,30 / 0,60 / 1,20 | EV ≤ 225 / 450 / 900 / 1 800 | 319 / 375 / 1 448 / 2 447 | Anahtar başına |
| Başarım (Quests, battlepass): 250'lik kademe | 0,012 × W(e) | 20 ⛃ (Çakıl), 45 (Nether), 105 (End) | 250 | Tek seferlik |
| Sohbet oyunu (kazanan) | 0,01 | 15 ⛃ | 0 (ödül boşa düşüyordu) | 10 dakikada 1 |
| Piñata (katılımcı başına) | 0,04 | 58 ⛃ | 263 | VoteParty |
| AFK havuzu | 0,004 × W(1) / sa | 5,8 ⛃/sa | 155 ⛃/sa | Sürekli |
| Balık satışı (EvenMoreFish) | S0 (20 sn av emeği); AFK koruması açık | 5,55 ⛃ / av | 17,2 | Av başına |
| Başlangıç kodu (sabit + rastgele) | 0,30 + 0,20 | 450 + ~300 ⛃ | 10 000 + 61 795 | Oyuncu başına 1 kez |

Kasa oranları Altın dükkânı fiyatlarıyla aynı oranda: 1 : 2 : 4 : 8 (sunshine 50, blaze 100, oceanic 200 Altın).
Bu yüzden **1 Altın = sunshine EV / 50 ≈ 4,1 ⛃**. Altın kasalara dönüştüğü için giriş ödüllerindeki Altın da bu
değerle sayılır. Kasa ölçeği, Çakıl EV'si hedefi aşmayacak en büyük ortak çarpandır. Bu çarpan para miktarlarına, eşya
adetlerine, Altın'a ve deneyim puanına uygulanır; adet en az 1 olur. Kozmetik ödüller ve anahtarlar ölçeklenmez. Anahtar ödüllerinin değeri, kasalar arasında sabit nokta
yinelemesiyle hesaplanır. Sunshine ve blaze, çağ izni eklendikten sonra zaten hedefin altında kaldı; bu iki kasada
miktarlar değişmedi. Üst çağlarda izinli eşyalar havuza girer (vote EV: Çakıl 37, Elmas 46, Netherit 75 ⛃;
`veri/kasa_degerleri.csv`).

Günlük görevlerde, Quests'te ve battlepass'te canlıdaki **göreli zorluk korunur**: her miktar aynı oranla ölçeklenir
(`yeni = eski × hedef_ortalama / eski_ortalama`). Ardından ödüller okunur sayılara yuvarlanır: 100'ün altı 5'in, 1 000'in
altı 10'un, 10 000'in altı 50'nin katına (en az 5).

**Kaldıraç sırası (piñata, AFK):** önce sıklık, sonra miktar. Piñatada vuruş ödülü şansı %35'ten %10'a iner (S30:
`kararlar.S30_pinata_oran` 0,074; bütçe varsayımı günde 0,5 parti, simülasyonda ölçülen 0,22); ölüm
ödülleri değer eşdeğeriyle kalır. AFK'da adetler en aza iner, anahtar ödülü kaldırılır ve ödül süresi 600 sn'den 2 700
sn'ye uzar. AFK'nın amacı oyuncuyu sunucuda tutmak; gelir sağlamak değil.

### 12.4 Gelir payı (bütçe)
Medyan oyuncu günde 2,2 saat oynar (§8) ve her yinelenen ödülü alır (üst sınır varsayımı). Ayrıca günde 4 saat AFK
yapar, 1 piñataya katılır ve 1 sohbet oyunu kazanır. Tek seferlik ödüller, Kadim'e kadarki birikimli kazancın payı olarak
sayılır: Σ W(e) × süre(e+1) = 1 844 011 ⛃.

| Kalem | Yeni ⛃/gün | Eski ⛃/gün |
|---|---|---|
| Oy (2 site) | 74 | 349 |
| Günlük görevler | 134 | 3 098 |
| Giriş ödülü (günlük + haftalık/7 + aylık/30) | 87 | 559 |
| Sohbet oyunları | 15 | 0 |
| Piñata | 58 | 263 |
| AFK (4 sa) | 23 | 620 |
| **Yinelenen toplam** | **391** (0,26 W(1)/gün) | **4 889** |
| Tek seferlik (Quests 41 375 + battlepass 2 485) | 43 860 → birikimli kazancın %2,4'ü | 480 600 → %26 |

| Çağ | Ödüllerin saatlik kazanca katkısı (yeni) | Eski |
|---|---|---|
| ◇ Çakıl | **%14,2** (yinelenen %11,9 + tek seferlik %2,4) | %174 |
| ◈ Bakır | %10,0 | %122 |
| ◆ Demir | %7,3 | %88 |
| ⬥ Elmas | %5,6 | %66 |
| ⬢ Netherit | %4,4 | %52 |
| ⚜ Kadim | %3,7 | %43 |

**Meslek payı varsayımıyla tutarlılık.** `gelir_payi: 0,40`, emek gelirinin (meslek + satış) bölüşümünü tanımlar:
meslek / (meslek + satış) = 0,40. Ödüller bu oranı değiştirmez; emek gelirinin **üstüne** eklenir. Toplam kazanç
içindeki meslek payı en kötü durumda (Çakıl) 0,40 / 1,142 = **0,35**, Demir Çağı'nda 0,373, Kadim'de 0,386 olur. Medyan
kazanç en çok 1,142 × W(e) olur ve §10 izleme bandında (W ± %20) kalır. Üretici iki eşiği uygular:
- `pay_hedef: 0,12`: yinelenen ödüllerin hedef payı. Şu an %11,9.
- `pay_tavan: 0,15`: yinelenen + tek seferlik toplamın üst sınırı. Toplam bu sınırı aşarsa üretim durur.

Hesap: `veri/odul_butcesi.csv`.

### 12.5 Bilinen sınırlar
- Oy sitesi sayısı bir varsayım (2). Site eklenirse `oduller.butce.oy_sitesi` güncellenmeli; oy başına değer kendiliğinden düşer.
- Rütbe ödülleri (`ranked_rewards.yml`, × 1,5) ve battlepass premium kademeleri parayla satın alınan avantaj olabilir
  (§1, ilke 3). Karar bekliyor (SORUNLAR S25).
- Balık satışında çürüme yok. EvenMoreFish 2.5.5'te satışa günlük sınır ya da çürüme anahtarı yok (jar: yalnızca
  `catch-limit` / `player-catch-limit`; ömür boyu sayaçtır ve veritabanı kapalıyken hiç çalışmaz). Otomatik balık
  çiftliği saatte ~1 000 ⛃ kazandırabiliyordu (180 av × 5,55). **S31:** `exploits.afk-fishing.enabled: true`
  (`max-caught: 10`, `range: 3`, canlıyla aynı). Olta iğnesi ilk konumun ±3 blokluk kutusuyla çakıştıkça sayaç artar;
  10. avdan sonra `PlayerFishEvent` iptal edilir (vanilla ganimet de gelmez). Yani oyuncu iğneyi ~7 blok uzağa atmalıdır.
  Sabit iğneli AFK çiftliği oturum başına en çok 10 av (~55 ⛃) kazanır. mcMMO kurulursa koruma kendini kapatır.
  Yedek seçenek (uygulanmadı): `economy.vault.enabled: false` ile EvenMoreFish satışı kapatılıp balık değeri çürüyen
  UltimateShop'a taşınabilir. Ancak EvenMoreFish balıkları NBT'li COD/SALMON'dur; UltimateShop ürün eşleşmesi materyale
  göre yapılır, vanilla balıkla ayrışmaz ve uzunluk/nadirlik değeri kaybolur.

---

## 13 · Yutaklar: gider kapıları (Gün 4)

### 13.1 Sorun
Gün 3'e kadar paketin yönettiği yutaklar çağ bedeli, Kadim Mühür, ölüm cezası, meslek vergisi ve dükkân alışıydı.
Mezat, takas, ödül koyma, warp, claim, ışınlanma ve komut ücretleri ya kapalıydı (mezat vergisi, ilan ücreti, ödül
vergisi, warp oluşturma) ya da çapayla ilgisizdi: RTP Çakıl'da 2 000 ⛃ (1,3 saatlik kazanç), claim bakımı
büyüklükten bağımsız günde 1 440 ⛃, warp giriş ücreti 100 000 ⛃'ye kadar vergisiz aktarım. Ticaret kilidi
eksikti: mezattan alım, teklif ve ödül koyma Çakıl'da açıktı; paketteki `playerauctions.sell` izni jar'da yoktu.
Envanter: `docs/GIDER_ENVANTERI.md`.

### 13.2 Çapa
```
gider (⛃)   = oran × W(e)                      W(e) = 1500 · 1,55^(e−1)
yüzde vergi = devir_vergisi_yuzde (%5)          çağdan bağımsız ölçeklenir
```
- **Grup bazlı fiyat destekleyen eklenti:** BetterRTP `PermissionGroup` (izin `betterrtp.group.cagN`, Priority = N).
  Her çağ kendi W(e)'sini öder.
- **Grup bazlı fiyat desteklemeyen eklentiler** (Essentials `command-costs`, PlayerWarps, UltimateClaims, NotBounties
  beyaz liste): tek fiyat, **referans çağ e = 3** (W = 3 604 ⛃). Essentials'ta yalnızca muafiyet izni var
  (`essentials.nocommandcost.<komut>`), fiyat kademesi yok. /home (20 ⛃) Çakıl'da saatlik kazancın %1,3'ü,
  Kadim'de %0,15'i.
- **Çağla büyüyen haklar** fiyat yerine izin sınırıyla verilir: ev (2/3/4/5/6/8), mezat ilanı (Çakıl 0, sonra
  3/5/7/9/12), oyuncu warpı (1/1/2/2/3/4), claim büyüklüğü (4/4/6/8/10/12 chunk). Üç eklenti de sayısal izinlerden
  en büyüğünü okur (jar).
- **Kozmetikler saf yutaktır** (güç vermez). DeluxeMenus satın alma menülerinde kategori ortalaması = saat × W(4);
  kategori içindeki göreli fiyatlar korunur. Canlı fiyatlar çapadan %1'den az sapıyor, bu yüzden değişmedi (tolerans
  %2). UltraCosmetics şapka ve emote'larının +2 zırhı kaldırıldı (S39, `GENERIC_ARMOR: 0`).

### 13.3 Oranlar (`denge.yml → yutaklar`)

| Gider | Oran / değer | Çakıl | Kadim | Canlı (eski) |
|---|---|---|---|---|
| /home, /warp, /pay, /ptime | 0,005 × W(3) | 20 | 20 | 0 |
| /tpa, /tpahere, /back, /hat, /enderchest | 0,01 × W(3) | 35 | 35 | 0 (eski yama: back 120) |
| /repair, /heal; /repair all | 0,10 × W(3); 0,30 × W(3) | 360; 1 100 | aynı | 0 (eski yama: 750, 600) |
| Mezat satış vergisi; ilan ücreti | %5; %1 (en az 5) | — | — | kapalı |
| Takas para vergisi (AxTrade) | %5 | — | — | %10 |
| Ödül koyma vergisi; beyaz liste | %5; 0,01 × W(3) | —; 35 | — | 0; 10 |
| Warp oluşturma; ad/taşıma; öne çıkarma | 0,5 / 0,05 / 2 × W(3) | 1 800 / 180 / 7 200 | aynı | 0 (ilk ücretsiz) / 0 / 10 000 |
| Warp giriş ücreti tavanı (aktarım) | 0,02 × W(3) | 70 | 70 | 100 000 |
| RTP: world / nether / end | 0,15 / 0,30 / 0,45 × W(e) | 230 / 450 / 680 | 2 000 / 4 050 / 6 050 | 2 000 / 4 500 / 10 000 |
| Claim bakımı (chunk başına, haftalık) | 0,20 × W(3) = 721 ⛃ | 0,0715 ⛃/dk/chunk | aynı | 1 ⛃/dk, büyüklükten bağımsız |
| Claim yakıtı (demir / elmas / netherit) | S0 / dakikalık ücret | 43 / 427 / 16 317 dk | — | 30 / 90 / 270 dk |
| Kozmetik kategori ortalaması | 0,36 – 13,5 × W(4) | 2 001 – 75 411 | — | aynı (korundu) |

### 13.4 Ticaret kilidi (Bakır Çağı, cag-2)
Para aktaran her yol aynı çağa bağlandı: `essentials.pay`, `axtrade.trade`, `pa.purchase` (mezattan alım satıcıya
para aktarır), `pa.bid`, `pa.limit.N` (ilan hakkı; izin yoksa sınır 0), `notbounties.set`, `notbounties.whitelist`
(S37). Hepsi jar'da doğrulandı. S38 (b): `essentials.pay` hiçbir çağda açılmaz; oyuncudan oyuncuya para yalnızca AxTrade
takasıyla (%5 vergi) aktarılır. Kalan vergisiz yol: warp giriş ücreti (tavan 70 ⛃). Ticaret kilidinin alt komutları için
PlayerAuctions ve NotBounties dil dosyaları Bakır Çağı'na yönlendirir (S57).

### 13.5 Yutak / kaynak hesabı (çağ başına, saatlik)
```
Kaynak    S(e) = W(e) · (1 + ödül payı(e))             W = meslek %40 + satış %60; ödül payı §12.4
Yinelenen Y(e) = ulaşım + tamir + RTP + claim + devir vergisi + dükkân alışı + kozmetik + meslek vergisi + ölüm
Çağ süresi T(e) = (sure(e+1) − sure(e)) × zaman_carpani          (sure: birikimli oyun saati kapısı)
Oran      r(e) = (Y·T + C(e+1)) / (S·T)                   r > 1 ise bedel bağlayıcı: T = C / (S − Y), r = 1
Kadim     C = Mühür I, T = kadim_sure_sa
Ömür boyu = Σ (Y·T + C) / Σ S·T                          hedef 0,70–0,95 (dışındaysa üretici durur)
```
Kullanım varsayımları (`yutaklar.butce`, Gün 5 simülasyonu bunları ölçecek): saatte 1,5 /home, 0,3 /tpa, 0,15 /back,
0,3 /warp, 0,1 /pay, 0,05 /repair, 0,1 RTP; saatte 0,1 PvE ölümü (bakiye = biriktirilen bedelin yarısı); oyuncuların
%60'ı claim sahibi (2/3/4/5/7/9 chunk, bakım günün 24 saati, medyan 2,2 sa oyun); gelirin %10'u mezatta, %3'ü takasta
el değiştirir; %5'i dükkân alışına, %0–8'i kozmetiğe gider; zaman çarpanı 1,5; Kadim'de 100 saatte bir mühür.

| Çağ | S ⛃/sa | Ulaşım+tamir | RTP | Claim | Devir | Dükkân | Kozmetik | Meslek vergisi | Ölüm | Y / S | Bedel | T (sa) | **r** |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ◇ Çakıl | 1 714 | 72 | 23 | 56 | 13 | 86 | 0 | 48 | 11 | 0,180 | 7 500 | 6,0 | **0,91** |
| ◈ Bakır | 2 558 | 72 | 35 | 84 | 19 | 128 | 26 | 74 | 42 | 0,188 | 28 000 | 16,5 | **0,85** |
| ◆ Demir | 3 867 | 72 | 54 | 112 | 29 | 193 | 77 | 115 | 129 | 0,202 | 86 000 | 37,5 | **0,80** |
| ⬥ Elmas | 5 897 | 72 | 84 | 140 | 44 | 295 | 236 | 179 | 375 | 0,242 | 250 000 | 60,0 | **0,95** |
| ⬢ Netherit | 9 042 | 72 | 130 | 197 | 68 | 452 | 543 | 277 | 855 | 0,287 | 570 000 | 90,0 | **0,99** |
| ⚜ Kadim | 13 917 | 72 | 200 | 253 | 104 | 696 | 1 113 | 429 | 1 125 | 0,287 | Mühür I 750 000 | 100 | **0,83** |
| **Ömür boyu** | | | | | | | | | | | | | **0,888** |

Hesap: `veri/yutak_butcesi.csv`. Okuma:
- Çağ bedeli yutağın büyük kısmıdır (C / S·T = 0,54–0,73). Yinelenen giderler gelirin %18–31'i; sabit ücretli
  kalemler (ulaşım) Çakıl'da %4, Kadim'de %0,5 ağırlık taşır, üst çağlarda ölüm cezası ve kozmetik öne geçer.
- **Netherit Çağı (S42, Gün 5'te çözüldü):** Gün 4'te 690 000 ⛃ Kadim bedeli bağlayıcıydı, Kadim'e geçiş 90 yerine
  ~110 saat sürüyordu. Kadim `saat_yuku` 80 → 66 ile bedel 570 000 ⛃: geçiş 90,0 saat (süre kapısı), r = 0,99,
  ömür boyu oran 0,899 → 0,888.
- Elmas Çağı bant sınırında (0,948). Kozmetik ve ölüm varsayımları en duyarlı kalemler.
- Model, oyuncunun kapı süresini dolduracak kadar oynayıp bedeli hemen ödediğini varsayar. Gün 5 simülasyonunda çağda
  geçen süre kapı süresinin 1,65–2,2 katı çıktı (varsayım 1,5): bütün kapıların birlikte sağlanması süreyi uzatır.
  Statik oran bu yüzden bir üst sınırdır; 60 günlük açılışta ham oran 0,563 (§8.2).

### 13.6 Bilinen sınırlar
- Essentials `command-costs` tek fiyat; `/pay` yüzde vergisi yok, bu yüzden oyunculara kapatıldı (S38 b).
- `sethome-multiple.default` yamada 2 (S40 a); eski oyuncuların fazla evi silinmez.
- BetterRTP rütbe grupları (guardian/champion) Priority 7 / 8 ile çağ gruplarından önce seçilir; grup çağı bilemediği için
  rütbeli oyuncu referans çağ (Demir) fiyatını öder (S43).
- Claim bakımı çevrimdışıyken de işler; uzun süre girmeyen oyuncunun claim'i güç −30'a inince dağılır (S41).
- Builder (yerleştirme) ve Explorer (yeni chunk) emekten hızlı döngüyle ödeme alabilir; meslek gelirinin üst sınırı Jobs
  saatlik tavanıdır (§5, J6).

---

## 14 · Menü, lore ve mesaj düzeni (Gün 6)

Oyuncunun gördüğü her metin üreticiden gelir; çıktı elle düzeltilmez. Kurallar `kaynak/menu_sablon.py` içindedir ve
sunucu skill'lerinin (renk paleti, sembol sözlüğü, ses sözlüğü, menü düzeni, sohbet simetrisi, piksel ölçümü) kod
karşılığıdır. Ayrıntı ve doğrulama: `docs/GUN6_MENU_METIN.md`.

- **Palet ve semboller:** rol adıyla (`vurgu`, `olumlu`, `akce`, `cag_3` …). Çağ sembolleri ◇ ◈ ◆ ⬥ ⬢ ⚜ (Netherit ✦ → ⬢,
  `denge.yml → caglar.liste[].sembol`). Tehdit sembolleri ☠ ➶ ✺ ♨ ◎ ♛ (elit yaratıklar). Para: ⛃ akçe, ✧ Ruh, ⚜ Kadim Parça.
- **Çağ menüsü (`/cag`, 54 yuva):** her çağ aynı yuvada beş durumla gösterilir; DeluxeMenus en küçük `priority`'si
  koşulu sağlayan öğeyi çizer:

  | priority | Durum | Sembol | `view_requirement` |
  |---|---|---|---|
  | 1 | Ulaşıldı | (✔) | `hs.cag.N` izni |
  | 2 | Hazır (yükselt düğmesi) | (✔) | önceki çağ izni + bedel, Ruh, Parça, süre, güç, meslek |
  | 3 | Yetersiz | (✘) | önceki çağ izni + oyun süresi |
  | 4 | Bekliyor | (⌛) | önceki çağ izni |
  | 5 | Kilitli | (⛓) | yok (son durum) |

  Kadim bedeli (570 000 ⛃, 8 000 ✧, 48 ⚜) `denge.yml`'den gelir; elle yazılmaz. Kadim Mühür aynı biçimde (hazır /
  yetersiz, 10 kademe) yuva 40'ta durur.
- **Piksel simetrisi:** ana öğelerin blok genişliği 233-250 px, giriş satırları arası ≤ 12 px, madde grupları ≤ 20 px.
  Cümleler birkaç adaydan piksel dengesine uyanla seçilir; uyan aday yoksa üretim durur. Sonuç `veri/menu_simetri.csv`.
- **Dükkân (hs-carsi, 6 şablon):** ürün lore'u canlı `tr_TR.yml` genel lore'unun üzerine yazılır (anlık alış/satış fiyatı
  `{buy-price}` `{sell-price}`, yarı ömür, taban adedi, bugün satılan `{sell-times-player}`, çağ kilidi). "Kalan tam
  fiyat adedi" için UltimateShop yer tutucusu yoktur (belge).
- **Mesajlar:** kişisel bildirimler sola hizalı, `[ᴇᴋᴏɴᴏᴍɪ] › cümle. (sembol)`; karşılama ve Çürük Lord duyurusu 154 px
  merkeze göre ortalı, iki dengeli cümle. Bakır Çağı ticaret kilidi reddi ve komut ücreti bildirimleri
  `ConditionalEvents/events/hs_mesajlar.yml`'dedir.
