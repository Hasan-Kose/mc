# Üretici ve Şema Raporu: Hard Survival paketi ve Paper 26.2

**Kapsam:** `sunucu/plugins/_HardSurvival-Paket/` (canlıya kurulmamış). Yalnızca analiz yapıldı. Canlı config'lere ve paketin `plugins/` çıktısına dokunulmadı.
**Tarih:** 2026-11-24
**Kanıt kaynakları:**
- Paketteki `kaynak/generator.py`, `kaynak/denge.yml` ve `plugins/**` çıktısı.
- Canlı config'ler: `sunucu/plugins/<Eklenti>/`.
- Eklenti jar'ları. İçlerindeki varsayılan YAML'lar ve sınıflar `javap -c -constants` ile okundu: sabit dizgeler, çağrı sırası, enum değerleri.
- MC 26.2 kimlik listesi. ViaVersion 5.12.2 jar'ındaki `identifiers-26.2.nbt` ve `identifier-table.nbt` çözüldü: 1537 eşya, 1196 blok, 158 varlık, 1968 ses, parçacıklar. Çözücü: `/tmp/claude-0/-home-user-Bruilsioz/dc70854a-4df4-5ea4-8106-0d756aa146f7/scratchpad/scripts/via_ids.py`.

Önem ölçeği: **Kritik** = kurulursa mevcut bir şeyi bozar. **Yüksek** = tasarlanan mekanik çalışmaz ya da istismara açık kalır. **Orta** = kısmen çalışır, veri kaybı veya bakım riski var. **Düşük** = görsel ya da kozmetik.

---

## 1. Üretici tutarlılığı

### 1.1 Çalıştırma

| Deneme | Ortam | Sonuç |
|---|---|---|
| A: paketin tam kopyası | `gen_test/`, `SUNUCU_PLUGINS` yok | rc=0. "104 eşya, 6 dükkân sayfası, 6 çağ". `diff -rq` ile paketle **byte düzeyinde aynı**, hiç fark yok. |
| B: kopya, `plugins/ veri/ kurulum/` silinmiş | temiz üretim | rc=0. Aşağıdaki 4 yol **üretilmedi** (bkz. 1.2). |
| C: kopya + `SUNUCU_PLUGINS=sunucu/plugins` | canlı config-mobs okunur | rc=0. Paketle byte düzeyinde aynı. Paketteki `config-mobs.yml` canlı dosyadan türetilmiş ve hâlâ tutarlı. |

Ortam: Python 3.13.18, PyYAML 6.0.3 (zaten kuruluydu). Üretici için ek paket gerekmedi. `nbtlib` yalnızca 26.2 kimlik listesini çözmek için pip ile kuruldu.

**Sonuç:** Üretici deterministik çalışıyor. Ürettiği dosyalar ve `veri/*.csv` paketle birebir aynı. Yine de "tek doğruluk kaynağı" iddiası **kısmen doğru**: paketin bir bölümünü üretici hiç üretmiyor.

### 1.2 Üreticinin üretmediği ya da koşullu ürettiği dosyalar

| Paket yolu | Durum | Neden |
|---|---|---|
| `plugins/MythicMobs/mobs/hs_elitler.yml`, `skills/hs_elitler.yml`, `items/hs_kadim.yml`, `randomspawns/hs_gece.yml` | **Üreticide yok**, elle yazılmış | `generator.py` içinde bunları yazan fonksiyon yok. Elit ödülleri, can ve hasar, şans değerleri `denge.yml`'den gelmiyor. Jobs `MMKill` değerleri (45/40/35/70/90/900) de `meslek_uret()` içinde sabit yazılmış (satır 289-290). |
| `plugins/DeluxeMenus/gui_menus/hardsurvival/kadim_tezgah.yml` | **Üreticide yok**, elle yazılmış | Bedeller (60.000 ⛃ / 2.500 ✧ / 12 ⚜ …) `denge.yml`'de yok. |
| `plugins/DeluxeMenus/config.yml` | **Üreticide yok**, elle yazılmış ve **eskimiş** | Canlı dosyada `survivalmenu1: {file: survivalmenu/survivalmenu1.yml}` kaydı var, paketteki kopyada yok (bkz. D1). |
| `plugins/ExcellentEconomy/currencies/{souls,parca}.yml` | Koşullu | `para_birimi_uret()` şablon olarak **paketin kendi çıktısını** okuyor (`KOK/plugins/ExcellentEconomy/currencies/souls.yml`, satır 659). Dosya silinince sessizce hiçbir şey üretmiyor. Şablon canlı `souls.yml`'den eski (bkz. E1). |
| `plugins/MythicMobs/config/config-mobs.yml` | Koşullu | `mm_config_uret()` varsayılan olarak `/mnt/user-data/uploads/plugins` yolunu okuyor (satır 352). Bu yol yok, fonksiyon sessizce çıkıyor ve paketteki eski kopya kalıyor. `SUNUCU_PLUGINS` verilince doğru çalışıyor. |

