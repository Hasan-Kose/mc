# Açık sorunlar 2: S66/S55, S31, S32, S63, simülasyon

Tarih: 2026-11-26. Canlı config'lere (`sunucu/plugins/<Eklenti>/`) ve `duzeltmeler/` dosyalarına dokunulmadı
(`LagFixer/modules/LagShield.yml` için verilen istisna kullanılmadı, gerekçe S63 satırında).
Ekonomi değişiklikleri yalnızca `kaynak/denge.yml`, `kaynak/deger_kayit.yml`, `kaynak/generator.py` üzerinden yapıldı ve
üretici yeniden çalıştırıldı. Kanıt: jar bayt kodu (`javap`, `scratchpad/jars/`), canlı config'ler, üretici ve simülasyon çıktısı.
Oyun içi test yapılmadı.

## Özet tablo

| Madde | Ne yapıldı | Eski → yeni | Kanıt |
|---|---|---|---|
| S66 | Üç satış çubuğunun hepsi üreticiye alındı (`satis_cubuklari_uret`). Canlı `sell_sticks/` klasöründeki her dosya okunur, kullanım sayısı canlıdan alınır, çarpan `ekonomi.sellstick_carpani`'dan gelir. Lore A.yml ile aynı şablon (sınırsız C'de "Kullanım › Bu çubuğun kullanım sınırı yoktur."). Çarpan 0'dan küçük ya da 0,9'dan büyükse, canlıda tanınmayan bir çubuk (D.yml …) ya da bilinmeyen bir anahtar varsa üretim durur | A ×1,2 → 0,9 (5 kullanım), **B ×1,3 → 0,9** (50), **C ×1,5 → 0,9** (sınırsız). Yeni paket dosyaları `plugins/UltimateShop/sell_sticks/B.yml`, `C.yml`; `veri/yutak_degisiklikleri.csv` +3 satır | `ObjectSellStick.<init>`: `usage-times`, `multiplier`, `infinite` (`usage-times < 0` veya `infinite: true` → sınırsız). `SellStickListener` satışı `SellProductMethod.startSell(…, multiplier)` ile yapar: normal dükkân satışıyla aynı yol, `sell-times` artar, yani çürüme geçerli ve çarpan çürümüş fiyatın üstüne biner. 0,9 → %10 kesinti yutaktır |
| S55 | Free sürüm kısıtları jar'dan doğrulandı; çubukların elde edilme yolu tarandı | Durum "Açık" → "Belgelendi" | `UltimateShop.freeVersion = true` (sabit). `SubGiveSellStick.premiumOnly = true`; `MainCommand` premium komutta `error.args` döndürüp çıkar (komut reddedilir). `ListenerManager.registerListeners` yalnızca `GUIListener`, `CacheListener`, `PromptListener`, `DupeListener` kaydeder: **`SellStickListener` hiç kaydedilmez**, yani elde bir çubuk olsa bile sağ tık satış yapmaz. Tarama (`grep -ri` canlı `plugins/`, paket hariç): `givesellstick`, `sell_stick`, çubuk adları ("Satış Asası", "Gelişmiş/Destansı Satış Asası") hiçbir kasa (ExcellentCrates), kupon (CrazyVouchers), görev (Quests, ODailyQuests), DeluxeMenus menüsü, AFK ödülü ya da dükkân dosyasında geçmiyor. Coinshop'taki "satış asası" (`coinshop/sellwands.yml`, 50/75/120/200 Altın) **AxSellwands** asasıdır (`sellwand give`), UltimateShop çubuğu değil; fiyatı zaten taban (%30, `AxSellwands/prices.yml`) |
| S31 | EvenMoreFish AFK koruması üreticiyle açıldı (`denge.yml → oduller.balik.afk_koruma/afk_azami_av/afk_menzil`), yalnızca değişen anahtar yazılır | `exploits.afk-fishing.enabled` **false → true**; `max-caught` 10 ve `range` 3 canlıyla aynı (yazılmadı). `veri/odul_degisiklikleri.csv` +1 satır | `MainConfig.isAFKProtectionEnabled` (`exploits.afk-fishing.enabled`, varsayılan false; mcMMO açık ve Overfishing etkinse false döner, sunucuda mcMMO yok), `getAFKMaxFishCaught` (`max-caught` + 1), `getAFKCheckRange`. `ExploitListener.onFish`: `CAUGHT_FISH`/`CAUGHT_ENTITY`'de `AFKFishingTracker.trackAFKFishing(iğne konumu)`; kutu = iğne ± menzil, önceki kutuyla çakışırsa sayaç artar, çakışmazsa sayaç 1'e döner. Sayaç ≥ azami + 1 ise `setExpToDrop(0)`, iğne silinir, **olay iptal** (vanilla ganimet de gelmez). Türkçe mesajlar canlı `messages.yml → exploits.afk-fishing` içinde hazır |
| S31 (satış sınırı) | Satışa günlük sınır/çürüme aranıp bulunamadı; seçenek belgelendi | — | Jar'da satış sınırı anahtarı yok (`MainConfig` satış anahtarları yalnızca `sell-gui.sell-over-drop`, `sellall`). `catch-limit` / `player-catch-limit` (rarity ve balık başına) **ömür boyu** yakalama sayacıdır (`FishManager.isFishWithinPlayerCatchLimit` → `FishStats`) ve `DatabaseUtil.isDatabaseOnline()` gerektirir; canlıda `database.enabled: false` → etkisiz. Seçenek (uygulanmadı): `economy.vault.enabled: false` + balığı çürüyen UltimateShop'a ürün olarak koymak; engel: EMF balıkları NBT'li vanilla materyal, UltimateShop free sürüm materyalle eşleştirir, uzunluk/nadirlik değeri kaybolur (tasarım §12.5) |
| S32 | Arbitraj hesabı yapıldı, zümrüt satılamaz yapıldı, üreticiye denetim eklendi (`koylu_arbitraji()`) | `EMERALD` satış S0 38,89 / taban 11,67 ⛃ → **satılamaz** (dükkân `sell-prices` ve lore satırları, `AxSellwands/prices.yml → EMERALD: 11.67` kalktı). Alış (Elmas Çağı, B0 124,44) kaldı. Yeni `denge.yml → koylu_takasi` (21 takas + 3 girdi emeği), `deger_kayit.yml` KURAL 3, yeni `veri/koylu_arbitraji.csv` | Hesap aşağıda. Jobs'ta `VTrade` ödeyen meslek yok (canlı `Jobs/jobs/*.yml`); canlı UltimateShop dükkânlarında zümrüt yok (yalnızca paketteki `hs_madenler`) |
| S63 (ek bulgu) | LagShield `entity_spawn` için doğum nedeni filtresi/beyaz liste arandı: **yok**. `LagShield.yml` değiştirilmedi (istisna yalnızca filtre varsa geçerliydi) | — (19 → 15 yaması aynen duruyor) | `LagShieldModule` alanları ve `loadConfig`: yalnızca `tps_threshold.*`, `dynamic_*` anahtarları; neden/tür/eklenti listesi yok. `onSpawn(CreatureSpawnEvent)` `@EventHandler(priority = HIGHEST, ignoreCancelled = true)`: `entitySpawn` bayrağı ve `canContinue(world)` dışında hiçbir şeye bakmadan `setCancelled(true)`. Etki daraltıldı: **bossların ve bütün MythicMobs spawner'larının** (`spawners/*.yml`, 18 dosya) dünyası `dungeon1`/`dungeon2`; modülün dünya listesi `world`, `world_nether`, `world_the_end` → bunlar **etkilenmez**. Etkilenen: survival dünyalarındaki elitler (`randomspawns/hs_*.yml`, `Action: REPLACE`, `Reason: NATURAL`), vanilla spawner blokları, yumurta/üreme. Elitler doğal doğumun yerine geçtiği için doğal doğum durduğunda zaten olmazlardı; ayrı bir kayıp değil |
| S68 (yeni) | Kurulum tablosu denetimi HEAD'de 47 bulgu veriyordu (önceki turların `duzeltmeler/` dosyaları tabloda yoktu). 25 satır eklendi; beş çakışan dosya `yama`, sunucu kökü `../`; toplu `rsync` dışlamaları ve yedek adımı (kök dosyalar) düzeltildi; denetim aracı sunucu kökünü tanıyor (`ic_yolu`) | 47 → **0 bulgu**; geri alma bloğu 65 → 110 satır (betikten) | `git archive HEAD` kopyasında `kurulum_tablo_denetimi.py` 47 bulgu. Çakışma: `duzeltmeler/AT-PinataParty/config.yml` `hit-chance: 35.0`, paket `plugins/AT-PinataParty/config.yml` `1.5`; eski rsync sırasında duzeltmeler sonra kopyalandığı için ekonomi değeri canlıya dönüyordu |

