# Açık sorunlar 3: J6 (S23), S49, S60

Tarih: 2026-11-26. Canlı config'lere (`sunucu/plugins/<Eklenti>/`) ve `duzeltmeler/` dosyalarına dokunulmadı. Ekonomi
değişiklikleri yalnızca `kaynak/denge.yml`, `kaynak/generator.py` ve `kaynak/egriler.py` üzerinden yapıldı, üretici ve
simülasyon yeniden çalıştırıldı. Kanıt: jar bayt kodu (`javap`, `scratchpad/jars/`: Jobs 5.2.6.6, ConditionalEvents
4.80.1, EssentialsX 2.22.1), canlı config'ler, yeni karşılaştırma betiği `araclar/jobs_meslek_karsilastir.py`.
Oyun içi test yapılmadı.

## Özet tablo

| Madde | Ne yapıldı | Eski → yeni | Kanıt |
|---|---|---|---|
| J6 (S23) | Üretici 12 meslek dosyasını canlıdan türetir (`meslek_turet`, `yorumlu_yama`). Yalnızca ödeme/XP yazılır: girdilerin `income`/`points`/`experience` değerleri, dört `*-progression-equation`, `max-level`. Geri kalan her şey canlıdan | Karşılaştırma betiği: **76 bulgu → 0**. Kaybolan 8 bölüm (61 girdi), 46 girdi, 15 ekonomi dışı değişiklik ve paketin hiç üretmediği 7 para veren meslek kalmadı | Betik çıktısı aşağıda; tasarım girdilerinin 106 değeri eski paket çıktısıyla birebir aynı |
| J6 (tasarım dışı meslekler) | Builder, Crafter, Enchanter, Brewer, Weaponsmith, Fisherman, Explorer aynı formüle bağlandı (gelir payı %40, doygun seviye çarpanı, XP eğrisi, `max-level` 100) | Canlıda bu meslekler eski denklemle (seviye 200'de ×2,99) ve emek çapasının **2,7 katı** tabanla ödüyordu. Örnek: balıkçı sıradan balık 15 → 3,70 ⛃ (180 av/sa: 2 700 → 666 ⛃/sa, 1. seviye) | `veri/meslek_eylemleri.csv` (662 satır) |
| J6 (bilgi menüleri) | Canlı `DeluxeMenus/gui_menus/jobs/info/*.yml` ödemeyi `%math%` ile eski denklemden ve eski tabandan hesaplıyordu; 622 ifade yeni denkleme ve yeni tabana çevrildi | Örnek: Taş kırma 1 + %1/seviye → `0.17*(1+0.6*L/(L+40))*(1-0.1*(n-1))` | Satırlar canlı girdiye taban değerleriyle eşlenir; eşlenemezse üretim durur |
| S49 | Limit formülü jar'dan doğrulandı; `limit_egim` 15 → **21** (taban 800 aynı) | Kadim girişinde limit 4 100 → 5 420 ⛃/sa (hedef 5 368). Simülasyonda kesinti %5,1 → **%2,0** | `GeneralConfigManager`, `JobsPlayer.reload` / `getTotalLevels` |
| S60 | `/repair all` için CE bildirimi; `/repair` bildirimi `/repair all`'da susar. Çağ menüsü başlığı small caps | `&8Çağlar` → `&8ɪʟᴇʀʟᴇᴍᴇ`; yeni olay `hs_ucret_repair_all` (1 100 ⛃) | CE `PlayerEventsListener` (`%arg_1%`), Essentials `Commandrepair` |

## J6: meslek dosyaları canlıyı tümüyle değiştiriyordu

### Önce (betik: `python3 araclar/jobs_meslek_karsilastir.py --ayrinti`)

| Bulgu | Adet | Ayrıntı |
|---|---|---|
| Paket üretmiyor, canlı değerlerle para veriyor | 7 | brewer, builder, crafter, enchanter, explorer, fisherman, weaponsmith |
| Eylem bölümü kayboldu | 8 (61 girdi) | Farmer `Tame` 5, `Breed` 11, `Shear` 17, `Milk` 1, `Place` 8, `Collect` 6; Miner `TNTBreak` 4, `Place` 9 |
| Eylem girdisi kayboldu | 46 | Miner `Break` 11 (kumtaşı, duvarlar, nether tuğlası, prizmarin); Digger `coarse_dirt`; Farmer `Break` 21 (koro, fidanlar, nilüfer, çiçekler, mantarlar, sarmaşık); Hunter `Kill` 6 (Wolf, GIANT, IRON_GOLEM, mushroom_cow, SNOWMAN, SQUID); Lumberjack soyulmuş 6 kütük |
| Ekonomi dışı değişiklik | 15 | 5 açıklama metni; `rejoinCooldown` 10 → 600 (5 meslek); Farmer `shortname` Fa → F, `ChatColour` BLUE → GREEN; Lumberjack `ChatColour` GREEN → DARK_GREEN, `Gui.ItemStack` birch_log → wooden_axe; Lumberjack `materials` liste biçimi sözlüğe dönüyordu |

Canlıda `permissions`, `commands`, `Quests`, `limitedItems`, `world-blacklist`, `softIncomeLimit` gibi bölümler yok
(jar `ConfigManager` bunları okur); betik bunlar eklenirse de korunduklarını denetler.

### Sonra

`Toplam bulgu: 0` · değişen ekonomi değeri 1 836 · olgunluk soneki eklenen 1 (`nether_wart` → `nether_wart-3`, S11) ·
tasarımdan eklenen girdi 39 (tuff, ancient_debris, mangrove/cherry/pale_oak/crimson/warped kütükleri, 26.x yaratıkları,
6 MythicMobs elit). Betik canlıda olmayan alan eklenmesini de bulgu sayar (Enchanter girdilerinde `points` yok,
eklenmedi).

### Kurallar (`generator.py → meslek_turet`, `denge.yml → meslek`)

| Kural | Girdi | Emek T | Adet |
|---|---|---|---|
| A | Tasarım tablosunda (`deger_kayit.yml → kirma_emek`, `yaratik_emek`; `denge.yml → elitler.jobs_emek`) | medyan emek | 66 (+40 canlıda yoktu, eklendi) |
| B | Canlıda olup tasarımda olmayan | canlı gelir / `canli_kalibrasyon` (0,50 ⛃/emek-sn) | 523 |
| B1 | Aynı malzeme meslekte tasarım bölümünde de var | T_tasarım × canlı gelir / canlı tasarım-bölüm geliri | 13 |
| C | `meslek.odemesiz` | ödeme 0, girdi dosyada kalır | 19 |
| S11 | Soneksiz canlı anahtar, sonekli tasarım anahtarıyla aynı ekin | soneksiz silinir (her yaşta eşleşir) | 1 |

- **Kalibrasyon.** 5 tasarım mesleğinde canlı ve tasarımda bulunan 67 girdinin canlı gelir / tasarım emeği oranlarının
  medyanı 0,500 ⛃/emek-sn. Paketin meslek ödemesi emek saniyesi başına 2 000 / 3 600 × 0,40 / 0,60 × 0,50 = 0,185 ⛃;
  B kuralı canlı tabanı **× 0,37** ölçekler. Değer `denge.yml`'de sabit; üretici medyanı her çalışmada yeniden hesaplar,
  %10'dan çok saparsa durur.
- **Balıkçı çapası.** `EvenMoreFish.common` = ödül bütçesindeki balık emeği (`oduller.balik.av_emegi_sn`, 20 sn/av);
  öteki nadirlikler canlıdaki oranla (rare 26,7, epic 29,3, legendary 33,3 sn).
- **B1 örnekleri.** Miner `Place iron_ore` −5 (canlı kırma 3,5) → T −12,9 sn, −2,38 ⛃ (kırma +1,67); `Place diamond_ore`
  −20,37 ⛃ = kırma ödemesi (canlı oran 1); `TNTBreak stone` 0,04 ⛃ (kırmanın ¼'ü, canlıdaki gibi); Farmer
  `Place sugar_cane` −0,83 ⛃. Yalnızca κ kullanılsaydı elmas cevheri cezası −3,70 olurdu ve ipek dokunuşla yerleştir-kır
  (900 sn sonra) kârlı kalırdı.
- **C (ödemesiz).** Farmer `Place` ekimleri (7): ekim hasat emeğinin içinde sayılı ve yerleştir-kır döngüsüyle
  tekrarlanır (kırma koruması aynı yerde 60 sn). Farmer çiçekleri (10): çimene kemik tozu dökülerek emeksiz üretilir;
  yerleştirme koruması doğal büyümeyi kapsamaz. Hunter `IRON_GOLEM`, `SNOWMAN`: otomatik çiftlik.
- **Meslek düzeyi.** `max-level` 200 → 100 ve dört denklem tasarım §5'ten (12 meslek). Canlıda olmayan meslek düzeyi
  anahtarı yazılmaz (üretim durur); yeni bölüm yalnızca `MMKill` (jar `ActionType.MMKILL`). `none.yml` (eylemsiz)
  dokunulmaz. `rejoinCooldown` artık canlıdaki 10 sn (eski paket 600 yazıyordu; ekonomi değeri değil, tasarımda yok).
- **Biçim.** Lumberjack `materials` listesi liste olarak kalır (`ad;gelir;puan;xp`, jar `ConfigManager`: `split(";", 4)`,
  sıra MONEY/POINTS/EXP); tasarımın yeni kütükleri listeye eklenir. Canlı dosyalar CRLF; çıktı LF (öteki türetilen
  dosyalarla aynı, Bukkit YAML ikisini de okur).

### Tasarım dışı meslekler para musluğu muydu?

Evet. Canlı tabanlar paketin emek çapasının 2,7 katı (κ = 0,50 / 0,185) ve eski denklem seviye 100'de ×1,99, 200'de
×2,99 veriyordu (yeni ×1,43). Seviye 100'de aynı eylem eskiden yaklaşık **3,8 kat** ödüyordu; eski XP eğrisi
(`10L + 4L²`) de yeniye göre çok hızlı. Paket bunlara hiç dokunmadığı için Jobs gelirinin tasarım dışı yarısı çapa
dışındaydı. Bağlandıktan sonra:

| Meslek | Örnek | Canlı → paket (⛃, 1. seviye) |
|---|---|---|
| Fisherman | sıradan / efsanevi balık | 15 / 25 → 3,70 / 6,17 |
| Builder | taş / kırıktaş yerleştirme | 1,3 / 0,7 → 0,48 / 0,26 |
| Crafter | çubuk / fener (beacon) | 0,1 / 100 → 0,04 / 37,04 |
| Brewer | nether siğili demleme | 7 → 2,59 |
| Weaponsmith | elmas kılıç | 8 → 2,96 |
| Enchanter | Verimlilik I | 1 → 0,37 |
| Explorer | ilk keşif / şüpheli kum | 2,5 / 5 → 0,93 / 1,85 |

Kalan risk (belgelendi, karar gerekmez): Builder yerleştir-kır döngüsü (kırma koruması yalnızca aynı yerde 60 sn;
geniş bir duvarda dönüşümlü yerleştirme korumaya takılmaz) ve Explorer elitra keşfi emekten hızlı ödeme üretebilir. İkisinin de üst sınırı Jobs saatlik
tavanıdır (S49): Çakıl'da 800, Kadim girişinde 5 420 ⛃/sa, yani en çok hedef meslek gelirinin 1,0–1,5 katı. Meslek
tümden kapatılmak istenirse (ör. Builder) bu bir kullanıcı kararıdır (`jobs.join.builder` izni).

### Bilgi menüleri (`jobs_bilgi_menu_uret`)

Canlı `gui_menus/jobs/info/<meslek>.yml` 12 menüde 622 satır, her satır bir canlı girdiyi gösterir ve değeri
`%math_2_(B+(B*(L-1)*0.01))-(…*((n-1)*0.05))%` ile eski denklemden hesaplar. Üretici her satırı taban değerleriyle canlı
girdiye eşler (canlı sırası; eşit değerli girdiler ancak yeni değerleri de aynıysa yer değiştirebilir), ifadeyi
`B*(1+0.6*L/(L+40))*(1-0.1*(n-1))` (XP: `X*(1-0.05*(n-1))`) ile değiştirir. Satırın geri kalanı (ad, renk, sembol)
aynıdır. Tasarımla eklenen 39 girdi menüde gösterilmez (menü elle genişletilmedi). Ad eşlemesi örnekle doğrulandı:
"Karahindiba" 0 ⛃ (C), "Meşe fidanı" 0,74 ⛃ (B).

## S49: saatlik limit ve çağ hedefi

**Jar (Jobs 5.2.6.6).** `GeneralConfigManager`: `Economy.Limit.Money.MoneyLimit` bir CMILib `Parser` denklemi,
varsayılan `500+500*(totallevel/100)`, geçersizse limit kapanır. `JobsPlayer.reload`: `totallevel` =
`getTotalLevels()` = oyuncunun **mevcut** mesleklerinin seviye toplamı; sonuç `(int)` ile kesilir; pencere
`TimeLimit` (3 600 sn). Paketteki `800+21*totallevel` geçerli sözdizimi.

**Hesap.** Çağ e'de toplam seviye, kapıdaki değerden (§4 "Meslek": 0, 10, 35, 80, 140, 220) bir sonraki kapıya (Kadim'de
300 = 3 × 100) ilerler. Hedef meslek geliri 0,40 × W(e).

| Çağ | Hedef ⛃/sa | Seviye | Eğim 15: giriş / orta / çıkış (limit ÷ hedef) | Eğim 21: giriş / orta / çıkış |
|---|---|---|---|---|
| Çakıl | 600 | 0–10 | 800 / 875 / 950 (1,33 / 1,46 / 1,58) | 800 / 905 / 1 010 (1,33 / 1,51 / 1,68) |
| Bakır | 930 | 10–35 | 950 / 1 138 / 1 325 (1,02 / 1,22 / 1,42) | 1 010 / 1 273 / 1 535 (1,09 / 1,37 / 1,65) |
| Demir | 1 442 | 35–80 | 1 325 / 1 663 / 2 000 (**0,92** / 1,15 / 1,39) | 1 535 / 2 008 / 2 480 (1,06 / 1,39 / 1,72) |
| Elmas | 2 234 | 80–140 | 2 000 / 2 450 / 2 900 (**0,90** / 1,10 / 1,30) | 2 480 / 3 110 / 3 740 (1,11 / 1,39 / 1,67) |
| Netherit | 3 463 | 140–220 | 2 900 / 3 500 / 4 100 (**0,84** / 1,01 / 1,18) | 3 740 / 4 580 / 5 420 (1,08 / 1,32 / 1,57) |
| Kadim | 5 368 | 220–300 | 4 100 / 4 700 / 5 300 (**0,76** / **0,88** / **0,99**) | 5 420 / 6 260 / 7 100 (1,01 / 1,17 / 1,32) |

Eğim 15'te limit Çakıl'da gevşek (1,33–1,58), Demir'den itibaren çağ girişinde medyan oyuncuyu kesiyor, Kadim'de en
yüksek seviyede bile hedefin altında. Kural: **çağ kapısındaki seviyede limit ≥ hedef**. Taban 800 sabitken bunu
sağlayan en küçük tam eğim 21 (Kadim (5 368 − 800) / 220 = 20,8). Tek anahtar değişti; tabanı yükseltmek (ör. 1 200)
Çakıl'ı gevşetir, Kadim'i düzeltmez (simülasyonda Kadim kesintisi %6,0 kalır).

**Simülasyon (`kaynak/egriler.py`, tohum 7; yeni ölçüm `jobs_limiti_kesinti_payi_cag`).**

| Gösterge | Eğim 15 | Eğim 21 |
|---|---|---|
| Kesilen meslek geliri (toplam) | %5,1 | **%2,0** |
| Çağ başına (Çakıl → Kadim) | 2,8 · 4,1 · 5,0 · 5,1 · 5,6 · 7,0 | 2,2 · 2,2 · 1,9 · 1,6 · 2,4 · 3,7 |
| Son 10 gün yutak / kaynak | 0,565 | 0,563 |
| Ayrılan birikim düzeltmeli oran | 0,860 | 0,860 |
| Haftalık büyüme (reel) | %37,7 (%24,7) | %37,8 (%24,7) |
| 60. gün Kadim / piramit | %1,0 / sağlıklı | %1,0 / sağlıklı (dağılım aynı: 0 · 43 · 141 · 160 · 52 · 4) |
| Netherit → Kadim (medyan) | 108,5 sa | 108,5 sa |
| 60. gün ortalama bakiye | 233 983 | 237 823 (+%1,6) |
| Ömür boyu oran (60 gün) | 0,549 | 0,547 |

Kalan %2'lik kesinti, verimi medyanın üstünde olan oyunculardan gelir (verim lognormal σ 0,35); limit artık aykırı
kazancı kesen bir tavan. S47'nin hedefleri etkilenmedi (oran −0,002). Eğim 22 ve 24 de denendi (kesinti %1,7 / %1,3,
oran 0,563 / 0,567); en az değişiklik ilkesiyle 21 seçildi.

