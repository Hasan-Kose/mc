# Eklenti Uyumluluk Raporu — Paper 26.2 (build 129, Java 25)

Tarih: 2026-11-24. Kaynak: 85 jar (`plugin.yml` / `paper-plugin.yml`, `unzip`/zip içerik taraması) ve `logs/latest.log` (20:10 açılışı). İnternet doğrulaması yapılmadı; kanıtı olmayan yargı "Bilinmiyor" yazıldı.

**Özet:** Düşük 56, Orta 18, Yüksek 2, Bilinmiyor 9 (toplam 85). Eksik zorunlu bağımlılık: yok (WorldEdit yalnız FAWE `provides` ile karşılanır). Logda yalnızca 14 eklenti vardı: 11 etkinleşti, 3 yüklenemedi (WorldGuard zinciri).

## 0. Yöntem ve risk kuralları

Her eklenti için şu kanıtlar toplandı:

- **api-version** (Paper, sunucudan yeni api-version'ı reddeder; eski olan yüklenir; 26.x değeri o sürüme derlendiğini gösterir). paper-plugin.yml de varsa Paper onu kullanır (BlueSlimeCore, CombatLogX, ExcellentEconomy, ExcellentEnchants, MiniMOTD, nightcore); tablo etkin dosyayı yansıtır.
- **Bağımlılık**: `depend` listesindeki her ad 85 jar'ın `name` veya `provides` değerleriyle eşlendi. paper-plugin.yml'de `required: true` (varsayılan) = depend, `required: false` = softdepend sayıldı.
- **NMS / sürüm-özel kod** (jar içinde `unzip -l` yol adları + sınıf baytı taraması): `v1_xx_Rn`, `v26_x`, `mc_26_1_2` gibi sürüm paketleri/sınıfları; `net/minecraft/...` ve `org/bukkit/craftbukkit/<Sınıf>` doğrudan başvuruları; `org.bukkit.craftbukkit.v1_…` yansıma dizeleri; manifest'te `paperweight-mappings-namespace` (mojang = Paper 1.20.5+ araçlarıyla derlenmiş; spigot = Paper yüklerken yeniden eşler); sürüm tablosu dizeleri (`V26_2`, `V_26_2`).
- **Log**: eklenti 26.2-129 üzerinde "Enabling" satırına ulaştı mı.
- Jar tarihi (içindeki en yeni, 1980 dışı giriş) yalnız **zayıf** sinyaldir (gömülü kütüphane/yeniden paketleme tarihi de olabilir).

| Risk | Kural |
|---|---|
| Düşük | 26.2'ye özel NMS adaptör modülü/sınıfı var (`v26_2` ve üzeri); veya doğrudan NMS yok ve en az bir olumlu kanıt var (logda etkinleşti, api-version >= 1.21, 26.x sürüm tablosu, mojang-mapped jar, 2026 derlemesi) |
| Orta | NMS/sürüm-özel kod var ama 26.2 adaptörü yok (yalnız sürüm tablosu veya logda açılmış olması); veya yalnız CraftBukkit yansıması + olumlu kanıt yok; veya zorunlu bağımlılığı Orta/Yüksek |
| Yüksek | NMS modülü var ama en yeni modül 26.1 (başka eklentilerin 26.2 için ayrı modül yazması gerekmiş) veya hiçbir 26.x kanıtı yok |
| Bilinmiyor | NMS izi yok **ve** olumlu kanıt yok (eski derleme, eski api-version): kod 26.2 ile ilgili hiçbir şey söylemiyor; tahmin yürütülmedi |

"Düşük" = "bu kanıtlarla kırılması beklenmez", doğrulanmış demek değildir. Statik tarama çalışma anı davranışını göstermez; yalnız logda etkinleşenler 26.2-129'da gerçekten yüklenmiştir.

## 1. Eklenti tablosu

softdepend sütunu: 85 jar arasında bulunanlar; parantez içi, listede olup 85 jar arasında bulunmayanların sayısı. `WorldEdit` FAWE tarafından sağlanır.

| Eklenti | Sürüm | api-version | depend | softdepend | Yükleme durumu (log) | 26.2 risk | Not |
|---|---|---|---|---|---|---|---|
| AT-PinataParty | 1.10.0 | 1.13 | — | FancyHolograms, PlaceholderAPI (+1 yok) | Yüklendi, etkin | Düşük | NMS/sürüm-özel kod yok; 26.2-129'da etkinleşti (log); jar tarihi 2026-08; libraries (Maven'dan); hologram: yerel armor stand (FancyHolograms yoktu) |
| AuraSkills | 2.4.0 | 1.13 | — | WorldGuard, PlaceholderAPI, Vault, ProtocolLib, LuckPerms, MythicMobs, FancyHolograms, packetevents (+4 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-09; libraries (Maven'dan) |
| AuthMe | 6.0.1-b2770 | 1.21.11 | — | Vault, LuckPerms, Multiverse-Core, Essentials, EssentialsSpawn, packetevents | Yüklendi, etkin | Düşük | NMS/sürüm-özel kod yok; 26.2-129'da etkinleşti (log); jar tarihi 2026-09; libraries (Maven'dan); protectInventory packetevents olmadığı için kapatıldı (uyarı); packetevents eklenince açılır |
| AxAFKZone | 1.13.0 | 1.20 | — | — | Denenmedi (o açılışta yoktu) | Orta | sürüm tablosunda 26.2 tanımlı; doğrudan NMS/CB sınıfı ~586; jar tarihi 2026-09 |
| AxGraves | 1.32.2 | 1.20 | — | — | Denenmedi (o açılışta yoktu) | Orta | sürüm tablosunda 26.2 tanımlı; doğrudan NMS/CB sınıfı ~586; jar tarihi 2026-11 |
| AxSellwands | 1.20.0 | 1.20 | — | PlaceholderAPI | Denenmedi (o açılışta yoktu) | Orta | sürüm tablosunda 26.2 tanımlı; doğrudan NMS/CB sınıfı ~586; jar tarihi 2026-11 |
| AxTrade | 1.28.2 | 1.20 | — | ExcellentEconomy, PlaceholderAPI (+16 yok) | Denenmedi (o açılışta yoktu) | Orta | sürüm tablosunda 26.2 tanımlı; doğrudan NMS/CB sınıfı ~586; jar tarihi 2026-09 |
| BackpackPlus | 3.2.0 | 1.20 | — | — (+3 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-06; libraries (Maven'dan) |
| BestTools | 2.3.0 | 1.16 | — | PlaceholderAPI (+1 yok) | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2024-10 |
| BetterRTP | 3.6.13 | 1.13 | — | Vault, WorldGuard, UltimateClaims, ProtocolLib, Multiverse-Core, Essentials, PlaceholderAPI (+10 yok) | Yüklendi, etkin | Düşük | 26.2-129'da etkinleşti (log); CraftBukkit yansıması; jar tarihi 2024-05 |
| Bloons | 1.1.6 | 1.18 | — | — | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2024-06 |
| BlueSlimeCore | 2.9.9.529 | 1.19 | — | PlaceholderAPI (+4 yok) | Yüklendi, etkin | Orta | yalnız EntityHandler/ServerHandler_26_1_R1 modülü var (26.2 yok), ama 26.2-129 üzerinde etkinleşti; spigot-mapped manifest; 26.2-129'da etkinleşti (log); paper-plugin.yml (plugin.yml de var); yalnız 26.1 modülü: 26_1_R1; doğrudan NMS/CB sınıfı ~58; spigot-mapped manifest |
| ChatColor2 | 1.17 | 1.16 | — | PlaceholderAPI | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-09 |
| ChatEmojis | 2.4.2 | 1.13 | — | — | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2025-07 |
| ChatGames | 1.4.6 | 1.21 | — | PlaceholderAPI | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; paper-plugin.yml; jar tarihi 2026-06 |
| Chunky | 1.5.66 | 1.21.8 | — | — (+4 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; paper-plugin.yml; mojang-mapped |
| Citizens | 2.0.43-SNAPSHOT (build 4231) | 1.13 | — | Vault, PlaceholderAPI, WorldGuard, packetevents (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | v26_1_R1 ve v26_2_R1 paketleri var; manifest spigot-mapped (BlueSlimeCore da spigot-mapped ve 26.2'de açıldı); 26.2+ modül/sınıf: 26_1_R1, 26_2_R1; doğrudan NMS/CB sınıfı ~1681; spigot-mapped manifest; jar tarihi 2026-07; libraries (Maven'dan) |
| CMILib | 1.6.0.1 | 1.13 | — | PlaceholderAPI (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | sürüm tablosunda 26.2 tanımlı; CraftBukkit yansıması; jar tarihi 2026-09; Jobs zorunlu bağımlı |
| CombatLogX | 11.7.0.0.1356 | 1.19 | BlueSlimeCore | — | Denenmedi (o açılışta yoktu) | Orta | zorunlu bağımlılığı BlueSlimeCore Orta riskli; kendi NMS kodu yok; NMS/sürüm-özel kod yok; paper-plugin.yml (plugin.yml de var) |
| ConditionalEvents | 4.80.1 | 1.13 | — | PlaceholderAPI, Citizens, WorldGuardEvents, WorldGuard, ProtocolLib (+3 yok) | Denenmedi (o açılışta yoktu) | Düşük | sürüm tablosunda 26.2 tanımlı; CraftBukkit yansıması; jar tarihi 2026-09 |
| CrazyVouchers | 5.2.1 | 26.1.2 | — | PlaceholderAPI (+6 yok) | Denenmedi (o açılışta yoktu) | Orta | api-version 26.1.2 (26.2 değil); gömülü fusion GuiUtils/ItemUtils mojang-mapped doğrudan NMS kullanıyor (ClientboundOpenScreenPacket, ItemParser, Holder): 26.1.2 için derlenmiş; paper-plugin.yml; doğrudan NMS/CB sınıfı ~3; mojang-mapped |
| DeathMessages | 1.5.0-SNAPSHOT | 1.13 | — | PlaceholderAPI, WorldEdit, WorldGuard, MythicMobs, CombatLogX (+5 yok) | Yüklendi, etkin | Düşük | 26.2-129'da etkinleşti (log); CraftBukkit yansıması; libraries (Maven'dan); WorldEdit/WorldGuard softdepend (FAWE sağlar) |
| DeluxeMenus | 1.14.1-Release | 1.13 | — | PlaceholderAPI, Vault (+9 yok) | Denenmedi (o açılışta yoktu) | Orta | CraftBukkit yansıması; jar tarihi 2025-06 |
| DiceFurniture | 3.9.4 | 1.13 | FurnitureLib | — | Denenmedi (o açılışta yoktu) | Orta | FurnitureLib'e zorunlu bağlı; kendi 26.x tanımı yok (v1_9..v1_21 sürüm paketleri); CraftBukkit yansıması; jar tarihi 2025-07 |
| DungeonDoors | 1.0.4-no-namespace | 1.21 | — | WorldGuard | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; mojang-mapped; jar tarihi 2026-08 |
| Essentials | 2.22.1-dev+25-cfb6f12 | 1.13 | — | Vault, LuckPerms | Denenmedi (o açılışta yoktu) | Düşük | sürüm tablosunda 26.2 tanımlı; CraftBukkit yansıması; mojang-mapped |
| EssentialsSpawn | 2.22.1-dev+25-cfb6f12 | 1.13 | Essentials | — | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; mojang-mapped |
| EternalTags | 1.3.5 | 1.16 | PlaceholderAPI | Vault (+2 yok) | Denenmedi (o açılışta yoktu) | Orta | CraftBukkit yansıması; libraries (Maven'dan) |
| EvenMoreFish | 2.5.5 | 1.21 | — | AuraSkills, PlaceholderAPI, Vault, WorldGuard, ExcellentEconomy, Essentials (+13 yok) | Denenmedi (o açılışta yoktu) | Düşük | sürüm tablosunda 26.2 tanımlı; libraries (Maven'dan) |
| ExcellentCrates | 6.6.1 | 1.21 | nightcore | PlaceholderAPI, ProtocolLib, packetevents | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2025-12 |
| ExcellentEconomy | 2.8.0 | 1.21 | nightcore | Vault, PlaceholderAPI (+2 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS yok; zorunlu bağımlılığı nightcore Düşük; NMS/sürüm-özel kod yok; paper-plugin.yml (plugin.yml de var) |
| ExcellentEnchants | 5.4.3 | 1.21 | nightcore | ProtocolLib, packetevents, PlaceholderAPI, MythicMobs | Denenmedi (o açılışta yoktu) | Yüksek | yalnız mc_26_1_2 RegistryHack var; 26.2 için ayrı modül yok. Başka eklentiler 26.1→26.2 için ayrı adaptör gerektirmiş (FAWE/Citizens/MythicMobs v26_2). Kayıt defteri (registry) kancası ilk kırılan yer olur; paper-plugin.yml (plugin.yml de var); yalnız 26.1 modülü: 26_1_2; doğrudan NMS/CB sınıfı ~5; spigot-mapped manifest; jar tarihi 2026-06 |
| FancyGlow | 2.10.3 | 1.19 | — | TAB, PlaceholderAPI | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2025-08 |
| FancyHolograms | 2.12.0 | 1.19 | — | PlaceholderAPI (+3 yok) | Denenmedi (o açılışta yoktu) | Düşük | paper-plugin.yml; 26.2+ modül/sınıf: 26_1, 26_2, 26_3; doğrudan NMS/CB sınıfı ~129 |
| FastAsyncWorldEdit | 2.15.5-SNAPSHOT+91b9bd8 | 1.21 | — | Vault | Açılışta yoktu (jar klasörde değildi) | Düşük | v26_1 ve v26_2 adaptör paketleri var (mojang jar türü). SNAPSHOT ve NMS-yoğun: ilk testte izlenecek; 26.2+ modül/sınıf: 26_1, 26_2; doğrudan NMS/CB sınıfı ~802; mojang-mapped |
| ForcePack | 1.3.75-SNAPSHOT | 1.13 | — | ViaVersion, ViaBackwards, ProtocolLib (+4 yok) | Denenmedi (o açılışta yoktu) | Düşük | 26.2+ modül/sınıf: 26_1, 26_3; CraftBukkit yansıması; packetevents gömülü (relocated) |
| FurnitureLib | 3.3.2 | 1.13 | — | ProtocolLib, ProtectionLib, Multiverse-Core, Vault (+5 yok) | Denenmedi (o açılışta yoktu) | Orta | ItemStackV26_2 okuyucusu var, ama sürüme bağlı yansıma (org.bukkit.craftbukkit.v1_20_R3 dizesi) ve paket tabanlı mobilya (ProtocolLib) mantığı; 26.2+ modül/sınıf: 26_1, 26_2; CraftBukkit yansıması; jar tarihi 2026-08 |
| Infiniteannouncements | 2.5.2 | 1.13 | — | PlaceholderAPI, Multiverse-Core | Denenmedi (o açılışta yoktu) | Orta | CraftBukkit yansıması; jar tarihi 2025-08 |
| InteractionVisualizer | 2026.1.4.0 | 1.13 | — | Essentials, PlaceholderAPI (+5 yok) | Denenmedi (o açılışta yoktu) | Düşük | 26.2+ modül/sınıf: 26_1, 26_1_1, 26_1_2, 26_2, 26_3; doğrudan NMS/CB sınıfı ~40; jar tarihi 2026-09 |
| InteractiveChat | 2026.1.1.0 | 1.13 | PlaceholderAPI, Vault | Essentials, ViaVersion, LuckPerms, ExcellentEnchants, ProtocolLib (+15 yok) | Denenmedi (o açılışta yoktu) | Düşük | 26.2+ modül/sınıf: 26_1, 26_1_1, 26_1_2, 26_2; doğrudan NMS/CB sınıfı ~46; jar tarihi 2026-07 |
| ItemJoin | 6.1.8-RELEASE-b1148 | 1.13 | — | AuthMe, Multiverse-Core, PlaceholderAPI, SkinsRestorer, Citizens, Vault, WorldGuard (+11 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-09 |
| Jobs | 5.2.6.6 | 1.13 | CMILib | Vault, Essentials, MythicMobs, WorldGuard, PlaceholderAPI, EvenMoreFish (+9 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-07 |
| LagFixer | 1.7.1 [build 151] | 1.13 | — | PlaceholderAPI, ModelEngine, MythicMobs, packetevents (+7 yok) | Yüklendi, etkin | Düşük | 26.2-129'da etkinleşti (log); 26.2+ modül/sınıf: 26_1, 26_2; doğrudan NMS/CB sınıfı ~235; libraries (Maven'dan) |
| LPC | 3.7.2 | 1.13 | LuckPerms | PlaceholderAPI | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-05 |
| LuckPerms | 5.5.85 | 1.13 | — | ViaVersion (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; mojang-mapped; loadbefore Vault |
| MiniMOTD | 2.2.5 | 1.21.8 | — | — (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; paper-plugin.yml (plugin.yml de var) |
| ModelEngine | R4.1.1 | 1.19 | — | MythicMobs, Citizens, ViaVersion (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | v26_1/v26_2/v26_3 NMS paketleri var; kapalı kaynak, NMS-yoğun: izlenecek; 26.2+ modül/sınıf: 26_1, 26_2, 26_3; doğrudan NMS/CB sınıfı ~738; mojang-mapped; libraries (Maven'dan) |
| Multiverse-Core | 5.8.1 | 1.13 | — | Vault, PlaceholderAPI | Denenmedi (o açılışta yoktu) | Düşük | CraftBukkit yansıması; jar tarihi 2026-08 |
| Multiverse-NetherPortals | 5.1.0 | 1.13 | Multiverse-Core | — (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-07 |
| MythicMobs | 5.13.0-aad3f1c9 | 1.13 | — | Multiverse-Core, Vault, WorldGuard, PlaceholderAPI (+9 yok) | Denenmedi (o açılışta yoktu) | Düşük | v26_1/v26_2 NMS paketleri var; NMS-yoğun: izlenecek; 26.2+ modül/sınıf: 26_1, 26_2; doğrudan NMS/CB sınıfı ~1014; libraries (Maven'dan) |
| nightcore | 2.16.6 | 1.21 | — | Vault, LuckPerms, PlaceholderAPI, ExcellentEconomy, VotingPlugin, ExcellentCrates (+9 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; paper-plugin.yml (plugin.yml de var); jar tarihi 2026-09; libraries (Maven'dan); ExcellentCrates/Economy/Enchants zorunlu bağımlı |
| NotBounties | 1.22.37 | 1.13 | — | PlaceholderAPI, Vault, SkinsRestorer, WorldGuard, Essentials, packetevents, Skript (+17 yok) | Denenmedi (o açılışta yoktu) | Düşük | CraftBukkit yansıması; jar tarihi 2026-07; libraries (Maven'dan) |
| ODailyQuests | 3.0.2 | 1.18 | — | Vault, Citizens, PlaceholderAPI, MythicMobs, Multiverse-Core, Votifier, EvenMoreFish, ExcellentCrates, EvenMoreFish (+22 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-01; libraries (Maven'dan) |
| Orebfuscator | 5.6.2 | 1.16 | ProtocolLib | — | Denenmedi (o açılışta yoktu) | Yüksek | NMS modülü yalnız v26_1; sürüm tablosunda 26.0.0/26.1.0. Çekirdek işlevi chunk paketi/NMS; yalnız 26.1 modülü: 26_1; doğrudan NMS/CB sınıfı ~99; mojang-mapped |
| packetevents | 2.14.0 | 1.13 | — | ProtocolLib, ViaVersion, ViaBackwards (+3 yok) | Denenmedi (o açılışta yoktu) | Düşük | 26.2+ modül/sınıf: 26_1, 26_3; mojang-mapped; ProtocolLib ile birlikte kullanılabilir ama çift dinleyici; bkz. §4 |
| PlaceholderAPI | 2.12.3 | 1.13 | — | — | Denenmedi (o açılışta yoktu) | Düşük | CraftBukkit yansıması; jar tarihi 2026-07 |
| PlayerAuctions | 1.34.2 | 1.13 | — | PlaceholderAPI, Vault, ProtocolLib (+6 yok) | Denenmedi (o açılışta yoktu) | Düşük | CraftBukkit yansıması; jar tarihi 2026-09 |
| PlayerProfiles | 8.0.5 | 1.21 | — | CombatLogX, PlaceholderAPI, WorldGuard, WorldEdit (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | CraftBukkit yansıması; jar tarihi 2026-08; WorldEdit softdepend (FAWE sağlar) |
| PlayerWarps | 5.0.0 | 1.13 | Vault | Multiverse-Core, Essentials, WorldGuard (+11 yok) | Denenmedi (o açılışta yoktu) | Orta | "net/minecraft/server/v1_8..v1_21" dizeleri gömülü SignGUI sarmalayıcılarından (yalnız tabela girişi etkilenir); sürüm listesi 1.21.5'te bitiyor, 26.x tanımı yok; doğrudan NMS/CB sınıfı ~72; jar tarihi 2026-08 |
| ProtectionLib | 1.8.5 | 1.13 | — | WorldGuard, EssentialsSpawn, Vault (+21 yok) | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2024-12 |
| ProtocolLib | 5.5.0-SNAPSHOT-583353e | 26.2 | — | — | Denenmedi (o açılışta yoktu) | Düşük | paper-plugin.yml; sürüm tablosunda 26.2 tanımlı; CraftBukkit yansıması; mojang-mapped; ViaVersion bundan önce yüklenir; api 26.2 |
| Quests | 3.16.1-430c34a | 1.13 | — | Citizens, Essentials, EvenMoreFish, MythicMobs, PlaceholderAPI, Vault, Votifier, VotingPlugin (+24 yok) | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok |
| RaidSkins | 1.0.0 | 1.13 | — | — | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2024-05 |
| RocketPlaceholders | 2.4 | 1.13 | — | Vault, PlaceholderAPI (+2 yok) | Denenmedi (o açılışta yoktu) | Orta | CraftBukkit yansıması; jar tarihi 2025-07 |
| SkBee | 3.26.0 | 1.21.11 | Skript | — (+1 yok) | Denenmedi (o açılışta yoktu) | Orta | zorunlu bağımlılığı Skript Orta riskli; kendi sürüm tablosunda 26.2 tanımlı; NMS/sürüm-özel kod yok; paper-plugin.yml |
| SkinsRestorer | 15.12.6 | 1.13 | — | ProtocolLib, ViaVersion, ViaBackwards, PlaceholderAPI (+4 yok) | Denenmedi (o açılışta yoktu) | Düşük | PaperMapping26_1 / SpigotMapping26_1 sınıfları 26.1-26.3 dizelerini içeriyor; doğrudan NMS/CB sınıfı ~22 |
| Skript | 2.17.1 | 1.21.5 | — | Vault, WorldGuard (+4 yok) | Denenmedi (o açılışta yoktu) | Orta | yansıma ağırlıklı; gömülü sürüm bilgisi 26.1.2'de bitiyor (26.2 yok); SkBee ve tüm .sk betikleri buna bağlı; CraftBukkit yansıması |
| sleep-most | 5.7.0 | 1.13 | — | PlaceholderAPI, Essentials (+3 yok) | Yüklendi, etkin | Düşük | NMS/sürüm-özel kod yok; 26.2-129'da etkinleşti (log); jar tarihi 2026-01 |
| SnakeYamlBase64Uyum | 1.0.0 | 1.20 | — | — | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-11; loadbefore UltimateClaims (SnakeYAML uyumu için ön yükleme) |
| TAB | 6.2.0 | 1.13 | — | PlaceholderAPI, LuckPerms, ViaVersion, Vault (+3 yok) | Denenmedi (o açılışta yoktu) | Düşük | 26.2+ modül/sınıf: 26_1, 26_2; doğrudan NMS/CB sınıfı ~171 |
| Topper | 4.7.0 | 1.13 | — | PlaceholderAPI, LuckPerms (+2 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; mojang-mapped; jar tarihi 2026-05 |
| UltimateClaims | 3.9.0 | 1.13 | — | Essentials, PlaceholderAPI, Vault (+11 yok) | Denenmedi (o açılışta yoktu) | Orta | nms/v26_1_R1 modülü var; 26.2 yalnız ClientVersion enum'unda; NMS sınıf sayısı yüksek; yalnız 26.1 modülü: 26_1_R1; sürüm tablosunda 26.2 tanımlı; doğrudan NMS/CB sınıfı ~564; jar tarihi 2026-07 |
| UltimateShop | 5.0.2 | 1.14 | — | WorldGuard, Vault, ExcellentEconomy, VotingPlugin, MythicMobs, FancyHolograms, packetevents, PlaceholderAPI (+32 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-09 |
| UltimateTimber | 5.1.1 | 1.18 | — | PlaceholderAPI, WorldGuard, Jobs, AuraSkills, UltimateClaims, ProtocolLib, Essentials (+14 yok) | Yüklendi, etkin | Düşük | 26.2-129'da etkinleşti (log); sürüm tablosunda 26.2 tanımlı; jar tarihi 2026-10; libraries (Maven'dan); ProtocolLib yoktu: armor stand hologramı kullanıldı |
| UltraCosmetics | 3.16-RELEASE | 1.17 | — | Vault, PlaceholderAPI, WorldGuard, Essentials, LuckPerms, PlayerAuctions, ExcellentEconomy (+7 yok) | Denenmedi (o açılışta yoktu) | Düşük | 26.2+ modül/sınıf: 26_1, 26_2; doğrudan NMS/CB sınıfı ~500; libraries (Maven'dan) |
| Vault | 1.7.3-b131 | 1.13 | — | — | Yüklendi, etkin | Düşük | NMS/sürüm-özel kod yok; 26.2-129'da etkinleşti (log); jar tarihi 2020-07 |
| ViaBackwards | 5.12.2 | 1.13 | ViaVersion | — | Yüklendi, etkin | Düşük | 26.2-129'da etkinleşti (log); sürüm tablosunda 26.2 tanımlı; mojang-mapped |
| ViaVersion | 5.12.2 | 1.13 | — | — | Yüklendi, etkin | Düşük | 26.2-129'da etkinleşti (log); 26.2+ modül/sınıf: 26_1, 26_2; mojang-mapped; sunucu sürümünü 26.2 (776) olarak algıladı; loadbefore ProtocolLib |
| VoidSpawn | 1.22.0 | 1.21.4 | — | — (+3 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2025-01 |
| Votifier | 2.7.3 | 1.13 | — | — | Denenmedi (o açılışta yoktu) | Bilinmiyor | NMS/sürüm-özel kod yok; jar tarihi 2021-07; yalnız ağ/Bukkit API kodu; 2021 derlemesi |
| VotingPlugin | 7.1.1 | 1.13 | — | Votifier, Vault, PlaceholderAPI, ProtocolLib, AuthMe, LuckPerms (+8 yok) | Denenmedi (o açılışta yoktu) | Düşük | CraftBukkit yansıması; mojang-mapped; jar tarihi 2026-07 |
| WorldGuard | 7.0.19+2400-f395a16 | 26.2 | WorldEdit | — | YÜKLENEMEDİ (WorldEdit yok) | Düşük | api-version "26.2": 26.2 için derlenmiş. Tek sorun bağımlılık: WorldEdit sağlayıcısı (FAWE) yoktu; NMS/sürüm-özel kod yok |
| WorldGuardEvents | 1.18.1 | 1.15 | WorldGuard | — | YÜKLENEMEDİ (WorldGuard yok) | Bilinmiyor | 2022-02 derlemesi, WorldGuard oturum API'sine bağlı; 26.x ile ilgili hiçbir kanıt yok; NMS/sürüm-özel kod yok; jar tarihi 2022-02; ConditionalEvents softdepend; FAWE gelince yüklenir |
| WorldGuardExtraFlags | 4.2.3 | 1.13 | WorldGuard | ProtocolLib | YÜKLENEMEDİ (WorldGuard yok) | Orta | 2024-02 derlemesi (1.21 öncesi); WorldGuard oturum/handler iç API'sine ve ProtocolLib paket dinleyicisine (RemoveEffectPacketListener) bağlı; NMS/sürüm-özel kod yok; jar tarihi 2024-02 |
| xApocalypse | 1.7.1 | 1.21.11 | — | MythicMobs, PlaceholderAPI (+1 yok) | Denenmedi (o açılışta yoktu) | Düşük | NMS/sürüm-özel kod yok; jar tarihi 2026-11 |

## 2. Eksik bağımlılıklar

85 jar'da toplam 19 zorunlu bağımlılık bildirimi var. Her biri 85 jar arasında karşılanıyor:

| Eklenti | depend | Karşılayan jar |
|---|---|---|
| CombatLogX | BlueSlimeCore | BlueSlimeCore |
| DiceFurniture | FurnitureLib | FurnitureLib |
| EssentialsSpawn | Essentials | Essentials |
| EternalTags | PlaceholderAPI | PlaceholderAPI |
| ExcellentCrates | nightcore | nightcore |
| ExcellentEconomy | nightcore | nightcore |
| ExcellentEnchants | nightcore | nightcore |
| InteractiveChat | PlaceholderAPI | PlaceholderAPI |
| InteractiveChat | Vault | Vault |
| Jobs | CMILib | CMILib |
| LPC | LuckPerms | LuckPerms |
| Multiverse-NetherPortals | Multiverse-Core | Multiverse-Core |
| Orebfuscator | ProtocolLib | ProtocolLib |
| PlayerWarps | Vault | Vault |
| SkBee | Skript | Skript |
| ViaBackwards | ViaVersion | ViaVersion |
| WorldGuard | WorldEdit | FastAsyncWorldEdit (`provides`) |
| WorldGuardEvents | WorldGuard | WorldGuard |
| WorldGuardExtraFlags | WorldGuard | WorldGuard |

- **Karşılanmayan zorunlu bağımlılık (85 jar kümesinde): yok.** Tek koşullu satır WorldGuard -> WorldEdit: yalnız `FastAsyncWorldEdit` jar'ı klasördeyse karşılanır (`provides: [ WorldEdit ]`).
- **20:10 açılışında (klasörde 14 eklenti) karşılanmayanlar:** WorldGuard (WorldEdit yok), ve zincirleme WorldGuardEvents ile WorldGuardExtraFlags (WorldGuard yok). Başka eksik zorunlu bağımlılık logda yok.
- Yükleme sırası kuralları (`loadbefore` / paper `load: AFTER`) birlikte değerlendirildi: döngü bulunmadı. FAWE `loadbefore: [WorldGuard, PlotSquared]`, UltimateClaims `loadbefore: [WorldGuard]`, SnakeYamlBase64Uyum `loadbefore: [UltimateClaims]`, ViaVersion `loadbefore: [ProtocolLib]`, LuckPerms `loadbefore: [Vault]`.
- Zorunlu olmayan ama 85 jar arasında bulunmayan en çok istenen softdepend'ler (eksik olması yükleme hatası değildir, ilgili entegrasyon çalışmaz): PlayerPoints (10), ItemsAdder (10), Oraxen (10), GriefPrevention (8), Nexo (8), Towny (7), CMI (7), floodgate (7), MMOItems (6), Residence (6).
- Not: AuthMe `protectInventory` özelliği packetevents ister (logda uyarı); 85 jar'da packetevents var, klasöre eklenince çözülür.

## 3. WorldGuard ↔ FastAsyncWorldEdit

**FAWE `plugin.yml` içinde `provides: [ WorldEdit ]` var: evet.** Ayrıca `name: FastAsyncWorldEdit`, `load: STARTUP`, `api-version: 1.21`, `softdepend: [ Vault ]`, `loadbefore: [ WorldGuard, PlotSquared ]`. WorldGuard 7.0.19 (`7.0.19+2400-f395a16`) `depend: [WorldEdit]` ve `api-version: "26.2"` bildiriyor; yani FAWE yüklüyken WorldGuard, WorldEdit bağımlılığını FAWE üzerinden karşılar ve FAWE'den sonra yüklenir (`loadbefore` bunu garanti eder).

**Logdaki hata neden oldu:** 20:10 açılışında `plugins` klasöründe 14 eklenti vardı ve FAWE jar'ı yoktu. Paper'ın `ModernPluginLoadingStrategy`'si WorldGuard'ın `depend` listesindeki `WorldEdit` adını sağlayan bir eklenti bulamadı:

```
[ModernPluginLoadingStrategy] Could not load 'plugins\worldguard-bukkit-7.0.19.jar' in 'plugins'
org.bukkit.plugin.UnknownDependencyException: Unknown/missing dependency plugins: [WorldEdit].
```

WorldGuard sağlayıcısı düştüğü için, ona `depend` eden WorldGuardEvents ve WorldGuardExtraFlags da aynı yükleyici aşamasında `Unknown/missing dependency plugins: [WorldGuard]` ile düştü. Yani üç hatanın tek kök nedeni FAWE'nin (WorldEdit sağlayıcısının) klasörde olmamasıdır; WorldGuard 26.2'ye uyumsuz değildir (api-version 26.2). Sunucu klasöründe `plugins/FastAsyncWorldEdit/` yapılandırma klasörü olması, FAWE'nin daha önce kurulu olduğunu, bu açılışta jar'ın çıkarıldığını gösterir.

**Çözüm adımları:**

1. `FastAsyncWorldEdit-Paper-2.15.5-SNAPSHOT.jar` dosyasını `plugins/` içine koy. Ayrıca bir `WorldEdit` jar'ı **koyma** (FAWE onun yerine geçer; ikisi birlikte çakışır).
2. `worldguard-bukkit-7.0.19.jar`, `WorldGuardEvents-1.18.1.jar`, `WorldGuardExtraFlags.jar` aynen kalsın; yeniden adlandırma veya ek bağımlılık gerekmez.
3. Sunucuyu başlat. Logda şu sırayı ara: `[FastAsyncWorldEdit] Enabling ...` -> `[WorldGuard] Enabling WorldGuard 7.0.19...` -> WorldGuardEvents ve WorldGuardExtraFlags etkinleşmesi. `UnknownDependencyException` satırı olmamalı.
4. Konsolda `plugins` ve `version WorldEdit` (cevabın FastAsyncWorldEdit olması gerekir), `wg version` ile doğrula.
5. FAWE açılışta kendini kapatırsa (sürüm/adaptör mesajı): FAWE jar'ında `v26_1` ve `v26_2` adaptör paketleri var; hata bu paketlerin yüklenmemesi veya NMS uyumsuzluğu olur. O zaman 26.2-129'a uygun daha yeni bir FAWE derlemesi gerekir (bu ortamda doğrulanamadı).
6. WorldGuard'ın istediği WorldEdit API sürümü ile FAWE 2.15.5'in sağladığı sürümün uyumu bu ortamda doğrulanamadı (`Bilinmiyor`); ilk açılıştaki WorldGuard hata satırı bunu gösterir.

Not: Paper'ın `provides` adlarını bağımlılık grafiğinde saymasına dayanıyorum; bu davranış bu ortamda çalıştırılarak doğrulanmadı, adım 3'teki log ile doğrulanır. Sunucu 26.1'e indirilirse WorldGuard (`api-version "26.2"`) yüklenmez.

## 4. Yinelenen / çakışan işlevler

Aynı kaynağı iki eklenti yönetirse sorun çıkar; yalnız örtüşenler listelendi. Satırlar eklenti açıklamalarından ve depend/softdepend ilişkilerinden çıkarıldı; çalışma anı davranışı test edilmedi (kesin çakışma değil, **aday** çakışma).

| İşlev | Eklentiler | Çakışma türü | Öneri |
|---|---|---|---|
| Ekonomi (Vault sağlayıcısı) | EssentialsX (Essentials), ExcellentEconomy; kullanıcılar: Vault, UltimateShop, Jobs, AxSellwands, PlayerAuctions, AxTrade, NotBounties, VotingPlugin | İki ekonomi sağlayıcısı Vault'a kayıt olur; bakiyeler ayrı tutulur. **Öncelik: yüksek** | Vault Akçe sağlayıcısını tasarıma göre tek eklentiye bağla (`docs/DURUM_ANALIZI.md`); diğerinin ekonomisini kapat, `/vault-info` ile doğrula |
| Claim / koruma | UltimateClaims, WorldGuard (+WGEvents, WGExtraFlags), ProtectionLib (API) | Claim ve bölge aynı bloğa farklı kural koyar; UltimateClaims `loadbefore: WorldGuard` | İkisinin kapsadığı dünyaları ayır; ProtectionLib yalnız sorgu API'si, çakışma değil |
| Hologram | FancyHolograms; AT-PinataParty ve UltimateTimber yerleşik armor stand kullandı (log); UltimateClaims DecentHolograms, UltimateShop FancyHolograms/DecentHolograms softdepend'i taşır | Gerçek ikilem yok (tek hologram eklentisi: FancyHolograms); FancyHolograms yokken iki eklenti yerleşik armor stand kullandı | FancyHolograms eklenince armor stand hologramlarının yinelenmediğini kontrol et; ayrıca DecentHolograms ekleme |
| Paket kütüphanesi | ProtocolLib, packetevents (ayrıca ForcePack ve Ax* eklentilerinde gömülü kopyalar) | İki bağımsız paket enjeksiyonu; aynı paketi iki dinleyici işler, yükleme sırası önemli (ViaVersion `loadbefore ProtocolLib`) | İkisi de gerekli: Orebfuscator/WGExtraFlags ProtocolLib, AuthMe/AuraSkills(isteğe bağlı) packetevents ister. Beraber açıp paket hatası izle |
| Sohbet biçimi / sohbet | LPC (LuckPerms sohbet biçimi), InteractiveChat, ChatColor2, ChatEmojis, EternalTags | Sohbet olayını biçimlendiren birden çok eklenti (LPC biçim, InteractiveChat içerik, ChatColor2 renk); olay önceliği sırası sonucu belirler | Biçimi tek eklenti belirlesin; sırayla aç, `/rtp`/sohbet testi yap |
| Yetenek / meslek / görev XP | Jobs, AuraSkills, Quests, ODailyQuests, EvenMoreFish (Jobs/AuraSkills kancası) | Aynı eylem (kırma, balık) birden çok ödül/XP üretir; para ve XP şişer | Hard Survival `denge.yml` değerleriyle hizala; çifte ödüllerden birini kapat |
| Dükkân / satış | UltimateShop, AxSellwands, PlayerAuctions, AxTrade | UltimateShop ve AxSellwands sistem fiyatıyla satın alır (iki fiyat kaynağı); PlayerAuctions ve AxTrade oyuncu-oyuncu ticaret (fiyat serbest) | Sistem satış fiyatını tek kaynaktan (Hard Survival `denge.yml` -> `generator.py`) ver |
| Işınlanma / ev / warp | EssentialsX (home, warp, tpa), EssentialsXSpawn, PlayerWarps, BetterRTP, Multiverse-Core (+NetherPortals) | /warp ve /spawn komut adı çakışması; Essentials ile PlayerWarps aynı kavramı yönetir | Komut önceliğini `commands.yml`/izinlerle ayır; PlayerWarps oyuncu warp'ı, Essentials yönetici warp'ı olsun |
| Sandık / ödül | ExcellentCrates, CrazyVouchers, ItemJoin, DeluxeMenus (katılış eşyası) | Katılışta eşya verme ve ödül dağıtma örtüşür | Katılış eşyasını yalnız ItemJoin veya DeluxeMenus'e ver |
| Olay / komut betiği | Skript (+SkBee), ConditionalEvents, DeluxeMenus eylemleri | Aynı olaya iki betik motoru tepki verebilir | Her olayın sahibini belirle; Skript yalnız `sohbetsil (1).sk` etkin |
| AFK / uyku | AxAFKZone, EssentialsX (AFK), SleepMost | AFK ve uyku sayımı birbirini etkiler (AFK oyuncular uyku oylamasını saymamalı) | SleepMost, Essentials softdepend'i taşır: AFK oyuncuların uyku oylamasında sayılıp sayılmadığını denetle |
| Ölüm / mezar / savaş | DeathMessages, AxGraves, CombatLogX | Ölüm olayında üç eklenti işlem yapar (mesaj, mezar, savaş günlüğü) | PlayerDeathEvent önceliklerini ve mezar/mesaj sırasını test et (DeathMessages CombatLogX softdepend'i taşır) |

Çakışma olmayanlar (karıştırılmasın): ViaVersion/ViaBackwards (protokol), Votifier/VotingPlugin (oy alma/ödül), FAWE (WorldEdit'in yerine geçer, tek başına), PlaceholderAPI/RocketPlaceholders (genişletme).

## 5. Önerilen açılış testi sırası (26.2'de ikiye bölme planı)

Amaç: 85 eklentiyi tek seferde açıp hata aramak yerine, her turda yalnız bir grup ekleyip hatayı en çok ~7 adımda (log2 85) tek eklentiye indirmek. Gruplar risk ve bağımlılık sırasına göre dizildi; her grubun zorunlu bağımlılıkları kendinden önceki turlarda (veya aynı grupta) bulunur (betikle doğrulandı).

**Kurallar (her tur için):**

1. Test, sunucu klasörünün **kopyasında** yapılır; `plugins/` içine yalnız o turun jar'ları eklenir (önceki turlar yerinde kalır). Yapılandırma klasörleri bozulursa kopya silinir.
2. Tur "geçti" sayılır: `Done (` satırı gelir, `Could not load`, `UnknownDependencyException`, `Error occurred while enabling` ve eklenti adı geçen `ERROR`/stack trace yok, `/plugins` listesinde grup tamamen yeşil, 2 dakika boşta bekledikten sonra yeni hata yok, bir oyuncu girişi ve `/rtp` benzeri tek komut sorunsuz.
3. Tur **kalırsa ikiye böl:** grubu bağımlılık sırasına göre (kütüphane önce) iki yarıya ayır, önce 1. yarıyı ekle. 1. yarı kalırsa onu böl; geçerse 2. yarıyı ekle. İki yarı tek başına geçip birlikte kalıyorsa sorun bir **etkileşimdir**: §4'teki çiftleri (ProtocolLib+packetevents, Essentials+ExcellentEconomy, LPC+InteractiveChat, UltimateClaims+WorldGuard, Jobs+AuraSkills) tek tek aç/kapat.
4. Kırılan eklenti bulunursa listeden çıkarılıp tur sürdürülür; sürüm güncelleme veya kaldırma kararı sonra verilir. Turlar arasında log dosyası `turX.log` adıyla saklanır.

| Tur | Grup (üye sayısı) | Eklentiler | Neden bu sırada / neye bak |
|---|---|---|---|
| 0 | Taban (0) | boş `plugins/` | Yalnız Paper 26.2-129 + Java 25 açılışı; "Done" ve oyuncu girişi |
| A | Kanıtlı (11) | Vault, ViaVersion, ViaBackwards, BlueSlimeCore, UltimateTimber, sleep-most, LagFixer, DeathMessages, BetterRTP, AuthMe, AT-PinataParty | 20:10 logunda 26.2-129'da zaten etkinleşti: gerileme tabanı. AuthMe packetevents uyarısı beklenir |
| B | FAWE -> WorldGuard zinciri (4) | FastAsyncWorldEdit, WorldGuard, WorldGuardEvents, WorldGuardExtraFlags | Asıl hata kaynağı (§3). FAWE `provides: WorldEdit`; sıra FAWE, WorldGuard, WGEvents, WGExtraFlags. WGExtraFlags ProtocolLib'i C turunda bulur (softdepend) |
| C | Çekirdek API / kütüphane (11) | LuckPerms, PlaceholderAPI, ProtocolLib, packetevents, nightcore, CMILib, Essentials, EssentialsSpawn, Multiverse-Core, Multiverse-NetherPortals, MiniMOTD | Sonraki turların bağımlılık kökleri: izin, placeholder, paket kütüphaneleri, nightcore, CMILib. ProtocolLib ve packetevents birlikte açılır (§4 çakışma çifti) |
| D | Düşük risk, 26.2 adaptörlü, NMS-yoğun (11) | TAB, FancyHolograms, Citizens, MythicMobs, ModelEngine, UltraCosmetics, InteractionVisualizer, InteractiveChat, SkinsRestorer, ForcePack, ExcellentCrates | Düşük ama en çok NMS/paket kullananlar: kırılırsa ilk burada kırılır. Yarılar: D1 = TAB, FancyHolograms, Citizens, MythicMobs, ModelEngine, UltraCosmetics; D2 = InteractionVisualizer, InteractiveChat, SkinsRestorer, ForcePack, ExcellentCrates |
| E | Düşük risk, saf API (21) | AuraSkills, BackpackPlus, ChatColor2, ChatGames, Chunky, ConditionalEvents, DungeonDoors, EvenMoreFish, ExcellentEconomy, ItemJoin, Jobs, LPC, NotBounties, ODailyQuests, PlayerAuctions, PlayerProfiles, Topper, UltimateShop, VoidSpawn, VotingPlugin, xApocalypse | Doğrudan NMS yok (yalnız Bukkit/Paper API, bazılarında CraftBukkit yansıması); toplu eklenir. Kalırsa yarılar: E1 = AuraSkills, BackpackPlus, ChatColor2, ChatGames, Chunky, ConditionalEvents, DungeonDoors, EvenMoreFish, ExcellentEconomy, ItemJoin, Jobs; E2 = LPC, NotBounties, ODailyQuests, PlayerAuctions, PlayerProfiles, Topper, UltimateShop, VoidSpawn, VotingPlugin, xApocalypse |
| F | Orta risk (17) | AxAFKZone, AxGraves, AxSellwands, AxTrade, CrazyVouchers, DeluxeMenus, EternalTags, Infiniteannouncements, RocketPlaceholders, PlayerWarps, FurnitureLib, DiceFurniture, Skript, SkBee, SnakeYamlBase64Uyum, UltimateClaims, CombatLogX | Her biri için gerekçe §1 tablosunda. Kalırsa yarılar: F1 = AxAFKZone, AxGraves, AxSellwands, AxTrade, CrazyVouchers, DeluxeMenus, EternalTags, Infiniteannouncements, RocketPlaceholders; F2 = PlayerWarps, FurnitureLib, DiceFurniture, Skript, SkBee, SnakeYamlBase64Uyum, UltimateClaims, CombatLogX. Skript açılınca `sohbetsil (1).sk` yüklendi mi bak; BlueSlimeCore -> CombatLogX, FurnitureLib -> DiceFurniture, Skript -> SkBee birlikte kalmalı |
| G | Bilinmiyor (8) | BestTools, Bloons, ChatEmojis, FancyGlow, ProtectionLib, Quests, RaidSkins, Votifier | Hiçbir 26.x kanıtı yok: tahmin yok. Toplu ekle, kalırsa 4+4 böl |
| H | Yüksek risk (2) | Orebfuscator, ExcellentEnchants | Tek tek ekle (Orebfuscator: ProtocolLib C'den gelir; ExcellentEnchants: nightcore C'den gelir). Beklenen kırılma: ExcellentEnchants `RegistryHack` / Orebfuscator NMS (v26_1 yalnız) |

Toplam: 85 eklenti, 8 tur (A-H) + taban. Her tur geçerse tüm sunucu en az 9 açılışta doğrulanmış olur; bir tur kalırsa en kötü durumda ek ceil(log2 n) açılış gerekir (D için 4, E ve F için 5, G için 3).

**İkiye bölme örneği (E grubu, 21 üye):** E tamamı kaldı -> E1 (11) geçti, E2 (10) eklendi, kaldı -> E2 ikiye bölünür (5+5) -> kalan yarı yine ikiye -> ... en çok 5 ek açılışta tek eklenti bulunur.

Test sonrası: geçen ve kalan eklentileri bu belgedeki "26.2 risk" sütununa işleyip "Not" sütununa tarih ve build numarası yazın; Düşük/Orta/Yüksek değerleri bu turlar tamamlanınca gerçek sonuçla değiştirilmelidir.