### 1.3 Üretici hataları

- **Yuvarlama hatası:** `sellwand_uret()` satır 225'te `int((1 - 0.9) * 100)` ifadesi 9 veriyor (float 9.999…). Satış çubuğu lore'unda "Kolaylık kesintisi: %9" yazıyor, doğrusu %10. Düzeltme: `round(...)`.
- **Yorumlar siliniyor:** `yaml.dump` ile yeniden yazılan `config-mobs.yml` ve `souls.yml` canlı dosyadaki tüm yorumları kaybediyor.
- **Yapı düzeyinde kopyalama:** `mm_config_uret()` `WorldScaling` bölümünü tümüyle değiştiriyor. Canlıdaki `world2` ve `world2_nether` girdileri düşüyor. Multiverse `worlds.yml`'de bu dünyalar yok, bu yüzden pratikte zararsız.

---

## 2. Eklenti bazında şema farkları

MC 26.2 adları için toplu kontrol yapıldı. Paketteki tüm `material`, `Id`, `Type` ve `prices.yml` anahtarları, Jobs `Break` (blok) ve `Kill` (varlık) anahtarları, MythicMobs `Type` değerleri, kullanılan tüm sesler (ör. `ui.toast.challenge_complete`, `block.smithing_table.use`) ve parçacıklar (`smoke`, `crit`, `item`, `flame`, `portal`, `campfire_cosy_smoke`, `explosion`, `soul`) 26.2 kimlik listesinde bulundu. **26.2'de kaldırılmış ya da yeniden adlandırılmış ad yok.** 1.21.9'dan 26.2'ye silinen eşya da yok. Yeni gelenler: sulfur ve cinnabar blokları, mızraklar, nautilus zırhları; yeni varlıklar: `parched`, `camel_husk`, `nautilus`, `zombie_nautilus`, `sulfur_cube`.

