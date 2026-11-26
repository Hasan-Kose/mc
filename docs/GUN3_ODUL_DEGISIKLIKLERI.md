# Gün 3: Ödül (gelir kapısı) değişiklikleri

**Tarih:** 2026-11-25
**Kapsam:** `sunucu/plugins/_HardSurvival-Paket/`. Değişiklikler yalnızca `kaynak/denge.yml` (yeni `oduller:` bölümü) ve
`kaynak/generator.py` (yeni "6) ÖDÜLLER" bölümü) üzerinden yapıldı. Paket çıktıları üretici çalıştırılarak oluştu;
hiçbiri elle düzenlenmedi. Canlı config'lere (`sunucu/plugins/<Eklenti>/`) dokunulmadı: `git status` yalnızca paket
içinde değişiklik ve yeni dosya gösteriyor.
**Belgeler:** envanter `docs/ODUL_ENVANTERI.md`, tasarım `01_TASARIM_BELGESI.md §12`, karar bekleyenler `SORUNLAR.md`
S24–S37. Kurulum tablosu `00_KURULUM.md §3` içinde, duman testi adımları 9–12.

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üreticiyi iki kez çalıştırma | 474 çıktı dosyasının (`plugins/`, `veri/`, `kurulum/`) sha256 özetleri aynı: deterministik |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | 475 dosya, **0 bulgu** |
| Eski çıktılar | Gün 1–2 çıktılarında fark yok (`git diff --stat` paket `plugins/` ve `veri/` için boş) |
| Her ödül çıktısı | Canlı YAML ile karşılaştırıldı. Ya `yorumlu_yama` (canlı + değişiklik = sonuç) ya da `_yaml_esit` kullanıldı: canlıdaki her string'e aynı dönüşüm uygulanınca sonuçla birebir eşleşmeli. Eşleşmezse üretim durur |
| Bütçe eşiği | Çakıl Çağı'nda toplam pay %14,2 ≤ `pay_tavan` 0,15. Tavanı aşan denge üretimi durdurur |
| Bilinmeyen eşya | Emek değeri olmayan bir ödül eşyası üretimi durdurur (`esya_emek_tahmini`'ne eklenmeli) |

## `denge.yml` değişiklikleri

Yeni bölüm: `oduller:`. Gerekçe tasarım belgesi §12'de.

| Anahtar | Değer | Anlamı |
|---|---|---|
| `butce.medyan_gunluk_saat` / `pay_hedef` / `pay_tavan` | 2,2 / 0,12 / 0,15 | Ödüllerin medyan saatlik kazanca katkısı (yinelenen hedef, toplam tavan) |
| `butce.oy_sitesi`, `afk_gunluk_saat`, `chatgames_gunluk_kazanma`, `pinata_gunluk` | 2, 4, 1, 1 | Bütçe varsayımları (S36) |
| `esya_emek_tahmini` | 33 eşya | deger_kayit.yml'de olmayan ödül eşyalarının emeği (sn) |
| `esya_cagi` | DIAMOND 4, NETHERITE 5, … | Çağ atlatma eşiği (önek eşleşmesi) |
| `oy.gunluk_toplam_oran` | 0,05 | 2 sitede oy başına 0,025 W(1) = 37,5 ⛃ |
| `kasalar.*.oran` | vote = oy, 0,15 / 0,30 / 0,60 / 1,20 | Anahtar başına beklenen değer (Çakıl) |
| `altin_degeri` | sunshine / 50 | 1 Altın ≈ 4,1 ⛃ |
| `gunluk_gorev` | 0,02 / 0,03 / 0,04 | Kolay / orta / zor ortalaması |
| `giris_odulu` | 0,01 / 0,20 / 0,60, rütbe × 1,5 | Günlük / haftalık / aylık (anahtar + Altın dahil) |
| `basarim` | 250'lik kademe = 0,012 × W(e); Nether anahtarları → e = 3, `end_stone` → e = 5 | Quests ve battlepass |
| `chatgames.oran`, `pinata.oran` | 0,01 / 0,04 | Kazanan başına / katılımcı başına |
| `afk` | saatte 0,004 × W(1), süre adımı 300 sn | AFK havuzu |
| `balik.av_emegi_sn` | 20 | EvenMoreFish av başına S0 |
| `baslangic_kodu` | 0,30 sabit + 0,20 rastgele | CrazyVouchers `startermoney` |

## `generator.py` değişiklikleri

| Fonksiyon | Ne yapar | Kanıt |
|---|---|---|
| `esya_degeri`, `esya_cagi`, `komut_degeri`, `yuvarla_odul` | Eşya, komut ve Altın değerlemesi; okunur yuvarlama | `veri/esya_fiyatlari.csv` formülü (S0) |
| `quests_uret` | `Quests/quests/` altındaki 442 dosyayı tek tek okur. `eco give` içeren 417 dosyada yalnızca ödül satırını ve lore'daki "Ödül" satırını ölçekler. Her dosyada tam olarak 1 ödül ve 1 lore satırı bekler, `repeatable: true` olursa durur. Battlepass görevleri pakete yazılmaz | Quests 3.16.1: `options.repeatable`, `options.permission-required` ve `quests.quest.<id>` anahtarları jar'da var |
| `odailyquests_uret` | Görev bloğu bazında `reward.amount` ve lore ⛃ satırını değiştirir; ayrıca `config.YAMA.yml` üretir (reroll) | ODailyQuests 3.0.2: `odailyquests.reroll` izninin varsayılanı OP (`plugin.yml`); `PlayerQuests.rerollQuest`, tamamlanan görev için `isRerollAllowedProgression` kontrolünü yapıyor |
| `kasa_uret` | 5 kasa. Çağı atlatan eşyalara `Required_Permissions` ekler. Ortak ölçeği ikili aramayla bulur (Çakıl EV ≤ hedef). Para, eşya adedi, Altın ve XP miktarlarını ölçekler. Önizleme adını (`"Nx "`) ve `Name`/`Description` sayılarını günceller. `coins give Shanvir` hatasını düzeltir | ExcellentCrates 6.6.1: `Crate.rollReward` önce nadirliği (`Rnd.getByWeight`), sonra nadirlik içinde ödülü seçer. `AbstractReward.canWin` = `isRollable` (Weight > 0) + `hasRequiredPermissions` (`anyMatch`) + `hasBadPermissions` |
| `menu_para_olcekle`, `giris_odulu_uret`, `battlepass_uret` | DeluxeMenus menülerinde `eco give %player_name% N` ve `&#FF77FF<N> &#FFC94D⛃` lore'larını eşlemeyle değiştirir. Giriş ödülünde hedeften anahtar ve Altın değeri düşülür | Komutu olmayan lore miktarı (canlıda uyuşmazlık) kaydedilir (S29) |
| `balik_uret` | `economy.vault.multiplier` = S0(20 sn) / av başına EV | EvenMoreFish 2.5.5: `SoldFish`/`WorthNBT` değeri `getWorthMultiplier() × getLength()` olarak hesaplıyor; `VaultEconomyType` bunu `getMultiplier()` ile çarpıp `depositPlayer` çağırıyor |
| `pinata_uret` | Çağı atlatan eşyaları değer eşdeğeri Akçe'ye çevirir. Önce `hit-chance`'i, yetmezse özgün para miktarlarını düşürür | AT-PinataParty 1.10.0: `PinataManager` canı `getOnlinePlayers().size() × hits-multiplier` olarak hesaplıyor (katılımcı başına ~50 vuruş); her katılımcıya 1 `death` ödülü veriyor |
| `chatgames_uret` | Olmayan kasanın anahtarı yerine kazanana 15 ⛃ verir | Canlı `ExcellentCrates/crates/` içinde `common` yok |
| `afk_uret` | Anahtar ödülünü kaldırır, elmasa `permission: hs.cag.4` ekler, adetleri düşürür, `reward-time-seconds`'ı saatlik hedefe göre ayarlar | — |
| `kupon_kodu_uret` | Sabit ve rastgele miktarları ölçekler; elması Akçe'ye çevirir; mesajdaki tutarı günceller | CrazyVouchers 5.2.1: `file-system: MULTIPLE` olduğu için `codes/` klasörü okunuyor; redeem izninin varsayılanı OP (`PermissionKeys`) |
| `odul_butcesi` | `veri/odul_butcesi.csv`, `odul_degisiklikleri.csv`, `kasa_degerleri.csv`; tavan denetimi | — |
| `CANLI_GEREKLI` | 22 yeni canlı dosya üretim başlamadan denetleniyor | Gün 2 kuralı |

## Bütçe özeti (eski → yeni)

| Kalem | Eski ⛃/gün | Yeni ⛃/gün |
|---|---|---|
| Oy (2 site) | 349 | 74 |
| Günlük görevler | 3 098 | 134 |
| Giriş ödülü | 559 | 87 |
| Sohbet oyunları | 0 | 15 |
| Piñata | 263 | 58 |
| AFK (4 sa) | 620 | 23 |
| **Yinelenen** | **4 889** | **391** |
| Tek seferlik (Quests + battlepass) | 480 600 | 43 860 |
| **Çakıl Çağı saatlik kazanca katkı** | **%174** | **%14,2** |
| Demir / Kadim | %88 / %43 | %7,3 / %3,7 |

Kasa beklenen değerleri (Çakıl, eski → yeni): vote 174 → 37, sunshine 319 → 207, blaze 375 → 331, oceanic 1 448 → 900,
amethyst 2 447 → 1 785. Üst çağlarda izinli eşyalar havuza girer: `veri/kasa_degerleri.csv`.

## Eski → yeni değerler

Tam liste (554 satır): `sunucu/plugins/_HardSurvival-Paket/veri/odul_degisiklikleri.csv`.

### Quests (417 dosya, tek seferlik)

| Kategori | Görev | Eski toplam ⛃ | Yeni toplam ⛃ | Çağ dağılımı (1/3/5) |
|---|---|---|---|---|
| blacksmith | 48 | 42.000 | 3.005 | 48/0/0 |
| brewer | 30 | 27.000 | 4.305 | 6/24/0 |
| building | 54 | 31.500 | 2.255 | 54/0/0 |
| enchanting | 24 | 38.750 | 2.790 | 24/0/0 |
| farming | 36 | 26.250 | 2.220 | 33/3/0 |
| fishing | 24 | 36.250 | 2.610 | 24/0/0 |
| hunter | 51 | 120.750 | 13.205 | 36/15/0 |
| lumberjack | 39 | 22.750 | 1.625 | 39/0/0 |
| mining | 42 | 49.250 | 5.325 | 30/11/1 |
| misc | 36 | 32.250 | 2.660 | 33/3/0 |
| smelter | 33 | 19.250 | 1.375 | 33/0/0 |
| **Toplam** | **417** | **446.000** | **41.375** | |

Örnekler (kademe oranı korunur):

| Dosya | Eski | Yeni | Not |
|---|---|---|---|
| `mining1cobblestone.yml` | 250 | 20 | tek seferlik, çağ 1 |
| `mining2cobblestone.yml` | 500 | 35 | tek seferlik, çağ 1 |
| `mining3cobblestone.yml` | 1.000 | 70 | tek seferlik, çağ 1 |
| `mining24diamondore.yml` | 5.000 | 360 | tek seferlik, çağ 1 |
| `mining33netherrack.yml` | 1.000 | 170 | tek seferlik, çağ 3 |
| `mining41ancientdebris.yml` | 6.000 | 1.050 | tek seferlik, çağ 3 |
| `mining42endstone.yml` | 500 | 210 | tek seferlik, çağ 5 |
| `hunter30blaze.yml` | 5.000 | 860 | tek seferlik, çağ 3 |
| `hunter51evoker.yml` | 5.000 | 360 | tek seferlik, çağ 1 |
| `misc36cure.yml` | 5.000 | 360 | tek seferlik, çağ 1 |
| `brewer3brew.yml` | 1.000 | 170 | tek seferlik, çağ 3 |

### ODailyQuests (30 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `quests/easy.yml` | quests.1.reward.amount | 150 | 25 | günlük, kategori easy |
| `quests/easy.yml` | quests.2.reward.amount | 80 | 10 | günlük, kategori easy |
| `quests/easy.yml` | quests.3.reward.amount | 150 | 25 | günlük, kategori easy |
| `quests/easy.yml` | quests.4.reward.amount | 300 | 45 | günlük, kategori easy |
| `quests/easy.yml` | quests.5.reward.amount | 50 | 10 | günlük, kategori easy |
| `quests/easy.yml` | quests.6.reward.amount | 100 | 15 | günlük, kategori easy |
| `quests/easy.yml` | quests.7.reward.amount | 180 | 25 | günlük, kategori easy |
| `quests/easy.yml` | quests.8.reward.amount | 300 | 45 | günlük, kategori easy |
| `quests/easy.yml` | quests.9.reward.amount | 600 | 90 | günlük, kategori easy |
| `quests/easy.yml` | quests.10.reward.amount | 70 | 10 | günlük, kategori easy |
| `quests/medium.yml` | quests.1.reward.amount | 600 | 50 | günlük, kategori medium |
| `quests/medium.yml` | quests.2.reward.amount | 500 | 40 | günlük, kategori medium |
| `quests/medium.yml` | quests.3.reward.amount | 400 | 30 | günlük, kategori medium |
| `quests/medium.yml` | quests.4.reward.amount | 700 | 55 | günlük, kategori medium |
| `quests/medium.yml` | quests.5.reward.amount | 400 | 30 | günlük, kategori medium |
| `quests/medium.yml` | quests.6.reward.amount | 300 | 25 | günlük, kategori medium |
| `quests/medium.yml` | quests.7.reward.amount | 600 | 50 | günlük, kategori medium |
| `quests/medium.yml` | quests.8.reward.amount | 800 | 65 | günlük, kategori medium |
| `quests/medium.yml` | quests.9.reward.amount | 900 | 70 | günlük, kategori medium |
| `quests/medium.yml` | quests.10.reward.amount | 400 | 30 | günlük, kategori medium |
| `quests/hard.yml` | quests.1.reward.amount | 1.200 | 30 | günlük, kategori hard |
| `quests/hard.yml` | quests.2.reward.amount | 1.500 | 40 | günlük, kategori hard |
| `quests/hard.yml` | quests.3.reward.amount | 3.200 | 80 | günlük, kategori hard |
| `quests/hard.yml` | quests.4.reward.amount | 5.500 | 140 | günlük, kategori hard |
| `quests/hard.yml` | quests.5.reward.amount | 1.700 | 45 | günlük, kategori hard |
| `quests/hard.yml` | quests.6.reward.amount | 1.400 | 35 | günlük, kategori hard |
| `quests/hard.yml` | quests.7.reward.amount | 1.200 | 30 | günlük, kategori hard |
| `quests/hard.yml` | quests.8.reward.amount | 2.800 | 70 | günlük, kategori hard |
| `quests/hard.yml` | quests.9.reward.amount | 1.800 | 45 | günlük, kategori hard |
| `quests/hard.yml` | quests.10.reward.amount | 3.100 | 80 | günlük, kategori hard |

### ExcellentCrates (50 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `crates/vote.yml` | coal_block (coal_block adet) | 4 | 1 |  |
| `crates/vote.yml` | iron_block (iron_block adet) | 2 | 1 |  |
| `crates/vote.yml` | bookshelf (bookshelf adet) | 8 | 1 |  |
| `crates/vote.yml` | firework_rocket (firework_rocket adet) | 16 | 3 |  |
| `crates/vote.yml` | paper.Commands | eco give %player_name% 300 | eco give %player_name% 50 |  |
| `crates/vote.yml` | diamond_pickaxe.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/vote.yml` | diamond.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/vote.yml` | diamond (diamond adet) | 6 | 1 |  |
| `crates/vote.yml` | diamond_chestplate.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/vote.yml` | paper_2.Commands | eco give %player_name% 2000 | eco give %player_name% 350 |  |
| `crates/vote.yml` | experience_bottle.Commands | experience add %player_name% 150 | experience add %player_name% 25 |  |
| `crates/vote.yml` | experience_bottle_1.Commands | experience add %player_name% 300 | experience add %player_name% 50 |  |
| `crates/vote.yml` | paper_3.Commands | coins give %player_name% 10 | coins give %player_name% 2 |  |
| `crates/vote.yml` | paper_4.Commands | coins give %player_name% 20 | coins give %player_name% 3 |  |
| `crates/vote.yml` | netherite_ingot.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/sunshine.yml` | diamond_axe.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/sunshine.yml` | diamond_pickaxe.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/sunshine.yml` | netherite_ingot.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/sunshine.yml` | enchanted_golden_apple.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/blaze.yml` | diamond.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/blaze.yml` | diamond_axe.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/blaze.yml` | diamond_shovel.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/blaze.yml` | netherite_ingot.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/oceanic.yml` | iron_block (iron_block adet) | 24 | 23 |  |
| `crates/oceanic.yml` | gold_block (gold_block adet) | 16 | 15 |  |
| `crates/oceanic.yml` | diamond.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/oceanic.yml` | diamond (diamond adet) | 20 | 19 |  |
| `crates/oceanic.yml` | netherite_sword.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/oceanic.yml` | netherite_pickaxe.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/oceanic.yml` | netherite_axe.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/oceanic.yml` | netherite_ingot.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/oceanic.yml` | paper.Commands | eco give %player_name% 10000 | eco give %player_name% 9700 |  |
| `crates/oceanic.yml` | paper_1.Commands | coins give %player_name% 200 | coins give %player_name% 194 |  |
| `crates/oceanic.yml` | paper_2.Commands | coins give Shanvir 250 | coins give %player_name% 242 |  |
| `crates/oceanic.yml` | trident.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | iron_block (iron_block adet) | 32 | 28 |  |
| `crates/amethyst.yml` | diamond.Required_Permissions | [] | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | diamond (diamond adet) | 64 | 56 |  |
| `crates/amethyst.yml` | silence_armor_trim_smithing_template (silence_armor_trim_smithing_template adet) | 4 | 3 |  |
| `crates/amethyst.yml` | netherite_sword.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | netherite_pickaxe.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | netherite_axe.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | netherite_shovel.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | paper.Commands | eco give %player_name% 15000 | eco give %player_name% 13100 |  |
| `crates/amethyst.yml` | paper_1.Commands | eco give %player_name% 20000 | eco give %player_name% 17500 |  |
| `crates/amethyst.yml` | netherite_ingot.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | netherite_ingot (netherite_ingot adet) | 8 | 7 |  |
| `crates/amethyst.yml` | paper_3.Commands | coins give %player_name% 450 | coins give %player_name% 394 |  |
| `crates/amethyst.yml` | nether_star.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |
| `crates/amethyst.yml` | 1x_elytra.Required_Permissions | [] | hs.cag.5 | çağ atlatan eşya → çağ izni |

### DeluxeMenus (21 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `gui_menus/rewards/rewards.yml` | eco give | 100 | 10 |  |
| `gui_menus/rewards/rewards.yml` | eco give | 1.500 | 60 |  |
| `gui_menus/rewards/rewards.yml` | eco give | 5.000 | 440 |  |
| `gui_menus/rewards/ranked_rewards.yml` | eco give | 500 | 5 |  |
| `gui_menus/rewards/ranked_rewards.yml` | eco give | 3.500 | 5 |  |
| `gui_menus/rewards/ranked_rewards.yml` | eco give | 5.000 | 520 |  |
| `gui_menus/battlepass/rewards_1.yml` | eco give | 500 | 35 |  |
| `gui_menus/battlepass/rewards_1.yml` | eco give | 750 | 55 |  |
| `gui_menus/battlepass/rewards_1.yml` | eco give | 800 | 60 |  |
| `gui_menus/battlepass/rewards_1.yml` | eco give | 1.500 | 110 |  |
| `gui_menus/battlepass/rewards_1.yml` | eco give | 1.750 | 130 |  |
| `gui_menus/battlepass/rewards_2.yml` | lore ⛃ (komutu yok) | 2.500 | 180 | canlıda lore/komut uyuşmazlığı: bu miktarı veren komut yok |
| `gui_menus/battlepass/rewards_2.yml` | eco give | 1.600 | 120 |  |
| `gui_menus/battlepass/rewards_2.yml` | eco give | 1.700 | 120 |  |
| `gui_menus/battlepass/rewards_2.yml` | eco give | 2.000 | 140 |  |
| `gui_menus/battlepass/rewards_2.yml` | eco give | 2.500 | 180 |  |
| `gui_menus/battlepass/rewards_2.yml` | eco give | 3.000 | 220 |  |
| `gui_menus/battlepass/rewards_3.yml` | eco give | 1.300 | 95 |  |
| `gui_menus/battlepass/rewards_3.yml` | eco give | 2.000 | 140 |  |
| `gui_menus/battlepass/rewards_3.yml` | eco give | 2.500 | 180 |  |
| `gui_menus/battlepass/rewards_3.yml` | eco give | 5.000 | 360 |  |

### EvenMoreFish (1 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `config.yml` | economy.vault.multiplier | 1.0 | 0.322 | av başına 17.2 → 5.55 ⛃ |

### AT-PinataParty (9 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `config.yml` | rewards.hit.9 | give %player% diamond 1 | eco give %player% 30 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.hit.10 | give %player% ancient_debris 1 | eco give %player% 260 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.hit.17 | give %player% enchanted_golden_apple 1 | eco give %player% 500 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.death.6 | give %player% diamond 1 | eco give %player% 30 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.death.9 | give %player% netherite_scrap 1 | eco give %player% 260 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.death.10 | give %player% totem_of_undying 1 | eco give %player% 250 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.death.11 | give %player% enchanted_golden_apple 1 | eco give %player% 500 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | rewards.last-hit.3 | give %player% diamond_block 1 | eco give %player% 280 | çağ atlatan eşya → değer eşdeğeri Akçe |
| `config.yml` | pinata.hit-chance | 35.0 | 1.5 |  |

### ChatGames (10 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `rewards.yml` | unscramble.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | unreverse.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | reaction.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | clickable.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | fillout.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | hoverable.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | random.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | variable.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | math.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |
| `rewards.yml` | trivia.rewards.reward_1 | [consolecmd] excellentcrates:crate key give %player% common 1 | [consolecmd] eco give %player% 15 | olmayan 'common' kasası → Akçe |

### AxAFKZone (9 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `zones/afk.yml` | rewards (<aqua>1 ᴀᴅᴇᴛ ᴇʟᴍᴀꜱ).permission | '' | hs.cag.4 | çağ atlatan eşya → çağ izni |
| `zones/afk.yml` | rewards (<gold>1 ᴀᴅᴇᴛ ɢüɴışığı ꜱᴀɴᴅıᴋ ᴀɴᴀʜᴛᴀʀı) | excellentcrates key give %player% sunshine 1 | kaldırıldı | AFK'dan kasa anahtarı çıkmaz |
| `zones/afk.yml` | rewards (bread adet) | 4 | 1 |  |
| `zones/afk.yml` | rewards (coal adet) | 16 | 1 |  |
| `zones/afk.yml` | rewards (iron_ingot adet) | 3 | 1 |  |
| `zones/afk.yml` | rewards (experience_bottle adet) | 8 | 1 |  |
| `zones/afk.yml` | rewards (gold_ingot adet) | 2 | 1 |  |
| `zones/afk.yml` | rewards (lapis_lazuli adet) | 4 | 1 |  |
| `zones/afk.yml` | reward-time-seconds | 600 | 2.700 |  |

### CrazyVouchers (7 değişiklik)

| Dosya | Öğe | Eski | Yeni | Not |
|---|---|---|---|---|
| `codes/Starter-Money.yml` | commands | 10.000 | 450 | sabit başlangıç kodu ödülü |
| `codes/Starter-Money.yml` | random-commands.1 | eco give {player} 100 | eco give {player} 5 |  |
| `codes/Starter-Money.yml` | random-commands.2 | eco give {player} 1000 | eco give {player} 5 |  |
| `codes/Starter-Money.yml` | random-commands.3 | eco give {player} 10000 | eco give {player} 50 |  |
| `codes/Starter-Money.yml` | random-commands.4 | eco give {player} 100000 | eco give {player} 490 |  |
| `codes/Starter-Money.yml` | random-commands.5 | eco give {player} 1000000 | eco give {player} 4850 |  |
| `codes/Starter-Money.yml` | random-commands.6 | give {player} diamond 5 | eco give {player} 150 |  |

## Elle uygulanacaklar ve yama

- `plugins/ODailyQuests/config.YAMA.yml`: canlı `config.yml` içinde `reroll_only_if_not_achieved: true`, `reroll_maximum: 1`.
- Üretilmeyenler (karar veya bilgi bekliyor; dosyalara dokunulmadı):
  - MythicMobs `mobs/bosses.yml` (S27).
  - Essentials `kits.yml`: kit izinleri bilinmiyor. Öneri: `essentials.kits.miner/explorer/pvp/builder` izinlerini `cag-3` grubuna verin.
  - NotBounties (S37, Gün 4).
  - VotingPlugin: değişiklik gerekmiyor. Oy ödülü vote anahtarı olarak kaldı; vote kasası ölçeklendi. Site eklenirse `oduller.butce.oy_sitesi`'ni güncelleyin.

## Doğrulanamayanlar

- **Oyun içi test yapılmadı.** Bütün davranış kanıtları jar bytecode'undan ve canlı dosyalardan.
- **AxAFKZone:** oyuncunun sahip olmadığı `permission` alanlı ödülün atlanıp yeniden mi çekildiği, yoksa hiç ödül vermediği; `chance` alanının ağırlık mı mutlak olasılık mı olduğu. Hesapta ağırlık kabul edildi; jar incelenmedi.
- **AT-PinataParty:** `chance` alanı ağırlık kabul edildi (`drawWeighted`, `min-rewards = max-rewards = 1`).
- **CrazyVouchers:** ağırlığı olmayan rastgele girdinin ("6", eskiden 5 elmas) varsayılan ağırlığı bilinmiyor; EV'ye katılmadı.
- **LuckPerms verisi depoda yok.** `crazyvouchers.redeem`, `odailyquests.reroll` ve Essentials kit izinlerinin oyunculara açık olup olmadığı bilinmiyor.
- **EvenMoreFish:** her olta avının özel balığa dönüştüğü ve av başına 20 sn emek varsayıldı. `Coinfish` `MONEY:50` olayına çarpanın uygulanıp uygulanmadığı bilinmiyor.
- **ExcellentCrates:** dosyanın sunucu çalışırken eklenti tarafından yeniden kaydedilip kaydedilmediği bilinmiyor. Bu yüzden kurulumda "sunucu kapalıyken kopyalayın" deniyor.
- **Bütçe varsayımları** (2 oy sitesi, 4 sa AFK, günde 1 piñata ve 1 sohbet oyunu kazanma) ve eşya emek tahminleri (`esya_emek_tahmini`, ör. elitra 7 200 sn) ölçülmedi. Gün 5 simülasyonunda doğrulanmalı.
- Üretici, ExcellentCrates'teki uzun SNBT string'lerini YAML'da iki satıra katlayabiliyor (`_dok`, genişlik 200). İçerik aynı ve doğrulamadan geçiyor, ama görünüm canlıdan farklı.
- AxAFKZone listesindeki yorum satırları (`# ── Sıradan ──` …) çıktıda düşüyor (liste bütün olarak yazılıyor).
