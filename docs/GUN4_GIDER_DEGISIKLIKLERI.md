# Gün 4: Gider (yutak) değişiklikleri

**Tarih:** 2026-11-25
**Kapsam:** `sunucu/plugins/_HardSurvival-Paket/`. Değişiklikler yalnızca `kaynak/denge.yml` (yeni `yutaklar:` bölümü)
ve `kaynak/generator.py` (yeni "7) YUTAKLAR" bölümü, `luckperms_uret` ve `KILITLER`) üzerinden yapıldı. Paket
çıktıları üretici çalıştırılarak oluştu; hiçbiri elle düzenlenmedi. Canlı config'lere (`sunucu/plugins/<Eklenti>/`)
dokunulmadı.
**Belgeler:** envanter `docs/GIDER_ENVANTERI.md`, tasarım `01_TASARIM_BELGESI.md §13`, karar bekleyenler `SORUNLAR.md`
S38–S46. Kurulum tablosu `00_KURULUM.md §3–4`, duman testi adımları 13–16.

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üreticiyi iki kez çalıştırma | 486 çıktı dosyasının (`plugins/`, `veri/`, `kurulum/`) sha256 listesi aynı: deterministik |
| Temiz üretim (yalnızca `kaynak/` kopyalanıp `SUNUCU_PLUGINS` ile) | Paketle byte düzeyinde aynı |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | 484 dosya, **0 bulgu** |
| Gün 2–3 çıktıları | Önceki 474 dosyadan yalnızca Gün 4 kapsamındaki 2 dosya değişti: `kurulum/luckperms_komutlari.txt`, `plugins/Essentials/config.YAMA.yml`. Diğer 472 dosya (Quests, kasalar, menüler, `caglar.yml` dahil) byte düzeyinde aynı. 12 yeni dosya |
| Canlıdan türetme | Her çıktı `canli_turet` ile üretildi: değiştirilecek her yaprak anahtar canlıda olmalı (yoksa üretim durur, sınandı); yalnızca değeri değişen yapraklar `yorumlu_yama` ile yazılır, sonuç `derin_birlestir(canlı, değişiklik)` ile karşılaştırılır. `diff canlı paket`: yalnızca başlık satırı ve tablodaki anahtarlar |
| Kozmetik ölçekleme yolu | Geçici kopyada `cosmetics_hats: 2.5` ile denendi: 3 dosya, 33 fiyat; `eco take`, bakiye koşulu ve lore aynı eşlemeyle değişti, `_yaml_esit` geçti |
| Bütçe eşiği | Ömür boyu yutak/kaynak 0,899 (hedef 0,70–0,95). Bant dışı denge üretimi durdurur |

## `denge.yml` değişiklikleri

Yeni bölüm `yutaklar:`. Gerekçe tasarım §13'te.

