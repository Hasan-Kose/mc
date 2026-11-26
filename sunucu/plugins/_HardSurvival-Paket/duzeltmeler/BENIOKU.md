# Düzeltmeler (canlı dosyalara dokunulmadı)

Bu klasördeki her dosya, `sunucu/plugins/<aynı göreli yol>` konumundaki canlı dosyanın düzeltilmiş kopyasıdır
(`duzeltmeler/` kökü `sunucu/plugins/` karşılığıdır). Kopyalamadan önce sunucuyu durdurun veya ilgili eklentiyi yeniden yükleyin.
Doğrulama: `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket/duzeltmeler` -> 0 bulgu.

**Üretici ile ilişki (S68).** Bir dosya hem düzeltme hem üretici çıktısı olacaksa (ekonomi + metin) buraya konmaz: düzeltilmiş temel
`kaynak/temel/<yol>` altında durur, üretici (`canli_yol`) onu canlı dosya yerine okur ve çıktı `plugins/` içinde ikisini birden taşır
(`AT-PinataParty/config.yml`, `AxAFKZone/zones/afk.yml`, `ODailyQuests/quests/{easy,medium,hard}.yml`). Üretici bu klasörde karşılığı olan dosyayı da
canlı yerine okur; ama `duzeltmeler/` ile paket `plugins/` arasında ortak dosya bırakmayın (yeni çakışma çıkarsa dosyayı `kaynak/temel/` altına taşıyın).

## S17 - MythicMobs/skills/bosses.yml
- Sorun: 152. satır sonunda `@modelpart{pid=jaw}` ardından bir sekme (TAB) karakteri; YAML "cannot start any token" hatası veriyordu.
- Düzeltme: yalnızca o sondaki sekme silindi (başka değişiklik yok). Sekme çıkarılmış eski dosya ile yeni dosya PyYAML ile ayrıştırıldığında eşit (23 üst anahtar).
- Kopyala: `duzeltmeler/MythicMobs/skills/bosses.yml` -> `plugins/MythicMobs/skills/bosses.yml`, ardından `/mm reload`.

## S18 - InteractionVisualizer config ve dil dosyaları
- Sorun: `Blacklist.List` içinde tırnaksız `*` (YAML takma-ad işareti): `["^Blacklisted Item$", *]`; ayrıştırıcı "expected alphabetic or numeric character, but found ']'" veriyordu.
- Düzeltme: `*` -> `"*"` (jar varsayılanı `InteractionVisualizer-2026.1.4.0.jar!/config.yml` 335. satır: `["^Blacklisted Item$", "*"]` ile aynı biçim). Anlam aynı: her materyal.
- Dosyalar: `InteractionVisualizer/config.yml` (329. satır, sunucuya özgü `^Karalistedeki Eşya$` girdisi korundu), `Language_Repo/sk_SK/config.yml` (324), `Language_Repo/zh_CN/config.yml` (348), `Language_Repo/zh_TW/config.yml` (328). CRLF/LF satır sonları orijinaliyle aynı.
- Kopyala: aynı göreli yola; `/iv reload` veya sunucu yeniden başlatma. Language_Repo dosyaları yalnızca depo kopyasıdır (`DownloadLanguageFiles: false`), canlı davranışı etkilemez.

## S19 - Topper/messages.yml
- Sorun: `prefix: '&7[&&7] &r'` ("Topper" adı kaybolmuş, `&&7` geçersiz).
- Düzeltme: `prefix: '&7[&bTopper&7] &r'` (jar varsayılanı `MessageConfig`: `&7[&bTopper&7] &r`).
- Kopyala: `duzeltmeler/Topper/messages.yml` -> `plugins/Topper/messages.yml`, `/topper reload`.
- PlayerWarps `&)`: sunucu dili `config.yml` içinde `language: English`. `lang/English.yml` ve `lang/Turkish.yml` içinde `&)` YOK; sorun yalnızca Chinese, Czech, French, German, Italian, Polish, Portuguese, Russian, Spanish dosyalarında (görsel "(&)" ipucu satırı, işlevsel etkisi yok). Kullanılmadıkları için düzeltilmedi.

