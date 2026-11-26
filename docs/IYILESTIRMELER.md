# İyileştirmeler — Paper 26.2 (build 129), ViaVersion, AuthMe, performans, X-ray, sadeleştirme, veritabanı

Tarih: 2026-11-25. Kapsam: `docs/DURUM_ANALIZI.md` S7, S8, S9 + performans, X-ray/dupe, sadeleştirme.
Canlı dosyalara dokunulmadı. Düzeltilmiş kopyalar `sunucu/plugins/_HardSurvival-Paket/duzeltmeler/` altında
(`sunucu/plugins/` karşılığı; sunucu kökündeki dosyalar `_sunucu_koku/` altında).
Doğrulama: `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket/duzeltmeler` → 13 dosya, 0 bulgu.

## 0. Kanıt kaynakları ve sınırlar

| Kaynak | Ne için kullanıldı |
|---|---|
| Paper kaynak kodu, commit `9240f58` (logdaki `26.2-129-ver/26.2@9240f58`), GitHub raw: `WorldConfiguration.java`, `GlobalConfiguration.java`, `SpigotWorldConfig.java`, `EngineMode.java`, `ChunkPacketBlockControllerAntiXray.java`, `PaperConfigurations.java` | Her Paper/Spigot anahtarının varlığı ve **varsayılan değeri**. Canlı `config/*.yml`, `spigot.yml`, `bukkit.yml` satır satır bu varsayılanlarla karşılaştırıldı: hepsi varsayılan değerde (sunucuda hiç ayar yapılmamış) |
| Jar'lar (`javap` ile bayt kodu): ViaVersion 5.12.2, AuthMe 6.0.1-b2770, packetevents 2.14.0, Orebfuscator 5.6.2, InteractiveChat 2026.1.1.0, NotBounties 1.22.37 | Uyarı kaynağı, eklenti adı, yükleme sırası, sürüm modülleri |
| Canlı config'ler (`sunucu/plugins/*`) ve Drive kopyasındaki `logs/latest.log` (20:10 açılışı) | Gerçekte açık olan özellikler, depolama türleri, ViaVersion uyarısının tam metni, AuthMe uyarısı |

Sınırlar: Oyun içi test ve ölçüm yok. Aşağıdaki "kazanç" ifadeleri beklentidir, ölçülmüş değil; uygulamadan önce ve sonra `/spark profiler` (30 dk, dolu saat) ile karşılaştırın.
AuthMe'nin canlı `config.yml`'i depoda yok (`sunucu/plugins/AuthMe/` kopyaya alınmamış); AuthMe maddesi jar varsayılanlarına ve loga dayanır.
Donanım (LagFixer `hardware_data.json`): Ryzen 5 3600, 6 çekirdek / 12 iş parçacığı, ~16 GB RAM, Windows.

## 1. ViaVersion — 1.20.5–1.21.4 protokol uyarısı (S8)

**Bulgu.** Açılış logu: `[ViaVersion] The Vanilla protocol of Minecraft 1.20.5-1.21.4 is easily exploitable. If you don't need to support these versions, consider adding them to block-versions ... "1.20.5-1.20.6", "1.21-1.21.1", "1.21.2-1.21.3", "1.21.4"`.
Jar doğrulaması (`ViaManagerImpl.exploitableVersionsWarning`): ViaVersion, desteklediği sürümler arasında 1.20.5–1.21.4 aralığında olup `block-versions`/`block-protocols` içinde olmayan her sürüm için bu uyarıyı üretir; engellenince uyarı kesilir. `block-versions` metin listesi (`getListSafe(String)`) olarak okunur, canlı değer `block-versions: []`.
Sunucu 26.2 (protokol 776) olduğu için bu eski istemciler yalnızca ViaVersion üzerinden girer.

**Yama dosyaları (iki seçenek)**
- Güvenli: `duzeltmeler/ViaVersion/config.YAMA-guvenli.yml` — `block-versions` içine ViaVersion'ın kendi önerdiği 4 grup yazıldı. 1.21.5+ ve 26.x istemciler etkilenmez; 1.20.5–1.21.4 istemciler "Kullandığınız Minecraft sürümü bu sunucuda desteklenmiyor." mesajıyla reddedilir (canlı `block-disconnect-msg`).
- Geniş uyumluluk: `duzeltmeler/ViaVersion/config.YAMA-genis.yml` — canlı değerle aynı (`block-versions: []`, yalnızca açıklama satırı eklendi); uyarı loga yazılmaya devam eder. Telafi: ViaVersion `packet-limiter` (`enabled: true`, 800/sn, kalıcı 200/sn) ve Paper `packet-limiter` (`all-packets` 500 paket/sn, KICK) zaten açık; bunları kapatmayın.