Değişen çıktılar: `plugins/Jobs/generalConfig.YAMA.yml` (`MoneyLimit: 800+21*totallevel`), `veri/meslek_seviyeleri.csv`
(limit sütunu), `egriler/` (6–9 ve `simulasyon_ozeti.yml`).

## S60: `/repair all` bildirimi ve çağ menüsü başlığı

**Jar.** Essentials `Commandrepair.run`: argüman yoksa, `hand` ise ya da `essentials.repair.all` izni yoksa eldeki eşya
onarılır ve `repair` bedeli alınır; `args[0]` `all` ise (`equalsIgnoreCase`) `repair-all` bedeli. ConditionalEvents
`PlayerEventsListener` (`player_command`): mesaj boşlukla bölünür; `%main_command%` ilk parça, `%arg_1%`… sonrakiler,
`%args_length%`. Koşul işleçleri `ConditionalType`: `equalsIgnoreCase`, `!equalsIgnoreCase` (ve `==`, `!=` …).

**Üretici (`ce_mesajlar_uret`).**
- Yeni `hs_ucret_repair_all`: `/repair` takma adları + `%arg_1% equalsIgnoreCase all` + `essentials.repair.all` izni +
  bakiye ≥ 1 100 + muafiyet yok → "/repair all komutunun ücreti 1.100 ⛃. (ℹ)" (5 dakikada bir).