## S14 - Portal kilidi yedeği (Multiverse-Core 5.8.1)
Dosyalar: `Multiverse-Core/config.YAMA.yml` (canlı `config.yml` ile aynı, yalnızca `world.enforce-access: true` + açıklama satırı; CRLF korundu), `luckperms_portal_izinleri.txt`.
Jar kanıtları (`multiverse-core-5.8.1.jar`, `multiverse-netherportals-5.1.0.jar`):
- Ayar adı 5.x'te de `world.enforce-access` (`CoreConfig.getEnforceAccess`); `WorldEntryChecker.canAccessWorld` false iken her şeye izin verir.
- İzin adı kodda `multiverse.access.<dünya>`dır (`CorePermissions.WORLD_ACCESS`). Config yorumundaki `mv.access.<worldname>` eskidir; `mv.access.*` YAZMAYIN, çalışmaz. Öntanımlı OP (OP olmayan herkes her dünya için izne ihtiyaç duyar).
- `<dünya>` = `MultiverseWorld.getName()` = worlds.yml `read-only.legacy-world-name`: world, world_nether, world_the_end, lobby, dungeon1, dungeon2 (anahtarlar `minecraft:...` olsa da izin eski adla).
- Denetim noktaları (`MVPlayerListener`): `playerTeleport` (öncelik `player-teleport: highest`, nedene bakmaz; `teleport.teleport-intercept: true` zaten açık, başka eklentilerin ışınlamalarını da kapsar) ve `playerPortal` (`player-portal: high`). İkisi de `WorldEntryChecker.canEnterWorld` çağırır, başarısızsa olayı iptal eder ve hata mesajı yollar (`mv-core.entrycheck.noworldaccess`; Türkçe: "Bu dünyaya erişim izniniz yok."). Olay zaten iptal edilmişse (ör. CE `cancel_event`) atlar; CE ve MV birlikte çalışabilir, MV gerçek yedektir.
- Multiverse-NetherPortals 5.1.0: izin/erişim denetimi YAPMAZ. Yalnızca `PlayerPortalEvent` hedefini (`setTo`) bağlı dünyaya çevirir; bağlantı yoksa olayı iptal eder. Erişim kararı Core'un `playerPortal` işleyicisine kalır (NetherPortals işleyicisinde açık öncelik yok, Core HIGH'da hedefi kontrol eder; varsayılan önceliğin NORMAL olduğu doğrulanmadı). `bounceback: true` yalnızca hedef kullanılamıyorsa oyuncuyu portaldan iter; `send-disabled-portal-message: false` ve `send-no-destination-message: false` canlı config'te zaten kapalı.
- Çağ eşlemesi: Nether `cag-3`, End `cag-5` (kalıtımlı gruplar, `kurulum/luckperms_komutlari.txt`), bu yüzden izin yalnızca ilgili ilk gruba verilir. Ek olarak Zindan I `cag-4`, Zindan II `cag-5` (CE `hs_kapi_zindan*` ile aynı).
- ÖNEMLİ: `enforce-access: true` OP olmayan herkesin `world` ve `lobby` için de izne ihtiyaç duymasına yol açar; bunlar `default` grubuna verildi. OP olmayan yetkililere `multiverse.access.*` verin.
- Uygulama sırası: (1) `luckperms_portal_izinleri.txt` komutlarını konsola yapıştır, (2) `config.YAMA.yml` -> `plugins/Multiverse-Core/config.yml`, (3) `/mv reload`, (4) cag-1/2 bir oyuncuyla Nether portalını, cag-3 ile geçişi dene.
- Doğrulanamadı: canlı sunucuda çalıştırılmadı (yalnızca jar bayt kodu ve config okundu). MV'nin kendi hata mesajı CE'nin renkli actionbar bildirimi kadar özelleştirilmiş değildir; mesajı değiştirmek için `plugins/Multiverse-Core/` altına `multiverse-core_tr.properties` ile `mv-core.entrycheck.noworldaccess` geçersiz kılma yöntemi denenmedi.

## İyileştirmeler (S7, S8, S9, performans, X-ray) — ayrıntı: `docs/IYILESTIRMELER.md`
Bu bölümdeki dosyalar canlı dosyanın tam kopyasıdır; yalnızca belgede listelenen satırlar değişti (satır sonları korundu).
`_sunucu_koku/` = sunucu kökü (`server.properties`, `bukkit.yml`, `spigot.yml`, `config/…`). Sunucuyu durdurup kopyalayın.

- `ViaVersion/config.YAMA-guvenli.yml` / `config.YAMA-genis.yml` -> `plugins/ViaVersion/config.yml` (S8). Birini seçin: güvenli 1.20.5–1.21.4 istemcilerini engeller, geniş değiştirmez.
- AuthMe (S7): yama yok; `packetevents-spigot-2.14.0.jar` dosyasını `plugins/` içine koyun (AuthMe `isPluginEnabled("packetevents")` arar, varsayılan `ProtectInventoryBeforeLogIn: true`).
- `_sunucu_koku/server.properties` (`view-distance` 10 -> 8, `simulation-distance` 10 -> 6). Dikkat: canlı dosyanın tam kopyası, `management-server-secret` satırını da içerir; kendi değerinizi koruyun.
- `_sunucu_koku/bukkit.yml` (`ambient` 15 -> 5, `water-ambient` 20 -> 10).
- `_sunucu_koku/spigot.yml` (etkinlik/takip menzilleri, birleştirme yarıçapı, `hopper-check`).
- `_sunucu_koku/config/paper-world-defaults.yml` (patlama, eşya birleştirme, çim yayılma, yüklenmemiş parçaya giriş). Anti-xray kapalı kalır (Orebfuscator kullanılıyorsa).
- `_sunucu_koku/config/paper-world-defaults.ANTIXRAY.yml`: yukarıdakinin aynısı + Paper anti-xray açık (`engine-mode: 1`, `max-block-height: 128`, ancient_debris/nether_gold_ore/nether_quartz_ore gizli). Aynı hedef dosya: ikisinden birini seçin. Orebfuscator ile **birlikte kullanmayın**; bunu seçerseniz `orebfuscator-bukkit-5.6.2.jar` dosyasını çıkarın (ProtocolLib kalır, InteractiveChat gerektirir).

