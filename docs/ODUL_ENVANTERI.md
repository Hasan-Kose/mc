# Ödül envanteri: pakete bağlanmamış gelir kapıları (Gün 3)

**Tarih:** 2026-11-25
**Kaynak:** canlı config'ler (`sunucu/plugins/<Eklenti>/`, salt okunur), jar'lar (`scratchpad/jars/`, `javap`).
**Çevrim:** eşyanın ⛃ karşılığı **S0 = T × 2000 / 3600 × 0,50** (`veri/esya_fiyatlari.csv`). Listede olmayan eşyalar
için emek tahmini kullanıldı; bunlar *t* ile işaretli ve `denge.yml → oduller.esya_emek_tahmini` içinde duruyor.
Kasaların beklenen değeri (EV) ExcellentCrates 6.6.1 `Crate.rollReward` mantığıyla hesaplandı: önce nadirlik
(`config.yml → Rewards.Rarities`, common 60 / rare 20 / epic 10), sonra nadirlik içinde ödül ağırlığı.
Kozmetik ödüller (kupon, mobilya, sırt çantası, arazi sınırı, rütbe) 0 ⛃ sayıldı.
**W(1) = 1 500 ⛃/sa** (Çakıl Çağı'nın hedef saatlik kazancı). Medyan oyuncu günde 2,2 saat oynar, yani günlük emek
geliri 3 300 ⛃'dir.

Sütunlarda "çağ etkisi" çağı atlatan eşyayı, "risk" de gelir dengesine etkiyi gösterir (K: kritik, Y: yüksek, O: orta, D: düşük).

## 1. Özet

Canlı ödüller, medyan bir Çakıl Çağı oyuncusunun saatlik kazancına **%174** ekliyor. Bunun %148'i yinelenen
ödüllerden, %26'sı tek seferlik ödüllerden geliyor. Tasarım, ödüllerin kazanca en çok %15 eklemesine izin veriyor.

| Kalem | Canlı günlük ⛃ | W(1) günlük payı | Yorum |
|---|---|---|---|
| Günlük görevler (ODailyQuests, 3 görev) | 3 098 | 2,07 | Tek başına günlük emek gelirine yakın |
| AFK havuzu (günde 4 sa AFK) | 620 | 0,41 | Pasif gelir, saatte 155 ⛃ |
| Giriş ödülleri (günlük, haftalık, aylık) | 559 | 0,37 | Anahtar ve altın dahil |
| Oy (2 site × vote kasası) | 349 | 0,23 | Kasa EV'si 174 ⛃; içinde netherit ve elmas zırh var |
| Piñata (günde 1 parti) | 263 | 0,18 | Katılımcı başına ~17 vuruş ödülü |
| Sohbet oyunları | 0 | — | Ödül, olmayan `common` kasasına gidiyor |
| **Yinelenen toplam** | **4 889** | **3,26** | Saatlik kazanca **%148** ekliyor |
| Tek seferlik: Quests (417) + battlepass | 480 600 | — | Kadim'e kadarki birikimli kazancın %26'sı |
| Başlangıç kodu `startermoney` (oyuncu başı 1 kez) | 71 795 | 47,9 | %5 olasılıkla 1 000 000 ⛃ |

Ayrıntı ve yeni değerler: `veri/odul_butcesi.csv`, `veri/kasa_degerleri.csv`, `veri/odul_degisiklikleri.csv`.
Anahtar ve Altın içeren eski değerler canlı kasa EV'leriyle hesaplandı (1 Altın = 318,5 / 50 = 6,4 ⛃). Yalnızca
piñata ve AFK'nın eski değerinde anahtar yeni EV ile sayıldı (fark %5'in altında).

## 2. Envanter

