# Açık sorunlar 1: S61, S63, A1, A4–A7, S23

Tarih: 2026-11-26. Canlı dosyalara, `kaynak/`, paket `plugins/` klasörüne ve eklenti dil/menü dosyalarına dokunulmadı.
Düzeltmeler `sunucu/plugins/_HardSurvival-Paket/duzeltmeler/` altında (`_sunucu_koku/` = sunucu kökü). Her dosya canlı dosyanın tam kopyasıdır; yalnızca aşağıda yazılan satırlar değişti.
Doğrulama: `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket/duzeltmeler` → 0 bulgu.
Kanıt: jar bayt kodu (`javap`, `scratchpad/jars/`), Paper kaynağı (commit `9240f58`, `RestartCommand`, `WatchdogThread`, `SpigotConfig`), canlı config'ler. Oyun içi test yok; Windows'ta çalıştırılmadı.

## Özet tablo

| Madde | Ne yapıldı | Dosya | Kanıt | Risk |
|---|---|---|---|---|
| S61 / A2 | **Yeni dosya** (depoda `start.bat` yoktu): Aikar G1 bayrakları, `-Xms8G -Xmx8G`, yeniden başlatma döngüsü | `duzeltmeler/_sunucu_koku/start.bat` | Bayrak seti **Java 25.0.5.1 üzerinde** çalıştırıldı (`java <bayraklar> -version`): hata ve uyarı yok. Java 25'te tanınmayan: `UseBiasedLocking`, `UseParNewGC`, `UseConcMarkSweepGC`, `AggressiveOpts` (denendi: "Unrecognized VM option"); `-Xloggc`, `PrintGCDetails` eski ve uyarı veriyor. Bunlar dosyada yok | Batch dosyası Windows'ta denenmedi. Jar adı bilinmiyor (`paper.jar` veya `paper-*.jar` aranır). 8 GB, 16 GB makine için orta yol (`LagFixer/hardware_data.json`: 17 101 787 136 bayt = 15,9 GiB) |
| S63 / A1 | LagShield `entity_spawn` 19 → **15** | `duzeltmeler/LagFixer/modules/LagShield.yml` | Anahtar `LagShield.values.tps_threshold.entity_spawn` (jar `LagShieldModule.loadConfig`: `getDouble("tps_threshold.entity_spawn")`). Koşul `tps < eşik` (`dcmpg`), yani `-1` hiç engellemez. `onSpawn(CreatureSpawnEvent)` **doğum nedenine bakmadan** iptal ediyor (yalnızca `getEntity().getWorld()` ve `canContinue`): doğal doğum, spawner, yumurta, MythicMobs elit/boss, akın, üreme. Canlı dosya jar varsayılanıyla aynı (19) | TPS 15 altında (gerçek çöküş) doğum yine durur. 15–19 arası doğum sürer, sunucu daha çok yük alır; sorun olursa 17'ye çıkarın. Yalnızca `world`, `world_nether`, `world_the_end` etkilenir |
| A4 | `errors_reporter` kapatıldı | `duzeltmeler/LagFixer/config.yml` | `main.errors_reporter` (jar `ErrorsManager`). Açıkken `bukkit` sürümü, `uuid`, varlık sayıları, CPU/RAM, `tps`, `mspt` ve hata/spark bağlantısı geliştiriciye gidiyor | LagFixer hataları geliştiriciye otomatik gitmez. `updater: true` ve `bStats: true` bilerek dokunulmadı (karar sizin). Dosyada `prefix: '&8[&e&8] '` canlıda bozuk (jar varsayılanı `&e&l⚡`), dokunulmadı |
| A5 | `restart-script: ./start.sh` → `start.bat` | `duzeltmeler/_sunucu_koku/spigot.yml` (önceki ajanın tüm değişiklikleri korundu: diff'te yalnızca bilinen 6 performans satırı + bu görevin satırları) | Paper `RestartCommand.addShutdownHook`: script `new File(...).isFile()` ise Windows'ta `cmd /c start <script>` çalıştırır, yoksa "does not exist! Stopping server." der. `./start.sh` yoktu, yani çökmede/`/restart`'ta yeniden başlama olmuyordu. `WatchdogThread` çökmede aynı kancayı `restart-on-crash` açıksa kurar | `./` öneki yazılmadı: cmd `./x.bat` ifadesini `.` + `/x.bat` diye ayrıştırır. Yol boşluk içeremez (Paper `split(" ")` yapar). **Çift başlatma önlemi:** döngülü `start.bat`, Spigot'un açtığı ikinci kopyayı `HS_DONGU` ortam değişkeniyle tanır ve yalnızca `yeniden_baslat.bayrak` bırakıp kapanır; döngü bayrağı görünce yeniden başlatır |
| A6 | İngilizce oyuncu mesajları Türkçeye çevrildi | `duzeltmeler/_sunucu_koku/config/paper-global.yml`, `.../spigot.yml` | `GlobalConfiguration.Messages` ve `SpigotConfig.messages` anahtarları (Paper `9240f58`). Biçim: paper-global MiniMessage (`<#FF5C5C>`), spigot.yml eski `&` kodu (Spigot onaylı hex'i desteklemez: `&c`, `&6`, `&e`). Palet: cümle beyaz, durum simgesi kendi renginde (`✘ #FF5C5C`, `⌛ #FFD84D`, `⚠ &6`), yapı grisi parantez | `authentication-servers-down`, `flying-player`, `flying-vehicle` ve paket sınırlayıcı `kick-message` `<lang:…>` anahtarı: istemci kendi dilinde gösterir, çevrilmedi. `{0}` yer tutucuları korundu. Kesme işareti kullanılmadı (MessageFormat riski) |
| A7 | `example-sql` kaldırıldı (yorumlandı) | `duzeltmeler/NotBounties/settings/databases.yml` | **Doğrulandı: gerçek bağlantı kurar.** `Databases.loadConfiguration` → `DataManager.loadDatabaseConfig`: `auto-connect-interval` dışındaki **her** üst anahtar için `loadNewDatabaseConfig` (SQL → `new MySQL`) → `AsyncDatabaseWrapper.reloadConfig` → `tryDatabaseConnections` → `connect`. "enabled" anahtarı ya da `example` süzgeci yok. Yani localhost:3306 `db` / `username` / `pass` ile her açılışta bağlantı denemesi yapılıyordu. Yama sonrası `getModifiableSections()` = `[""]` olduğu için `ResourceConfiguration` jar varsayılanlarındaki eksik anahtarları geri eklemez (`key.startsWith("")` her zaman doğru) | Düşük. Yerelde MySQL yoksa eski hâl yalnızca başarısız bağlantı uyarısıydı; veri yerel dosyada kalıyordu. Çok sunuculu kullanıma geçilirse bloğu açın ve **şifreyi değiştirin** |
| S23 (a) %9/%10 | **Zaten düzeltilmiş**, ek iş yok | (`kaynak/generator.py` satır 504, paket `plugins/UltimateShop/sell_sticks/A.yml`) | `int((1-0.9)*100)` = 9, `int(round(...))` = 10 (çalıştırıldı). Üretici Gün 6'da `int(round(...))` kullanıyor (commit `8a491b3`); paket A.yml'de "%10" ve `multiplier: 0.9` tutarlı; depoda "%9" geçen dosya yok | Canlı `UltimateShop/sell_sticks/A.yml` lore'unda yüzde yazmıyor (`multiplier: 1.2`), paket yama ile gelirse "%10" görünür. AxSellwands'ta lore `%multiplier%x` yazar (0,8x / 1,0x), yuvarlama sorunu yok. Ekonomi değerine (`denge.yml → sellstick_carpani`) dokunulmadı. Canlı `B.yml` (×1,3) ve `C.yml` (×1,5) para basar: S55 açık |
| S23 (b) kafa | Belgelendi, **menü değişikliği gerekmiyor** | bkz. aşağıdaki bölüm | DeluxeMenus 1.14.1 jar: `HeadType`, `NamedHeadHook`, `MenuItem.getItemStack`, `SkullUtils` | Bkz. aşağıdaki bölüm |

## S61 / A2: start.bat ayrıntıları

- **Yeni dosya.** Eski `start.bat` (`-Xms2G -Xmx2G`) yalnızca Drive kopyasında vardı, depoda yok. Bu dosya sunucu köküne kopyalanır (`paper.jar` ile aynı klasör).
- **Bellek.** `-Xms8G -Xmx8G` (`set "RAM=8G"`). Gerekçe: toplam 15,9 GiB; Windows 11 boşta ~3–4 GB, JVM'in yığın dışı belleği (Metaspace, Netty, FAWE, NMS) ~1–2 GB. 8 GB yığın, Windows ve diğer uygulamalara ~6 GB bırakır. Görev Yöneticisi'nde bellek 5 GB'ın altına inmiyorsa `10G`. Xms = Xmx (Aikar: yeniden boyutlandırma duraklaması yok), `AlwaysPreTouch` açılışı birkaç saniye uzatır.
- **Bayraklar.** Aikar "yeni bayraklar" (12 GB altı yığın için standart küme): `UseG1GC`, `ParallelRefProcEnabled`, `MaxGCPauseMillis=200`, `UnlockExperimentalVMOptions`, `DisableExplicitGC`, `AlwaysPreTouch`, `G1NewSizePercent=30`, `G1MaxNewSizePercent=40`, `G1HeapRegionSize=8M`, `G1ReservePercent=20`, `G1HeapWastePercent=5`, `G1MixedGCCountTarget=4`, `InitiatingHeapOccupancyPercent=15`, `G1MixedGCLiveThresholdPercent=90`, `G1RSetUpdatingPauseTimePercent=5`, `SurvivorRatio=32`, `PerfDisableSharedMem`, `MaxTenuringThreshold=1`. Ek: `--enable-native-access=ALL-UNNAMED` (Java 24+ yerel kod uyarılarını susturur), `-Dfile.encoding=UTF-8`.
- **Eklenmeyenler (Java 25'te kaldırıldı):** `UseBiasedLocking`, `UseParNewGC`, `UseConcMarkSweepGC`, `AggressiveOpts`. Eski ve uyarı veren: `-Xloggc`, `-XX:+PrintGCDetails`. `-XX:+UseCompactObjectHeaders` Java 25'te kabul ediliyor ama Paper 26.2 + 85 eklentiyle denenmediği için dosyada yorum satırı.
- **Yeniden başlatma döngüsü:** `/stop` (kod 0) yeniden başlatmaz; `/restart` ve Paper bekçisi çökmesi (spigot.yml `restart-script`) yeniden başlatır; JVM çökmesi (kod ≠ 0) 10 sn sonra yeniden başlatır; `durdur.txt` varsa hiçbir durumda başlatmaz; 120 sn'den kısa sürede 3 kez üst üste çökerse döngü durur (sonsuz çökme döngüsü yok). Zaman ölçümü Windows 11'de hazır gelen PowerShell ile.
- **Dosya biçimi:** ASCII, CRLF (Türkçe karakter yok: cmd kod sayfası bozulması olmasın).
- **Uygulama:** (1) sunucuyu `/stop` ile durdurun, (2) `start.bat` ve `spigot.yml` (A5) dosyalarını sunucu köküne kopyalayın (eskiyi yedekleyin), (3) jar adı `paper.jar` değilse `JAR` satırını düzeltin, (4) `start.bat`'ı çift tıklayın, (5) test: `/restart` → tek pencerede yeniden açılmalı (iki sunucu penceresi açılırsa bildirin), `/stop` → kapanmalı.

## S23 (b): oyuncu kafası

**DeluxeMenus 1.14.1 jar'ından doğru biçim:**
- `material: head-<oyuncu adı>` (`HeadType.NAMED`, önek `head-`, `NamedHeadHook`). Ad kısmı `MenuHolder.setPlaceholdersAndArguments` ile çözülür, yani `head-%player_name%` doğru ve görüntüleyenin kafasını verir. Kafa `Bukkit.getOfflinePlayer(ad)` ile kurulur (`SkullUtils.getSkullByName`).
- Öbür önekler: `basehead-<base64>` (`BASE64`), `texture-<karma>` (`TEXTURE`), `hdb-<id>` (HeadDatabase). Oyuncu adı **yalnızca** `head-` ile çalışır.
- `data:` ve `damage:` anahtarları tamsayı bekler (`Ints.tryParse`); `basehead-%player_name%` + `data` birleşimi yanlıştır (rapor D2).

**Kullanılan yerler ve durum:**

| Dosya | Satır | Biçim | Durum |
|---|---|---|---|
| paket `plugins/DeluxeMenus/gui_menus/hardsurvival/caglar.yml` | 80 | `head-%player_name%` | Doğru. D2 (`basehead-%player_name%`) Gün 6'da üreticide düzeltildi (`generator.py:1122`), S51 |
| canlı `gui_menus/survivalmenu/survivalmenu.yml` | 10 | `head-%player_name%` | Doğru, değişiklik yok |
| canlı `gui_menus/jobs/shop.yml` | 353 | `head-%player_name%` | Doğru, değişiklik yok |
| canlı `gui_menus/bounty/bounty.yml` | 10 | `head-%notbounties_top_1_current_name%` | Biçim doğru |
| canlı `gui_menus/skills/leaderboards.yml` | 120 kayıt | `head-%topper_auraskillsrank…;top_name;N%` | Biçim doğru |
| canlı cosmetics, petshop, coinshop (yüzlerce kayıt) | — | `basehead-<base64>` | Sabit doku, doğru |

**Düzeltme listesi:** kafa biçimi için **düzeltilecek menü satırı kalmadı**. Menü dosyalarına dokunulmadı.

**Doğrulanamayan riskler (öneri, zorunlu değil):**
1. Sunucu `online-mode=false`. Görüntüleyenin kendi kafası çevrimiçi oyuncu profilinden gelir (SkinsRestorer dokusu dahil olması beklenir); **çevrimdışı/başka oyuncunun** (`bounty` en çok aranan, `leaderboards` ilk 10) kafası Mojang adı sorgusuna bağlıdır ve korsan hesaplarda Steve/Alex görünebilir. Oyunda test edin.
2. `NamedHeadHook` kafayı ad anahtarıyla önbelleğe alır; yalnızca o oyuncu çıkınca silinir. Skin değişince eski kafa menüde kalabilir (menü yeniden başlatılana kadar).
3. Topper/NotBounties sıralamada kimse yoksa yer tutucu boş veya `-` dönerse boş addan varsayılan kafa üretilir; hata değil, yalnızca görsel.

## SORUNLAR güncellemesi (SORUNLAR.md'ye dokunulmadı; önerilen yeni durumlar)

| # | Yeni durum olmalı |
|---|---|
| S61 | **Düzeltme hazır, kullanıcı uygular** (`duzeltmeler/_sunucu_koku/start.bat`, yeni dosya). Java 25'te bayraklar doğrulandı; batch Windows'ta denenmedi, `/restart` ve `/stop` duman testi (S58 gibi) |
| S63 | **Yama üretildi** (`duzeltmeler/LagFixer/modules/LagShield.yml`, `entity_spawn: 15`). Ek bulgu: modül doğum nedenine bakmadan her `CreatureSpawnEvent`'i iptal ediyor (MythicMobs elit/boss, spawner dahil) |
| S65 | **Kısmen.** A4: yama üretildi (`LagFixer/config.yml`). A5: `spigot.yml` + `start.bat` ile çözüldü (uygulanınca). A6: `paper-global.yml` ve `spigot.yml` mesajları Türkçeye çevrildi. A7: doğrulandı (`example-sql` **gerçek bağlantı kuruyordu**), yama üretildi (`NotBounties/settings/databases.yml`). A8: bilgi, açık kalır |
| S23 | **Kısmen.** %9/%10: **Düzeltildi** (üretici, Gün 6; canlıda doğrulandı, ekonomi değerine dokunulmadı). Oyuncu kafası: **Belgelendi**, düzeltilecek menü satırı yok (biçim jar'dan doğrulandı; çevrimdışı oyuncu kafası riski S58'e eklenmeli). J6 açık. Ev sınırı S40'ta karar bekliyor |
| S58 | Doğrulanamayanlara ekleyin: `/restart` sonrası tek sunucu penceresi, `head-` ile çevrimdışı oyuncu kafası |
| S55 | Değişmedi (canlı `sell_sticks/B.yml` ×1,3 ve `C.yml` ×1,5 hâlâ para basar) |