**Uygulama.** Seçilen dosyayı `plugins/ViaVersion/config.yml` üzerine kopyala → sunucuyu yeniden başlat (`viaversion reload` kullanma: ProtocolLib varken oyuncuları atar, bkz. config `reload-disconnect-msg`) → logda uyarı satırının kaybolduğunu doğrula (güvenli seçenek).
**Risk.** Güvenli: 1.20.5–1.21.4 kullanan oyuncular girişini kaybeder. Geniş: protokol istismarı riski (Via'nın kendi değerlendirmesi) sürer.
**Karar gerekiyor mu: Evet** — sunucunun desteklemek istediği istemci aralığı bilinmiyor. Öneri: duyuruda "1.21.5 ve üzeri" yazılıyorsa güvenli; "eski sürümler de gelsin" kararı varsa geniş.

## 2. AuthMe `protectInventory` ↔ PacketEvents (S7)

**Bulgu (jar: `PacketEventsService.setup/reload`, `ServerListener`).**
- AuthMe şu çağrıyla arar: `Bukkit.getPluginManager().isPluginEnabled("packetevents")` — **küçük harfli `packetevents`**. packetevents 2.14.0'ın `plugin.yml` adı da `packetevents` (`main: io.github.retrooper.packetevents.PacketEventsPlugin`); eşleşir. Ayrıca `PluginEnableEvent`/`PluginDisableEvent` ile adı `packetevents` olan eklentinin sonradan açılıp kapanmasını izler (açılırsa `setup()` yeniden çalışır; kapanırsa dinleyiciler kaldırılır).
- Yoksa log: `WARNING! The protectInventory feature requires PacketEvents! Disabling it...` (20:11:01 logunda var). Bu yalnızca özelliği o oturumda kaydetmez; AuthMe config'ini değiştirmez.
- Varsayılanlar (jar `RestrictionSettings`): `settings.restrictions.ProtectInventoryBeforeLogIn` = **true**, `settings.restrictions.DenyTabCompleteBeforeLogin` = false. `settings.enablePremium` = false (premium doğrulama zaten kapalı; çevrimdışı sunucu için doğru).
- Yükleme sırası: AuthMe `softdepend: [Vault, LuckPerms, Multiverse-Core, Essentials, EssentialsSpawn, packetevents]` → packetevents, AuthMe'den önce yüklenir. packetevents `softdepend: [ProtocolLib, ProtocolSupport, ViaVersion, ViaBackwards, ViaRewind, Geyser-Spigot]`, ViaVersion `loadbefore: [ProtocolLib]` → zincir ViaVersion → ProtocolLib → packetevents → AuthMe; döngü yok (UYUMLULUK §2 ile uyumlu).
- packetevents 2.14.0 `ServerVersion.V_26_2` ve `ClientVersion.V_26_2` sabitlerini içeriyor (sunucu sürümünü tanır). AuthMe `com.github.retrooper.packetevents.*` sınıflarını gömmez, eklentinin kendisini kullanır; jar'daki paket adı eşleşir.

**Yama dosyası: gerekmez.** AuthMe config'inde değişiklik yok; çözüm `packetevents-spigot-2.14.0.jar` dosyasını `plugins/` içine koymak. Config anahtarı elle denetlensin: `plugins/AuthMe/config.yml` → `settings.restrictions.ProtectInventoryBeforeLogIn: true`.
**Uygulama.** (1) `jars/packetevents-spigot-2.14.0.jar` → `plugins/`. (2) Yeniden başlat. (3) Logda `[AuthMe] WARNING! The protectInventory ...` satırı **olmamalı**; `[packetevents] Enabling` AuthMe'den önce gelmeli. (4) Oyunda giriş yapmamış hesapta envanter boş görünmeli, giriş sonrası dolu gelmeli.
**Risk.** Düşük. ProtocolLib ile aynı pakette çift dinleyici (UYUMLULUK §4: iki paket kütüphanesi birlikte çalışır, sıra önemlidir); packetevents'i ExcellentCrates/ExcellentEnchants/Citizens/UltimateShop/NotBounties/LagFixer de isteğe bağlı kullanır (özellikleri açılır, §5'e bakın). 26.2'de paket düzeyi çalışma doğrulanmadı.
**Karar gerekiyor mu: Hayır** (S7'yi kapatır; yalnızca jar eklenir).

## 3. Performans

### 3.1 LagFixer'ın zaten yaptıkları (çakışma denetimi)

| LagFixer ayarı (`plugins/LagFixer/modules/…`) | Etkisi | Bu belgedeki yamayla ilişki |
|---|---|---|
| `LagShield.dynamic_simulation_distance`: `enabled: true`, eşikler `20.1:5, 18:4, 15:3, 10:1` (dünyalar `world`, `world_nether`, `world_the_end`) | Eşik 20.1 azami TPS'nin (20) üstünde olduğu için config yorumundan çıkarım: bu üç dünyada simülasyon mesafesi sürekli ≤5 (jar'da doğrulanmadı). Üst sınır `simulation-distance` ayarıdır | `server.properties` `simulation-distance` yalnızca üst sınır/yedek (6). Çakışma yok; LagFixer 5'te tutar. `lobby`, `dungeon1/2` LagFixer listesinde yok → bu dünyalarda 6 geçerli |
| `LagShield.dynamic_view_distance`: kapalı | Görüş mesafesine karışmıyor | `view-distance` 8 yaması çakışmaz |
| `LagShield.dynamic_tick_speed`: açık (3/2/1/0) | `randomTickSpeed` gamerule'unu TPS'ye göre değiştirir | Yamalarda `random-tick` / büyüme anahtarına dokunulmadı |
| `LagShield.tps_threshold`: `entity_spawn: 19`, `tick_hopper: 18`, `redstone: 18`, `liquid_flow: 18`, `explosions: 18.5` | TPS bu değerlerin altında oluşumu/huniyi/kırmızı taşı/sıvıyı/patlamayı durdurur | Huni yamaları (`hopper-check`) yük azaltır, çakışmaz. **Dikkat:** `entity_spawn: 19` TPS 19'un altına düşer düşmez doğal mob oluşumunu durdurur (Hard Survival dengesi için sert; bkz. §8 aday A1) |
| `EntityLimiter`: `creatures: 15`/parça, `vehicles: 3`, `projectiles: 5`, `items: -1`; MythicMobs/ModelEngine hariç | Mob ve mermi sayısını parça başına sınırlar | `bukkit.yml` mob limitleri (monsters 70, animals 10) değiştirilmedi; `entity-per-chunk-save-limit` değiştirilmedi (mermi zaten 5) |
| `MobAiReducer`: `collides: false`, `silent: true`, hayvan/canavar/köylü/diğer YZ azaltma, `ignore_models: true` | Mob YZ ve çarpışma maliyetini düşürür | `max-entity-collisions`, `armor-stands.tick`, `update-pathfinding-on-block-update` değiştirilmedi (kazanç az, mob davranışı riski). `entity-activation-range` yalnız hayvan/su için hafif düşürüldü |
| `RedstoneLimiter`: 1100 kırmızı taş / 50 piston itme, parça başına saniyede | Kırmızı taşı sınırlar | `misc.redstone-implementation` `VANILLA` bırakıldı (Alternate Current olay desenini değiştirir; LagFixer sayacıyla etkileşimi doğrulanamadı) |
| `ExplosionOptimizer.anti_chain` (TNT/kristal zinciri engeli) | Patlama zincirlerini keser | Paper `optimize-explosions` farklı bir katman (hesaplama önbelleği); birlikte kullanılabilir |
| `WorldCleaner`: her 240 sn yerdeki eşya (10 sn'den eski) ve belirli mob temizliği (`world*`) | Eşya/mob sayısını sınırlar | `item-despawn-rate` (6000) değiştirilmedi; eşya birleştirme (aşağıda) temizlenecek eşya sayısını azaltır |
| `AFKOptimizer.hide_entities` (3 dk AFK) | AFK oyuncuya varlık göndermeyi keser | Takip menzili yaması ile aynı yönde, çakışmaz |

### 3.2 Değişiklikler (eski → yeni → gerekçe → risk)

Canlı değerlerin tamamı Paper/Spigot kod varsayılanıdır (`SpigotWorldConfig`, `WorldConfiguration`). Yeni dosya: `duzeltmeler/_sunucu_koku/<dosya>`.

| Dosya · anahtar | Eski | Yeni | Gerekçe | Risk |
|---|---|---|---|---|
| `server.properties` · `view-distance` | 10 | **8** | Gönderilen parça sayısı 21² → 17² (yaklaşık %34 azalır); Paper logda 3 parça işçisi + 1 G/Ç iş parçacığı kullanıyor | Uzak manzara kısalır; oyuncu kendi ayarını daha da düşük tutabilir |
| `server.properties` · `simulation-distance` | 10 | **6** | LagFixer 5'e iner; LagFixer çalışmazsa/dünya listesinde yoksa (`lobby`, `dungeon1/2`) 10 yerine 6 geçerli olur | Çiftlikler 6 parça (96 blok) dışında çalışmaz; LagFixer zaten 5 uyguluyor, ana dünyalarda fark yok |
| `bukkit.yml` · `spawn-limits.ambient` | 15 | **5** | Yarasa üst sınırı; oyunu etkilemeyen mob. `WorldCleaner` zaten `BAT` siler | Mağarada daha az yarasa |
| `bukkit.yml` · `spawn-limits.water-ambient` | 20 | **10** | Balık sürüsü üst sınırı | Okyanusta daha az süs balığı; EvenMoreFish olta balığı etkilenmez |
| `spigot.yml` · `entity-activation-range.animals` | 32 | **24** | Uzak hayvanlar tik almaz | Uzak hayvan çiftliği (>24 blok) hareket etmez |
| `spigot.yml` · `entity-activation-range.water` | 16 | **8** | Su mobu tiki | Uzak balık/kalamar donar |
| `spigot.yml` · `entity-tracking-range.players` | 128 | **96** | Oyuncuya gönderilen oyuncu paketi azalır | 96 bloktan uzaktaki oyuncu görünmez |
| `spigot.yml` · `entity-tracking-range.animals` / `monsters` / `misc` | 96 / 96 / 96 | **64 / 64 / 64** | Takip paket yükü ve istemci mob sayısı azalır (en büyük ağ kazancı) | 64 bloktan uzak mob/yerdeki eşya görünmez; `display` (hologram) 128'de bırakıldı |
| `spigot.yml` · `merge-radius.item` | 0.5 | **2.5** | Yerdeki eşya varlığı sayısı düşer (klasik Spigot değeri) | Birleştirme yarıçapı büyür; duvar arkası birleşmeyi aşağıdaki Paper ayarı önler |
| `spigot.yml` · `merge-radius.exp` | -1.0 (vanilla) | **3.0** | XP küreleri birleşir; XP çiftliği kasması azalır | XP çok büyük tek küre olur (`experience-merge-max-value: -1` sınırsız) |
| `spigot.yml` · `ticks-per.hopper-check` | 1 | **4** | Boşta huni her tikte envanter/eşya aramaz | Üstündeki eşyayı ≤3 tik geç alır; `hopper-transfer: 8` (ayıklayıcı zamanlaması) dokunulmadı |
| `config/paper-world-defaults.yml` · `environment.optimize-explosions` | false | **true** | Patlama hesabı önbellekli (LagFixer `anti_chain` ile birlikte kullanılabilir) | Nadir: hasar/yıkım farklılıkları |
| `config/paper-world-defaults.yml` · `fixes.fix-items-merging-through-walls` | false | **true** | Büyütülen birleştirme yarıçapının duvar arkasındaki eşyaları karıştırmasını önler | Küçük CPU bedeli |
| `config/paper-world-defaults.yml` · `tick-rates.grass-spread` | 1 | **4** | Çim yayılma tiki | Çim 4 kat yavaş yayılır |
| `config/paper-world-defaults.yml` · `chunks.prevent-moving-into-unloaded-chunks` | false | **true** | Yüklenmemiş parçaya girişi engeller (§4 sertleştirme) | Parça yüklemesi yavaşsa elytra/hızlı yolda geri çekilme (rubber-band); sorun olursa geri alın |
| `config/paper-global.yml` | — | **değişiklik yok** | `unsupported-settings` güvenli, `chunk-loading-*`/`player-auto-save` varsayılan ve ev bilgisayarı için uygun, `spark.enabled` zaten açık | — |

Bilerek **değiştirilmeyenler:** `bukkit.yml` `monsters: 70`/`animals: 10` ve `ticks-per.*` (mob oluşum dengesi); `spigot.yml` `entity-activation-range.monsters/raiders/villagers/flying-monsters` (grind/akın/ticaret salonu), `mob-spawn-range`, `hopper-transfer`, `item-despawn-rate`; Paper `entities.spawning.per-player-mob-spawns` (true kalsın), `redstone-implementation`, `hopper.disable-move-event` (UltimateClaims/WorldGuard huni korumaları dinliyor olabilir), `armor-stands.tick` (hologram/ModelEngine), `tick-rates.mob-spawner` ve `behavior.villager.validatenearbypoi`, `entity-per-chunk-save-limit`, `item-obfuscation`, `pause-when-empty-seconds` (-1 kalmalı: UltimateClaims bakımı ve zamanlayıcılar boş sunucuda da işlemeli).

**Uygulama.** Sunucuyu durdur → her dosyayı aynı göreli yola kopyala (`_sunucu_koku/server.properties` → sunucu kökü, `_sunucu_koku/config/paper-world-defaults.yml` → `config/`) → başlat → `/spark tps`, `/spark health` ile karşılaştır. Kopyalar tüm dosyayı içerir; satır sonları (CRLF/LF) korundu.
**Karar gerekiyor mu: Hayır** (hepsi geri alınabilir). Mob limitleri ve aktivasyon aralıkları için "hiç dokunma" tercihi varsa `spigot.yml`/`bukkit.yml` yamalarını atlayın; ağ/bellek kazancının çoğu `view-distance` + takip menzillerinden gelir.

### 3.3 Java başlatma (dosya yaması yok, çok önemli)
Drive kopyasındaki `start.bat`: `-Xms2G -Xmx2G` (özel JVM bayrağı yok). 16 GB RAM'li makinede, 85 eklenti ve 100 oyuncu kapasitesi için 2 GB yığın çok düşük; çöp toplama duraklamaları TPS'yi yer. Öneri: `-Xms6G -Xmx6G` ve Aikar G1 bayrakları (`-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=200 …`). `start.bat` depoda yok ve bu görev dışında; SORUNLAR adayı A2. Karar: kullanıcı.

## 4. X-ray ve dupe

### 4.1 Orebfuscator ↔ Paper anti-xray
**Bulgu.** Orebfuscator 5.6.2 jar'ında NMS modülleri `v1_16_R3 … v1_21_R7` ve **yalnızca `v26_1`** (26.x için); `docs/UYUMLULUK.md`: Yüksek risk, "Çekirdek işlevi chunk paketi/NMS". 26.2'de açılış/çalışma doğrulanmadı (test turu H). Canlı `Orebfuscator/config.yml` `world`, `world_nether`, `world_the_end` için hem `obfuscation` hem `proximity` (24 blok; sandık, fırın, spawner, elmas/zümrüt) açık; `lobby`, `dungeon1/2` kapsam dışı. `ProtocolLib`'e **zorunlu** bağımlı (`depend`).
Paper'ın yerleşik anti-xray'i (`anticheat.anti-xray`) canlıda `enabled: false`, `engine-mode: 1`.
Kaynak doğrulaması (`ChunkPacketBlockControllerAntiXray`): mod 1 (`HIDE`) gizli blokları hava ile temas etmiyorsa boyuta özel taşla değiştirir (overworld taş/deepslate, **nether netherrack, end end_stone**); `replacement-blocks` yalnızca mod 2/3'te kullanılır. Bu yüzden mod 1 tek dosyayla üç boyutta doğru çalışır (mod 2/3 Nether için dünya başına geçersiz kılma ister; `paper-world.yml` yolu 26.2'de dünya klasörü düzeniyle doğrulanamadı → mod 1 seçildi). `max-block-height` mutlak Y'ye göre `>>4<<4`.