| Anahtar | Değer | Anlamı |
|---|---|---|
| `referans_cag` | 3 | Çağ bilmeyen eklentilerde sabit ücretlerin çapası, W(3) = 3 604 ⛃ |
| `devir_vergisi_yuzde` | 5 | AxTrade para takası, PlayerAuctions satış ve teklif, NotBounties ödül koyma |
| `ticaret_kilidi` | cag 2: `essentials.pay`, `axtrade.trade`, `pa.purchase`, `pa.bid`, `notbounties.set`, `notbounties.whitelist` | Bakır Çağı kilidi (jar'dan doğrulandı) |
| `essentials.komut_oran` | home/warp/pay/ptime 0,005; tpa/tpahere/back/hat/enderchest 0,01; feed 0,02; repair/heal 0,10; repair-all 0,30 | × W(3) |
| `essentials.ev_siniri` | 2/3/4/5/6/8 | Eski `luckperms_uret` içindeki sabit tablo buraya taşındı; `KILITLER` (çağ menüsü) de buradan okuyor (çıktı aynı) |
| `mezat` | ilan %1, asgari 0,002 × W(3), ilan hakkı 3/5/7/9/12 (cag 2–6) | PlayerAuctions |
| `odul_koyma.beyaz_liste_oran` | 0,01 | NotBounties beyaz liste |
| `warp` | oluşturma 0,5; ad/taşıma 0,05; öne çıkarma 2,0; giriş tavanı 0,02; sınır 1/1/2/2/3/4 | PlayerWarps |
| `rtp.dunya_oran` | world 0,15; nether 0,30; end 0,45 | × W(e), BetterRTP grupları |
| `claim` | chunk başına haftalık 0,20 × W(3); DEFAULT; sınır 4/4/6/8/10/12 | UltimateClaims |
| `kozmetik` | çağ 4, tolerans 0,02, 17 kategori saati (0,36 – 13,5) | DeluxeMenus kozmetik menüleri |
| `butce` | oran 0,70–0,95, zaman çarpanı 1,5, Kadim 100 sa, ölüm 0,1/sa, kullanım ve pay varsayımları | §13.5 hesabı ve Gün 5 simülasyon parametreleri |

İlk denemede Elmas Çağı oranı 0,96 çıktı (bant dışı). Ayar: claim haftalık 0,25 → 0,20, RTP 0,25/0,50/0,75 →
0,15/0,30/0,45. Sonuç 0,948.

## `generator.py` değişiklikleri

| Fonksiyon | Ne yapar | Kanıt |
|---|---|---|
| `canli_anahtar_denetle`, `canli_turet` | Canlıda olmayan anahtarda durur; yalnızca değişen yaprakları yazar; değişiklikleri `veri/yutak_degisiklikleri.csv`'ye kaydeder | Gün 2–3 kuralı |
| `essentials_yama_uret` | Canlı `config.yml`'i okur, `sethome-multiple` ve `command-costs` bölümlerinin varlığını ve komut adlarını (`ESS_KOMUTLAR`) denetler; canlı rütbe kayıtlarını yamaya not olarak yazar | EssentialsX 2.22.1: `plugin.yml → commands`; `Settings.getHomeLimit`, `Settings.getCommandCost`, `EssentialsCommand.run → Trade.charge`, `Commandrepair` → `repair-all` |
| `mezat_uret` | PlayerAuctions `percentage-cut` (satış, teklif), `sell-price`, `sell-price-rate`, `min-sell-price-rate` | PlayerAuctions 1.34.2: `l.b.getSellPrice`, `auction.g` (`/100`) |
| `takas_uret` | AxTrade `currencies.Vault.tax` | AxTrade 1.28.2: `TaxUtils` |
| `odul_koyma_uret` | NotBounties `bounty-tax`, `bounty-whitelist.cost` | NotBounties 1.22.37: `Commands` izinleri, `Money` |
| `warp_uret` | PlayerWarps FIXED fiyat ve ücretler | PlayerWarps 5.0.0: `EconomyAction.calculate`, `CustomPrice.getPrice` (her zaman 0), `TeleportToWarpAction$1` (giriş ücreti sahibe) |
| `rtp_uret` | `economy.yml` varsayılan fiyatlar (canlıdan türetilir) + `config.YAMA.yml` (6 çağ grubu, dünya başına `Priority`/`Price`) | BetterRTP 3.6.13: `WorldPermissionGroup` (Priority, Price, `setupDefaults`), `HelperRTP` (en yüksek Priority), `PermissionCheck` (`betterrtp.group.`) |
| `claim_uret` | UltimateClaims dakikalık chunk ücreti, `Cost Equation`, yakıt dakikaları (S0'dan) | UltimateClaims 3.9.0: `PowerCell.tick`, `getEconomyValue`, `PowerCellTask` (1 200 tick), `PlayerUtils.getNumberFromPermission` (en büyük) |
| `kozmetik_uret` | 31 menüden `eco take` fiyatlarını kategori bazında okur; kategori ortalaması = saat × W(4); sapma toleransın altındaysa dokunmaz (önceki çıktıyı siler), üstündeyse `eco take`, `%vault_eco_balance% >= N` ve lore'u aynı eşlemeyle değiştirir; `veri/kozmetik_fiyatlari.csv` | Menü yapısı: `click_requirement` javascript + `[console] lp user … permission set` + `eco take` |
| `yutak_butcesi` | Çağ başına saatlik kaynak/yutak, `veri/yutak_butcesi.csv`; ömür boyu oran bant dışındaysa durur | Tasarım §13.5 |
| `luckperms_uret` | Ticaret kilidi `denge.yml`'den; `playerauctions.sell` (jar'da yok) çıkarıldı; `pa.limit.N`, `playerwarps.limit.N`, `ultimateclaims.maxclaims.N`, `betterrtp.group.cagN` eklendi. Essentials yaması artık burada değil | Jar izinleri (`docs/GIDER_ENVANTERI.md §4`) |
| `CANLI_GEREKLI` | 10 yeni canlı dosya üretim başlamadan denetleniyor | Gün 2 kuralı |

## Eski → yeni değerler

Tam liste (59 satır): `sunucu/plugins/_HardSurvival-Paket/veri/yutak_degisiklikleri.csv`.

### Doğrudan kopyalanan dosyalar (canlıdan türetildi)

| Eklenti | Dosya | Anahtar | Eski (canlı) | Yeni | Not |
|---|---|---|---|---|---|
| PlayerAuctions | `config.yml` | `settings.auction.percentage-cut` | -1 | 5 | Satış vergisi %, yakılır |
| PlayerAuctions | `config.yml` | `settings.bidding.percentage-cut` | -1 | 5 | Teklifli satış vergisi % |
| PlayerAuctions | `config.yml` | `settings.auction.economy.sell-price` | -1 | 1 | İlan ücreti (fiyatın %'si) |
| PlayerAuctions | `config.yml` | `settings.auction.economy.sell-price-rate` | false | true | |
| PlayerAuctions | `config.yml` | `settings.auction.economy.min-sell-price-rate` | 0 | 5 | 0,002 × W(3) |
| AxTrade | `currencies.yml` | `currencies.Vault.tax` | 10 | 5 | Devir vergisi |
| NotBounties | `settings/money.yml` | `bounty-tax` | 0.0 | 0.05 | |
| NotBounties | `config.yml` | `bounty-whitelist.cost` | 10 | 35 | 0,01 × W(3) |
| PlayerWarps | `config.yml` | `config.free-warps` | 1 | 0 | |
| PlayerWarps | `config.yml` | `config.warp-pricing` | FREE | FIXED | CUSTOM bu sürümde 0 |
| PlayerWarps | `config.yml` | `config.warp-fixed-price` | 0 | 1 800 | 0,5 × W(3) |
| PlayerWarps | `config.yml` | `config.rename-warp-fee` | 0 | 180 | |
| PlayerWarps | `config.yml` | `config.relocate-warp-fee` | 0 | 180 | |
| PlayerWarps | `config.yml` | `config.feature-warp-fee` | 10 000 | 7 200 | 2 × W(3) |
| PlayerWarps | `config.yml` | `config.max-warp-admission` | 100 000 | 70 | Vergisiz aktarım tavanı |
| BetterRTP | `economy.yml` | `Economy.Price` | 2 000 | 540 | Grup izni olmayanlar |
| BetterRTP | `economy.yml` | `CustomWorlds.Prices` (world / nether / end) | 2 000 / 4 500 / 10 000 | 540 / 1 100 / 1 600 | W(3) |
| UltimateClaims | `config.yml` | `Main.PowerCell Economy Value` | 1 | 0.0715 | Chunk başına ⛃/dk |
| UltimateClaims | `config.yml` | `Main.Cost Equation` | NONE | DEFAULT | × chunk sayısı |
| UltimateClaims | `items.yml` | `items.0.value` (demir) | 30 | 43 | S0 3,06 / 0,0715 |
| UltimateClaims | `items.yml` | `items.1.value` (elmas) | 90 | 427 | S0 30,56 / 0,0715 |
| UltimateClaims | `items.yml` | `items.2.value` (netherit) | 270 | 16 317 | S0 1 166,67 / 0,0715 |

### Yamalar (elle birleştirilir)

| Dosya | Anahtar | Canlı | Eski paket yaması | Yeni |
|---|---|---|---|---|
| `Essentials/config.YAMA.yml` | `sethome-multiple.cag1…cag6` | yok (default 3, guardian 5, champion 10, warlord 20) | 2/3/4/5/6/8 | 2/3/4/5/6/8 (değişmedi; artık `denge.yml`'den) |
| `Essentials/config.YAMA.yml` | `command-costs.home` | — | — | 20 |
| | `command-costs.tpa` / `tpahere` | — | — | 35 / 35 |
| | `command-costs.back` | — | 120 | 35 |
| | `command-costs.warp` | — | — | 20 |
| | `command-costs.pay` | — | — | 20 |
| | `command-costs.repair` / `repair-all` | — | 750 / — | 360 / 1 100 |
| | `command-costs.feed` | — | 150 | 70 |
| | `command-costs.heal` | — | 600 | 360 |
| | `command-costs.hat` | — | 50 | 35 |
| | `command-costs.enderchest` | — | 40 | 35 |
| | `command-costs.ptime` | — | 25 | 20 |
| `BetterRTP/config.YAMA.yml` | `PermissionGroup.Groups` + cag1…cag6 (world / nether / end) | guardian, champion | — | cag1 230/450/680 · cag2 350/700/1 050 · cag3 540/1 100/1 600 · cag4 840/1 700/2 500 · cag5 1 300/2 600/3 900 · cag6 2 000/4 050/6 050 |

### LuckPerms (`kurulum/luckperms_komutlari.txt`)

| Satır | Eski | Yeni |
|---|---|---|
| `cag-2` / `default` `playerauctions.sell` | true / false | **kaldırıldı** (jar'da böyle bir izin yok; `pa.sell` yalnızca `sell-command-permission: true` iken aranır) |
| `cag-2` / `default` `pa.purchase`, `pa.bid`, `notbounties.set`, `notbounties.whitelist` | — | true / false |
| `cag-2`…`cag-6` `pa.limit.N` | — | 3 / 5 / 7 / 9 / 12 |
| `cag-1`…`cag-6` `playerwarps.limit.N` | — | 1 / 1 / 2 / 2 / 3 / 4 |
| `cag-1`…`cag-6` `ultimateclaims.maxclaims.N` | — | 4 / 4 / 6 / 8 / 10 / 12 |
| `cag-1`…`cag-6` `betterrtp.group.cagN` | — | true |
| `essentials.pay`, `axtrade.trade`, sethome, jobs satırları | aynı | aynı (sıra korunarak `denge.yml`'den) |

### Kozmetik menüleri

17 kategori, 422 satın alma, katalog toplamı 16 604 861 ⛃. Her kategorinin ölçeği 0,9993 – 1,0049 (tolerans %2
içinde) → **fiyatlar değişmedi**, menü dosyaları pakete yazılmadı. `backpacks` ve `fishing_baits` işlevsel, dokunulmadı.
Ayrıntı: `veri/kozmetik_fiyatlari.csv`.

## Elle uygulanacaklar

- `plugins/Essentials/config.YAMA.yml`: `sethome-multiple` altına 6 kayıt ekleyin, `command-costs` altına 13 bedel
  yazın. `default: 3` kararı S40.
- `plugins/BetterRTP/config.YAMA.yml`: 6 grubu `PermissionGroup.Groups` listesinin sonuna ekleyin (rütbe grubu notu,
  S43).
- `kurulum/luckperms_komutlari.txt`: Gün 4 satırları. Önce `lp group default permission info` (S44, S45).
- Karar bekleyen ve üreticinin dokunmadığı: UltraCosmetics `Attribute-Bonus` (S39), `/pay` vergisi (S38).

## Doğrulanamayanlar

- **Oyun içi test yapılmadı.** Bütün davranış kanıtları jar bytecode'undan ve canlı dosyalardan.
- LuckPerms verisi depoda yok: default grupta `pa.limit.*`, `pa.purchase`, `essentials.eco.loan` olup olmadığı;
  `pa.commands` gibi Bukkit üst izni açıkken açık `pa.purchase false` düğümünün önce geldiği (S45).
- BetterRTP grup fiyatının `Economy.Enabled` ile birlikte uygulandığı (`WorldPermissionGroup` `Economy.Enabled`
  okuyup `Price`'ı alıyor; oyun içinde denenmedi). Rütbe grubu çakışması (S43).
- Essentials `/tpa` ücretinin istek sahibinden kabul anında alındığı (`Commandtpaccept` `Trade` kuruyor; kimden
  çekildiği satır satır izlenmedi).
- UltimateClaims yakıt değeri ondalık değil tamsayı (`ItemManager.getItemValue` int); `PowerCell Economy Value`
  ondalık (`getDouble`).
- Bütçe tablosundaki kullanım ve pay varsayımları ölçülmedi (S46); `zaman_carpani` 1,5 bir tahmin.
