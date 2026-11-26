# HARD SURVIVAL ◆ Kurulum Rehberi

> Sürüm: Gün 7 teslimi · 25.11.2026, kararlar 26.11.2026 (`docs/KARARLAR_UYGULAMA.md`) · Paper 26.2 (build 129) · Java 25
> Bu paket, sunucudaki **mevcut eklentilerle** çalışır; yeni eklenti gerekmez. Canlı dosyalarınız değiştirilmedi:
> tüm içerik `plugins/_HardSurvival-Paket/` altındadır, kopyalamayı siz yaparsınız.
> Tasarım: `01_TASARIM_BELGESI.md` · 7 günün özeti ve eski → yeni değerler: `DEGISIKLIKLER.md` ·
> bekleyen kararlar ve ölçümler: `docs/SONRAKI_ADIMLAR.md` · mevcut oyuncular: `docs/GECIS.md`.

**Kurulum sırası (tek bakışta).** Her adımın ayrıntısı aynı numaralı bölümdedir.

| Sıra | Adım | Sunucu | Bölüm |
|---|---|---|---|
| 1 | Ön koşulları denetleyin; PlaceholderAPI genişletmelerini indirin; `lp export` ve `lp group default permission info` çıktısını saklayın | açık | §0, §1, §2 |
| 2 | Duyuru, `whitelist on`, `save-all`, `stop`; `plugins/` tam yedeği | kapalı | §0 |
| 3 | Dosyaları kopyalayın (tablo) ve yamaları elle birleştirin (Multiverse yaması hariç) | kapalı | §3 |
| 4 | Sunucuyu açın (`whitelist on` sürsün), logu denetleyin | açık | §3, §7 adım 1–5 |
| 5 | LuckPerms: çağ grupları, sonra portal izinleri, sonra doğrulama | açık | §4 |
| 6 | Multiverse `enforce-access` yaması ve `/mv reload` (LuckPerms'ten SONRA) | açık | §4 |
| 7 | Dünya ayarları | açık | §5 |
| 8 | Mevcut oyuncular için kararınızı uygulayın (karar yoksa seçenek C geçerlidir) | açık | §8 |
| 9 | Tam yeniden başlatma, duman testi, `whitelist off` | açık | §6, §7 |

---

## 0 · Ön koşullar ve yedek

### 0.1 Ön koşullar

| Koşul | Beklenen | Nasıl denetlenir | Sorun |
|---|---|---|---|
| Sunucu | Paper 26.2 (build 129), Java 25 | konsol: `version` | — |
| WorldEdit | `FastAsyncWorldEdit-Paper-2.15.5-SNAPSHOT.jar` `plugins/` içinde. **Ayrı bir WorldEdit jar'ı OLMAMALI** (FAWE `provides: WorldEdit` ile WorldGuard'ın bağımlılığını karşılar; ikisi birlikte çakışır) | `version WorldEdit` → FastAsyncWorldEdit; `wg version` | S3 |
| Vault ekonomisi (⛃ Akçe) | **Essentials** sağlar. ExcellentEconomy yalnızca Altın (`coins`), Ruh (`souls`) ve yeni Kadim Parça (`parca`) birimlerini tutar | `/vault-info` → ekonomi: Essentials | S2 |
| `currencies/money.yml` | **OLUŞTURULMAZ.** Oluşturulursa ExcellentEconomy Vault'u daha yüksek öncelikle devralır, Essentials bakiyeleri görünmez olur ve `eco take` ölüm cezası ile tüm `eco give` ödülleri yanlış hesaba gider | `ls plugins/ExcellentEconomy/currencies` → yalnızca `coins.yml`, `souls.yml` (kurulumdan sonra `parca.yml` de) | S2 |
| Sürümler | LuckPerms 5.5.85, Essentials 2.22.1-dev+25, ExcellentEconomy 2.8.0, Jobs 5.2.6.6, DeluxeMenus 1.14.1, UltimateShop 5.0.2 (free sürüm), ConditionalEvents 4.80.1, MythicMobs 5.13.0, Multiverse-Core 5.8.1, PlaceholderAPI 2.12.3 | `/version <eklenti>` | S55 |
| Alt sürüm farkı | Paket bu sürümlerin jar'larına göre doğrulandı (`docs/UYUMLULUK.md`). Farklı sürümde anahtar adları değişmiş olabilir; üretici canlıda olmayan anahtar yazmaz, durur | `python3 kaynak/generator.py` | — |
| 26.2 riski bilinen eklentiler | Orebfuscator ve ExcellentEnchants yalnızca 26.1 NMS modülü içeriyor; açılmazlarsa paketin geri kalanını etkilemez | açılış logu | S16 |

### 0.2 Yedek

Sunucu **kapalıyken**, `plugins/` klasörünün tam kopyası:
```
mkdir -p _duzenleme-yedekleri/hs-oncesi-$(date +%F)/config
cp -a plugins _duzenleme-yedekleri/hs-oncesi-$(date +%F)/
# sunucu kökü dosyaları (duzeltmeler/_sunucu_koku/ bunların yerine geçer; geri alma $YEDEK/../ yolunu kullanır)
cp -a bukkit.yml server.properties spigot.yml start.bat _duzenleme-yedekleri/hs-oncesi-$(date +%F)/
cp -a config/paper-global.yml config/paper-world-defaults.yml _duzenleme-yedekleri/hs-oncesi-$(date +%F)/config/
```
Sunucu **kapanmadan önce**, açıkken (dosyalar `plugins/LuckPerms/` içine yazılır ve yedeğe girer):
```
lp export hs-oncesi
lp group default permission info
```
İkinci komutun çıktısını bir not dosyasına yapıştırın: geri alma sırasında default grubun kurulumdan önceki hâliyle karşılaştırılır.
Dünya klasörlerine bu paket dokunmaz.

---

## 1 · PlaceholderAPI genişletmeleri

Sunucu açıkken, konsolda:
```
papi ecloud download Player
papi ecloud download Vault
papi ecloud download Statistic
papi ecloud download Math
papi ecloud download LuckPerms
papi reload
```
`LuckPerms` genişletmesini ödül menüleri kullanır (`%luckperms_…%`), canlıda zaten varsa atlayın. Jobs, AuraSkills ve ExcellentEconomy
kendi yer tutucularını kaydeder. Doğrulama (oyunda; tam liste duman testi adım 5):
```
/papi parse me %excellenteconomy_balance_raw_souls%
/papi parse me %jobsr_user_totallevels%
/papi parse me %statistic_hours_played%
/papi parse me %auraskills_power%
```
Herhangi biri sayı döndürmüyorsa doğru adı `kaynak/denge.yml → placeholder:` bölümüne yazıp `python kaynak/generator.py` çalıştırın;
tüm menüler yeniden üretilir (S58).

## 2 · Ekonomi sağlayıcısını teyit edin

`/vault-info` Vault ekonomisini **Essentials** olarak göstermelidir. Bu durumda `denge.yml → olum.komut = eco take %player% {miktar}`
varsayılandır ve değiştirilmez. `money.yml` oluşturmayın (§0.1). Essentials dışında bir sağlayıcı görünüyorsa kurulumu durdurun:
önce `ExcellentEconomy/currencies/money.yml` dosyasını kaldırıp yeniden başlatın, sonuç değişmezse SORUNLAR S2'ye bakın.

---

## 3 · Dosyaları kopyalayın

Sunucu kapalı, `whitelist on` açık. **İsteğe bağlı (önerilir):** canlı config'ler depodaki kopyadan (24.11.2026 içe aktarımı)
sonra değiştiyse, "üzerine yaz" dosyaları bu değişiklikleri silmesin diye üreticiyi canlı config'lerle yeniden çalıştırın:
```
SUNUCU_PLUGINS=<sunucu>/plugins python kaynak/generator.py
```
(Paket `plugins/_HardSurvival-Paket/` içindeyse `SUNUCU_PLUGINS` gerekmez; varsayılan bir üst klasördür. Gerekli: Python 3, PyYAML.)
Temel alınan canlı dosya yoksa üretici hiçbir şey yazmadan hata verir.

**Kopyalama tablosu.** *Kaynak* paket köküne göredir (`plugins/_HardSurvival-Paket/`), *Hedef* sunucunun `plugins/` klasörüne göredir.
Tür: **yeni** (hedefte dosya yok) · **üzerine yaz** (hedefteki dosya değişir; yedeğiniz var) · **yama** (üzerine YAZMAYIN, §3.2 ile elle birleştirin) ·
**konsol** (LuckPerms komut dosyası, §4). Tabloyu `python3 araclar/kurulum_tablo_denetimi.py` paketle karşılaştırır.

### 3.1 Dosya tablosu