**İKİSİNİ BİRLİKTE AÇMAYIN.** Orebfuscator ve Paper anti-xray aynı parça paketini değiştirir: çift CPU, görsel bozulma (yanlış blok) ve hata riski. Hangisi çalışacaksa diğeri kapalı kalmalı.

**Yama dosyası:** `duzeltmeler/_sunucu_koku/config/paper-world-defaults.ANTIXRAY.yml` (§3'teki performans yamasının üstüne) — `anti-xray.enabled: true`, `engine-mode: 1` (değişmedi), `max-block-height: 64 → 128` (Nether 0–128; Netherit Çağı hedefi ancient debris her yükseklikte), `hidden-blocks`'a `ancient_debris`, `nether_gold_ore`, `nether_quartz_ore` eklendi (26.2 blok listesinde mevcut). `use-permission: false` (herkese uygulanır). `paper-world-defaults.yml` (anti-xray kapalı sürüm) ile **aynı hedef dosya**: birini seçin.
**Uygulama (Paper anti-xray'e geçiş).** (1) `plugins/` içinden `orebfuscator-bukkit-5.6.2.jar` dosyasını çıkar (ProtocolLib'i **bırak**, bkz. §5: InteractiveChat'e gerekli). (2) `ANTIXRAY.yml` dosyasını `config/paper-world-defaults.yml` olarak kopyala. (3) Yeniden başlat; yeni/yüklenen parçalar anında korunur. (4) Doğrula: yer altında gizli maden dokusu paketiyle ana cevher görünmemeli; mağara duvarındaki açık cevher görünür kalır (normal).
**Orebfuscator kalacaksa:** `paper-world-defaults.yml` (anti-xray `false`) yamasını kullanın; Orebfuscator önce tek başına test edilsin (açılışta NMS hatası → eklenti kapanır, bu durumda yukarıdaki geçiş yapılır).
**Kayıp:** Paper anti-xray'de `proximity` yok (sandık/fırın/spawner yakınlık gizleme); yalnızca hava ile temas etmeyen gizli bloklar gizlenir. Hard Survival'ın "yer altı baz gizliliği" için bu fark önemliyse Orebfuscator 26.2 testinden geçerse tercih edilir.
**Risk.** Orta-düşük: mod 1'in CPU maliyeti mod 2/3'ten düşüktür (ölçülmedi); `lobby`/`dungeon` dünyaları da varsayılanı alır (sorun değil, orada cevher yok). **Karar gerekiyor mu: Evet** (Orebfuscator mı Paper mı).

### 4.2 Dupe ile ilgili ayarlar (canlı → Paper `9240f58` varsayılanı)

| Ayar | Canlı | Güvenli mi |
|---|---|---|
| `paper-global` `unsupported-settings.allow-piston-duplication` | false | Evet (TNT/halı/ray kopyalamayı kapalı tutar) |
| `…allow-headless-pistons` | false | Evet |
| `…allow-permanent-block-break-exploits` | false | Evet |
| `…allow-unsafe-end-portal-teleportation` | false | Evet (kum kopyalama) |
| `…skip-tripwire-hook-placement-validation` | false | Evet (tripwire kopyalama kapalı) |
| `…perform-username-validation` | true | Evet; çevrimdışı sunucuda önemli |
| `…skip-vanilla-damage-tick-when-shield-blocked` / `update-equipment-on-player-actions` | false / true | Varsayılan |
| `…oversized-item-component-sanitizer.dont-sanitize` | `[]` | Evet (boş = tümü temizlenir) |
| `paper-world-defaults` `unsupported-settings.fix-invulnerable-end-crystal-exploit` | true | Evet |
| `entities.spawning.duplicate-uuid.mode` | `SAFE_REGEN` | Evet (logda yarasa çift UUID uyarısı var, otomatik çözülüyor) |
| `entities.spawning.filter-bad-tile-entity-nbt-from-falling-blocks` | true | Evet |
| `fixes.split-overstacked-loot` | true | Evet |
| `fixes.disable-unloaded-chunk-enderpearl-exploit` | false | Bu derlemede varsayılan; dokunulmadı (stasis çiftliği meşru; sorun yok) |
| `fixes.prevent-tnt-from-moving-in-water`, `tnt-entity-height-nerf`, `falling-block-height-nerf` | false/kapalı | Dupe değil, TNT topu ayarı; açmak oyuncu araçlarını kısıtlar, önerilmez |
| `chunks.prevent-moving-into-unloaded-chunks` | false | **Yamada true** (§3.2) |
| `chunks.flush-regions-on-save` | false | Varsayılan. Windows ev sunucusunda çökme/kapanmada geri alma (rollback) kopyalaması için `true` düşünülebilir; her kayıtta disk yazma bedeli (opsiyonel, yamaya konmadı) |

Sonuç: dupe ayarlarının hepsi güvenli değerde; ek değişiklik yalnızca `prevent-moving-into-unloaded-chunks`.

## 5. Sadeleştirme önerileri (kaldırma kararı kullanıcıda)

| Aday | Bulgu (kanıt) | Öneri |
|---|---|---|
| Skript 2.17.1 + SkBee 3.26.0 | `Skript/scripts/` içinde yalnızca `sohbetsil (1).sk` etkin (`-examples` kapalı); SkBee'ye yalnızca Skript bağlı; UYUMLULUK: Skript "Orta" (gömülü sürüm bilgisi 26.1.2'de bitiyor, SkBee ve tüm betikler buna bağlı). Betik: genel/kişisel sohbet temizleme + muafiyet izinleri; LPC `/lpc clear` yalnızca genel temizler | Betiğe değer veriliyorsa kalsın; yoksa Skript+SkBee kaldırılır (2 eklenti, yansıma riski azalır). **Karar: kullanıcı** |
| ProtocolLib | **Kalmalı.** Hard bağımlı: Orebfuscator. Ama InteractiveChat 2026.1.1.0 jar'ı `ProtocolLib` yoksa başlatma hatası veriyor ("No protocol provider ... install ProtocolLib, or the PacketEvents addon"; addon jar'ı yok). AuraSkills, ConditionalEvents, ForcePack, ExcellentCrates (hologram: packetevents **veya** ProtocolLib) isteğe bağlı. BetterRTP `ProtocolLibSound: false`, PlayerAuctions `use-modded-serialization: false` (kullanılmıyor) | Orebfuscator kalksa da ProtocolLib kalır. InteractiveChat bırakılırsa ProtocolLib da bırakılabilir |
| packetevents | AuthMe (S7), ExcellentCrates/Enchants, Citizens, UltimateShop, NotBounties, AuraSkills, LagFixer (isteğe bağlı) | Eklensin (§2); ProtocolLib ile birlikte tutulur |
| Sohbet biçimi | Canlıda: LPC (`chat-format`, biçimi belirler), InteractiveChat (`chat-placeholders: false`, hover/eşya gösterimi), ChatColor2 (`event-priority: LOWEST`, depolama `yaml`, oyuncu renk seçimi), ChatEmojis (126 satır), EternalTags (75 etiket, `DeluxeMenus/coinshop/tags.yml` menüsüne bağlı). EssentialsChat jar'ı yok → Essentials sohbet biçimi çakışması yok | Çakışma kanıtı yok; hepsi menü/izinle bağlı, kaldırma önerilmez. Biçimi yalnızca LPC belirliyor, bu doğru; sıra sorunu görülürse ChatColor2 önceliğine bakın |
| WorldGuardExtraFlags | Canlı `WorldGuard/worlds/*/regions.yml`'de 30 farklı bayrak var (pvp, game-mode, blocked-cmds, deny-spawn, time-lock, furniture-build …); aranan 11 örnek ad WGExtraFlags jar'ında yok (WorldGuard `Flags`'ına veya FurnitureLib'e ait), WGExtraFlags'in kendi bayrakları (fly, glide, give-effects, keep-inventory vb.) hiçbir bölgede yok; ProtocolLib dinleyicisi (`RemoveEffectPacketListener`) taşır; UYUMLULUK: Orta, 2024 derlemesi | Kullanılmıyor görünüyor: aday kaldırma (WorldGuard zinciri 3 jar'dan 2'ye iner). Kullanıcı bayrak planı varsa kalsın |
| WorldGuardEvents | `ConditionalEvents/events/more_events.yml` `wgevents_region_enter` kullanıyor | Kalmalı |
| FurnitureLib + DiceFurniture | `DeluxeMenus/gui_menus/furniture/furniture.yml` (`furniture give …`), WG `furniture-build` bayrağı, `Essentials/warps/furniture.yml` | Kullanılıyor, kalmalı (UYUMLULUK: Orta; ProtocolLib kullanır) |
| SkinsRestorer | Sunucu çevrimdışı (`online-mode=false`): çevrimdışı oyuncuların skin'i için gerekli | Kalmalı |
| Ekonomi | Vault'u Essentials sağlıyor (S2, karar: olduğu gibi bırak); ExcellentEconomy yalnız Akçe/Ruh/Parça para birimleri | Çakışma yok, dokunma |
| Hologram | FancyHolograms etkin (`holograms.yml` var), AT-PinataParty yerleşik armor stand, AuraSkills FancyHolograms `enabled: false`; ExcellentCrates hologram (packetevents/ProtocolLib) | Gerçek çakışma yok |
| Görev | Quests (battlepass menüleri `quests:quests start bp…`) ve ODailyQuests (günlük görev) ikisi de menüden kullanılıyor | Biri kaldırılmamalı (ödül envanteri S24 ikisini kapsıyor) |
| Metrik klasörleri `bStats`, `pStats`, `faststats`, `FancyAnalytics` | Telemetri; LagFixer `main.errors_reporter: true` hata ve spark profilini geliştiriciye yollar | Gizlilik tercihine göre kapatılabilir (§8 A4) |