| # | Dosya | Sorun | Kanıt | Önem | Önerilen düzeltme (generator.py'de yeri) |
|---|---|---|---|---|---|
| **D1** | DeluxeMenus/config.yml | Paketteki kopya canlıdan eski: `survivalmenu1` kaydı yok. 00_KURULUM "üzerine yaz" diyor; uygulanırsa survivalmenu1 menüsü kaydını kaybeder. | `diff`: canlıda `survivalmenu1: file: survivalmenu/survivalmenu1.yml` var, pakette yok. | **Kritik** | Bu dosyayı paketten çıkarın. Ya canlı `config.yml`'e yalnızca 2 kaydı (`caglar`, `kadim_tezgah`) ekleyen bir yama üretin (`cag_menu_uret()` sonuna, `SUNUCU_PLUGINS` okuyarak) ya da kurulum rehberinde elle ekleme isteyin. |
| **J1** | Jobs/jobs/farmer.yml | `Break` anahtarları yaşsız: `wheat`, `carrots`, `potatoes`, `beetroots`, `cocoa`, `nether_wart`, `sweet_berry_bush`. Jobs eşleşmeyi düz adla da yapıyor. Olgunlaşmamış ekini kırmak da para veriyor (ek-kır istismarı). | `Job.lambda$getJobInfo$0`: `JobInfo.getName()` önce `getNameWithSub()`, sonra `name:meta`, sonra **düz `getName()`** ile karşılaştırılıyor. Jar'daki `jobs/farmer.yml` ve canlı farmer.yml `wheat-7`, `carrots-7`, `potatoes-7`, `beetroots-3`, `cocoa-2` kullanıyor. | **Yüksek** | `deger_kayit.yml → kirma_emek.ciftci` anahtarlarını olgunluk sonekiyle yazın: `wheat-7`, `carrots-7`, `potatoes-7`, `beetroots-3`, `nether_wart-3`, `cocoa-2`, `sweet_berry_bush-3`. `meslek_dosyasi()` `ad_.lower()` ile soneki korur. |
| **J2** | Jobs/generalConfig.YAMA.yml | `Economy.Taxes.Use` ve `Economy.DynamicPayment.Use` büyük harfle yazılmış. Jar küçük harf okuyor. Vergi (%8 saf yutak) devreye girmez. | `GeneralConfigManager` sabitleri: `Economy.Taxes.use`, `Economy.DynamicPayment.use`. Canlı dosyada da `use:`. (`Economy.Limit.Money.Use` ise doğru, büyük harf.) | **Yüksek** | `meslek_uret()` içindeki `yama` metninde (satır 302 ve 317) `Use:` → `use:`. |
| **J3** | Jobs/generalConfig.YAMA.yml | `PlaceAndBreak.GlobalBlockTimer: {use, timer}` yapısı jar ile uyuşmuyor. | Jar: `...GlobalBlockTimer.Place.Use/Timer` ve `...GlobalBlockTimer.Break.Use/Timer` (eski düz biçim `GlobalBlockTimer.Use` / `.Timer`, büyük harf). Canlı: `Place: {Use: true, Timer: 3}`, `Break: {Use: true, Timer: 3}`. | **Yüksek** | Yamayı canlı yapıya göre yazın: `GlobalBlockTimer: {Place: {Use: true, Timer: 3600}, Break: {Use: true, Timer: 3600}}` (satır 327-329). |
| **J4** | Jobs/generalConfig.YAMA.yml | `ExploitProtections.General.SilkTouchProtection` yanlış düzeyde. | Jar: `ExploitProtections.General.PlaceAndBreak.SilkTouchProtection`. Canlıda da bu konumda. | Orta | `SilkTouchProtection` satırını `PlaceAndBreak:` altına taşıyın (satır 330). |
| **J5** | Jobs/generalConfig.YAMA.yml | `ExploitProtections.General.StopFishing` ve `ExploitProtections.Spawner.BonusMultiplier` anahtarları jar'da yok, etkisizler. `PreventSlimeSplit` ve `PreventMagmaCubeSplit` geçerli. | Bu iki dizge Jobs jar'ının hiçbir sınıfında geçmiyor. Spawner kesintisi zaten `luckperms_komutlari.txt` içindeki `jobs.nearspawner.-0.85` izniyle sağlanıyor. Canlıda `enable-pay-near-spawner: true`. | Orta | İki satırı yamadan silin (satır 331 ve 335). Tasarım belgesindeki "Spawner %15" maddesini LP iznine bağlayın. |
| **J6** | Jobs/jobs/{miner,farmer,…}.yml | Paket dosyaları canlıyı tümüyle değiştiriyor. `max-level` 200'den 100'e iniyor. Canlıdaki şu bölümler düşüyor: miner `TNTBreak`, `Place`; farmer `Tame`, `Breed`, `Shear`, `Milk`, `Place`, `Collect`. Bu eylemler artık ödeme yapmaz. Seviyesi 100'ü aşan oyuncuların durumu doğrulanamadı (Jobs veritabanı kopyada yok). | Python anahtar karşılaştırması: canlı ve paket üst düzey anahtarları. | Orta | Kararı bilinçli verin. `meslek_dosyasi()` canlı dosyayı (`SUNUCU_PLUGINS`) okuyup yalnızca `Break`/`Kill`/`MMKill` ve denklemleri değiştirebilir, diğer bölümleri koruyabilir. |
| J7 | Jobs/jobs/hunter.yml | `MMKill` değerleri üreticide sabit. 26.x yeni mobları (`parched`, `camel_husk`, `zombie_nautilus`, `sulfur_cube`) `Kill` listesinde yok. | generator.py satır 289-290. 26.2 varlık listesi. | Düşük | MMKill emeğini `deger_kayit.yml → yaratik_emek` altına taşıyın, yeni mobları ekleyin. |
| **M1** | MythicMobs/randomspawns/hs_gece.yml | `hs_rs_magara_dokumacisi`: `altitude{a=<40}` Y seviyesini değil, **yerden yüksekliği** ölçüyor. Koşul ayrıca varlık koşulu. "y < 40" niyeti gerçekleşmez. | `AltitudeCondition`: ad `altitude`, takma ad `heightfromsurface`, açıklama "Tests how far above the ground the target entity is", `IEntityCondition`. Y için: `HeightCondition` (`height`, alan `h`, "Checks if the target's Y location is within a range") ve `HeightBelowCondition` (`heightBelow`). | **Yüksek** | `height{h=<40} true` ya da `heightBelow{h=40} true`. Bu dosyayı üreticiye taşıyın (yeni bir `mm_elit_uret()`). |
| **M2** | MythicMobs/skills/hs_elitler.yml | `hs_lord_cagri`: `health{h=<50%}`. `health` mutlak can değerini karşılaştırır, yüzdeyi değil. | `HealthCondition` alanı `amount` (takma adlar `a`, `h`), açıklama "Matches the target's health". Yüzde için `HealthPercentCondition` (`healthpercent`, alan `percent`/`p`, açıklama "e.g., 50% or 0.5"). | Orta | `healthpercent{p=<50%} true`. |
| M3 | MythicMobs/skills/hs_elitler.yml | `particles{p=item;material=COBWEB}`: `ParticleEffect` yapıcısının okuduğu anahtarlar arasında `material` yok. Eşya verisi yok sayılabilir ya da `requiresData` uyarısı çıkabilir. | `ParticleEffect.<init>` dizgeleri: particle/p, mob/m, amount/a, hspread/hs, vspread/vs, speed/s, color/c … `material` geçmiyor. | Düşük (doğrulanamadı) | Duman testinde konsolu izleyin. Gerekirse veri gerektirmeyen bir parçacık (ör. `p=cloud`) kullanın. |
| M4 | MythicMobs/mobs/hs_elitler.yml, items/hs_kadim.yml | Görünen adlar `&#RRGGBB` biçiminde. Canlı mob dosyaları MiniMessage kullanıyor (`Display: '<red>BİLİNMEYEN'`). MythicMobs 5.13'ün `&#` desteği jar'dan doğrulanamadı. | Canlı `mobs/dungeon1.yml`, `bosses.yml`. | Düşük (doğrulanamadı) | `<#9C2F2F>` biçimine geçin. Üreticiye taşınınca tek yerden değişir. |
| M5 | MythicMobs/config/config-mobs.yml | Varsayılan kaynak yolu yok, bu yüzden üretim sessizce atlanıyor. Üretildiğinde yorumlar siliniyor. `world2`/`world2_nether` girdileri düşüyor (dünyalar Multiverse'de yok, zararsız). Anahtarlar canlıyla aynı (`ScalingEquations`, `WorldScaling.<dünya>.Enabled/ScaleVanillaMobs/PerBlocksFromSpawn`). | Deneme B ve C. Canlı ile paket arasındaki YAML farkı. | Orta | `mm_config_uret()`: varsayılan `SUNUCU_PLUGINS` = `KOK/../` (yani `sunucu/plugins`). Kaynak yoksa `print` ile uyarı verin, sessiz `return` yapmayın. |
| M6 | MythicMobs (mobs/skills/items/randomspawns) | Şema geçerli: tüm mekanikler (`leap`, `throw`, `teleport{spreadh,spreadv}`, `summon{type,amount,radius}`, `ignite{ticks}`, `potion`, `command{c}`, `damage{amount}`, `message{m}`), `CMD` drop tipi, randomspawn anahtarları (`Action`, `Type`, `Worlds`, `Reason`, `Chance`, `Priority`, `PositionType=LAND`, `UseWorldScaling`, `Cooldown`, `Conditions`), mob seçenekleri ve eşya öznitelikleri (`AttackDamage` → `ATTACKDAMAGE`) jar'da var. Sorun: üretici bu dosyaları üretmiyor (1.2). | `RandomSpawner` sabitleri. `SpawnPointType` LAND/SEA/AIR/LAVA/GROUND. `RandomSpawnerAction` ADD/REPLACE/DENY/SCALE. `DropExecutor`: CMD/COMMAND. `BukkitAttribute`. | Orta | Üreticiye bir fonksiyon ekleyin. Ödül tabanı ve şanslar `denge.yml`'den gelsin. |
| **E1** | ExcellentEconomy/currencies/souls.yml | "Üzerine yaz" denirse canlı `Prefix: ʀᴜʜ` değeri `ꜱᴏᴜʟꜱ` olarak geri döner, `Icon` ve `Symbol` değişir, yorumlar silinir. `Name: Ruh` ve `Transfer_Allowed: false` canlıda zaten var. | YAML farkı: Format, Icon, Prefix, Symbol. Şablon paketin kendi çıktısı (generator.py satır 659). | Orta | `para_birimi_uret()` şablonu `SUNUCU_PLUGINS/ExcellentEconomy/currencies/souls.yml` dosyasından okusun. `Prefix` ve `Symbol` `denge.yml`'den gelsin. Yalnızca değişen anahtarlar yazılsın. |
| E2 | ExcellentEconomy/currencies/parca.yml | Şema canlı coins.yml ve souls.yml ile aynı anahtarları taşıyor, geçerli. Yeni sütun (`Column_Name: parca`) ve komut takma adı sunucu yeniden başlatması ister (rehberde yazıyor). | Anahtar karşılaştırması. | Düşük | Yok. |
| **C1** | ConditionalEvents/events/hs_sistem.yml | Nether ve End kapı kilidi `player_teleport` olayına dayanıyor. CE yalnızca `PlayerTeleportEvent` dinliyor, `PlayerPortalEvent` için dinleyici yok. Portal geçişinin Paper 26.2'de CE'ye `PlayerTeleportEvent` olarak gelip gelmediği jar'dan **kanıtlanamıyor**. Warp ve `/tp` ile zindan girişleri yakalanır. | `PlayerEventsListener.onPlayerTeleport(PlayerTeleportEvent)`. Jar'da `PlayerPortalEvent` geçmiyor. | **Yüksek** (doğrulanamadı) | Duman testi 5. adımı zorunlu. Yedek çözüm: Multiverse `enforce-access: true` (canlıda false) ve LP ile `cag-3` grubuna `mv.access.world_nether`, `cag-5` grubuna `mv.access.world_the_end`. Canlı Multiverse config açıklaması: "players will only be able to enter worlds they have the `mv.access.<worldname>` permission". Üreticide `luckperms_uret()` içine eklenebilir. |
| C2 | ConditionalEvents/events/hs_sistem.yml | Ölüm cezası `%math_0_{vault_eco_balance}*0.03%` sözdizimi doğrulanamadı. Math genişlemesi jar'ı kopyada yok, ama canlı PAPI config'inde `math:` bölümü var, yani kurulu. | PlaceholderAPI/config.yml → `expansions.math`. | Orta (doğrulanamadı) | Duman testi 6. adım. Oyunda `/papi parse me %math_0_{vault_eco_balance}*0.03%` ile önceden deneyin. |
| C3 | ConditionalEvents/events/hs_sistem.yml | Doğrulananlar: `player_join`, `player_death`, `player_teleport` olay tipleri; `cancel_event`, `actionbar`, `playsound`, `centered_message`, `wait`, `console_command` eylemleri; `%killer_type%`, `%to_world%` değişkenleri; ` or ` ve `execute <grup>` sözdizimi. Dünya adları `world`, `world_nether`, `world_the_end`, `dungeon1`, `dungeon2` doğru. | `EventType` ve `ActionType` enum'ları. `onDeath`: `%killer_type%`. `onPlayerTeleport`: `%to_world%`. Jar `config.yml` örnekleri. Dünya adları: Multiverse `legacy-world-name` ve AuraSkills `regiondata/world`, `regiondata/world_the_end` klasör adları. | Düşük | Yok. |
| D2 | DeluxeMenus/…/caglar.yml | `profil` öğesi: `material: PLAYER_HEAD` + `data: basehead-%player_name%`. `data`, `damage` anahtarının takma adı ve tamsayı bekliyor. Kafa oyuncu derisini göstermez. `basehead-` ayrıca base64 doku bekler, oyuncu adı değil. | `DeluxeMenusConfig`: `damage` ve `data` → `Ints.tryParse`, hata metni "-> <number>". `HeadType` önekleri: `head-` (NAMED), `basehead-` (BASE64), `texture-`, `hdb-`. | Düşük | `cag_menu_uret()` satır 434: `"material": "head-%player_name%"`, `data` silinsin. |
| D3 | DeluxeMenus/…/kadim_tezgah.yml | Elle yazılmış. Bedeller `denge.yml`'de yok, tek kaynak ihlali. Şema geçerli. | Bkz. 1.2. | Orta | `denge.yml → kadim_tezgah:` listesi ekleyin, `cag_menu_uret()` benzeri bir fonksiyonla üretin. |
| D4 | DeluxeMenus menüleri (genel) | Şema geçerli: `has permission`, `has money`, `>=` (input/output) gereksinimleri; `[takemoney]`, `[console]`, `[broadcast]`, `[sound]`, `[refresh]`, `[close]`, `[player]`, `[message]` eylemleri; `[sound]` için `Sound.valueOf` enum adları (canlı menülerle aynı stil). | `RequirementType` ve `ActionType` dizgeleri. `SoundUtils.getSound` → `Sound.valueOf`. | Düşük | Yok. |
| ES1 | Essentials/config.YAMA.yml | `sethome-multiple.cag1: 2` canlıdaki `default: 3` değerinden küçük. Essentials en yüksek değeri verir; `essentials.sethome.multiple` izni olan oyuncuda cag1 etkisiz kalır. "Aynı anahtarlar" mantığıyla blok değiştirilirse `guardian: 5`, `champion: 10`, `warlord: 20` rütbe hakları silinir. `command-costs` şeması doğru. | `Settings.getHomeLimit(User)`: önce `essentials.sethome.multiple` → `default`, sonra her `essentials.sethome.multiple.<ad>` için büyük olanı alıyor. | Orta | `luckperms_uret()` içindeki Essentials yaması mevcut anahtarları korusun, yalnızca `cagN` eklesin. `default` değerini 2'ye çekin ya da temel izni default gruptan kaldırın. |
| U1 | UltimateShop/shops/hs_*.yml, şablon, çarşı | Şema geçerli: tüm ürün anahtarları (`display-name`, `price-mode`, `product-mode`, `products`, `buy-prices`, `sell-prices`, `buy-conditions`, `buy-times-reset-mode/time`, `sell-times-reset-mode/time`); fiyat anahtarları (`economy-plugin`, `amount`, `min-amount`, `max-amount`, `start-apply`, `placeholder`); `ANY` fiyat modu; `TIMED` sıfırlama; `{buy-times-server}` ve `{sell-times-player}` değişkenleri; `^` işleci. `min-amount`/`max-amount` hesaplanan fiyatı sınırlıyor (`compareTo`). Menü eylemleri `shop_menu`, `open_menu`, `close`, `sound`; komut `/shop menu`. | `ObjectItem`, `ObjectSinglePrice`, `ThingMode` {ALL, CLASSIC_ALL, ANY, CLASSIC_ANY}, `ObjectUseTimesCache` {TIMED, TIMER, COOLDOWN_*, CUSTOM}. Gömülü `crunch` kütüphanesinin `BinaryOperator` sınıfında `EXPONENT ^`. `SubMenu`, `ActionShopMenu`. | Düşük | Yok. Tek satın almada 64 adetlik işlemin birim birim mi hesaplandığı doğrulanamadı (duman testi 3. adım). |
| U2 | UltimateShop/sell_sticks/A.yml | Lore'da "%9" yazıyor, doğrusu %10 (1.3). Canlı A.yml'nin Türkçe görünümü de değişiyor. | generator.py satır 225. | Düşük | `int(round((1 - EK['sellstick_carpani']) * 100))`. |
| AX1 | AxSellwands/prices.yml | Şema geçerli (`MATERYAL: fiyat`, `hooks.price-plugin: builtin`). Canlıdaki 205 girdiden 137'si yeni dosyada yok, bu eşyalar asayla satılamaz hâle gelir. Tasarım gereği olabilir, ama `GRASS_BLOCK`, `DIRT` gibi bloklar da düşüyor. | Canlı `hooks.yml`, jar `hooks.yml`. Girdi sayımı. | Düşük | Bilinçli karar. Liste `deger_kayit.yml`'den geliyor. |
| AU1 | AuraSkills/xp_requirements.yml | Şema jar varsayılanıyla aynı (`default.expression/multiplier/base`). Eğri değişikliğinin mevcut oyuncuların seviyelerine etkisi doğrulanamadı. | Jar `xp_requirements.yml`. | Düşük | Yok. |
| PH1 | Placeholder'lar (DeluxeMenus, CE) | Doğrulananlar: `%auraskills_power%` (`PlaceholderApiProvider`: `power`), `%jobsr_user_totallevels%` (kimlik `jobsr`, `user_totallevels`), `%excellenteconomy_balance_raw_<birim>%` (§3). `%statistic_hours_played%` doğrulanamadı: Statistic genişlemesi jar'ı yok, PAPI config'inde de bölümü yok. | Jar sabitleri. | Orta (statistic) | 00_KURULUM 1. adımı (`papi ecloud download Statistic`) korunsun, sonucu `/papi parse` ile kontrol edilsin. |

---

## 3. Tasarım belgesi §11: dört doğrulanmamış nokta

| # | Nokta | Sonuç | Jar kanıtı |
|---|---|---|---|
| 1 | UltimateShop ürün düzeyinde `buy-conditions` | **Doğrulandı** | `ObjectItem.initBuyCondition()` önce `conditions` bölümünü okuyor; yoksa `buy-conditions` bölümünü okuyor (`ldc "buy-conditions"`). `initSellCondition()` için aynı mantık `sell-conditions` ile geçerli, ayrıca `display-conditions` var. Koşul tipi `permission`: `ConditionPermission` `permission` anahtarını okuyor. Not: bir üründe hem `conditions` hem `buy-conditions` olursa `buy-conditions` yok sayılır; paket yalnızca `buy-conditions` yazıyor. `apply-conditions` yalnızca fiyat ve eşya düzeyinde var (editor sınıfları). |
| 2 | ConditionalEvents `player_teleport` + `cancel_event` | **Kısmen doğrulandı** | `EventType.PLAYER_TELEPORT`, `ActionType.CANCEL_EVENT` ve `%to_world%` değişkeni var (`onPlayerTeleport(PlayerTeleportEvent)`). Portal geçişleri **doğrulanamadı**: CE `PlayerPortalEvent` dinlemiyor ve Paper 26.2'nin portal yolculuğunda bu olayı CE'ye ulaştırıp ulaştırmadığı jar'lardan çıkarılamıyor. Warp, `/tp` ve `/rtp` ile dünya değişimleri yakalanır. Yedek çözüm C1 satırında. |
| 3 | ExcellentEconomy placeholder `balance_raw_<birim>` | **Doğrulandı** (2.8.0) | `PlayerBalancePlaceholders` şu anahtarları `registerMapped(..., ExcellentCurrency.class)` ile kaydediyor: `balance`, `balance_raw`, `balance_clean`, `balance_short`, `balance_short_clean`, `balance_legacy`, `balance_short_legacy`, `payments_state`. nightcore `PlaceholderRegistry.findHandler` anahtarı son `_` işaretinden bölüyor, sağ taraf birim kimliği oluyor. PAPI kimliği `NightPlugin.getPlaceholderAPIIdentifier()` = `LowerCase(getName())` = `excellenteconomy`. `formatRaw` `DecimalFormat("#")` kullanıyor; çıktı ayraçsız sayı, DeluxeMenus `>=` karşılaştırmasına uygun. Dolayısıyla `%excellenteconomy_balance_raw_souls%` ve `%excellenteconomy_balance_raw_parca%` doğru. |
| 4 | MythicMobs `arrowvolley` / `distanceFromSpawn` | **Doğrulandı** (5.13.0) | `ArrowVolleyMechanic` @MythicMechanic `arrowvolley`, alanları: `amount` (`arrows`, `a`), `spread` (`s`), `fireTicks` (`ft`, `f`), `removeDelay` (`rd`, `r`), `velocity` (`v`), `canPickup` (`pickup`). Paketin kullandıkları geçerli. `DistanceFromSpawnCondition` @MythicCondition `distanceFromSpawn`, alan `distance` (takma ad `d`), `RangedDouble` ile `equalsSquared`. `>1500` aralık biçimi geçerli. Koşul `ILocationCondition`, randomspawn konum koşulu olarak kullanılabilir. **Ek bulgular:** aynı dosyalarda `altitude` (M1) ve `health{h=<50%}` (M2) yanlış. |

---

## 4. Vault sağlayıcısı

### Kanıt

1. **ExcellentEconomy 2.8.0** (`CurrencyManager.loadCurrency`): Bir para birimi dosyası yalnızca Vault kuruluysa, `Integration.Vault.Enabled` true ise ve dosya kimliği `Integration.Vault.EconomyCurrency` (`money`) ile büyük/küçük harf duyarsız eşleşiyorsa `CurrencyFactory.createEconomy` ile `EconomyCurrency` olur. Diğer dosyalar `createNormal` ile normal para birimi olur.
2. Vault `Economy` servisi yalnızca `EconomyCurrency` içinden kaydediliyor (`ServicesManager.register(Economy.class, …, ServicePriority.High)`).
3. `createDefaults()` (coins ve money oluşturur) yalnızca `currencies/` klasörü **yoksa** çalışıyor. Klasör var ve içinde yalnızca `coins.yml` ve `souls.yml` bulunuyor, bu yüzden `money` hiç oluşmaz.
4. **EssentialsX 2.22.1:** `Essentials.onLoad()` Vault sınıfı mevcutsa `VaultEconomyProvider` nesnesini `ServicePriority.Normal` ile koşulsuz kaydediyor.
5. ExcellentEconomy hiçbir `eco` komutu kaydetmiyor (yalnızca `ecogive`, `ecotake`, … benzeri adlar ve birim takma adları). Dolayısıyla `/eco` Essentials'ındır.
6. `ExcellentEconomy/operations.log` dosyasındaki 78 satırın tamamı `[souls]` ya da `[coins]` kaydı; `money` işlemi hiç yok.

### Değerlendirme

**Bu hâliyle Vault'u Essentials sağlar.** Bunun sonuçları:
- UltimateShop `economy-plugin: Vault`, Jobs ödemeleri, AxSellwands (`economy-plugin: Vault`), DeluxeMenus `has money` ve `[takemoney]`, `%vault_eco_balance%` ile `%vault_eco_balance_commas%` placeholder'larının tümü Essentials bakiyesi üzerinden çalışır. Bu, paketin "Akçe (Vault)" varsayımıyla tutarlı.
- ExcellentEconomy'deki `coins` ("Altın") Vault dışı ayrı bir para birimi olarak kalır. Vault ayarındaki `money` değeri ölü bir ayardır, hata vermez.
- **Risk:** Biri `currencies/money.yml` oluşturursa ExcellentEconomy Vault'u daha yüksek öncelikle (High > Normal) devralır. Essentials bakiyeleri görünmez olur; taşıma gerekir. Ayrıca para biriminin komutu dosyanın `Command_Aliases` değeridir. 00_KURULUM'daki `money take` önerisi ancak bu takma ad `money` içerirse çalışır.

### `denge.yml → olum.komut` önerisi

- `komut: 'eco take %player% {miktar}'` **olduğu gibi kalsın**. Essentials `/eco take` doğru hedef. `%player%` ConditionalEvents'in oyuncu adı değişkeni.
- Belirsizliği kalıcı kaldırmak için iki seçenek var. Biri `ExcellentEconomy/config.yml → Integration.Vault.Enabled: false` yapmak. Daha az müdahaleci olanı, 00_KURULUM 2. adımını "money.yml oluşturmayın; `/vault-info` Essentials göstermeli" diye netleştirmek.
- Essentials `min-money: -10000`. Ceza bakiyenin %3'ü ve 30.000 ⛃ ile sınırlı olduğundan eksi bakiye oluşmaz.

---

## 5. Gün 2 için önerilen düzeltme sırası

1. **D1:** DeluxeMenus `config.yml` paketten çıkarılsın; yerine 2 kayıtlık bir yama ya da elle ekleme talimatı gelsin.
2. **J1-J5:** `generator.py` içindeki Jobs yaması büyük/küçük harf ve yapı olarak canlıya uydurulsun. farmer anahtarları olgunluk sonekiyle yazılsın.
3. **M1, M2:** `height{h=<40}` ve `healthpercent{p=<50%}`. Elit mob, skill, item ve randomspawn dosyaları ile `kadim_tezgah.yml` üreticiye taşınsın.
4. **C1:** Portal kilidi duman testiyle doğrulansın. Olmazsa Multiverse `enforce-access` ve `mv.access.*` izinleri kullanılsın.
5. **E1, M5:** `para_birimi_uret()` ve `mm_config_uret()` canlı dosyayı (`SUNUCU_PLUGINS`, varsayılan `sunucu/plugins`) okusun, sessiz atlamasın.
6. **ES1, U2, D2:** Essentials yaması mevcut anahtarları korusun. Satış çubuğundaki %9/%10 yuvarlaması ve oyuncu kafası (`head-%player_name%`) düzeltilsin.