**Dükkân, satış ve meslekler**

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `plugins/UltimateShop/shops/hs_*.yml` | 6 | `UltimateShop/shops/` | yeni | bloklar, bloklar_2, çiftlik, ganimet, madenler, odun |
| `plugins/UltimateShop/shop_menu_templates/hs-sablon-hs_*.yml` | 6 | `UltimateShop/shop_menu_templates/` | yeni | dükkân sayfası başına şablon; paketin eski sürümünden `hs-sablon.yml` kaldıysa silin |
| `plugins/UltimateShop/menus/hs-carsi.yml` | 1 | `UltimateShop/menus/hs-carsi.yml` | yeni | `/shop menu hs-carsi` |
| `plugins/UltimateShop/sell_sticks/{A,B,C}.yml` | 3 | `UltimateShop/sell_sticks/` | üzerine yaz | çarpan 1,2 / 1,3 / 1,5 → 0,9 (kullanım sayısı canlıdan); free sürümde çubuk hiç çalışmaz (S55, S66) |
| `plugins/AxSellwands/prices.yml` | 1 | `AxSellwands/prices.yml` | üzerine yaz | asa fiyatları tabana (dükkân taban fiyatının %30'u) çekildi; zümrüt satılamaz (S32) |
| `plugins/Jobs/jobs/{brewer,builder,crafter,digger,enchanter,explorer,farmer,fisherman,hunter,lumberjack,miner,weaponsmith}.yml` | 12 | `Jobs/jobs/` | üzerine yaz | canlıdan türetildi (J6, S23): yalnızca ödeme/XP (`income`, `points`, `experience`, ilerleme denklemleri, `max-level` 100) değişti; ad, açıklama, GUI, bölümler canlıdaki gibi. Çiftçi ekinleri olgunluk sonekli (`wheat-7` …; S11, S22); hunter MythicMobs emekleri. `none.yml` paket dışı |
| `plugins/AuraSkills/xp_requirements.yml` | 1 | `AuraSkills/xp_requirements.yml` | üzerine yaz | yetenek XP eğrisi |

**Yaratıklar, para birimleri, olaylar ve menüler**

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `plugins/MythicMobs/config/config-mobs.yml` | 1 | `MythicMobs/config/config-mobs.yml` | üzerine yaz | canlıdan türetildi: yalnızca `ScalingEquations`, `WorldScaling` dünyaları, `DoPerPlayerDropsByDefault`; yorumlar ve öteki anahtarlar korunur |
| `plugins/MythicMobs/{mobs,skills,items,randomspawns}/hs_*.yml` | 4 | `MythicMobs/{mobs,skills,items,randomspawns}/` | yeni | elit yaratıklar, yetenekleri, Kadim eşyalar, gece doğma |
| `plugins/MythicMobs/mobs/bosses.yml` | 1 | `MythicMobs/mobs/bosses.yml` | üzerine yaz | canlıdan türetildi: yalnızca boss Ruh ödülü 4 000 / 5 000 → 300 / 500 ✧ (son vuruşa, S27; `kararlar.S27_boss_ruh`). `duzeltmeler/MythicMobs/skills/bosses.yml` ayrı dosyadır (S17) |
| `plugins/ExcellentEconomy/currencies/parca.yml` | 1 | `ExcellentEconomy/currencies/parca.yml` | yeni | Kadim Parça (⚜) birimi; yeniden başlatma ister (§6) |
| `plugins/ExcellentEconomy/currencies/souls.yml` | 1 | `ExcellentEconomy/currencies/souls.yml` | üzerine yaz | canlıdan türetildi: yalnızca `Symbol`, `Format`, `Icon`, `Transfer_Allowed`; `Prefix` ve yorumlar korunur |
| `plugins/ConditionalEvents/events/hs_*.yml` | 2 | `ConditionalEvents/events/` | yeni | `hs_sistem.yml` (ilk giriş, ölüm cezası, çağ kapıları), `hs_mesajlar.yml` (Bakır Çağı ticaret kilidi reddi, komut ücreti bildirimleri); PlaceholderAPI `Player`, `Vault`, `Math` gerekir |
| `plugins/DeluxeMenus/gui_menus/hardsurvival/*.yml` | 3 | `DeluxeMenus/gui_menus/hardsurvival/` | yeni | `caglar.yml`, `kadim_tezgah.yml`, `rehber.yml` (yeni oyuncu rehberi, `/rehber`) |
| `plugins/DeluxeMenus/config.YAMA.yml` | 1 | `DeluxeMenus/config.yml` | yama | `gui_menus:` altına 3 kayıt ekleyin (§3.2) |

**Ödüller (Gün 3, tasarım §12).** Hepsi canlı dosyadan türetildi, yalnızca ödül değerleri değişti. Eski → yeni: `docs/GUN3_ODUL_DEGISIKLIKLERI.md`,
`veri/odul_degisiklikleri.csv`. Bu dosyaları **sunucu kapalıyken** kopyalayın; ExcellentCrates ve CrazyVouchers kendi dosyalarını yeniden kaydedebilir.

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `plugins/Quests/quests/*.yml` | 417 | `Quests/quests/` | üzerine yaz | her dosyada yalnızca `eco give` satırı ve lore'daki "Ödül" satırı değişti; 25 battlepass görevi pakette yok, canlıdaki gibi kalır |
| `plugins/ODailyQuests/quests/{easy,medium,hard}.yml` | 3 | `ODailyQuests/quests/` | üzerine yaz | `reward.amount` ve lore'daki ödül satırı; S59 metin düzeltmesi de içinde (S68) |
| `plugins/ODailyQuests/config.YAMA.yml` | 1 | `ODailyQuests/config.yml` | yama | `reroll_only_if_not_achieved: true`, `reroll_maximum: 1` (S33) |
| `plugins/ExcellentCrates/crates/{vote,sunshine,blaze,oceanic,amethyst}.yml` | 5 | `ExcellentCrates/crates/` | üzerine yaz | para ve eşya adetleri, çağı atlatan eşyalara `Required_Permissions: [hs.cag.N]`, `Name`/`Description` sayıları, oceanic'teki `coins give Shanvir` hatası (S28) |
| `plugins/DeluxeMenus/gui_menus/rewards/{rewards,ranked_rewards}.yml` | 2 | `DeluxeMenus/gui_menus/rewards/` | üzerine yaz | yalnızca akçe miktarları (komut ve lore) |
| `plugins/DeluxeMenus/gui_menus/battlepass/rewards_{1,2,3}.yml` | 3 | `DeluxeMenus/gui_menus/battlepass/` | üzerine yaz | yalnızca akçe miktarları |
| `plugins/DeluxeMenus/gui_menus/jobs/info/{brewer,builder,crafter,digger,enchanter,explorer,farmer,fisherman,hunter,lumberjack,miner,weaponsmith}.yml` | 12 | `DeluxeMenus/gui_menus/jobs/info/` | üzerine yaz | meslek bilgi menüleri: yalnızca `%math%` ödeme ifadeleri yeni denkleme ve taban değerlere çevrildi (J6); `Jobs/jobs/` ile birlikte kurun |
| `plugins/EvenMoreFish/config.yml` | 1 | `EvenMoreFish/config.yml` | üzerine yaz | yalnızca `economy.vault.multiplier` (1,0 → 0,322) ve `exploits.afk-fishing.enabled` (false → true, S31) |
| `plugins/AT-PinataParty/config.yml` | 1 | `AT-PinataParty/config.yml` | üzerine yaz | `pinata.hit-chance` %35 → %10 (S30), çağı atlatan eşyaların Akçe karşılığı, `eco give` miktarları; S59 metin düzeltmesi de içinde (S68) |
| `plugins/ChatGames/rewards.yml` | 1 | `ChatGames/rewards.yml` | üzerine yaz | olmayan `common` kasası yerine kazanana 15 ⛃ (S34) |
| `plugins/AxAFKZone/zones/afk.yml` | 1 | `AxAFKZone/zones/afk.yml` | üzerine yaz | `reward-time-seconds` 600 → 2 700, adetler, elmasa çağ izni, anahtar ödülü kaldırıldı; liste içindeki yorum satırları düşer; S59 metin düzeltmesi de içinde (S68) |
| `plugins/CrazyVouchers/codes/Starter-Money.yml` | 1 | `CrazyVouchers/codes/Starter-Money.yml` | üzerine yaz | sabit 10 000 → 450 ⛃, rastgele miktarlar ölçeklendi; kod kapatıldı (`options.enabled: false`, S26; `kararlar.S26_baslangic_kodu_acik`) |

**Yutaklar (Gün 4, tasarım §13).** Hepsi canlı dosyadan türetildi; yalnızca değeri değişen anahtarlar yazıldı. Eski → yeni:
`docs/GUN4_GIDER_DEGISIKLIKLERI.md`, `veri/yutak_degisiklikleri.csv`; bütçe: `veri/yutak_butcesi.csv`.

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `plugins/PlayerAuctions/config.yml` | 1 | `PlayerAuctions/config.yml` | üzerine yaz | satış ve teklif kesintisi %5 (yakılır), ilan ücreti fiyatın %1'i, en az 5 ⛃ |
| `plugins/AxTrade/currencies.yml` | 1 | `AxTrade/currencies.yml` | üzerine yaz | yalnızca `currencies.Vault.tax` (10 → 5) |
| `plugins/NotBounties/settings/money.yml` | 1 | `NotBounties/settings/money.yml` | üzerine yaz | yalnızca `bounty-tax` (0,0 → 0,05) |
| `plugins/NotBounties/config.yml` | 1 | `NotBounties/config.yml` | üzerine yaz | yalnızca `bounty-whitelist.cost` (10 → 35) |
| `plugins/PlayerWarps/config.yml` | 1 | `PlayerWarps/config.yml` | üzerine yaz | oluşturma 1 800 ⛃ (FIXED), ad ve taşıma 180, öne çıkarma 7 200, giriş ücreti tavanı 70 |
| `plugins/BetterRTP/economy.yml` | 1 | `BetterRTP/economy.yml` | üzerine yaz | varsayılan fiyatlar (grup izni olmayanlar): 540 / 1 100 / 1 600 |
| `plugins/UltimateClaims/config.yml` | 1 | `UltimateClaims/config.yml` | üzerine yaz | `PowerCell Economy Value` 1 → 0,0715 (chunk başına dakikalık), `Cost Equation` NONE → DEFAULT |
| `plugins/UltimateClaims/items.yml` | 1 | `UltimateClaims/items.yml` | üzerine yaz | yakıt dakikaları emek değerinden: demir 43, elmas 427, netherit 16 317 |
| `plugins/BetterRTP/config.YAMA.yml` | 1 | `BetterRTP/config.yml` | yama | 6 çağ grubu `PermissionGroup.Groups` listesinin sonuna; `guardian`, `champion` canlıdakinin yerine (Priority 7 / 8 + Price, S43) |
| `plugins/Essentials/config.YAMA.yml` | 1 | `Essentials/config.yml` | yama | `sethome-multiple` (`default: 2` dahil, S40) ve `command-costs` bölümleri, `min-money: 0` (S44) |
| `plugins/UltraCosmetics/config.yml` | 1 | `UltraCosmetics/config.yml` | üzerine yaz | canlıdan türetildi: yalnızca `Attribute-Bonus.{EMOTES,HATS}.GENERIC_ARMOR` 2 → 0 (para ile güç kalktı, S39) |
| `plugins/PlayerAuctions/lang/tr_TR.yml` | 1 | `PlayerAuctions/lang/tr_TR.yml` | üzerine yaz | canlıdan türetildi: yalnızca `lang.no-permission.pa.{purchase,bid}` eklendi (Bakır Çağı'na yönlendiren metin, S57) |
| `plugins/NotBounties/language.yml` | 1 | `NotBounties/language.yml` | üzerine yaz | canlıdan türetildi: yalnızca `no-permission` metni (kelle ödülü Bakır Çağı'nda açılır, S57) |
| `plugins/Jobs/generalConfig.YAMA.yml` | 1 | `Jobs/generalConfig.yml` | yama | vergi, saatlik limit, dinamik ödeme, blok koruması, `max-jobs` (S12) |

Kozmetik menüleri (`DeluxeMenus/gui_menus/{cosmetics,tags,toolskins,petshop,furniture}`) çapaya bağlandı ama canlı fiyatlar çapadan %1'den az
saptığı için değişmedi; pakette bu menüler yoktur, canlıdakiler kalır (`veri/kozmetik_fiyatlari.csv`).

**Bağımsız düzeltmeler (`duzeltmeler/`, Gün 2).** Ayrıntı: `duzeltmeler/BENIOKU.md`. Kök klasör `plugins/` karşılığıdır.

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `duzeltmeler/MythicMobs/skills/bosses.yml` | 1 | `MythicMobs/skills/bosses.yml` | üzerine yaz | 152. satırdaki sekme karakteri silindi, dosya yüklenmiyordu (S17) |
| `duzeltmeler/InteractionVisualizer/config.yml` | 1 | `InteractionVisualizer/config.yml` | üzerine yaz | `Blacklist.List` içinde tırnaksız `*` → `"*"` (S18) |
| `duzeltmeler/InteractionVisualizer/Language_Repo/{sk_SK,zh_CN,zh_TW}/config.yml` | 3 | `InteractionVisualizer/Language_Repo/` | üzerine yaz | aynı düzeltme; yalnızca depo kopyası, canlı davranışı etkilemez, isteğe bağlı (S18) |
| `duzeltmeler/Topper/messages.yml` | 1 | `Topper/messages.yml` | üzerine yaz | bozuk `prefix` (S19) |
| `duzeltmeler/Multiverse-Core/config.YAMA.yml` | 1 | `Multiverse-Core/config.yml` | yama | yalnızca `world.enforce-access: true` (+ açıklama satırı); **LuckPerms izinlerinden SONRA** (§4) |

**Sonraki düzeltme turları (`duzeltmeler/`, S59 metin, iyileştirmeler, açık sorunlar 1).** Ayrıntı: `duzeltmeler/BENIOKU.md`, `docs/METIN_DUZELTMELERI.md`,
`docs/IYILESTIRMELER.md`, `docs/ACIK_SORUNLAR_1.md`. Her dosya canlı dosyanın tam kopyasıdır, yalnızca belgede yazılan satırlar değişti.

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `duzeltmeler/AT-PinataParty/lang/tr_TR.yml` | 1 | `AT-PinataParty/lang/tr_TR.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/AuraSkills/menus/{abilities,leaderboard,level_progression,skills,sources,stat_info,stats}.yml` | 7 | `AuraSkills/menus/` | üzerine yaz | metin (S59) |
| `duzeltmeler/AuraSkills/messages/messages_tr.yml` | 1 | `AuraSkills/messages/messages_tr.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/AxTrade/guis.yml` | 1 | `AxTrade/guis.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/BackpackPlus/localization/tr.yml` | 1 | `BackpackPlus/localization/tr.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/Bloons/{config.yml,balloons/color_pack_example.yml}` | 2 | `Bloons/` | üzerine yaz | metin (S59) |
| `duzeltmeler/ChatColor2/{gui,old-gui}.yml` | 2 | `ChatColor2/` | üzerine yaz | metin (S59) |
| `duzeltmeler/ChatGames/games/{multiple-choice,multiple-choice-orta,multiple-choice-zor,trivia,trivia-orta,trivia-zor}.yml` | 6 | `ChatGames/games/` | üzerine yaz | metin (S59) |
| `duzeltmeler/DeluxeMenus/gui_menus/{coinshop/tags,tags/tags_texts_1,warps/warps}.yml` | 3 | `DeluxeMenus/gui_menus/` | üzerine yaz | metin (S59) |
| `duzeltmeler/EternalTags/tags.yml` | 1 | `EternalTags/tags.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/EvenMoreFish/gui/{journal/fish,sell/confirm}.yml` | 2 | `EvenMoreFish/gui/` | üzerine yaz | metin (S59) |
| `duzeltmeler/ExcellentCrates/lang/{lang_tr,messages_tr}.yml` | 2 | `ExcellentCrates/lang/` | üzerine yaz | metin (S59; `messages_tr.yml` eski biçim, `lang_tr.yml` varken okunmaz) |
| `duzeltmeler/Jobs/locale/messages_tr.yml` | 1 | `Jobs/locale/messages_tr.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/PlayerWarps/categories.yml` | 1 | `PlayerWarps/categories.yml` | üzerine yaz | metin (S59) |
| `duzeltmeler/LagFixer/config.yml` | 1 | `LagFixer/config.yml` | üzerine yaz | hata raporlayıcı kapalı (A4, S65) |
| `duzeltmeler/LagFixer/modules/LagShield.yml` | 1 | `LagFixer/modules/LagShield.yml` | üzerine yaz | `entity_spawn` 19 → 15 (S63) |
| `duzeltmeler/NotBounties/settings/databases.yml` | 1 | `NotBounties/settings/databases.yml` | üzerine yaz | `example-sql` yorumlandı (A7, S65) |
| `duzeltmeler/ViaVersion/config.YAMA-{guvenli,genis}.yml` | 2 | `ViaVersion/config.yml` | yama | ikisinden **biri** (S8, S64) |
| `duzeltmeler/_sunucu_koku/bukkit.yml` | 1 | `../bukkit.yml` | yama | **sunucu kökü** (`plugins/` değil); doğum sınırları (İyileştirmeler) |
| `duzeltmeler/_sunucu_koku/server.properties` | 1 | `../server.properties` | yama | sunucu kökü; kendi `management-server-secret` değerinizi koruyun (S62) |
| `duzeltmeler/_sunucu_koku/spigot.yml` | 1 | `../spigot.yml` | yama | sunucu kökü; `restart-script: start.bat` ve Türkçe mesajlar, `start.bat` ile birlikte (A5, A6) |
| `duzeltmeler/_sunucu_koku/config/paper-global.yml` | 1 | `../config/paper-global.yml` | yama | sunucu kökü `config/`; Türkçe Paper mesajları (A6) |
| `duzeltmeler/_sunucu_koku/config/paper-world-defaults{,.ANTIXRAY}.yml` | 2 | `../config/paper-world-defaults.yml` | yama | ikisinden **biri**; ANTIXRAY Orebfuscator ile birlikte kullanılmaz |
| `duzeltmeler/_sunucu_koku/start.bat` | 1 | `../start.bat` | yeni | sunucu kökü; depoda eski `start.bat` yoktu, kopyalamadan önce sizinkini yedekleyin (S61) |

**LuckPerms komut dosyaları** (konsola sırayla yapıştırılır, kopyalanmaz)

| Kaynak | Adet | Hedef | Tür | Not |
|---|---|---|---|---|
| `kurulum/luckperms_komutlari.txt` | 1 | `LuckPerms konsolu` | konsol | çağ grupları, track, ticaret kilidi ve çağa bağlı sınırlar (§4 adım 1) |
| `duzeltmeler/luckperms_portal_izinleri.txt` | 1 | `LuckPerms konsolu` | konsol | `multiverse.access.*` izinleri (§4 adım 3) |

**Kopyalanmayanlar:** `kaynak/` (üretici ve tek doğruluk kaynağı `denge.yml`), `veri/` (CSV tabloları), `egriler/` (simülasyon grafikleri ve özeti),
`veri_modelleri/`, `kaynak_paketi_GRAINLORD-logo/`, `duzeltmeler/BENIOKU.md` ve bu belgeler. Pakette `plugins/DeluxeMenus/config.yml` artık yoktur;
eski bir kopya elinizdeyse kullanmayın, canlıdaki `survivalmenu1` kaydını siler (S10).

### 3.2 Toplu kopyalama komutları

Sunucu klasöründe (paket `plugins/_HardSurvival-Paket/` içinde):
```
P=plugins/_HardSurvival-Paket
rsync -a --exclude='*.YAMA.yml' $P/plugins/ plugins/
rsync -a --exclude='*.YAMA*.yml' --exclude='BENIOKU.md' --exclude='*.txt' --exclude='/_sunucu_koku' $P/duzeltmeler/ plugins/
```
`*.YAMA*.yml`, BENIOKU, `.txt` ve sunucu kökü dosyaları (`_sunucu_koku/`) bilerek dışarıda kalır. Piñata, AFK bölgesi ve ODailyQuests metin düzeltmeleri artık üretici çıktısının içindedir (`kaynak/temel/` → `plugins/`; S68), `duzeltmeler/` ile `plugins/` arasında ortak dosya yoktur, kopyalama sırası fark etmez
(tablodaki "yama" ve "konsol" satırları; `start.bat` sunucu köküne elle kopyalanır). Dışarıda kalan `.YAMA.yml` dosyalarını okuyarak
aşağıdaki yamaları elle birleştirin:

| Yama | Canlı dosyada yapılacak | Dikkat |
|---|---|---|
| `DeluxeMenus/config.YAMA.yml` | `DeluxeMenus/config.yml → gui_menus:` altına `caglar`, `kadim_tezgah` ve `rehber` kayıtlarını **ekleyin** | Mevcut kayıtlar (`survivalmenu1` dahil) olduğu gibi kalır; doğrulama `/dm list` (S10) |
| `Jobs/generalConfig.YAMA.yml` | `Jobs/generalConfig.yml` içindeki aynı anahtarları güncelleyin: `max-jobs` 3 → 2, `Economy.Taxes`, `Economy.DynamicPayment`, `Economy.Limit.Money`, `ExploitProtections.General.PlaceAndBreak` | Harf durumu Jobs 5.2.6.6 ile birebir: `Taxes.use` ve `DynamicPayment.use` küçük, `Limit.Money.Use` büyük. `GlobalBlockTimer.Place.Timer` en çok 900, `Break.Timer` en çok 60 sn (S12, S21) |
| `Essentials/config.YAMA.yml` | `sethome-multiple:` altına `cag1`…`cag6` ekleyin ve `default: 3` → `2` **değiştirin** (S40; `guardian`, `champion`, `warlord` kalır); `command-costs:` altına 13 bedeli yazın (canlıda boş); `min-money: -10000` → `0` **değiştirin** (S44) | Mevcut oyuncunun 3. evi silinmez, yenisi kurulamaz. `min-money: 0` borçlanmayı kapatır (`essentials.eco.loan` etkisiz) |
| `BetterRTP/config.YAMA.yml` | `BetterRTP/config.yml → PermissionGroup.Groups` listesinin **sonuna** 6 çağ grubunu ekleyin; `guardian` ve `champion` gruplarını yamadaki hâlleriyle **değiştirin** (Cooldown aynı, `Priority` 7 / 8 ve `Price` eklendi) | S43: rütbeli oyuncunun bekleme süresi korunur; fiyatı referans çağın (Demir) fiyatıdır, çünkü rütbe grubu çağı bilemez. `world_the_nether` girdileri olduğu gibi kalır |
| `ODailyQuests/config.YAMA.yml` | `ODailyQuests/config.yml` içinde iki anahtarı güncelleyin | Yeniden çekme ile tekrar ödül alınmasını kapatır (S33) |
| `Multiverse-Core/config.YAMA.yml` | **Şimdi uygulamayın.** §4 adım 4'te, LuckPerms izinlerinden sonra | Dosya canlı `config.yml` ile aynıdır, yalnızca `enforce-access` ve bir açıklama satırı farklıdır; canlı dosya değişmediyse üzerine kopyalamak da olur (CRLF korunur) |

### 3.3 Pakette olmayan, önerilen elle düzenlemeler

Aşağıdakiler SORUNLAR'daki açık maddelerdir; paket bunlara dokunmaz. Kararı siz verirsiniz.

| Madde | Dosya | Düzenleme | Durum |
|---|---|---|---|
| ~~S44~~ | `Essentials/config.yml` | Artık pakette: `Essentials/config.YAMA.yml → min-money: 0` ve LuckPerms `essentials.eco.loan false` | uygulandı (26.11.2026) |
| ~~S26~~ | `CrazyVouchers/codes/Starter-Money.yml` | Artık pakette: `options.enabled: false` | uygulandı (26.11.2026) |
| ~~S39~~ | `UltraCosmetics/config.yml` | Artık pakette: `GENERIC_ARMOR: 0` (`{}` çalışmaz: eklenti varsayılanları geri yazar, `docs/KARARLAR_UYGULAMA.md`) | uygulandı (26.11.2026) |
| S55 | UltimateShop premium | Free sürümde `/shop givesellstick` reddedilir ve çubuk dinleyicisi hiç kaydedilmez (jar); B ve C artık paketten ×0,9 gelir (S66, §2). Premium'a geçerseniz paketteki üç çubuğu kurduğunuzdan emin olun | bilgi |

---

## 4 · LuckPerms ve portal kilidi

**Sıra önemlidir.** Çağ izinleri ve `multiverse.access.*` izinleri ÖNCE verilir, `enforce-access` ayarı SONRA açılır. Aksi hâlde OP olmayan
herkes `world` ve `lobby` dâhil hiçbir dünyaya giremez. Hepsi sunucu açık, `whitelist on` iken yapılır (grup yokken girenler `cag-1` alamaz).

**Önce kontrol (S44, S45).** `lp group default permission info` çıktısında şunlar **olmamalı**: `pa.limit.*`, `pa.purchase`, `pa.bid`,
`essentials.eco.loan`, `playerwarps.settings.setadmission`. Varsa kaldırın (`lp group default permission unset <izin>`) ya da bilinçli kalsın.
**S44 adımı:** ayrıca `lp search essentials.eco.loan` ile izni taşıyan grup ve oyuncuları bulun; çıktıyı not edin ve hepsinden kaldırın
(`lp group <grup> permission unset essentials.eco.loan`). Komut dosyası `default` grupta izni açıkça `false` yapar; `min-money: 0` (Essentials yaması)
ile birlikte borçlanma her durumda kapanır. Eksi bakiyeli oyuncu varsa (`/baltop` sonu) bakiyesi olduğu gibi kalır, yeni borç alınamaz.
**S38 (b):** `essentials.pay` hiçbir çağ grubuna verilmez (komut dosyası `default` grupta `false`, `cag-2`'de `unset`); para aktarımı yalnızca
AxTrade takasıyla (%5 vergi). Rütbe veya yetkili gruplarınızda `essentials.pay` varsa ve bu grupların da takası kullanmasını istiyorsanız
`lp group <grup> permission unset essentials.pay`; yetkililer için bırakılabilir (CE reddi `essentials.pay` izni olanı etkilemez).

1. **Çağ grupları.** `kurulum/luckperms_komutlari.txt` içindeki satırları sırayla konsola yapıştırın; `#` ile başlayan yorum satırlarını atlayın
   (`grep -v '^#' plugins/_HardSurvival-Paket/kurulum/luckperms_komutlari.txt`). Dosya: `cag-1`…`cag-6` grupları (kalıtımlı, ağırlık 11–16), `cag` track'i,
   ev, ticaret, `pa.limit`, warp, claim ve BetterRTP izinleri, default grup kısıtları. **Dosyanın sonundaki yorumlu `bulkupdate` satırını ASLA açmayın:**
   `group.default` düğümünü `group.cag-1` ile *değiştirir*, oyuncu `default` grubunu (ticaret kilidi, `jobs.max.2` …) yitirir. Zaten gerekmez:
   ilk girişte ConditionalEvents (`hs_ilk_giris`) herkese `parent add cag-1` verir ve `default`'u korur.
2. `lp sync`, sonra doğrulama: `lp track cag info` (6 grup sırayla), `lp group cag-3 info` (ebeveyn `cag-2`).
3. **Portal izinleri.** `duzeltmeler/luckperms_portal_izinleri.txt` satırlarını yapıştırın (aynı yorum kuralı). Bu dosya çağ gruplarının var olmasını ister (adım 1'den sonra).
   `default`: `multiverse.access.world`, `multiverse.access.lobby` · `cag-3`: `world_nether` · `cag-4`: `dungeon1` · `cag-5`: `world_the_end`, `dungeon2`.
   İzin adı **`multiverse.access.<dünya>`**dir; config yorumundaki `mv.access.*` eski ve çalışmaz. **OP olmayan yetkili/yönetici gruplarınız varsa**
   onlara `lp group <grup> permission set multiverse.access.* true` verin. Doğrulama: `lp user <oyuncu> permission check multiverse.access.world_nether`.
4. **Multiverse yaması.** `duzeltmeler/Multiverse-Core/config.YAMA.yml` içeriğini canlı `Multiverse-Core/config.yml`'e uygulayın (`world.enforce-access: true`),
   sonra `/mv reload`. Doğrulama: duman testi 13–16 (S14). Sorun çıkarsa acil kapatma: `enforce-access: false` + `/mv reload` (§9.3).

**Çağ ataması (test hesapları, geçiş).** Doğru komut `lp user <oyuncu> parent settrack cag cag-3` (track'teki öteki grupları kaldırır, rütbe ve
`default` korunur; sıra numarasıyla da olur: `settrack cag 3`). **`parent set` KULLANMAYIN**: oyuncunun tüm gruplarını siler. Çağdan çıkarmak: `parent clear-track cag`.
Normal yükselme: `lp user <oyuncu> promote cag` (çağ menüsü bunu kullanır).

---

## 5 · Dünya ayarları (oyun içi, bir kez)

```
mv modify world set difficulty hard
/gamerule keepInventory false       (world, world_nether, world_the_end)
/gamerule doInsomnia true
/gamerule playersSleepingPercentage 50
```
`mv modify` sözdizimi Multiverse 5.8.1'de doğrulanmadı; tab tamamlama ile bakın, olmazsa her dünyada `/difficulty hard` yazın.
SleepMost kullanıldığı için uyku yüzdesini oradan da eşitleyin. `keepInventory false` ölümde eşya düşürür (AxGraves mezarı bunu karşılar).

---

## 6 · Yeniden yükleme ve yeniden başlatma sırası

**Önerilen yol:** dosyalar sunucu **kapalıyken** kopyalandıysa ayrıca yeniden yükleme gerekmez; §4'ü bitirip sunucuyu **bir kez tam yeniden başlatın**
(`parca` yeni birimi ve UltimateClaims bunu ister). Sunucu açıkken tek tek dosya değiştirirseniz (ör. `denge.yml` değişikliğinden sonra yeni çıktı) sıra:
```
lp sync → mm reload → shop reload → jobs reload → ce reload → dm reload
```
| Değişen | Komut | Not |
|---|---|---|
| LuckPerms | `lp sync` | grup ve izin değişikliği |
| MythicMobs | `mm reload` | elitler, `bosses.yml`, `config-mobs.yml` |
| UltimateShop | `shop reload` | dükkân, şablon, `hs-carsi` |
| Jobs | `jobs reload` | meslekler ve `generalConfig.yml` |
| ConditionalEvents | `ce reload` | `hs_sistem.yml`, `hs_mesajlar.yml` |
| DeluxeMenus | `dm reload` | `config.yml` kayıtları, `caglar`, `kadim_tezgah`, `rehber`, ödül menüleri |
| AuraSkills, AxSellwands | `skills reload`, `axsellwands reload` | |
| Gün 4 dosyaları | `pa reload`, `axtrade reload`, `notbounties reload`, `pw reload`, `rtp reload`, `essentials reload` | PlayerAuctions `tr_TR.yml` ve NotBounties `language.yml` (S57) de bu komutlarla |
| UltraCosmetics | `uc reload` ya da yeniden başlatma | `Attribute-Bonus` (S39); yeniden başlatmadan sonra değerin 0 kaldığını denetleyin (duman testi 52) |
| Multiverse, düzeltmeler | `mv reload`, `iv reload`, `topper reload` | |
| **Yeniden başlatma şart** | ExcellentEconomy (yeni `parca` birimi, `Command_Aliases`), UltimateClaims (`config.yml`, `items.yml`) | |
| **Kapalıyken kopyalayıp yeniden başlatın** | Quests, ODailyQuests, ExcellentCrates, CrazyVouchers, EvenMoreFish, AT-PinataParty, ChatGames, AxAFKZone | bu eklentilerin yeniden yükleme komutu doğrulanmadı; ExcellentCrates ve CrazyVouchers kendi dosyalarını yeniden kaydedebilir |

---

## 7 · Duman testi (yaklaşık 2 saat, tek numaralı liste)

**Test hesapları.** `T1`: OP olmayan, çevrimiçi test oyuncusu (sunucu `online-mode=false`, AuthMe `/register` gerekir); `T2`: ikinci test oyuncusu
(ticaret testleri); `Y`: yönetici/konsol. Çağ: `lp user T1 parent settrack cag cag-N`. Bakiye: `eco set T1 <miktar>` (⛃), `souls give|set T1 <n>` (✧),
`parca give|set T1 <n>` (⚜). **Deop olun**: OP komutları (ve `essentials.nocommandcost.*`) çoğu testi gizler. Test bitince hesapları sıfırlayın (adım 56).
"Başarısızsa" sütunundaki **S…** numaraları `SORUNLAR.md`'dedir; oyunda doğrulanması hâlâ açık olanlar **[AÇIK]** ile işaretlidir ve dizinleri §7.1'dedir.

### A · Açılış ve altyapı

1. **Açılış logu.** Eylem: sunucu açılınca `grep -E "UnknownDependencyException|Could not load|Error occurred while enabling" logs/latest.log`; konsolda `plugins`.
   Beklenen: eşleşme yok, liste yeşil, `Done (` satırı var. Başarısızsa: S3 (FAWE jar'ı klasörde mi, ayrı WorldEdit yok mu), S16 **[AÇIK]** (Orebfuscator,
   ExcellentEnchants 26.2), S17 (`bosses.yml`), S18 (InteractionVisualizer), `docs/UYUMLULUK.md` §5 (ikiye bölme); YAML için `python3 araclar/yaml_denetimi.py`.
2. **FAWE zinciri.** Eylem: konsol `version WorldEdit`, `wg version`. Beklenen: FastAsyncWorldEdit; WorldGuard 7.0.19; WorldGuardEvents ve WorldGuardExtraFlags etkin.
   Başarısızsa: S3 **[AÇIK]** (FAWE 26.2 adaptörü, ikinci bir WorldEdit jar'ı).
3. **Ekonomi sağlayıcısı.** Eylem: `/vault-info`; `ls plugins/ExcellentEconomy/currencies`; `/eco give T1 100`, `/bal`. Beklenen: Vault ekonomisi Essentials;
   klasörde `coins.yml`, `souls.yml`, `parca.yml` (**money.yml yok**); bakiye ⛃ olarak artar. Başarısızsa: S2 (`money.yml` varsa silip yeniden başlatın).
4. **Para birimi komutları.** Eylem: `/souls`, `/parca`, `parca give T1 1`, `/parca`. Beklenen: komutlar tanınır, bakiye `1 ⚜`. Başarısızsa: `parca.yml` yerinde mi,
   ExcellentEconomy yeniden başlatıldı mı (yeni birim yeniden başlatma ister), S15.
5. **PlaceholderAPI.** Eylem: `/papi parse T1 %player_has_permission_hs.cag.1%`, `%vault_eco_balance%`, `%statistic_hours_played%`, `%math_0_10*0.03%`,
   `%excellenteconomy_balance_raw_souls%`, `%jobsr_user_totallevels%`, `%auraskills_power%`. Beklenen: yes/no, sayı, sayı, `0`, sayı, sayı, sayı (ham `%…%` kalmamalı).
   Başarısızsa: §1 ecloud komutları; ad farklıysa `denge.yml → placeholder:` ve üretici; S58 **[AÇIK]** (PAPI `Player` ve `Vault` genişletmeleri).

### B · Çağlar, LuckPerms ve menüler

6. **LuckPerms grupları.** Eylem: `lp track cag info`, `lp group cag-3 info`. Beklenen: 6 grup sıralı, `cag-3` ebeveyni `cag-2`. Başarısızsa: §4 adım 1
   (yorum satırlarını mı yapıştırdınız, `lp sync` çalıştı mı).
7. **İlk giriş.** Eylem: `T1` ilk kez girer (ya da `lp user T1 parent clear-track cag` sonrası yeniden girer); `lp user T1 parent info`. Beklenen: sohbette ortalı karşılama
   (5 satır, `BLOCK_NOTE_BLOCK_PLING`); grup `cag-1` ve `default` birlikte. Başarısızsa: S58 **[AÇIK]** (CE `message:` eyleminin baştaki `&r` + boşluğu koruması),
   S52 (ortalama kayıyorsa), `ce reload` hatası, PAPI `Player`.
8. **DeluxeMenus kayıtları.** Eylem: `/dm list`. Beklenen: `caglar`, `kadim_tezgah`, `rehber` ve `survivalmenu1` birlikte. Başarısızsa: S10 (`config.YAMA.yml` birleştirmesi;
   `survivalmenu1` yoksa `config.yml` üzerine yazılmıştır, yedekten geri alın).
9. **Çağ menüsü.** Eylem: `/cag` (T1). Beklenen: Çakıl Çağı yeşil ✔ (ulaşıldı); Bakır Çağı sarı ⌛ (4 saat dolmadan) ya da kırmızı ✘ (süre doldu, güç/meslek/bedel eksik);
   üst çağlar ⛓ (demir parmaklık); Kadim satırı "Yakılır: 570.000 ⛃, 8.000 ✧ ve 48 ⚜"; açılışta ender sandık sesi. Başarısızsa: S51 (DeluxeMenus 1.14.1 anahtarları),
   S53 (palet ve semboller), `/dm reload` logu.
10. **Çağ yükseltme (hazır).** Eylem: 4 saat oyun süresi, güç 20 ve meslek toplamı 10'u gerçekten sağlayan hesapla (kontrol: adım 5 komutları), `eco set T1 10000`, `/cag`,
    Bakır Çağı düğmesine tıklayın. Beklenen: düğme yeşil beton ✔ (hazır); tıklayınca 7 500 ⛃ düşer, `lp user T1 parent info` → `cag-2` (`cag-1` ve `default` korunur),
    ekranda başlık, herkese "▸ T1 artık ◈ Bakır Çağı mensubu. (✔)". Başarısızsa: S58 **[AÇIK]** (`[takemoney]` Vault ister, `[console] lp … promote cag`), S51.
    Kapılar sağlanamıyorsa adım 11 ile yetinin; tıklama yolu ilk gerçek yükselmede doğrulanır.
11. **Reddedilen tıklama.** Eylem: koşullar sağlanmazken Bakır Çağı düğmesine tıklayın. Beklenen: `ENTITY_VILLAGER_NO` sesi ve "Gereksinimler karşılanmıyor. (✘)";
    bakiye ve grup değişmez. Başarısızsa: S51 (`deny_commands`, `view_requirement`).
12. **Kadim Tezgâh.** Eylem: `/kadimtezgah` (cag-1: reddedilmeli); sonra `lp user T1 parent settrack cag cag-6`, `eco set T1 100000`, `souls give T1 3000`, `parca give T1 12`,
    `/kadimtezgah`, Kadim Kılıç'a tıklayın. Beklenen: Çakıl'da "Kadim Tezgâh, ⚜ Kadim Çağ ile açılır. (⛓)"; Kadim'de eşya ✔ hazır; tıklayınca 60 000 ⛃, 2 500 ✧, 12 ⚜ düşer,
    envantere `KadimKilic` gelir. Başarısızsa: S51, `mm reload` (`hs_kadim.yml`), `parca` birimi (adım 4).

### C · Çağ kapıları (portal kilidi)

13. **Nether kilitli.** Eylem: `T1` (cag-1 ya da cag-2) Nether portalına girer. Beklenen: geçiş olmaz; eylem çubuğunda "Nether kapısı, ◆ Demir Çağı ile açılır. (⛓)" (ConditionalEvents)
    ve/veya "Bu dünyaya erişim izniniz yok." (Multiverse); `ENTITY_VILLAGER_NO`. Hangi mesajın geldiğini not edin: yalnızca Multiverse mesajı geliyorsa CE `player_teleport`
    portalı yakalamıyor demektir, kilit yine de tutar. Başarısızsa (T1 portaldan geçiyorsa): S14 **[AÇIK]**, S58 **[AÇIK]**; `lp user T1 permission check multiverse.access.world_nether` `false`
    olmalı; Multiverse `enforce-access` açık mı; `/mv reload`.
14. **Nether açılır.** Eylem: `lp user T1 parent settrack cag cag-3`, Nether portalı, geri dönüş. Beklenen: gidiş ve dönüş çalışır (`world` izni `default`'ta). Başarısızsa: S14 **[AÇIK]**
    (`lp group cag-3 permission info` içinde `multiverse.access.world_nether`).
15. **End ve zindanlar.** Eylem: `lp user T1 parent settrack cag cag-4`; End portalı ve `/mv tp dungeon1`, `/mv tp dungeon2`, `/mv tp world_the_end`; sonra `cag-5` ile yineleyin. Beklenen:
    cag-4'te `dungeon1` açık, `dungeon2` ve End kapalı ("Zindan II, ⬢ Netherit Çağı ile açılır. (⛓)", "End kapısı, ⬢ Netherit Çağı ile açılır. (⛓)"); cag-5'te üçü de açık.
    Başarısızsa: S14 **[AÇIK]** (CE `hs_kapi_*` ve Multiverse izinleri).
16. **Yan etki denetimi.** Eylem: `T1` (cag-1) `/mv tp world`, `/mv tp lobby`; OP olmayan bir yetkili hesabıyla Nether. Beklenen: `world` ve `lobby` serbest; yetkili `multiverse.access.*` ile her yere girer.
    Başarısızsa: `default` grupta `multiverse.access.world` ve `lobby` eksik (herkes kilitli kalır; acil çıkış §9.3), yetkiliye `multiverse.access.*` verilmemiş. S14 **[AÇIK]**.

### D · Dükkân ve fiyatlar

17. **Çarşı menüsü.** Eylem: `/shop menu hs-carsi` (T1). Beklenen: 5 kategori düğmesi (6 dükkân sayfası), geri (`/cag`) ve kapat düğmeleri, tıklamada ses. Başarısızsa: S58 **[AÇIK]**
    (`[player] shop menu hs-carsi`), S55 **[AÇIK]** (UltimateShop free sürüm: özel ve koşullu yer tutucular `ERROR: Free Version`), `shop reload`.
18. **Çürüyen satış.** Eylem: `/shop menu hs-carsi` → Madenler; envanterdeki 64 kömürü satın (SAT, satın alma değil), her satışta fiyatı izleyin. Beklenen: her satışta birim fiyat biraz düşer (1,67 → ~1,53 ⛃;
    yarı ömür 512 adet, taban 0,5 ⛃); gece 00:00'da sıfırlanır. Başarısızsa: `shops/hs_madenler.yml → sell-prices.amount` formülü, `shop reload`.
19. **Ürün lore'u.** Eylem: kömür ürününe bakın. Beklenen: Alış Fiyatı, Satış Fiyatı, "Her 512 adette fiyat yarıya iner", "Taban 0.5 ⛃, 890 adetten sonra", "Bugün Satılan N adet";
    çağ kilitli üründe "Alış Kilidi › ◆ Demir Çağı ile açılır. (⛓)"; ham `{buy-price}` kalmamalı. "Kalan tam fiyat adedi" satırı bilerek yok. Başarısızsa: S54, S55 **[AÇIK]**,
    S56 (canlı `tr_TR.yml` değiştiyse üreticiyi yeniden çalıştırın).
20. **Çağ kilitli alım.** Eylem: T1 (Çakıl) elmas ya da netherit satın almayı dener. Beklenen: reddedilir, "Alım koşulu karşılanmıyor. (✘)". Başarısızsa: tasarım §11/1 (`buy-conditions`),
    `shops/hs_madenler.yml` koşulları.
21. **Satış çubuğu ve asası.** Eylem: `/shop givesellstick A <oyuncu>` (premium işaretli); AxSellwands asasıyla sandık satın; Madenler'de zümrüde bakın. Beklenen: free sürümde komut "hatalı kullanım" der, çubuk verilmez;
    asa taban fiyat (dükkân taban fiyatının %30'u) öder, zümrüt için asa ve dükkân satış fiyatı yok (yalnızca alış). Başarısızsa: S55, S66 (`sell_sticks/{A,B,C}.yml → multiplier: 0.9`), S32 (`prices.yml`'de `EMERALD` olmamalı).

### E · Meslekler, yaratıklar, Ruh ve Parça

22. **Çiftçi.** Eylem: Çiftçi mesleği, yeni ekilmiş buğdayı kırın; sonra olgun buğdayı. Beklenen: olgunlaşmamış → ödeme **yok**; olgun → ödeme; tohum ekmek ödeme vermez (`denge.yml → meslek.odemesiz`, J6). Başarısızsa: S11 (`farmer.yml` anahtarı `wheat-7`).
23. **Öteki ekinler.** Eylem: `nether_wart` ve `sweet_berry_bush` (olgunluk 3), ayrıca havuç, patates (7), pancar (3), kakao (2): önce genç, sonra olgun. Beklenen: genç ödemesiz, olgun ödemeli.
    Başarısızsa: S22 **[AÇIK]** (türetilmiş `nether_wart-3`, `sweet_berry_bush-3`; yanlışsa `denge.yml` değil üreticideki `OLGUNLUK_YASI` tablosu düzeltilir).
24. **Yerleştir-kır koruması.** Eylem: madenci/oduncu, bir blok yerleştirip hemen kırın. Beklenen: ödeme yok (yerleştirme 900 sn, kırma 60 sn korumalı). Başarısızsa: S12 (`generalConfig.yml`
    yaması uygulandı mı, `jobs reload`); daha uzun koruma gerekiyorsa S21 (`restrictedBlocks.yml → blocksTimer`).
25. **Meslek sınırı.** Eylem: T1 (cag-1) 2 mesleğe katılır, üçüncüye katılmayı dener; `cag-3` sonrası yeniden. Beklenen: cag-1'de üçüncü reddedilir; cag-3'te `jobs.max.3` ile açılır.
    Başarısızsa: LuckPerms `jobs.max.2` (default) ve `jobs.max.3` (cag-3), `max-jobs: 2` yaması (S12).
26. **Spawner cezası.** Eylem: spawner yakınında yaratık öldürün. Beklenen: Jobs ödemesinin yalnızca %15'i (`jobs.nearspawner.-0.85`). Başarısızsa: `lp group default permission info`, `enable-pay-near-spawner`.
27. **Gece Avcısı.** Eylem: `/mm m spawn hs_gece_avcisi`, öldürün; `/souls`. Beklenen: Ruh +3 + yaratık seviyesi (görünen `[seviye]`), Hunter mesleği varsa Jobs ödemesi, %3 olasılıkla +1 ⚜.
    Başarısızsa: `mm reload` hatası (S13: `height{h=<40}`, `healthpercent{p=<50%}`), `parca` komutu (adım 4), S17.
28. **Çürük Lord.** Eylem: `/mm m spawn hs_curuk_lord`; canını %50'nin altına indirin; öldürün. Beklenen: doğma duyurusu iki dengeli cümle, ortalı ("Gecenin içinden Çürük Lord yükseldi." / "Eşyalarınızı toplayıp savaşa hazırlanın.");
    %50 altında hizmetkâr çağırır (mesaj: "Çürük Lord hizmetkârlarını çağırıyor!"); ölünce 2 ⚜ garanti, Ruh = 120 + seviye. Başarısızsa: S58 **[AÇIK]** (MythicMobs `message{m="…"}` boşlukları), S13.
29. **Zindan boss'u.** Eylem: `cag-4` bir grupla Zindan I boss'unu kesin. Beklenen: `bosses.yml` hatasız yüklenir, son vuruşu yapana 300 ✧ (Zindan II: 500 ✧) gelir; bölüşüm yoktur. Başarısızsa: S17;
    4 000 ✧ geliyorsa `plugins/MythicMobs/mobs/bosses.yml` kopyalanmamıştır (S27, `kararlar.S27_boss_ruh`).

### F · Ödüller (gelir kapıları)

30. **Oy kasası.** Eylem: `excellentcrates key give T1 vote 20` verin, 20 kasa açın (T1 Çakıl). Beklenen: elmas, elmas göğüslük ve netherit **çıkmaz** (`hs.cag.4`/`hs.cag.5` izni); para ödülü 50 ya da 350 ⛃.
    Başarısızsa: `crates/vote.yml → Required_Permissions`, ExcellentCrates yeniden başlatma (S24).
31. **Kasa ödülü kazanana.** Eylem: oceanic kasası açın (`excellentcrates key give T1 oceanic 1`); konsol logunu izleyin. Beklenen: `coins give <T1>` satırı görülür, `coins give Shanvir` **hiç** görülmez.
    Başarısızsa: S28 (`crates/oceanic.yml → paper_2`).
32. **Günlük görevler.** Eylem: `/dq`. Beklenen: kolay görevlerin lore'unda 10–90 ⛃, zor görevlerinkinde 30–140 ⛃. Başarısızsa: ODailyQuests yeniden başlatıldı mı (S24).
33. **Yeniden çekme.** Eylem: bir günlük görevi tamamlayın, aynı görevi yeniden çekmeyi dener; ikinci yeniden çekmeyi deneyin. Beklenen: tamamlanan görev yeniden çekilemez; `reroll_maximum: 1` ikinci çekmeyi reddeder.
    Başarısızsa: S33 (`ODailyQuests/config.yml` yaması uygulanmadı; T1'de `odailyquests.reroll` izni olmamalı).
34. **Görevler.** Eylem: `/quests`, "Madencilik ▪ Elmas" gibi bir görevi açın ve tamamlayın. Beklenen: ödül satırı `eco give` ile aynı (ör. 360 ⛃); tamamlayınca bakiyeye o miktar geçer.
    Başarısızsa: S24 (`Quests/quests/*.yml` yeniden başlatmayla yüklenir).
35. **AFK havuzu.** Eylem: AFK bölgesinde 45 dakika (2 700 sn) bekleyin. Beklenen: tek ödül gelir; kasa anahtarı gelmez; Çakıl'da elmas gelmez. Başarısızsa: S35 **[AÇIK]**
    (AxAFKZone izinsiz ödülü atlamıyorsa `afk.yml`'den elmas satırını kaldırın).
36. **Rütbe ve battlepass ödülleri.** Eylem: `/rewards` günlük ödül, battlepass `rewards_2` premium 12. kademe. Beklenen: miktar lore ile komutla aynı; **bilinen sapma:** 12. kademede lore 180, komut 120 ⛃ (S29).
    Rütbe ödülü normalin ×1,5'i (S25 **[AÇIK]**, karar bekliyor). Başarısızsa: `rewards/*.yml`, `battlepass/rewards_*.yml`.
37. **Başlangıç kodu.** Eylem: T1 `Starter-Money` kodunu kullanır. Beklenen: kod kapalı (S26, `options.enabled: false`): CrazyVouchers kodu geçersiz sayar, bakiye değişmez.
    Başarısızsa: `CrazyVouchers/codes/Starter-Money.yml` kopyalandı mı, CrazyVouchers yeniden başlatıldı mı; S35 **[AÇIK]** (`crazyvouchers.redeem`).
38. **Balık satışı.** Eylem: balık yakalayıp EvenMoreFish satışıyla satın. Beklenen: av başına yaklaşık 5,55 ⛃ (`multiplier` 0,322). Gözlem: otomatik balık çiftliği saatte ~1 000 ⛃ kazandırabilir;
    S31 **[AÇIK]** (öneri: `exploits.afk-fishing.enabled: true`).
39. **Piñata.** Eylem: yönetici olarak piñata partisi başlatın (VoteParty her 200 oyda), 100 vuruşta kaç ödül düştüğünü sayın. Beklenen: vuruş ödülü şansı %10 (100 vuruşta ~10 ödül; S30); ödül miktarları Akçe.
    Başarısızsa: S35 **[AÇIK]** (`chance` alanı ağırlık mı mutlak olasılık mı); `hit-chance: 10.0` değilse paket dosyası kopyalanmamıştır.
40. **Sohbet oyunu.** Eylem: bir ChatGames oyununu kazanın. Beklenen: kazanana 15 ⛃ (anahtar yok). Başarısızsa: S34 (`ChatGames/rewards.yml`).

### G · Yutaklar ve ticaret kilidi

41. **Ticaret kilidi (Çakıl).** Eylem: T1 (cag-1) `/pay T2 100`, `/trade T2`, `/pa sell 100`, mezattan alım ve `/bounty set T2 100`. Beklenen: hepsi reddedilir; `/pay` için
    "/pay kapalı; takas ◈ Bakır Çağı ile açılır. (⛓)", `/trade` için "Oyuncu takası, ◈ Bakır Çağı ile açılır. (⛓)" ve ses; mezattan alım ve teklif için
    "Mezattan satın almak, ◈ Bakır Çağı ile açılır." / "Mezatta teklif vermek, …" (PlayerAuctions `tr_TR.yml`, S57); `/bounty set` için "Yetkiniz yok; kelle ödülü koymak ◈ Bakır Çağı ile açılır."
    (NotBounties). Başarısızsa: S45 **[AÇIK]** (default grupta açık `pa.purchase false` düğümünün üst izinden önce gelmesi), S57 **[AÇIK]** (PlayerAuctions izne özel metni oyunda
    denenmedi; istemci dili İngilizceyse `attempt-detect-lang: true` yüzünden `en_US.yml` çıkar), S58 **[AÇIK]** (CE `player_command` + `%main_command%`).
42. **Bakır Çağı'nda açılır.** Eylem: `lp user T1 parent settrack cag cag-2`; adım 41'in tüm komutlarını yineleyin. Beklenen: `/pay` dışında hepsi çalışır; `/pay`
    "Para aktarımı için takas kullanın: /takas. (✘)" der (S38 b). Başarısızsa: `lp group cag-2 permission info` (`axtrade.trade`, `pa.purchase`, `pa.bid`, `notbounties.set`,
    `notbounties.whitelist` var, `essentials.pay` **yok**).
43. **Mezat.** Eylem: Bakır Çağı'nda 1 000 ⛃'ye ilan verin; başka hesapla satın alın; 4. ilanı vermeyi deneyin. Beklenen: ilan anında 10 ⛃ düşer; satıldığında satıcıya 950 ⛃ geçer; en çok 3 ilan (`pa.limit.3`);
    Çakıl'da ilan hakkı yok. Başarısızsa: S45 **[AÇIK]** (`pa.limit.*` default grupta mı).
44. **Takas vergisi.** Eylem: T1'den T2'ye takasta 1 000 ⛃ koyun. Beklenen: alıcıya geçen miktar %5 eksik (vergi 10 → 5). Başarısızsa: `AxTrade/currencies.yml`, `axtrade reload`.
45. **`/pay` kapalı, aktarım takasla.** Eylem: `/pay T2 100` ve `/epay T2 100` (Bakır Çağı); ardından T1 → T2 takasla 100 ⛃. Beklenen: `/pay` reddedilir, bakiye değişmez, ücret bildirimi
    gelmez; takasta T2'ye 95 ⛃ geçer. `essentials.pay` izni olan yetkili hesapla `/pay` çalışır ve 20 ⛃ ücret bildirilir. Başarısızsa: S38 (`lp user T1 permission check essentials.pay` `false` olmalı;
    rütbe grubunuz izni veriyorsa §4 S38 notu).
46. **Komut ücretleri.** Eylem: `/home`, `/warp <ad>`, `/tpa` (kabulde isteyenden), `/back`, `/repair`. Beklenen: 20 / 20 / 35 / 35 / 360 ⛃ düşer; "/home komutunun ücreti 20 ⛃. (ℹ)" bildirimi 5 dakikada bir
    (`cooldown: 300`); `/repair all` (`essentials.repair.all` izniyle) 1 100 ⛃ ve "/repair all komutunun ücreti 1.100 ⛃." bildirimi; izinsiz `/repair all` eldeki eşyayı onarır, 360 ⛃ bildirilir (S60). Başarısızsa: S58 **[AÇIK]** (cooldown), Essentials `command-costs` yaması, T1'de `essentials.nocommandcost.*` olmamalı.
47. **Rastgele ışınlanma.** Eylem: `/rtp` (Çakıl), sonra `lp user T1 parent settrack cag cag-5` ve yeniden; rütbeli (guardian/champion) hesapla bir kez. Beklenen: Çakıl'da 230 ⛃, Netherit'te 1 300 ⛃;
    rütbeli hesapta (S43) çağdan bağımsız 540 ⛃ (referans çağ) ve rütbenin bekleme süresi (guardian 300 sn, champion 60 sn). Başarısızsa: S45 **[AÇIK]** (BetterRTP grup fiyatı),
    S43 (`guardian`/`champion` grupları yamadaki `Priority` 7 / 8 ile değiştirildi mi, `rtp reload`).
48. **Claim ve güç hücresi.** Eylem: claim açın, güç hücresine 100 ⛃ yatırın, `/c` ile 4 chunk'a büyütün. Beklenen: güç 4 chunk'ta yaklaşık 350 dakika (100 / (0,0715 × 4)) gösterir. Başarısızsa:
    `UltimateClaims/config.yml` (yeniden başlatma). S41: uzun süre girmeyen oyuncu için `Minimum PowerCell power` (güç −30'da claim dağılır) gözden geçirilmeli.
49. **Oyuncu warpı.** Eylem: `/pw create <ad>`, ad değiştirme, taşıma, giriş ücreti belirleme. Beklenen: oluşturma 1 800 ⛃ (ilk warp da ücretli), ad ve taşıma 180 ⛃, giriş ücreti tavanı 70 ⛃; sınır cag-1'de 1.
    Başarısızsa: S45 **[AÇIK]** (`playerwarps.settings.setadmission` default'ta kapalı olmalı).
50. **Ödül koyma.** Eylem: Bakır Çağı'nda `/bounty set T2 100`, `/bounty whitelist`. Beklenen: %5 vergi uygulanır; beyaz liste 35 ⛃. Başarısızsa: S37 (`notbounties.set`, `notbounties.whitelist` cag-2'de).
51. **Ev sınırı.** Eylem: T1 (Çakıl) `/sethome` ile kaç ev kurabildiğini sayın; cag-3'te yineleyin. Beklenen: Çakıl'da 2 (yama `default: 2`, S40); cag-3'te 4. 3 kurulabiliyorsa
    Essentials `sethome-multiple.default` hâlâ 3'tür (yama uygulanmadı ya da `essentials reload` yapılmadı).
52. **Kozmetik ve güç.** Eylem: bir UltraCosmetics şapkası takın; `/attribute @s minecraft:armor get`. Beklenen: şapkasız değerle aynı (S39: `GENERIC_ARMOR: 0`). 2 fazlaysa
    `UltraCosmetics/config.yml` kopyalanmamış ya da yeniden yüklenmemiştir; eklenti yeniden başlatmadan sonra `Attribute-Bonus` değerlerinin 0 kaldığına bakın (varsayılan birleştirmesi,
    `docs/KARARLAR_UYGULAMA.md`). Kozmetik fiyatları değişmedi.
53. **Default grup ve kit denetimi.** Eylem: `lp group default permission info`, `lp user T1 permission check essentials.eco.loan`, `/kit` (T1). Beklenen: `pa.limit.*`, `pa.purchase true`, `essentials.eco.loan`,
    `playerwarps.settings.setadmission` yok; `lp user T1 permission check essentials.eco.loan` `false`; konsolda `eco take T1 <bakiye+1>` bakiyeyi eksiye indirmez (min-money 0, S44);
    kitlerde para ya da çağ atlatan eşya yok. Başarısızsa: S44 (`Essentials/config.yml → min-money: 0` uygulandı mı, `essentials reload`), S45 **[AÇIK]**, S35 **[AÇIK]** (Essentials kit izinleri).

### H · Ölüm ve dünya

54. **Ölüm cezası.** Eylem: `eco set T1 10000`; bir yaratık T1'i öldürsün (`world`, `world_nether`, `world_the_end`). Beklenen: bakiye 9 700 ⛃; "Ölüm bedeli olarak bakiyenizin %3'ü yandı. (⚠)" ve çan sesi;
    1 000 ⛃ altında ceza yok; 1 000 000 ⛃ üstünde sabit 30 000 ⛃; oyuncu öldürürse ceza yok. Başarısızsa: S58 **[AÇIK]** (`%math_0_…%`, `%killer_type%`), `ce reload`.
55. **Dünya ayarları.** Eylem: `/difficulty` (zorluk), `/gamerule keepInventory`, `doInsomnia`, `playersSleepingPercentage` (üç dünyada). Beklenen: hard, false, true, 50; ölümde eşya düşer (AxGraves mezarı oluşur).
    Başarısızsa: §5, SleepMost yüzdesi.

### J · Rehber ve kararlar (26.11.2026; 56. adımdan ÖNCE yapın)

57. **Yeni oyuncu rehberi.** Eylem: T1 `/rehber`. Beklenen: 45 yuvalık menü, başlık `ʀᴇʜʙᴇʀ`, ender sandık sesi; üst sırada ⛃ Akçe, ✧ Ruh, ⚜ Kadim Parça; ortada Çağlar, Ticaret Kilidi,
    Meslekler; altta Ölüm Cezası, Çürüyen Satış; kapat 40. yuvada. Değerler `denge.yml` ile aynı (Bakır 7.500 ⛃, Kadim 570.000 ⛃, ölüm %3 / 30.000 ⛃, boss 300 / 500 ✧).
    Başarısızsa: `DeluxeMenus/config.yml → gui_menus.rehber` kaydı (yama), `/dm reload`.
58. **Rehber tıklamaları.** Eylem: Çağlar öğesine sol tıklayın; menüyü yeniden açıp Çürüyen Satış öğesine sol tıklayın. Beklenen: `UI_BUTTON_CLICK` sesiyle çağ menüsü (`/cag`) ve çarşı
    (`/shop menu hs-carsi`) açılır; öteki öğeler tıklanınca bir şey yapmaz. Başarısızsa: S58 **[AÇIK]** (`[player] shop menu hs-carsi`), `[openguimenu] caglar` için `/dm list`.
59. **Borç kontrolü (S44).** Eylem: konsol `lp search essentials.eco.loan`. Beklenen: yalnızca `default` grubunda `false`. Başka grup ya da oyuncu `true` taşıyorsa §4'teki S44 adımıyla kaldırın.
60. **Rütbeli /pay (S38).** Eylem: rütbeli (guardian/champion) bir test hesabıyla `/pay T2 10`. Beklenen: reddedilir ve takasa yönlendirir; rütbe grubu `essentials.pay` veriyorsa komut
    çalışır, bu durumda §4'teki S38 notuna göre karar verin.

### I · Kapanış

56. **Son denetim ve sıfırlama.** Eylem: adım 1'in `grep` komutunu yineleyin; 10 dakika boşta bekleyin; `/topper` ön eki `[Topper]` (S19); test hesaplarını sıfırlayın:
    `eco set T1 1000`, `souls set T1 0`, `parca set T1 0`, `lp user T1 parent settrack cag cag-1`; `whitelist off`. Beklenen: yeni hata yok. Başarısızsa: logdaki eklentiyi `docs/UYUMLULUK.md` §5 ile bölün.

### 7.1 Açık maddeler → test adımı

| Madde | Adım | Madde | Adım | Madde | Adım |
|---|---|---|---|---|---|
| S2 | 3 | S29 | 36 | S44 | 53, 59 |
| S3 | 1, 2 | S30 | 39 | S45 | 41, 43, 47, 49, 53 |
| S10 | 8 | S31 | 38 | S51 | 9, 11, 12 |
| S11 | 22 | S33 | 33 | S52 | 7 |
| S12 | 24, 25 | S34 | 40 | S53 | 9 |
| S13 | 27, 28 | S35 | 35, 37, 39, 53 | S54 | 19 |
| S14 | 13–16 | S37 | 50 | S55 | 17, 19, 21 |
| S15 | 4 | S38 | 41, 42, 45, 60 | S56 | 19 |
| S16 | 1 | S39 | 52 | S57 | 41 |
| S17 | 1, 27, 29 | S40 | 51 | S58 | 5, 7, 10, 13, 17, 28, 41, 46, 54 |
| S18 | 1 | S41 | 48 | S60 | 46 |
| S22 | 23 | S43 | 47 | S19 | 56 |
| S24 | 30, 32, 34 | S25 | 36 | S26 | 37 |
| Rehber (`/rehber`) | 57, 58 | | | | |
| S27 | 29 | S28 | 31 | S21 | 24 |

Gün 2–6'daki eski duman testinin adımları yeni numaralarda: 1→9, 2→17, 3→18, 4→27, 5→13, 6→54, 7→22, 8→8, 9→30, 10→32, 11→34, 12→35, 13→41–42, 14→43, 15→46–47, 16→48.
Eski belgelerdeki ("duman testi 9–12, 13–16") gönderimler bu eşlemeye göre okunur.

---

## 8 · Mevcut oyuncular

Karar henüz verilmedi (`docs/GECIS.md`, `docs/SONRAKI_ADIMLAR.md`): **A** tam sıfırlama, **B** dönüşüm (bakiye ÷ K, çağ ataması), **C** dokunmadan kur.
Hiçbir seçimi uygulamadan kurarsanız fiilen **C** geçerlidir: `hs_ilk_giris` herkese ilk girişte `cag-1` verir, bakiye, Ruh ve seviyeler olduğu gibi kalır.
C'nin riskleri (eski zenginlik üst çağ bedellerini anında öder, ticaret kilidi delinir, Kadim ilk haftada %8'i aşabilir) `docs/GECIS.md` §2'dedir; **halka açmadan önce karar verin.**
Hangi seçeneği seçerseniz seçin: çağ ataması `parent settrack` ile yapılır (`parent set` değil), `bulkupdate` kullanılmaz, Altın (`coins`) bakiyesine dokunulmaz.

---

## 9 · Geri alma

**Kural:** geri alma kararını oyuncu etkinliği başlamadan verin; ilk saatlerden sonra yedekten dönüş, aradaki kazançları da etkileyebilir. Tam `plugins/` klasörünü yedekten geri yüklemek
kurulumdan sonraki oyuncu verisini de (bakiye, Jobs, Quests ilerlemesi, LuckPerms H2) eski hâline döndürür; aşağıdaki **seçici** yol yalnızca paket dosyalarını geri alır.

### 9.1 Sıra

1. Duyuru, `whitelist on`, `save-all`, `stop`.
2. **Dosyalar (§9.2).** Sunucu kapalıyken betiği çalıştırın. Multiverse yamasını geri alan satır da içindedir: `enforce-access` kapanır, böylece 4. adımda izinler silinse de kimse kilitlenmez.
   MythicMobs `hs_*.yml`, DeluxeMenus `hardsurvival`, ConditionalEvents `hs_*.yml` ve `parca.yml` birlikte silinir (yaratık ölümünde `parca give`, menülerde `parca take` hata vermesin).
3. Sunucuyu `whitelist on` ile açın; `/dm list` (`survivalmenu1` var), `/mv list`, `/vault-info` (Essentials).
4. **LuckPerms (§9.4).** Kurulum öncesi `lp group default permission info` notunuzla karşılaştırın.
5. `lp sync`, tam yeniden başlatma, duman testinin 1–3, 8 ve 17. adımları.

### 9.2 Dosya geri yükleme (sunucu kapalı)

Yedek: §0.2'deki `_duzenleme-yedekleri/hs-oncesi-<tarih>/`. Betik kopyalama tablosundan üretilir ve `python3 araclar/kurulum_tablo_denetimi.py` onunla karşılaştırır.
"B" bölümü, yedekteki `Multiverse-Core`, `DeluxeMenus`, `Jobs`, `Essentials`, `BetterRTP` ve `ODailyQuests` config'lerini de geri yükler: bu dosyalarda kurulumdan sonra **başka** değişiklik yaptıysanız
onları elle koruyun.

<!-- GERI-ALMA-BASLA -->
```bash
cd <sunucu klasörü>   # plugins/ klasörünün bulunduğu yer
YEDEK=_duzenleme-yedekleri/hs-oncesi-<TARIH>/plugins   # <TARIH>: yedeği aldığınız gün

# A) Yeni eklenen dosyaları sil
rm -f plugins/UltimateShop/shops/hs_*.yml
rm -f plugins/UltimateShop/shop_menu_templates/hs-sablon-hs_*.yml
rm -f plugins/UltimateShop/menus/hs-carsi.yml
rm -f plugins/MythicMobs/mobs/hs_*.yml
rm -f plugins/MythicMobs/skills/hs_*.yml
rm -f plugins/MythicMobs/items/hs_*.yml
rm -f plugins/MythicMobs/randomspawns/hs_*.yml
rm -f plugins/ExcellentEconomy/currencies/parca.yml
rm -f plugins/ConditionalEvents/events/hs_*.yml
rm -f plugins/DeluxeMenus/gui_menus/hardsurvival/*.yml
rm -f plugins/../start.bat

# B) Üzerine yazılan dosyaları ve elle yama yaptığınız config'leri yedekten geri yükle
cp -a $YEDEK/UltimateShop/sell_sticks/A.yml plugins/UltimateShop/sell_sticks/
cp -a $YEDEK/UltimateShop/sell_sticks/B.yml plugins/UltimateShop/sell_sticks/
cp -a $YEDEK/UltimateShop/sell_sticks/C.yml plugins/UltimateShop/sell_sticks/
cp -a $YEDEK/AxSellwands/prices.yml plugins/AxSellwands/
cp -a $YEDEK/Jobs/jobs/brewer.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/builder.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/crafter.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/digger.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/enchanter.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/explorer.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/farmer.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/fisherman.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/hunter.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/lumberjack.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/miner.yml plugins/Jobs/jobs/
cp -a $YEDEK/Jobs/jobs/weaponsmith.yml plugins/Jobs/jobs/
cp -a $YEDEK/AuraSkills/xp_requirements.yml plugins/AuraSkills/
cp -a $YEDEK/MythicMobs/config/config-mobs.yml plugins/MythicMobs/config/
cp -a $YEDEK/MythicMobs/mobs/bosses.yml plugins/MythicMobs/mobs/
cp -a $YEDEK/ExcellentEconomy/currencies/souls.yml plugins/ExcellentEconomy/currencies/
cp -a $YEDEK/DeluxeMenus/config.yml plugins/DeluxeMenus/
cp -a $YEDEK/Quests/quests/*.yml plugins/Quests/quests/
cp -a $YEDEK/ODailyQuests/quests/easy.yml plugins/ODailyQuests/quests/
cp -a $YEDEK/ODailyQuests/quests/medium.yml plugins/ODailyQuests/quests/
cp -a $YEDEK/ODailyQuests/quests/hard.yml plugins/ODailyQuests/quests/
cp -a $YEDEK/ODailyQuests/config.yml plugins/ODailyQuests/
cp -a $YEDEK/ExcellentCrates/crates/vote.yml plugins/ExcellentCrates/crates/
cp -a $YEDEK/ExcellentCrates/crates/sunshine.yml plugins/ExcellentCrates/crates/
cp -a $YEDEK/ExcellentCrates/crates/blaze.yml plugins/ExcellentCrates/crates/
cp -a $YEDEK/ExcellentCrates/crates/oceanic.yml plugins/ExcellentCrates/crates/
cp -a $YEDEK/ExcellentCrates/crates/amethyst.yml plugins/ExcellentCrates/crates/
cp -a $YEDEK/DeluxeMenus/gui_menus/rewards/rewards.yml plugins/DeluxeMenus/gui_menus/rewards/
cp -a $YEDEK/DeluxeMenus/gui_menus/rewards/ranked_rewards.yml plugins/DeluxeMenus/gui_menus/rewards/
cp -a $YEDEK/DeluxeMenus/gui_menus/battlepass/rewards_1.yml plugins/DeluxeMenus/gui_menus/battlepass/
cp -a $YEDEK/DeluxeMenus/gui_menus/battlepass/rewards_2.yml plugins/DeluxeMenus/gui_menus/battlepass/
cp -a $YEDEK/DeluxeMenus/gui_menus/battlepass/rewards_3.yml plugins/DeluxeMenus/gui_menus/battlepass/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/brewer.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/builder.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/crafter.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/digger.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/enchanter.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/explorer.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/farmer.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/fisherman.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/hunter.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/lumberjack.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/miner.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/DeluxeMenus/gui_menus/jobs/info/weaponsmith.yml plugins/DeluxeMenus/gui_menus/jobs/info/
cp -a $YEDEK/EvenMoreFish/config.yml plugins/EvenMoreFish/
cp -a $YEDEK/AT-PinataParty/config.yml plugins/AT-PinataParty/
cp -a $YEDEK/ChatGames/rewards.yml plugins/ChatGames/
cp -a $YEDEK/AxAFKZone/zones/afk.yml plugins/AxAFKZone/zones/
cp -a $YEDEK/CrazyVouchers/codes/Starter-Money.yml plugins/CrazyVouchers/codes/
cp -a $YEDEK/PlayerAuctions/config.yml plugins/PlayerAuctions/
cp -a $YEDEK/AxTrade/currencies.yml plugins/AxTrade/
cp -a $YEDEK/NotBounties/settings/money.yml plugins/NotBounties/settings/
cp -a $YEDEK/NotBounties/config.yml plugins/NotBounties/
cp -a $YEDEK/PlayerWarps/config.yml plugins/PlayerWarps/
cp -a $YEDEK/BetterRTP/economy.yml plugins/BetterRTP/
cp -a $YEDEK/UltimateClaims/config.yml plugins/UltimateClaims/
cp -a $YEDEK/UltimateClaims/items.yml plugins/UltimateClaims/
cp -a $YEDEK/BetterRTP/config.yml plugins/BetterRTP/
cp -a $YEDEK/Essentials/config.yml plugins/Essentials/
cp -a $YEDEK/UltraCosmetics/config.yml plugins/UltraCosmetics/
cp -a $YEDEK/PlayerAuctions/lang/tr_TR.yml plugins/PlayerAuctions/lang/
cp -a $YEDEK/NotBounties/language.yml plugins/NotBounties/
cp -a $YEDEK/Jobs/generalConfig.yml plugins/Jobs/
cp -a $YEDEK/MythicMobs/skills/bosses.yml plugins/MythicMobs/skills/
cp -a $YEDEK/InteractionVisualizer/config.yml plugins/InteractionVisualizer/
cp -a $YEDEK/InteractionVisualizer/Language_Repo/sk_SK/config.yml plugins/InteractionVisualizer/Language_Repo/sk_SK/
cp -a $YEDEK/InteractionVisualizer/Language_Repo/zh_CN/config.yml plugins/InteractionVisualizer/Language_Repo/zh_CN/
cp -a $YEDEK/InteractionVisualizer/Language_Repo/zh_TW/config.yml plugins/InteractionVisualizer/Language_Repo/zh_TW/
cp -a $YEDEK/Topper/messages.yml plugins/Topper/
cp -a $YEDEK/Multiverse-Core/config.yml plugins/Multiverse-Core/
cp -a $YEDEK/AT-PinataParty/lang/tr_TR.yml plugins/AT-PinataParty/lang/
cp -a $YEDEK/AuraSkills/menus/abilities.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/menus/leaderboard.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/menus/level_progression.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/menus/skills.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/menus/sources.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/menus/stat_info.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/menus/stats.yml plugins/AuraSkills/menus/
cp -a $YEDEK/AuraSkills/messages/messages_tr.yml plugins/AuraSkills/messages/
cp -a $YEDEK/AxTrade/guis.yml plugins/AxTrade/
cp -a $YEDEK/BackpackPlus/localization/tr.yml plugins/BackpackPlus/localization/
cp -a $YEDEK/Bloons/config.yml plugins/Bloons/
cp -a $YEDEK/Bloons/balloons/color_pack_example.yml plugins/Bloons/balloons/
cp -a $YEDEK/ChatColor2/gui.yml plugins/ChatColor2/
cp -a $YEDEK/ChatColor2/old-gui.yml plugins/ChatColor2/
cp -a $YEDEK/ChatGames/games/multiple-choice.yml plugins/ChatGames/games/
cp -a $YEDEK/ChatGames/games/multiple-choice-orta.yml plugins/ChatGames/games/
cp -a $YEDEK/ChatGames/games/multiple-choice-zor.yml plugins/ChatGames/games/
cp -a $YEDEK/ChatGames/games/trivia.yml plugins/ChatGames/games/
cp -a $YEDEK/ChatGames/games/trivia-orta.yml plugins/ChatGames/games/
cp -a $YEDEK/ChatGames/games/trivia-zor.yml plugins/ChatGames/games/
cp -a $YEDEK/DeluxeMenus/gui_menus/coinshop/tags.yml plugins/DeluxeMenus/gui_menus/coinshop/
cp -a $YEDEK/DeluxeMenus/gui_menus/tags/tags_texts_1.yml plugins/DeluxeMenus/gui_menus/tags/
cp -a $YEDEK/DeluxeMenus/gui_menus/warps/warps.yml plugins/DeluxeMenus/gui_menus/warps/
cp -a $YEDEK/EternalTags/tags.yml plugins/EternalTags/
cp -a $YEDEK/EvenMoreFish/gui/journal/fish.yml plugins/EvenMoreFish/gui/journal/
cp -a $YEDEK/EvenMoreFish/gui/sell/confirm.yml plugins/EvenMoreFish/gui/sell/
cp -a $YEDEK/ExcellentCrates/lang/lang_tr.yml plugins/ExcellentCrates/lang/
cp -a $YEDEK/ExcellentCrates/lang/messages_tr.yml plugins/ExcellentCrates/lang/
cp -a $YEDEK/Jobs/locale/messages_tr.yml plugins/Jobs/locale/
cp -a $YEDEK/PlayerWarps/categories.yml plugins/PlayerWarps/
cp -a $YEDEK/LagFixer/config.yml plugins/LagFixer/
cp -a $YEDEK/LagFixer/modules/LagShield.yml plugins/LagFixer/modules/
cp -a $YEDEK/NotBounties/settings/databases.yml plugins/NotBounties/settings/
cp -a $YEDEK/ViaVersion/config.yml plugins/ViaVersion/
cp -a $YEDEK/../bukkit.yml plugins/../
cp -a $YEDEK/../server.properties plugins/../
cp -a $YEDEK/../spigot.yml plugins/../
cp -a $YEDEK/../config/paper-global.yml plugins/../config/
cp -a $YEDEK/../config/paper-world-defaults.yml plugins/../config/
```
<!-- GERI-ALMA-BITIS -->

### 9.3 Multiverse portal kilidini kapatma (yalnızca bunu geri almak için)

Acil durum ya da yalnızca portal kilidini kaldırmak için, sunucu açıkken: `Multiverse-Core/config.yml → world.enforce-access: false`, sonra `/mv reload`. İzinleri silmeniz gerekmez (`multiverse.access.*`
`enforce-access` kapalıyken kullanılmaz). Sırayı tersine çevirmeyin: izinleri önce silerseniz ve `enforce-access` açık kalırsa OP olmayan herkes `world` ve `lobby` dâhil hiçbir dünyaya giremez.
CE `hs_kapi_*` olayları ayrıca çalışır; onları da kapatmak için `ConditionalEvents/events/hs_sistem.yml` dosyasını silin (ilk giriş ve ölüm cezası da kapanır).

### 9.4 LuckPerms grupları ve izinleri

Sunucu açık, `enforce-access` kapalı iken. Önce default gruba yazılan izinler, sonra track ve gruplar silinir; gruplara yazılan izinler (`hs.cag.N`, `multiverse.access.*`, `pa.limit.N` …) gruplarla birlikte gider:

<!-- LP-GERI-ALMA-BASLA -->
```
# 1) default gruba yazılan izinleri kaldır (Multiverse enforce-access ÖNCE kapatılmış olmalı)
lp group default permission unset essentials.pay
lp group default permission unset axtrade.trade
lp group default permission unset pa.purchase
lp group default permission unset pa.bid
lp group default permission unset notbounties.set
lp group default permission unset notbounties.whitelist
lp group default permission unset essentials.eco.loan
lp group default permission unset jobs.nearspawner.-0.85
lp group default permission unset jobs.max.2
lp group default permission unset multiverse.access.world
lp group default permission unset multiverse.access.lobby

# 2) çağ track'i ve grupları sil (gruplara yazılan izinler onlarla birlikte gider)
lp deletetrack cag
lp deletegroup cag-6
lp deletegroup cag-5
lp deletegroup cag-4
lp deletegroup cag-3
lp deletegroup cag-2
lp deletegroup cag-1
```
<!-- LP-GERI-ALMA-BITIS -->

- `lp deletegroup`, oyunculardaki `group.cag-N` düğümlerini her zaman temizlemez; kalanlar etkisizdir (olmayan grubu miras alır). İsterseniz kalıntıları `lp bulkupdate` ile silebilirsiniz,
  ancak o komut **geri alınamaz** ve söz dizimi bu ortamda doğrulanmadı: önce `lp export hs-sonrasi` alın.
- Default grubun kurulumdan önce bu izinlerden bazılarını zaten taşıdıysa (kaydettiğiniz `permission info` notu), `unset` satırlarını yalnızca paketin eklediklerine kısıtlayın.
- Yetkili gruplarınıza elle verdiğiniz `multiverse.access.*` izni kalabilir; zararsızdır.
- Mevcut oyuncuları geçişle (§8) çağlara atadıysanız `lp user <uuid> parent clear-track cag` ile çıkarın (rütbe ve `default` korunur).

### 9.5 ExcellentEconomy `parca` birimi

`parca.yml` §9.2'de silinir; birim sunucu yeniden başlatılınca kalkar (`/parca` komutu kaybolur). Oyuncuların `parca` bakiyeleri veri tabanındaki `parca` sütununda kalır; eklenti sütunu silmez
(doğrulanmadı) ve kalması zararsızdır, paketi yeniden kurarsanız bakiyeler geri gelir. Kalıcı silmek isterseniz önce sunucu kapalıyken `ExcellentEconomy/data.db` yedeğini alın;
SQLite sütun silme komutu sürüme bağlıdır ve burada doğrulanmadı. `souls.yml` yedekten geri döner (`Symbol` ve `Format` eski hâline), Ruh bakiyeleri değişmez; Altın (`coins`) hiçbir adımda etkilenmez.

### 9.6 Tek özelliği kapatma (kısmi)

| Özellik | Yapılacak |
|---|---|
| Bakır Çağı ticaret kilidi | `lp group default permission unset essentials.pay` (ve `axtrade.trade`, `pa.purchase`, `pa.bid`, `notbounties.set`, `notbounties.whitelist`) ya da `cag-1` yerine default'a `true` verin; CE `hs_mesajlar.yml` kilit olaylarını silip `ce reload` |
| Portal kilidi | §9.3 |
| Ölüm cezası | `ConditionalEvents/events/hs_sistem.yml` içinde `hs_olum_cezasi` olayını silip `ce reload` (dosya üretilmiştir; yeniden üretimde geri gelir) |
| Komut ücretleri | `Essentials/config.yml → command-costs:` içini boşaltıp `essentials reload`; CE `hs_ucret_*` olaylarını silin |
| Dükkân | `UltimateShop/shops/hs_*.yml` ve `menus/hs-carsi.yml` silinip `shop reload` |
| Çağ menüsü | `DeluxeMenus/config.yml → gui_menus:` içinden `caglar` ve `kadim_tezgah` kayıtlarını silip `dm reload` |
| Rehber menüsü | `gui_menus:` içinden `rehber` kaydını silip `dm reload` |
| Kararlar (S26, S27, S30, S38, S39, S40, S43, S44, S57) | `kaynak/denge.yml → kararlar` içinde ilgili satırı "eski" değerine çevirin, `python kaynak/generator.py`, değişen dosyayı yeniden kopyalayın / yamayı geri alın. Her satırın etkisi `docs/KARARLAR_UYGULAMA.md`'de |