| Eklenti | Kaynak dosya | Ödül | ⛃ karşılığı | Sıklık | Çağ etkisi | Risk |
|---|---|---|---|---|---|---|
| VotingPlugin | `VoteSites.yml → EverySiteReward` | 1 `vote` anahtarı | 174 (vote EV) | Site başına günde 1 oy | Dolaylı: vote kasası | Y: siteler açılınca vote kasası çalışır. Şu an iki site de `Enabled: false` |
| VotingPlugin | `SpecialRewards.yml → VoteParty` | 200 oyda `pp summon spawn1` (piñata) | Piñata satırına bakın | 200 oyda bir | — | O: oy sayısına bağlı. Kilometre taşları, seriler ve sıralama ödülleri hep `Enabled: false` |
| VotingPlugin | `Shop.yml` | Elmas (3 puan), zümrüt (5 puan) | 31 / 39 | — | Elmas | D: `VoteShop.Enabled: false`, `PointsOnVote: 0` |
| ODailyQuests | `quests/easy.yml` (10 görev) | MONEY 50–600 | Ortalama 198 | Günde 1 | — | K |
| ODailyQuests | `quests/medium.yml` (10) | MONEY 300–900 | Ortalama 560 | Günde 1 | — | K |
| ODailyQuests | `quests/hard.yml` (10) | MONEY 1 200–5 500 (Wither 5 500) | Ortalama 2 340 | Günde 1 | Wither görevi Nether ister | K |
| ODailyQuests | `config.yml → global_reward`, `categories_rewards` | 2 000 ⛃ + 16 demir; 750–1 500 ⛃ + 1–3 elmas | 2 049; 781–1 592 | Görev başına | Elmas | Y: şu an `enabled: false`, açılırsa çağ atlatır |
| ODailyQuests | `totalRewards.yml` | 500–5 000 ⛃ (10/50/100/200 görevde) | 500–5 000 | Tek seferlik | — | O: `enabled: false` |
| ODailyQuests | `config.yml → reroll_*` | `reroll_only_if_not_achieved: false`, `reroll_maximum: -1` | Sınırsız | — | — | Y: `odailyquests.reroll` izni verilirse tamamlanan görev yeniden çekilip tekrar ödül alınabilir (izin varsayılanı OP, `plugin.yml`) |
| Quests | `quests/*.yml` (417 dosya) | `eco give` 250–6 000, tek seferlik (`repeatable: false`) | Toplam 446 000 | Görev başına 1 kez | Elmas/zümrüt cevheri, Nether, End görevleri | K: toplam, Netherit Çağı bedelinin (250 000) 1,8 katı |
| Quests | `quests/battlepass*.yml` (25) | Battlepass kademe izni | DeluxeMenus battlepass satırına bakın | Tek seferlik | — | — |
| ExcellentCrates | `crates/vote.yml` | 4 kömür bloğu, 2 demir bloğu, 8 kitaplık, 300/2 000 ⛃, 6 elmas, Koruma II elmas göğüslük, Verimlilik II elmas kazma, 1 netherit külçe, 10/20 Altın, sunshine/blaze anahtarı, arazi 5–6 chunk | EV 174 | Oy başına 1 | **Çakıl'da elmas zırh, elmas ve netherit** | K |
| ExcellentCrates | `crates/sunshine.yml` | 8 demir / 4 altın bloğu, elmas balta/kazma (Verimlilik IV), 2 netherit külçe, 6 büyülü altın elma, 2 500/4 000 ⛃, 80 Altın, blaze/oceanic anahtarı | EV 319 | Haftalık ödül, AFK, Altın dükkânı (50) | Netherit, büyülü altın elma | Y |
| ExcellentCrates | `crates/blaze.yml` | 12 demir / 8 altın bloğu, 8 elmas, elmas aletler (Onarım), 3 netherit külçe, 5 000 ⛃, 800 XP, 120 Altın, oceanic/amethyst anahtarı | EV 375 | Aylık ödül, battlepass, Altın dükkânı (100) | Netherit, elmas | Y |
| ExcellentCrates | `crates/oceanic.yml` | 24 demir / 16 altın bloğu, 20 elmas, netherit kılıç/kazma/balta, 5 netherit külçe, yaba (Onarım), 10 000 ⛃, 200 Altın, **`coins give Shanvir 250`** | EV 1 448 | Altın dükkânı (200), battlepass | Netherit alet ve külçe | K: ayrıca bir ödül, kazanan yerine sabit bir oyuncuya (`Shanvir`) 250 Altın veriyor |
| ExcellentCrates | `crates/amethyst.yml` | **64 elmas**, 32 demir bloğu, Keskinlik V/Onarım netherit aletler, **8 netherit külçe** (9 333), **Nether yıldızı** (1 667), **elitra** (2 000 *t*), 15 000/20 000 ⛃, 450 Altın | EV 2 447 | Altın dükkânı, oceanic/blaze kasaları | Çakıl'da tam netherit donanım ve elitra | K |
| ChatGames | `rewards.yml` (10 oyun) | `key give common 1` | 0 (kasa yok) | 10 dakikada 1 oyun, 1 kazanan | — | O: şu an boşa düşüyor; `common` kasası eklenirse saatte 6 anahtar |
| AT-PinataParty | `config.yml → rewards.hit` (%35 vuruş şansı) | Yemek, demir/altın külçe, zümrüt, elmas (%2,5), antik kalıntı (%0,5), büyülü altın elma (%0,1), 50 ⛃ (%15), 1 Altın | Vuruş ödülü EV ≈ 12; katılımcı başına ≈ 17 ödül | VoteParty (200 oy) | Elmas, antik kalıntı (261 ⛃), büyülü altın elma (500 *t*) | O |
| AT-PinataParty | `rewards.death` (her katılımcıya) | 100 ⛃, demir/altın bloğu, elmas, netherit hurdası (%1,5), ölümsüzlük totemi (%1) | EV ≈ 49 | Parti başına | Netherit hurdası, totem | O |
| AT-PinataParty | `rewards.last-hit` | sunshine/vote anahtarı, elmas bloğu | EV ≈ 95 | Parti başına 1 oyuncu | Elmas bloğu | D |
| AxAFKZone | `zones/afk.yml` (600 sn'de bir) | 4 ekmek, 16 kömür, 3 demir, 8 XP şişesi, 2 altın, 4 lal taşı, 1 elmas, 1 altın elma, **%5 sunshine anahtarı** | Tur başına 26; **saatte 155** | 24 saat AFK yapılabilir (IP başına 1 bölge) | Elmas | K: pasif gelir, günde 3 720 ⛃'ye kadar |
| CrazyVouchers | `codes/Starter-Money.yml` (`file-system: MULTIPLE` ile etkin) | 10 000 ⛃ sabit + rastgele 100 / 1 000 / 10 000 / 100 000 / **1 000 000** ⛃ (ağırlık 45/25/15/10/5) + 5 elmas | EV **71 795** | Oyuncu başına 1 kez (`users.yml`) | Elmas | K: `enabled: true`. `/crazyvouchers redeem` izninin varsayılanı OP; default grupta olup olmadığı doğrulanamadı (LuckPerms verisi depoda yok) |
| CrazyVouchers | `vouchers/*.yml` (45 kupon) | Yalnızca `lp ... permission set` (kozmetik, rütbe 30 gün) | 0 | Kasa ve battlepass ödülü | — | D: rütbe kuponları (Titan, Champion, Warlord) ranked ödüllerini açar |
| CrazyVouchers | `vouchers.yml → money`, `codes.yml` | Elmas zırh + rastgele 1 000 000 ⛃ | — | Yüklenmiyor (`MULTIPLE`) | — | D: `file-system: SINGLE` yapılırsa K |
| EvenMoreFish | `config.yml → economy.vault`, `rarities/*.yml` | Satış = `worth-multiplier × boy` (`SoldFish`, `WorthNBT`) × `multiplier 1.0` | **Av başına 17,2** | Av başına ~20 sn; çürüme yok | — | Y: UltimateShop dışı satış yolu. Saatte ~3 100 ⛃ = 2 × W(1), günlük sınır yok, `afk-fishing.enabled: false` |
| EvenMoreFish | `rarities/epic.yml → Coinfish` | `interact-event: MONEY:50` | 50 | Epik balığın 1/16'sı | — | D |
| NotBounties | `settings/auto-bounties.yml`, `challenges/challenges.yml` | Rastgele/zamanlı ödül (`min-time: 0`, `time: 0`), meydan okuma 3 elmas | 0 / 92 | Kapalı / `enabled: false` | Elmas | D. Not: oyuncunun koyduğu ödül bir **aktarım** yoludur, Bakır Çağı ticaret kilidini atlatır (Gün 4) |
| DeluxeMenus | `gui_menus/rewards/rewards.yml` | Günlük 100 ⛃ + 1 Altın; haftalık 1 500 ⛃ + 8 Altın + sunshine; aylık 5 000 ⛃ + 30 Altın + blaze | 106 / 1 870 / 5 566 | 1 / 7 / 30 günde bir | — | Y (listede yoktu, tarama sırasında bulundu) |
| DeluxeMenus | `gui_menus/rewards/ranked_rewards.yml` (`open.menu.rankedrewards`) | Günlük 500 ⛃ + vote; haftalık 3 500 ⛃ + 2 vote + 2 sunshine; aylık 5 000 ⛃ + 2 sunshine + blaze | 706 / 4 549 / 6 140 | 1 / 7 / 30 gün | — | Y: rütbeyle (satın alma, kupon) para kazanılıyor |
| DeluxeMenus | `gui_menus/battlepass/rewards_1..3.yml` | Ücretsiz ve premium kademeler: 500–5 000 ⛃, demir/zümrüt, kozmetik, anahtar | Toplam 34 600 ⛃ | Tek seferlik (Quests battlepass görevleri) | — | O. `rewards_2` premium 12. kademe: lore 2 500 ⛃ yazıyor, komut 1 700 ⛃ veriyor (canlıda uyuşmazlık) |
| DeluxeMenus | `gui_menus/coinshop/keys.yml` | Altın → anahtar (sunshine 50, blaze 100, oceanic 200 Altın) | Altın'ın ⛃ karşılığını belirler | — | Kasalar üzerinden | O: Altın tasarımda yok ama kasa yoluyla ⛃'ye dönüşüyor |
| MythicMobs | `mobs/bosses.yml` | `souls give` **4 000 / 5 000 ✧** | — | Boss başına | **Netherit Çağı'nın Ruh bedeli 2 500, Kadim'in 8 000** | K: tek boss, birden çok çağ bedelinin Ruh'unu karşılıyor (karar bekliyor) |
| MythicMobs | `mobs/dungeon1.yml` (13 yaratık) | `souls give` 2–6 ✧ | — | Yaratık başına | Elitlerle (3 + L) uyumlu | D |
| xApocalypse | `config.yml → kill-commands` | Zombi başına %10 ihtimalle 5 / 25 ⛃ | 0,5 / 2,5 | Öldürme başına | — | D: `enabled: false` |
| Essentials | `kits.yml` | firstjoin (taş aletler, demir göğüslük); pvp/builder/miner/explorer günlük, farmer 2 günde bir (demir donanım, 64 blok) | Kit başına ~10–60 | 24 / 48 saatte bir | Çakıl'da demir donanım (hafif) | O: kitlerin hangi gruba açık olduğu doğrulanamadı (LuckPerms verisi depoda yok) |
| Essentials | `config.yml → starting-balance: 1000`, `worth.yml` | Yeni hesaba 1 000 ⛃; `/sell` için fiyat yok (`worth: []`) | 1 000 / 0 | Hesap başına 1 kez | — | D: alt hesaplar para aktaramaz (Bakır kilidi). `/sell` kapalı |
| ItemJoin | `items.yml` | Menü kâğıdı (`survival-item`) | 0 | Giriş/doğma | — | Yok |
| ExcellentEnchants | `enchants/*.yml` | Doğrudan para yok. Dolaylı: `double_catch` (EMF av ×2), `silk_spawner`, `veinminer`/`blast_mining`/`tunnel`/`treefeller` (emek T'sini düşürür) | — | — | — | O: emek çapasını (T) delen büyüler. Ayrıca S16 (26.2 NMS) |
| Köylü ticareti | vanilla + `UltimateShop` (zümrüt satışı S0 38,89) | Köylü çiftliği → sınırsız zümrüt | Taban 11,67 / zümrüt, sınırsız | — | — | Y: çürüme günlük geliri sınırlar ama taban fiyatta sınırsız satış var (paketin dükkânı) |

## 3. Kapsam dışı / bilgi

- **PlayerAuctions, AxTrade, `/pay`, NotBounties ödülleri:** oyuncudan oyuncuya aktarım. Para basmaz; Gün 4 yutak tarafında ele alınacak.
- **UltimateShop, AxSellwands, Jobs:** zaten paket üretiyor (Gün 1–2).
- **Altın (ExcellentEconomy `coins`):** tasarımdaki üç birimin dışında, devredilemez. Kozmetik dükkânlarında harcanıyor ama
  `coinshop/keys.yml` ile kasa anahtarına dönüşüyor. Yeni değer: 1 Altın = sunshine EV / 50 ≈ **4,1 ⛃**.