## S32: köylü arbitrajı

Zümrüt S0 = 140 sn × 2000/3600 × 0,50 = **38,89 ⛃**, taban 11,67 ⛃ (yarı ömür 64, taban 112 adetten sonra, satış sınırı yok).
Girdinin doğrudan satış değeri = adet × S0(girdi). Vanilla (Java 1.21+/26.2) köylünün zümrüt ödediği en ucuz takaslar, indirimsiz:

| Takas | Adet / zümrüt | Zümrüt başına emek | Girdi S0 değeri | Zümrüt S0 / girdi |
|---|---|---|---|---|
| Kütüphaneci kâğıt | 24 | 7,2 sn | 2,00 | **19,44** |
| Okçu çubuk | 32 | 9,6 sn | 2,67 | 14,58 |
| Çiftçi karpuz (blok) / kasap tatlı meyve | 4 / 10 | 10 sn | 2,78 | 14,00 |
| Duvarcı kil | 10 | 15 sn | 4,17 | 9,33 |
| Çiftçi balkabağı | 6 | 18 sn | 5,00 | 7,78 |
| Çiftçi pancar / duvarcı taş | 15 / 20 | 24 sn | 6,67 | 5,83 |
| Çiftçi buğday | 20 | 40 sn | 11,11 | 3,50 |
| Din adamı çürük et | 32 | 48 sn | 13,33 | 2,92 |
| Çoban yün | 18 | 108 sn | 30,00 | 1,30 |
| Kasap çiğ tavuk (en pahalı) | 14 | 126 sn | 35,00 | 1,11 |

