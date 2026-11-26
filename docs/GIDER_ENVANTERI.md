# Gider (para yutağı) envanteri — Gün 4

**Tarih:** 2026-11-25
**Kapsam:** canlı config'ler (`sunucu/plugins/<Eklenti>/`, salt okunur) ve jar'lar (`scratchpad/jars/`). Her satırda
canlıdaki değer, önerilen (üreticinin yazdığı) değer ve gerekçe var. Önerilen değerler `kaynak/denge.yml → yutaklar`
bölümünden gelir: `gider = oran × W(e)`, `W(e) = 1500 × 1,55^(e−1)`. Çağı bilmeyen eklentilerde `e = referans_cag = 3`
(W(3) = 3 604 ⛃). Tasarım: `01_TASARIM_BELGESI.md §13`. Değişiklik listesi: `docs/GUN4_GIDER_DEGISIKLIKLERI.md`.

Kanıt yöntemi: `unzip -p <jar> plugin.yml`, `javap -c -p -constants` ile ilgili sınıflar. "Jar" sütunu doğrulanan
davranışı özetler.

## 1. Para giderleri (yutaklar)

| Eklenti | Dosya | Gider | Mevcut ⛃ | Önerilen ⛃ | Gerekçe ve jar kanıtı |
|---|---|---|---|---|---|
| PlayerAuctions 1.34.2 | `config.yml → settings.auction.percentage-cut` | Satış vergisi | -1 (kapalı) | **%5** | Devir vergisi ile aynı oran. `auction.g`: `percentage-cut × (−1) / 100`; `percentage-cut-holder: ""` → para yakılır (config açıklaması). Satıcı öder (`buyer-pays-fee: false`) |
| PlayerAuctions | `settings.bidding.percentage-cut` | Teklifli satış vergisi | -1 | **%5** | Aynı |
| PlayerAuctions | `settings.auction.economy.sell-price` + `sell-price-rate` + `min-sell-price-rate` | İlan ücreti | -1 / false / 0 | **fiyatın %1'i, en az 5** | `l.b.getSellPrice`: rate açıkken `(int)(fiyat × sell-price / 100)`, sonra `max(…, min-sell-price-rate)`. Asgari = 0,002 × W(3) = 7,2 → 5 |
| PlayerAuctions | `settings.auction.expire-time` | İlan süresi | 2 880 dk | değişmedi | Süre gider değil; ilan sınırı `pa.limit.N` ile çağa bağlandı |
| PlayerAuctions | `sell-ranks-price`, `expire-ranks-time` | Grup bazlı ilan ücreti/süresi | `{}` | kullanılmadı | Vault grup desteği var (`Permission.hasGroupSupport`, ilk eşleşen grup). Yüzde ücret zaten çağdan bağımsız ölçeklendiği için gerek yok |
| AxTrade 1.28.2 | `currencies.yml → currencies.Vault.tax` | Para takası vergisi | %10 | **%5** | Devir vergisi tek oran (mezat ile aynı). `TaxUtils.getTaxPercent`: `settings.tax`, en çok 100; alıcıya `tutar × (1 − tax/100)` verilir, fark yakılır. Eşya takası vergisiz |
| NotBounties 1.22.37 | `settings/money.yml → bounty-tax` | Ödül koyma vergisi | 0,0 | **0,05** (%5) | Ondalık: 100'lük ödül 105'e konur. Devir vergisi ile aynı |
| NotBounties | `config.yml → bounty-whitelist.cost` | Beyaz liste (oyuncu başına) | 10 | **35** | 0,01 × W(3). Beyaz liste, ödülü yalnızca seçilen oyuncunun alabilmesini sağlar (alt hesap aktarımı, S37) → izin de Bakır'a bağlandı |
| NotBounties | `settings/money.yml → death-tax` | Ödüllü oyuncunun ölüm vergisi | 0,0 | değişmedi | Tasarım §7.3: PvP ölümünde ceza yok |
| NotBounties | `settings/immunity.yml` (SCALING, oran 1,0) | Ödül dokunulmazlığı satın alma | harcama kadar koruma | değişmedi | İsteğe bağlı yutak; oyuncu korunmak istediği tutar kadar öder |
| PlayerWarps 5.0.0 | `config.yml → config.warp-pricing / warp-fixed-price / free-warps` | Warp oluşturma | FREE, 0, ilk 1 ücretsiz | **FIXED, 1 800, ücretsiz yok** | 0,5 × W(3). `EconomyAction.calculate`: `getPrice(sahip_olunan − free-warps)`. **`CustomPrice.getPrice` her zaman 0 döndürür** → canlıdaki CUSTOM formülü (`100000 + {amount} × 20000`) bu sürümde çalışmaz |
| PlayerWarps | `rename-warp-fee`, `relocate-warp-fee` | Ad değiştirme, taşıma | 0, 0 | **180, 180** | 0,05 × W(3) |
| PlayerWarps | `feature-warp-fee` | 1 saat öne çıkarma | 10 000 | **7 200** | 2 × W(3) |
| PlayerWarps | `max-warp-admission` | Giriş ücreti tavanı | 100 000 | **70** | Giriş ücreti **yutak değil, aktarım**: `TeleportToWarpAction$1` ziyaretçiden `withdrawPlayer`, sahibe `depositPlayer` (vergisiz). Tavan 0,02 × W(3). Ayar izni `playerwarps.settings.setadmission` plugin.yml'de tanımsız (OP) |
| PlayerWarps | `set-status/type/preview/description/display-name-fee` | Diğer ayarlar | 0 | değişmedi | Kozmetik ayar, ücret gereksiz |
| UltimateClaims 3.9.0 | `config.yml → Main.PowerCell Economy Value` | Claim bakımı (güç hücresine yatırılan para) | 1 ⛃/dk (claim başına) | **0,0715 ⛃/dk/chunk** | `PowerCellTask` 1 200 tick'te (1 dk) bir `tick()`: güç −1; güç bitince önce eşya, sonra para (`economyBalance −= getEconomyValue()`). **Sahibi çevrimdışıyken de işler.** Haftalık chunk başına 0,20 × W(3) = 721 ⛃ |
| UltimateClaims | `Main.Cost Equation` | Bakımın büyüklükle ölçeklenmesi | NONE | **DEFAULT** | `getEconomyValue`: DEFAULT → değer × `getClaimSize()` |
| UltimateClaims | `items.yml → items.N.value` | Yakıt eşyası dakika değeri | demir 30, elmas 90, netherit 270 | **43, 427, 16 317** | Dakika = S0(eşya) / dakikalık ücret (emek çapası). Eşya yakıtı büyüklükle ölçeklenmez (`tick()` eşya başına sabit dakika ekler) |
| UltimateClaims | `Main.Max Chunks` | Claim büyüklüğü | 4 | 4 (Çakıl/Bakır) | Çağla büyür: `ultimateclaims.maxclaims.N` (`PlayerUtils.getNumberFromPermission`, en büyüğü) → 4/4/6/8/10/12 |
| UltimateClaims | claim oluşturma/genişletme | — | ücret yok | — | Jar'da claim oluşturma ücreti yok. Güç hücresi tarifi (8 demir + 1 elmas) eşya yutağı |
| Essentials 2.22.1 | `config.yml → command-costs` | /home, /tpa, /tpahere, /back, /warp, /pay, /repair, /feed, /heal, /hat, /enderchest, /ptime | canlıda boş (eski paket yaması: repair 750, feed 150, heal 600, back 120, hat 50, enderchest 40, ptime 25) | **home 20, tpa 35, tpahere 35, back 35, warp 20, pay 20, repair 360, repair-all 1 100, feed 70, heal 360, hat 35, enderchest 35, ptime 20** | **Grup bazlı değil:** `Settings.getCommandCost` tek değer döndürür, muafiyet yalnızca `essentials.nocommandcost.<komut>` / `.all`. Bu yüzden W(3) ile fiyatlandı. Her komut `EssentialsCommand.run` sonunda `Trade(getName()).charge` ile ücretlendirilir; `repair-all` `Commandrepair` alt maliyeti, `warp-<ad>` warp başına |
| Essentials | `sethome-multiple` | Ev sınırı (S23) | default 3, guardian 5, champion 10, warlord 20 | **+ cag1..cag6: 2/3/4/5/6/8** | `Settings.getHomeLimit`: `essentials.sethome.multiple` varsa `default` taban, sonra yetkili olunan her rütbenin en büyüğü. **default 3 > Çakıl 2** (S40) |
| Essentials | `/pay` | Oyuncuya para gönderme | ücretsiz | **20 sabit** + Bakır kilidi | Yüzde vergi desteklenmez (`Commandpay` yalnızca `Trade(BigDecimal)` aktarır). Büyük aktarımlar vergisiz kalır (S38) |
| BetterRTP 3.6.13 | `economy.yml → Economy.Price`, `CustomWorlds.Prices` | Rastgele ışınlanma (grup izni olmayanlar) | world 2 000, nether 4 500, end 10 000 | **540 / 1 100 / 1 600** (W(3)) | Varsayılan fiyat; çağ grubu olan oyuncu aşağıdaki fiyatı öder |
| BetterRTP | `config.yml → PermissionGroup.Groups` | Çağ başına RTP fiyatı | guardian, champion (yalnızca Cooldown) | **+ cag1..cag6** (world 0,15·W(e), nether 0,30·W(e), end 0,45·W(e)) | **Grup bazlı fiyat var:** `WorldPermissionGroup` dünya ayarında `Priority`, `Price`, `Cooldown` okur; `HelperRTP` izni olan gruplardan Priority'si en yüksek olanı seçer. İzin `betterrtp.group.<grup>` |
| UltimateShop (paket) | `shops/hs_*.yml` | Sunucudan alış | B0 = 1,6 V, talep eğrisi | değişmedi | Gün 1–2 paketi (tasarım §3.3) |
| DeluxeMenus (kozmetik menüleri) | `gui_menus/{cosmetics,tags,toolskins,petshop,furniture}/*.yml` | Şapka, emote, mermi/parçacık efekti, balon, sohbet rengi, parlama, etiket, alet görünümü, evcil hayvan, mobilya | 17 kategori, 422 satın alma, katalog toplamı 16,6 milyon ⛃ (kategori ortalaması 2 001 – 75 411) | **çapaya bağlandı, değerler korundu** | Satın alma: `eco take` + `lp user … permission set ultracosmetics.*/eternaltags.tag.*/…`. Kategori ortalaması = saat × W(4); tüm kategoriler çapadan %1'den az sapıyor (tolerans %2) → fiyatlar değişmedi. W veya saat değişirse kategori yeniden ölçeklenir (`veri/kozmetik_fiyatlari.csv`) |
| DeluxeMenus | `gui_menus/backpacks/backpacks.yml` | Sırt çantası (BackpackPlus) | 1 800, 3 200 | dokunulmadı | İşlevsel (depolama), kozmetik değil |
| DeluxeMenus | `gui_menus/fishing/fishing_baits.yml` | Balık yemi (EvenMoreFish) | 30 – 580 | dokunulmadı | İşlevsel: balık gelirini etkiler (S31 ile birlikte Gün 5) |
| UltraCosmetics 3.16 | `config.yml → No-Permission.Allow-Purchase`, `Purchase-Price` (540 adet, hepsi 500) | Menüden kozmetik satın alma | `Allow-Purchase: false` | değişmedi | Kapalı; fiyatlar etkisiz. Satış DeluxeMenus menülerinden yapılıyor |
| UltraCosmetics | `TreasureChests.Key-Price`, `Pets-Rename.Requires-Money.Price` | Hazine anahtarı, evcil hayvan adı | 1 000, 100 | değişmedi | İkisi de kapalı (`Enabled: false`) |
| Jobs 5.2.6.6 | `generalConfig.yml → Economy.Taxes` | Meslek vergisi | Gün 2 yaması: %8 | değişmedi | Saf yutak (`TransferToServerAccount: false`), bütçede sayıldı |
| Jobs | meslek katılma/ayrılma | — | anahtar yok | — | Jar'da katılma/ayrılma para ücreti anahtarı yok (yalnızca yeniden katılmada seviye kaybı). `SkipQuestCost: 0` (Jobs görevleri kapalı) |
| Jobs | `shopItems.yml` | Jobs dükkânı (`vaultPrice: 10000`) | örnek öğeler | değişmedi | `RequiredPermission: jobs.item.pickaxe`, `HideWithoutPermission`; örnek dosya |
| ConditionalEvents (paket) | `events/hs_sistem.yml → hs_olum_cezasi` | PvE ölüm cezası | Gün 1: %3, 1 000 altı muaf, tavan 30 000 | değişmedi | Tasarım §7.3; bütçede sayıldı |
| DeluxeMenus (paket) | `hardsurvival/caglar.yml`, `kadim_tezgah.yml` | Çağ bedeli, Kadim Mühür, Kadim teçhizat | Gün 1–2 | değişmedi | Tasarım §4; bütçede sayıldı |
| Citizens | `config.yml → npc-cost` | NPC oluşturma | 100 | değişmedi | `citizens.npc.create` yalnızca yetkili; oyuncu gideri değil |