## S59 - Canlı metin düzeltmeleri (ayrıntı: `docs/METIN_DUZELTMELERI.md`)
- Kapsam: oyuncuya görünen metin değerleri; YAML anahtarları, komutlar ve yer tutucular değişmedi (her dosyada anahtar kümesi ve yer tutucu çokluğu canlıyla aynı, CRLF/LF korundu).
- Dosyalar (canlıdaki aynı göreli yola kopyalanır): `AuraSkills/messages/messages_tr.yml`, `AuraSkills/menus/*.yml`, `AxTrade/guis.yml`, `BackpackPlus/localization/tr.yml`, `Bloons/config.yml`, `Bloons/balloons/color_pack_example.yml`, `AT-PinataParty/lang/tr_TR.yml`, `ChatColor2/gui.yml`, `ChatColor2/old-gui.yml`, `ChatGames/games/{multiple-choice,multiple-choice-orta,multiple-choice-zor,trivia,trivia-orta,trivia-zor}.yml`, `DeluxeMenus/gui_menus/{warps/warps,tags/tags_texts_1,coinshop/tags}.yml`, `EternalTags/tags.yml`, `EvenMoreFish/gui/journal/fish.yml`, `EvenMoreFish/gui/sell/confirm.yml`, `Jobs/locale/messages_tr.yml`, `PlayerWarps/categories.yml`.
- Not: `AT-PinataParty/config.yml`, `AxAFKZone/zones/afk.yml` ve `ODailyQuests/quests/{easy,medium,hard}.yml` metin düzeltmeleri de S59'dandır, ama artık `kaynak/temel/` altında üretici girdisidir (S68).
- Başlıca değişiklikler: `ꜱ`->`s`, `ꜰ`->`ғ` (yasak small caps), `ᴡᴀʀᴘɪ`->`ɴᴏᴋᴛᴀsı`, cümle sonu noktaları, `❖` başlığındaki `·` ve tırnaklı özdeyişlerin sadeleştirilmesi, `(⌛)`/`(✔)` satır sonuna, `tıkla`->`tıklayın` (BackpackPlus), Jobs'taki İngilizce iki ileti Türkçeye.
- Kopyalama sonrası: `/dm reload`, ilgili eklentinin reload komutu ya da sunucu yeniden başlatma; ODailyQuests ve EternalTags için sunucu yeniden başlatması en güvenlisi. Oyun içinde denenmedi.
- Doğrulama: `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket/duzeltmeler` -> 0 bulgu.

## S61, S63, A4-A7 - start.bat, LagFixer, mesajlar, NotBounties (ayrıntı: `docs/ACIK_SORUNLAR_1.md`)
Bu bölümdeki dosyalar canlı dosyanın tam kopyasıdır (yalnızca belgede yazılan satırlar değişti), `start.bat` hariç: o **yeni dosyadır** (depoda yoktu). Sunucuyu durdurup kopyalayın.

- `_sunucu_koku/start.bat` (YENİ) -> sunucu kökü. Aikar bayrakları (Java 25.0.5.1'de denendi), `-Xms8G -Xmx8G`, yeniden başlatma döngüsü. Jar adı `paper.jar` değilse `JAR` satırını düzeltin. Windows'ta denenmedi: sonra `/restart` ve `/stop` deneyin.
- `_sunucu_koku/spigot.yml` -> sunucu kökü. Önceki performans satırları korundu; eklenenler: `restart-script: start.bat` (`./` yok, çünkü cmd `./x.bat`'ı yanlış ayrıştırır) ve Türkçe `messages.*`. `start.bat` ile birlikte kopyalanmalı (yalnız biri yetmez).
- `_sunucu_koku/config/paper-global.yml` -> `config/paper-global.yml`. `messages.no-permission` ve `messages.kick.connection-throttle` Türkçe (MiniMessage, palet renkleri). `<lang:…>` anahtarları istemci dilinde görünür, çevrilmedi.
- `LagFixer/modules/LagShield.yml` -> `plugins/LagFixer/modules/LagShield.yml`: `entity_spawn` 19 -> 15. LagFixer'ı yeniden yükleyin veya sunucuyu açın. LagShield doğum nedenine bakmadan her yaratık doğumunu iptal eder; `-1` hiç engellemez.
- `LagFixer/config.yml` -> `plugins/LagFixer/config.yml`: `main.errors_reporter: false` (hata ve spark verisi geliştiriciye gitmesin).
- `NotBounties/settings/databases.yml` -> `plugins/NotBounties/settings/databases.yml`: `example-sql` yorumlandı. NotBounties bu dosyadaki her üst anahtarı gerçek veritabanı bağlantısı olarak yüklüyordu (localhost:3306, örnek şifre).