## 6. Varsayılan veritabanı şifreleri (S9)

Şifre değerleri yazılmadı; yalnızca dosya yolu ve anahtar adı. "Varsayılan/örnek" = değer `root`/`password` türünden yaygın örnek değer (betikle sınıflandırıldı).

**Sonuç: etkin MySQL/MariaDB/PostgreSQL kullanan eklenti yok.** Tamamı yerel dosya (SQLite/H2/YAML/flat); uzak veritabanı yalnızca kapalı bloklarda duruyor.

| Eklenti | Etkin depolama (anahtar) | Şifre anahtarı (dosya) | Durum |
|---|---|---|---|
| AuthMe | SQLite (`DataSource.backend` varsayılan SQLITE; log "SQLite Setup finished") | `DataSource.mySQLPassword` (`plugins/AuthMe/config.yml`, depoda yok) | MySQL yok; config dosyası denetlenemedi |
| LuckPerms | H2 (`storage-method: h2`) | `data.password`, `redis/nats/rabbitmq.password` (`LuckPerms/config.yml`) | MySQL yok; RabbitMQ blok `guest` kullanıcı (kapalı) |
| ExcellentEconomy, ExcellentCrates, nightcore | `Database.Type: SQLITE` | `Database.MySQL.Password` (`ExcellentEconomy/engine.yml`, `ExcellentCrates/engine.yml`: varsayılan/örnek; `nightcore/engine.yml`: boş) | MySQL yok |
| Jobs | `storage.method: sqlite` | `mysql.password` (`Jobs/generalConfig.yml`, boş) | MySQL yok |
| UltimateClaims | `Connection Settings.Type: H2` | `Connection Settings.Password` (`UltimateClaims/database.yml`, varsayılan/örnek) | MySQL yok |
| UltimateTimber | H2 (`database.yml` `Type: H2`; log `jdbc:h2:file`) | `Connection Settings.Password` (`UltimateTimber/database.yml`, boş) | MySQL yok |
| VotingPlugin | `DataStorage: SQLITE` (`DbType: MYSQL` yalnızca MySQL seçilirse okunur) | `Database.Password` (`VotingPlugin/Config.yml`, boş); `BungeeSettings.yml` (3 anahtar, boş) | MySQL yok |
| PlayerAuctions | SQLite (`database.mysql.enabled: false`) | `database.mysql.password` (`PlayerAuctions/config.yml`, varsayılan/örnek) | MySQL yok |
| ODailyQuests | `storage_mode: SQLite` | `database.password` (`ODailyQuests/config.yml`, varsayılan/örnek) | MySQL yok |
| Quests | `storage.provider: "yaml"` | `storage.database-settings.network.password` (`Quests/config.yml`, boş) | MySQL yok |
| BackpackPlus | `Database.type: SQLite` | `Database.password` (`BackpackPlus/config.yml`, boş) | MySQL yok |
| InteractiveChat | `StorageType: SQLITE` | `MYSQL.Password` (`InteractiveChat/storage.yml`, varsayılan/örnek) | MySQL yok |
| InteractionVisualizer | `Database.Type: SQLITE` | `Database.MYSQL.Password` (`InteractionVisualizer/config.yml`, varsayılan/örnek) | MySQL yok |
| EvenMoreFish | `database.enabled: false` (düz dosya) | `database.password` (`EvenMoreFish/config.yml`, varsayılan/örnek) | MySQL yok |
| AuraSkills | `sql.enabled: false` (dosya) | `sql.password` (`AuraSkills/config.yml`, varsayılan/örnek) | MySQL yok |
| UltimateShop | `database.enabled: false` | `database.properties.password` (`UltimateShop/config.yml`, varsayılan/örnek) | MySQL yok |
| UltraCosmetics | `MySQL.Enabled: false` | `MySQL.password` (`UltraCosmetics/config.yml`, varsayılan/örnek) | MySQL yok |
| ItemJoin | `Database.MySQL: false` | `Database.pass` (`ItemJoin/config.yml`, varsayılan/örnek) | MySQL yok |
| TAB | `mysql.enabled: false` | `mysql.password` (`TAB/config.yml`, varsayılan/örnek) | MySQL yok |
| ChatColor2 | `type: yaml` | `database.password` (`ChatColor2/config.yml`, varsayılan/örnek) | MySQL yok |
| EternalTags | SQLite/dosya (`mysql-settings.enabled: false`, `save-tagdata-sql: false`) | `mysql-settings` blok | MySQL yok |
| Topper | `storage-type: flat` | — | MySQL yok |
| RocketPlaceholders | `mysql.enabled: false` | `mysql.password` (boş) | MySQL yok |
| WorldGuard | `blacklist.logging.database.enable: false` | `blacklist.logging.database.pass` (`WorldGuard/config.yml`, boş) | MySQL yok |
| NotBounties | Yerel veri (`settings/databases.yml` yalnızca isteğe bağlı bağlantılar) | `example-sql.password` (`NotBounties/settings/databases.yml`, varsayılan/örnek) | `example-sql` bir **örnek** girdi (`localhost:3306/db`); eklenti bunu gerçek bağlantı olarak yüklerse başarısız bağlantı denemesi olur: doğrulanmadı. Girdiyi silin/yorumlayın |