## 2. Para gideri olmayan eklentiler (kontrol edildi)

| Eklenti | Bulgu |
|---|---|
| ExcellentEnchants 5.4.3 | `AnvilCost`, `MinCost/MaxCost` deneyim seviyesidir, para değil. Örs vanilla deneyimi kullanır |
| AxGraves 1.32.2 | Para ayarı yok (`xp-keep-percentage: 1.0`, `despawn-time-seconds: 600`) |
| CombatLogX | Para ayarı yok; savaştan çıkan oyuncu ölür (ConditionalEvents PvE cezası uygulanır, `%killer_type%` oyuncu değil) |
| EternalTags 1.3.5, ChatColor2 1.17, FancyGlow 2.10.3 | Eklentide fiyat yok; izinler DeluxeMenus kozmetik menülerinden satılıyor (yukarıda) |
| SkinsRestorer | Canlıda config klasörü yok; para ayarı yok |
| ExcellentCrates | `CostOptions` yalnızca anahtar (`Type: key`). Altın (`coins`) `Transfer_Allowed: false` |
| VotingPlugin `Shop.yml` | Oy puanı, Vault değil |

## 3. Kaynak tarafında bulunanlar (Gün 3 kapsamı dışında kalan)

| Eklenti | Ayar | Not |
|---|---|---|
| Essentials | `starting-balance: 1000` | Her yeni hesaba 1 000 ⛃ (0,67 W(1)). Bakır kilidi nedeniyle alt hesap bu parayı Bakır'a çıkmadan (7 500 ⛃ bedel) gönderemez |
| Essentials | `min-money: -10000` | `essentials.eco.loan` izni olan oyuncu 10 000 ⛃ borçlanabilir (para basma). LuckPerms verisi depoda yok (S44) |