- `hs_ucret_repair`: `%arg_1% !equalsIgnoreCase all or <izin> == no` koşulu eklendi; `/repair all` yazana yanlış
  (360 ⛃) bildirim çıkmaz, izni olmayanın `/repair all` komutu (Essentials'ta el onarımı) 360 ⛃ bildirir.
- Metin denetimi: yeni mesajda 0 hata, 0 uyarı (denetimin noktasız mesajı yakaladığı ayrıca sınandı).

**Başlık.** Small caps kümesinde `ğ` yok (`menu_sablon.kucuk_harf` reddeder), bu yüzden "Çağlar" small caps yazılamıyordu
ve başlık düz harf kalmıştı (Kadim Tezgâh `ᴋᴀᴅɪᴍ ᴛᴇᴢɢâʜ`). Başlık `ğ`'siz eş anlamlıyla `&8ɪʟᴇʀʟᴇᴍᴇ` oldu (tasarım §4
"ilerleme omurgası"); menünün ilk öğesi yine "Çağlar". `souls`/`parca` `Format` renksiz bırakılması S60'ın bilerek
yapılan kısmıdır, değişmedi.

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üretici iki kez | Çıktı sha256 ve günlük birebir aynı (516 dosya: `plugins/`, `veri/`, `kurulum/`) |
| Temiz üretim (yalnızca `kaynak/` + `duzeltmeler/`, `SUNUCU_PLUGINS` canlı) | `plugins/`, `veri/`, `kurulum/` paketle aynı |
| Simülasyon iki kez | `egriler/` sha256 aynı |
| Önceki çıktıyla fark | Yalnızca hedeflenenler: `Jobs/jobs/*` (5 değişti, 7 yeni), `Jobs/generalConfig.YAMA.yml`, `DeluxeMenus/gui_menus/jobs/info/*` (12 yeni), `ConditionalEvents/events/hs_mesajlar.yml`, `DeluxeMenus/gui_menus/hardsurvival/caglar.yml`, `veri/meslek_seviyeleri.csv`, `veri/meslek_eylemleri.csv` (yeni) |
| Tasarım girdileri | 5 meslekte 106 girdi + denklemler eski paket çıktısıyla aynı |
| `python3 araclar/jobs_meslek_karsilastir.py` | 0 bulgu (önce 76) |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | 0 bulgu |
| `python3 araclar/kurulum_tablo_denetimi.py` | 0 bulgu (552 dosya, 68 satır; geri alma bloğu betikten) |
| `python3 araclar/metin_denetimi.py` | yazar 0 hata 0 uyarı; canlıdan türetilenlerde yeni 0 |
| Oyun içi test | Yapılmadı |

## Kalan (bu turun konusu dışında)

- Canlıda seviyesi 100'ü aşan oyuncular (`max-level` 200 → 100, 12 meslek): Jobs veritabanı depoda yok (S69).
- Builder ve Explorer döngüleri tavanla sınırlı (yukarıda); meslek kapatma kullanıcı kararı.
- Bilgi menülerinde tasarımla eklenen girdiler (tuff, yeni kütükler, 26.x yaratıkları, elitler) gösterilmiyor.