**Uyarı:** Uzak veritabanına geçilirse (özellikle birden fazla sunucu) yukarıdaki "varsayılan/örnek" şifreler **değiştirilmeli**; MySQL'i yalnızca `127.0.0.1`'e bağlayın. Ayrıca depodaki `sunucu/server.properties` içindeki `management-server-secret` düz metin olarak git'te duruyor (bkz. §8 A3).
**Karar gerekiyor mu: Hayır** (şu an etkin risk yok).

## 7. Önerilen uygulama sırası
1. (Karar) ViaVersion seçeneği → `config.YAMA-guvenli.yml` veya `-genis.yml`.
2. `packetevents-spigot-2.14.0.jar` ekle (S7).
3. Performans yamaları (`_sunucu_koku/*`), ardından başlat ve `/spark` ile ölç.
4. (Karar) X-ray: Orebfuscator kalsın mı? Paper'a geçilecekse `ANTIXRAY.yml` + Orebfuscator jar'ı çıkar.
5. (Karar) §5 sadeleştirme adayları.
6. Java yığın boyutu (`start.bat`).

## 8. SORUNLAR adayları (S numarası verilmedi)

- **A1 (Orta).** LagFixer `LagShield.tps_threshold.entity_spawn: 19`: TPS 19'un altına her düşüşte (ör. ev bilgisayarı, JVM duraklaması) doğal mob oluşumu durur; Hard Survival'da canavar akışı ve ödül/ruh gelir dengesi etkilenir. Öneri: 17 civarı (`plugins/LagFixer/modules/LagShield.yml`). Ayrıca `WorldCleaner` her 240 sn yerdeki eşyayı (10 sn'den eskiyi) siler: ölüm eşyaları mezar (AxGraves) dışında kaybolabilir. Karar: kullanıcı.
- **A2 (Yüksek).** Drive kopyasındaki `start.bat`: `-Xms2G -Xmx2G`, optimize bayrak yok; makinede ~16 GB RAM var (`LagFixer/hardware_data.json`). 85 eklenti için yetersiz. `start.bat` depoda değil.
- **A3 (Orta).** `sunucu/server.properties` `management-server-secret` değeri git'te düz metin (yönetim sunucusu `management-server-enabled=false`, ama değer yayınlanmış sayılmalı). Yönetim sunucusunu açmadan önce yenileyin. `duzeltmeler/_sunucu_koku/server.properties` canlı dosyanın tam kopyası olduğu için aynı satırı içerir; yamayı uygulamadan önce satırı kendi değerinizle koruyun.
- **A4 (Düşük).** LagFixer `main.errors_reporter: true` hata ve spark profilini geliştiriciye gönderir; `Updater`/bStats/`FancyAnalytics` telemetri açık. Gizlilik tercihine göre kapatılabilir.
- **A5 (Düşük).** `spigot.yml` `restart-on-crash: true`, `restart-script: ./start.sh` Windows sunucuda (`start.bat`) işlemez; çökmede otomatik yeniden başlatma olmaz. `start.bat`'ı döngülü yapmak (veya bu ayarı kapatmak) gerekir.
- **A6 (Düşük).** Oyuncuya görünen İngilizce metinler: `paper-global.yml` `messages.no-permission`, `messages.kick.connection-throttle`; `spigot.yml` `messages.*` (`unknown-command`, `server-full`, `whitelist`, `restart`, `outdated-client`).
- **A7 (Düşük).** `NotBounties/settings/databases.yml` `example-sql` örnek girdisi etkin bağlantı olarak yüklenip yüklenmediği doğrulanmadı (§6).
- **A8 (Düşük).** Orebfuscator yalnızca `world`, `world_nether`, `world_the_end` dünyalarını kapsıyor; Paper anti-xray'e geçilirse varsayılan tüm dünyalara (`lobby`, `dungeon1/2` dahil) uygulanır (zararsız, bilgi).