## 4. Bakır Çağı ticaret kilidi (para aktarım yolları)

Bütün izinler jar'dan doğrulandı. Kurulum: `kurulum/luckperms_komutlari.txt` (default grupta `false`, `cag-2`'de `true`;
cag-2'nin ağırlığı 12 > default).

| Yol | İzin | Varsayılan (plugin.yml) | Jar kanıtı |
|---|---|---|---|
| `/pay` | `essentials.pay` | OP (tanımsız varsayılan) | `Commandpay` komut izni |
| AxTrade takas | `axtrade.trade` | true | `Commands` sınıfında `@CommandPermission("axtrade.trade")`; sağ-shift tıklama `EntityInteractListener` aynı izni arar |
| Mezattan alım | `pa.purchase` | OP | `i.g.j`: `Player.hasPermission("pa.purchase")`. Alım satıcıya para aktarır (alt hesap pahalı çöp ilanı alır) |
| Mezatta teklif | `pa.bid` | OP | `e.b.g`: komut izni |
| Mezata ilan | `pa.limit.N` | OP | `l.b`: `pa.limit.` önekli izinlerden en büyüğü; **izin yoksa sınır 0** → Çakıl'da ilan verilemez. Eski paketteki `playerauctions.sell` izni jar'da yok; `pa.sell` yalnızca `sell-command-permission: true` iken aranır |
| Ödül koyma | `notbounties.set` | true | `Commands`: 7 yerde `notbounties.set` |
| Ödül beyaz listesi | `notbounties.whitelist` | true | `Commands`: 10 yerde |
| Warp giriş ücreti | `playerwarps.settings.setadmission` | tanımsız (OP) | Kilitlenmedi; tavan 70 ⛃ (yukarıda) |

Kalan açık: Bakır+ iki hesap arasında `/pay` vergisizdir (S38). Ruh ve Kadim Parça zaten devredilemez.