Tamamı: `veri/koylu_arbitraji.csv` (21 satır, hepsi "evet"). Taban fiyatta bile kâğıt yolu 11,67 / 2,00 = 5,8 kat.
Takas başına 12–16 kullanım ve iş bloğunda Minecraft gününde 2 yenileme (gerçek saatte en çok ~6): 10 köylülük bir salon saatte
birkaç yüz zümrüt verir. Kür / Köyün Kahramanı indirimi girdi adedini düşürür, tablo alt sınırdır.
Çiftlik kategorisi seçeneği (T = 7,2 sn, H 1 728 → S0 2,00) S0 düzeyinde arbitrajı kapatırdı ama zümrüde ikinci bir satış
sayacı açar (şeker kamışı çiftliğine 1 728 adetlik ek tam fiyat kotası, §3.5 sayaç bölme) ve kür indirimine karşı korumasız
kalır. Bu yüzden **satılamaz** seçildi (tasarım §3.6).

## Simülasyon (görev 5)

`python3 kaynak/generator.py && python3 kaynak/egriler.py`. Değişen değerlerin üçü de (zümrüt satışı, AFK balık, çubuk çarpanı)
Gün 5 modelinde **kaynak olarak yoktu**: model zümrüt satmıyor, balık çiftliği ve satış çubuğu kullanmıyordu (paketin hâliyle
tutarlı: koruma açık, zümrüt satılamaz, free sürümde çubuk çalışmaz). Bu yüzden taban koşu Gün 5 ile **birebir aynı**:

| Gösterge | Gün 5 | Şimdi | Kayma |
|---|---|---|---|
| Son 10 gün yutak / kaynak (ham) | 0,565 | 0,565 | 0 |
| Ayrılan birikim düzeltmeli oran | 0,860 | 0,860 | 0 |
| Haftalık büyüme (son 4 hafta) | 0,377 | 0,377 | 0 |
| 60. gün Kadim payı | 0,01 | 0,01 | 0 |
| Netherit → Kadim medyan | 108,5 sa | 108,5 sa | 0 |
| Ömür boyu (60 gün) / statik bütçe | 0,549 / 0,888 | 0,549 / 0,888 | 0 |

`simulasyon_ozeti.yml`'de `senaryolar:` bölümünden önceki her satır ve 9 PNG Gün 5 çıktısıyla bayt düzeyinde aynı.
Paketin neyi önlediğini ölçmek için `egriler.py`'ye üç istismar kanalı eklendi (`denge.yml → simulasyon.istismar`, taban 0 =
kapalı; kapalı kanal kaleme hiç eklenmez) ve 8 senaryo yazıldı:

| Senaryo | Son 10 gün oran | Düzeltmeli | Haftalık büyüme | 60. gün bakiye | Kanalın kaynak payı |
|---|---|---|---|---|---|
| Taban (paket: koruma açık, zümrüt satılamaz, çubuk yok) | 0,565 | 0,860 | 0,377 | 233 983 | 0 |
| S31 koruma kapalı: AFK saatinin yarısı balık çiftliğinde (180 av/sa × 5,56 ⛃) | 0,546 (−0,019) | 0,819 | 0,352 | 281 205 | %10,1 |
| S32 zümrüt satılır: otomasyoncu saatte 30 zümrüt | 0,550 (−0,015) | 0,835 | 0,378 | 253 930 | %4,6 |
| S32 zümrüt satılır: saatte 100 zümrüt | 0,531 (−0,034) | 0,799 | 0,379 | 281 816 | %10,3 |
| S66 premium: oyuncuların %10'u C çubuğu ×1,5 (canlı) | 0,557 (−0,008) | 0,847 | 0,375 | 243 267 | %2,3 |
| S66 premium: oyuncuların %10'u çubuk ×0,9 (paket) | 0,570 (+0,005) | 0,863 | 0,377 | 232 103 | −%0,4 (yutak) |

Okuma: kapatılan üç kanal açık olsaydı ham oranı 0,008–0,034 düşürür, 60. gün ortalama bakiyeyi %4–20 artırırdı. AFK balık ve
saatte 100 zümrüt, tek başına kaynağın %10'u kadar para basar (Jobs meslek gelirinin yaklaşık üçte biri). Kapı süreleri
değişmediği için çağ piramidi neredeyse aynı kalır (Netherit+ %14 → %14–14,7): istismar ilerlemeyi değil enflasyonu besler.
Senaryo varsayımları (180 av/sa, 30/100 zümrüt/sa, %10 çubuk kullanıcısı) ölçülmedi.

## Değişen dosyalar

- `kaynak/denge.yml`: `oduller.balik` (afk_koruma, afk_azami_av, afk_menzil), yeni `koylu_takasi`, `simulasyon.istismar`, 8 senaryo.
- `kaynak/deger_kayit.yml`: `EMERALD sat: false`, KURAL 3.
- `kaynak/generator.py`: `satis_cubuklari_uret`, `balik_uret` (AFK anahtarları, canlı anahtar denetimi), `koylu_arbitraji`.
- `kaynak/egriler.py`: istismar kanalları (yalnızca açıkken), senaryo kaynak payı S31/S32/S66, yeni rastgele dizi en sonda.
- Üretici çıktıları: `plugins/UltimateShop/sell_sticks/{A,B,C}.yml` (B, C yeni), `plugins/UltimateShop/shops/hs_madenler.yml`,
  `plugins/AxSellwands/prices.yml`, `plugins/EvenMoreFish/config.yml`, `veri/esya_fiyatlari.csv`, `veri/odul_degisiklikleri.csv`,
  `veri/yutak_degisiklikleri.csv`, `veri/koylu_arbitraji.csv` (yeni), `egriler/simulasyon_ozeti.yml`.
- Belgeler: `01_TASARIM_BELGESI.md` (§3.5, yeni §3.6, §8.3, §12.3, §12.5), `00_KURULUM.md` (tablo, rsync, yedek, geri alma,
  duman testi 21, §3.3 S55), `SORUNLAR.md` (S31, S32, S55, S63, S66, yeni S68), `araclar/kurulum_tablo_denetimi.py` (`ic_yolu`).

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üretici + simülasyon iki kez | `plugins/`, `veri/`, `kurulum/`, `egriler/` altındaki 506 dosyanın sha256 listesi aynı |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | **0 bulgu** |
| `python3 araclar/kurulum_tablo_denetimi.py` | **0 bulgu** (538 dosya, 72 satır; HEAD'de 47) |
| `python3 araclar/metin_denetimi.py …/plugins/UltimateShop/sell_sticks` | Bulgu yok |
| Canlı `EvenMoreFish/config.yml` ile fark | yalnızca `economy.vault.multiplier` ve `exploits.afk-fishing.enabled` (+ başlık) |

## Doğrulanamayanlar

- Oyun içi: AFK korumasının oyuncuyu ne sıklıkla rahatsız ettiği (aynı noktaya atan meşru oyuncu da 10 avdan sonra iğnesini ~7 blok
  taşımalı; mesaj "{range} blok" der, gerçek eşik kutu çakışması yüzünden 2 × menzil). Sorun olursa `afk_azami_av` artırılır.
- Vanilla takas adetleri Minecraft Wiki'deki Java tablosundan; 26.2'de değişip değişmediği oyunda denenmedi (oranlar o kadar büyük ki
  sonuç değişmez).
- UltimateShop premium'a geçilirse çubuk satışının gerçekten çürümeyi uyguladığı oyunda denenmedi (bayt kodu: aynı `startSell` yolu).
