# HARD SURVIVAL ◆ Değişiklikler (7 günün özeti)

> Dönem: 24–25.11.2026 · Karşılaştırma tabanı: `4c1274a` (sunucu yapılandırmasının içe aktarıldığı commit) → Gün 7 teslimi.
> Kaynaklar: `git log --oneline`, `git diff 4c1274a -- sunucu/plugins/_HardSurvival-Paket/kaynak/denge.yml`, `veri/*_degisiklikleri.csv`, `docs/GUN2…GUN6`.
> Kurulum için: `00_KURULUM.md`. Bekleyen kararlar: `docs/SONRAKI_ADIMLAR.md`. 26.11.2026 kararları: §5 ve `docs/KARARLAR_UYGULAMA.md`.

## 1 · Yedi günün özeti

| Gün | Commit'ler | Ne yapıldı | Sayılar |
|---|---|---|---|
| 1 · Uyumluluk | `84146ae`, `61b3c44`, `46ba005` | Eklenti × Paper 26.2 uyumluluk tablosu, üretici ve şema raporu, YAML denetim betiği, `SORUNLAR.md` | 85 jar: Düşük 56 / Orta 18 / Yüksek 2 / Bilinmiyor 9; 1 574 YAML dosyası, 40 bulgu |
| 2 · Kritik düzeltmeler | `e42e1f9`, `16b027e`, `546d1a0` | DeluxeMenus `config.yml` üzerine yazma riski (yama), Jobs anahtarları, MythicMobs koşulları, canlıdan türetme, `duzeltmeler/` klasörü, Multiverse portal kilidi yedeği | S10–S19 çözüldü; paket YAML denetimi 0 bulgu |
| 3 · Gelir kapıları | `e72ca78` | `denge.yml → oduller`; Quests, ODailyQuests, ExcellentCrates, ödül menüleri, EvenMoreFish, piñata, ChatGames, AFK, kupon ödülleri ölçeklendi; çağ atlatan eşyalar `hs.cag.N` izniyle kilitlendi | 554 değişiklik; Çakıl'da ödül payı %174 → %14,2 |
| 4 · Gider kapıları | `d4de30f` | `denge.yml → yutaklar`; mezat, takas, ödül koyma, warp, RTP, claim, Essentials komut ücretleri; Bakır Çağı ticaret kilidi | 59 değişiklik; ömür boyu yutak/kaynak 0,899 |
| 5 · Simülasyon ve geçiş | `90c6344`, `769fe9a` | Ajan tabanlı 60 günlük simülasyon (`egriler.py`), Kadim bedeli 690 000 → 570 000 ⛃, mevcut oyuncular için geçiş önerisi (`docs/GECIS.md`) | Kadim %1; son 10 gün oran 0,565 ve haftalık büyüme %37,7 hedef dışı (S47) |
| 6 · Menü ve metin | `8a491b3` | `/cag` ve Kadim Tezgâh yeniden yazıldı (DeluxeMenus 1.14.1), dükkân lore'u, ticaret kilidi ve komut ücreti mesajları, metin denetimi | 0 hata / 0 uyarı (üretici dosyaları); canlı metinde 126 hata, 210 uyarı (S59) |
| 7 · Teslim | bu teslim | `00_KURULUM.md` baştan yazıldı (tablo betikle doğrulanıyor), 56 adımlık duman testi, geri alma betiği, `DEGISIKLIKLER.md`, `docs/SONRAKI_ADIMLAR.md` | 489 dosya, 43 tablo satırı, tablo = paket |

Paketin son durumu: `plugins/` altında 480 dosya (417'si Quests), `duzeltmeler/` 8 dosya (BENIOKU hariç), `kurulum/` 1 dosya; paketin ürettiği her ekonomi ayarı `denge.yml`'den gelir (elle bırakılanlar: `00_KURULUM.md` §3.3).
Canlı config'lere (`sunucu/plugins/<Eklenti>/`) hiçbir gün dokunulmadı.

## 2 · `denge.yml` eski → yeni değerler

### 2.1 Mevcut anahtarlarda değişenler (`git diff 4c1274a`)

`git diff 4c1274a -- …/kaynak/denge.yml`: 413 satır eklendi, yalnızca 2 satır değişti. Çapa, çürüme, yarı ömür, meslek, yetenek ve yaratık katsayılarının hiçbiri değişmedi.

| Anahtar | Eski | Yeni | Gün | Gerekçe ve sonuç |
|---|---|---|---|---|
| `caglar.liste[Kadim].saat_yuku` | 80 | **66** | 5 (S42) | Kadim bedeli 690 000 → **570 000 ⛃**; Netherit → Kadim geçişi 110,1 → 90,0 sa; Netherit oranı 1,00 → 0,99; ömür boyu yutak/kaynak 0,899 → 0,888; Kadim payı %1 (değişmedi) |
| `caglar.liste[Netherit].sembol` | `✦` | **`⬢`** | 6 | Sembol sözlüğü (✦ kaldırıldı); ekonomik etkisi yok |

### 2.2 Yeni bölümler (eskiden bu değerler üreticide sabit ya da canlı config'te vardı)

"Eski" sütunu, canlı eklenti config'indeki değerdir (`veri/*_degisiklikleri.csv`). Tüm satırlar: `veri/odul_degisiklikleri.csv` (554), `veri/yutak_degisiklikleri.csv` (59).

**`meslek` (Gün 2)**

| Anahtar | Eski (canlı Jobs) | Yeni |
|---|---|---|
| `blok_koruma_yerlestir_sn` | `GlobalBlockTimer.Place.Timer` 3 | 900 (Jobs sınırı) |
| `blok_koruma_kir_sn` | `GlobalBlockTimer.Break.Timer` 3 | 60 (Jobs sınırı) |
| `vergi_yuzde` (yama) | `Taxes.use` false, `Amount` 15, vergi sunucu hesabına | `use` true, `Amount` 8, hiçbir hesaba aktarılmaz |
| saatlik limit (yama) | `Limit.Money.Use` false, `500+500*(totallevel/100)` | `Use` true, `800+15*totallevel`; Açık sorunlar 3 (S49): `800+21*totallevel` |
| dinamik ödeme (yama) | `use` false, `MaxPenalty` 50, `MaxBonus` 300 | `use` true, 30, 30 |
| `max_meslek` (yama) | `max-jobs` 3 | 2 (3. meslek Demir Çağı, `jobs.max.3`) |
| çiftçi ekinleri | `wheat` (olgunsuz da öder) | `wheat-7`, `carrots-7`, `potatoes-7`, `beetroots-3`, `cocoa-2`, `nether_wart-3`, `sweet_berry_bush-3` |

**`elitler`, `elit_spawn`, `kadim_tezgah`, `para_birimleri` (Gün 2):** eskiden üreticideki sabit tablolardı; değerler aynı kaldı (can, hasar, Ruh tabanı, Parça şansı, Tezgâh bedelleri 60 000 / 60 000 / 80 000 / 15 000 ⛃), artık `denge.yml`'den geliyor.
`para_birimleri.souls`: canlı `Symbol ''`, `Format '%amount%'` → `✧`, `'%amount% ✧'`; yeni birim `parca` (⚜, devredilemez).

**`oduller` (Gün 3)**

| Kalem | Eski (⛃/gün ya da değer) | Yeni | `denge.yml` anahtarı |
|---|---|---|---|
| Oy (2 site) | 349 | 74 | `oy.gunluk_toplam_oran` 0,05 |
| Günlük görevler | 3 098 | 134 | `gunluk_gorev` 0,02 / 0,03 / 0,04 |
| Giriş ödülü | 559 | 87 | `giris_odulu` 0,01 / 0,20 / 0,60, rütbe × 1,5 |
| Sohbet oyunları | 0 (ödül boşa düşüyordu) | 15 | `chatgames.oran` 0,01 |
| Piñata (vuruş şansı) | 263 (%35) | 58 (%1,5) | `pinata.oran` 0,04 |
| AFK (4 sa) | 620 (`reward-time-seconds` 600) | 23 (2 700) | `afk.saatlik_oran` 0,004 |
| Quests + battlepass (tek seferlik) | 480 600 | 43 860 | `basarim.birim_oran` 0,012 |
| Çakıl'da ödülün saatlik kazanca katkısı | %174 | %14,2 (tavan %15) | `butce.pay_tavan` 0,15 |
| Kasa beklenen değeri (vote / sunshine / blaze / oceanic / amethyst) | 174 / 319 / 375 / 1 448 / 2 447 | 37 / 207 / 331 / 900 / 1 785 | `kasalar.*.oran` |
| EvenMoreFish av başına | 17,2 (`multiplier` 1,0) | 5,55 (0,322) | `balik.av_emegi_sn` 20 |
| Başlangıç kodu | 10 000 sabit (beklenen 71 795) | 450 sabit + rastgele (beklenen 752) | `baslangic_kodu` 0,30 / 0,20 |

**`yutaklar` (Gün 4)**

| Kalem | Eski | Yeni | `denge.yml` anahtarı |
|---|---|---|---|
| PlayerAuctions satış / teklif kesintisi | -1 (yok) | %5 (yakılır) | `devir_vergisi_yuzde` 5 |
| PlayerAuctions ilan ücreti | yok | fiyatın %1'i, en az 5 ⛃ | `mezat.ilan_ucreti_yuzde` 1 |
| AxTrade vergisi | %10 | %5 | `devir_vergisi_yuzde` |
| NotBounties ödül vergisi / beyaz liste | 0,0 / 10 | 0,05 / 35 ⛃ | `devir_vergisi_yuzde`, `odul_koyma.beyaz_liste_oran` 0,01 |
| PlayerWarps oluşturma / ad ve taşıma / öne çıkarma / giriş tavanı | 0 (FREE) / 0 / 10 000 / 100 000 | 1 800 / 180 / 7 200 / 70 ⛃ | `warp.*` |
| BetterRTP varsayılan (world / nether / end) | 2 000 / 4 500 / 10 000 | 540 / 1 100 / 1 600; çağ grupları 230 … 6 050 | `rtp.dunya_oran` |
| UltimateClaims bakım | claim başına 1 ⛃/dk | chunk başına 0,0715 ⛃/dk | `claim.chunk_haftalik_oran` 0,20 |
| UltimateClaims yakıt (demir / elmas / netherit) | 30 / 90 / 270 dk | 43 / 427 / 16 317 dk | taban satış değeri / dakikalık ücret |
| Essentials `command-costs` | boş | home 20, tpa 35, back 35, warp 20, pay 20, repair 360 (`repair-all` 1 100), feed 70, heal 360, hat 35, enderchest 35, ptime 20 | `essentials.komut_oran` × W(3) |
| Essentials ev sınırı | `default: 3` (+ rütbeler) | cag1…cag6: 2 / 3 / 4 / 5 / 6 / 8 | `essentials.ev_siniri` |
| Ticaret kilidi | yok | `essentials.pay`, `axtrade.trade`, `pa.purchase`, `pa.bid`, `notbounties.set`, `notbounties.whitelist` Bakır Çağı'ndan itibaren | `ticaret_kilidi` |
| Kozmetik menüleri | — | fiyatlar değişmedi (ölçek 0,9993 – 1,0049) | `kozmetik.tolerans` 0,02 |

**`simulasyon` (Gün 5):** yalnızca `egriler.py` okur, hiçbir config'i etkilemez (tohum 7, 60 gün, 400 oyuncu, 5 tip, 13 senaryo).

## 3 · Düzeltilen hatalar

| # | Hata | Gün | Düzeltme |
|---|---|---|---|
| S10 | Paketteki DeluxeMenus `config.yml` canlıdan eskiydi; kopyalanırsa `survivalmenu1` kaybolurdu | 2 | Dosya kaldırıldı, yalnızca 2 kayıt ekleyen `config.YAMA.yml` |
| S2 | Vault sağlayıcısı belirsizdi; `money take` önerisi ancak `money.yml` varsa çalışırdı | 2 | Essentials sağlayıcı; `money.yml` oluşturulmaz, ölüm cezası `eco take` |
| S11 | Çiftçi ekinleri soneksiz yazıldığı için olgunlaşmamış ekin para veriyordu | 2 | Olgunluk sonekli anahtarlar |
| S12 | Jobs yaması yanlış yapı ve harf durumu, olmayan anahtarlar (`StopFishing`, `BonusMultiplier`), 3 600 sn blok koruması (sınır 900) | 2 | Jobs 5.2.6.6 ile doğrulanmış yama, 900/60 sn |
| S13 | MythicMobs `altitude{a=<40}` ve `health{h=<50%}` yanlış koşullar | 2 | `height{h=<40}`, `healthpercent{p=<50%}` |
| S14 | Nether/End kilidi yalnızca CE `player_teleport`'a dayanıyordu | 2 | Multiverse `enforce-access` + `multiverse.access.<dünya>` yedeği (config yorumundaki `mv.access` yanlıştı) |
| S15 | MythicMobs, `kadim_tezgah.yml`, DeluxeMenus config'i üretilmiyor; `souls.yml` kaynak yoksa sessizce atlanıyordu | 2 | Üreticiye taşındı; canlı temel dosya yoksa üretici durur |
| S17 | `MythicMobs/skills/bosses.yml:152` sekme: dosya yüklenmiyordu | 2 | Sekme silindi |
| S18 | InteractionVisualizer `Blacklist.List` tırnaksız `*` | 2 | `"*"` (4 dosya) |
| S19 | Topper `prefix: '&7[&&7] &r'` | 2 | `&7[&bTopper&7] &r` |
| S24 | Canlı ödüller Çakıl'da emek gelirinin %174'ünü basıyordu; kasalardan Çakıl'da netherit, elitra, 64 elmas çıkıyordu | 3 | Ödüller `W(e)` oranına çekildi; çağ atlatan eşyalar çağ iznine bağlandı |
| S28 | Oceanic kasası her açılışta sabit oyuncuya (`Shanvir`) 250 Altın veriyordu | 3 | `%player_name%` |
| S34 | ChatGames ödülü var olmayan `common` kasasına gidiyordu | 3 | Kazanana 15 ⛃ |
| S33 | ODailyQuests: tamamlanan görev yeniden çekilip tekrar ödül alınabiliyordu | 3 | `config.YAMA.yml` (`reroll_only_if_not_achieved: true`, `reroll_maximum: 1`) |
| S37 | NotBounties ödül koyma, Bakır Çağı ticaret kilidini atlatıyordu | 4 | `notbounties.set` ve `notbounties.whitelist` cag-2'ye bağlandı |
| S6 | Pakete bağlanmamış para kapıları (oy, görev, kasa, kupon, mezat, arazi, ışınlanma) | 3–4 | Hepsi `denge.yml`'e bağlandı |
| — | `playerauctions.sell` izni jar'da yoktu (eski paket bunu veriyordu) | 4 | LuckPerms satırlarından kaldırıldı |
| S42 | Netherit'te Kadim bedeli bağlayıcıydı; geçiş 90 yerine ~110 sa | 5 | `saat_yuku` 80 → 66 (570 000 ⛃) |
| S51 | `caglar.yml`: `enchantment_glow` yok, `hide_attributes` kullanımdan kalkmış, `basehead-%player_name%` oyuncu başı vermez | 6 | `enchantment_glint_override`, `item_flags`, `head-%player_name%` |
| S52 | DeluxeMenus `[message]` metni `trim()` ediyor: ortalama kalıbı çalışmıyordu | 6 | Ortalı satırlar `&r` ile başlar |
| S53 | Eski palet, semboller ve sözlük dışı sesler | 6 | Palet, sembol ve ses sözlüğüne göre yeniden üretildi |
| — | Kurulum rehberi: Jobs `generalConfig.YAMA.yml` ve LuckPerms portal dosyası kopyalama tablosunda yoktu; "64 kömür satın" (doğrusu sat); Multiverse enforce-access, izinlerden önce sayılmıyordu; geri alma yalnızca iki satırdı | 7 | `00_KURULUM.md` yeniden yazıldı; tablo `araclar/kurulum_tablo_denetimi.py` ile paketle karşılaştırılır |

| S23 (J6) | Jobs meslek dosyaları canlıyı tümüyle değiştiriyordu (8 bölüm, 46 girdi, ad/renk/GUI kayboluyordu); 7 tasarım dışı meslek eski denklemle para veriyordu | Açık sorunlar 3 | 12 meslek canlıdan türetilir, yalnızca ödeme/XP yazılır; bilgi menüleri yeni değerleri gösterir (`docs/ACIK_SORUNLAR_3.md`) |
| S49 | Jobs saatlik limiti Demir–Kadim girişinde hedef meslek gelirinin altındaydı | Açık sorunlar 3 | `limit_egim` 15 → 21 |
| S60 | `/repair all` ücreti bildirilmiyordu; çağ menüsü başlığı small caps değildi | Açık sorunlar 3 | CE bildirimi; başlık `ɪʟᴇʀʟᴇᴍᴇ` |

Düzeltilmeyen, karar ya da ölçüm bekleyenler: `docs/SONRAKI_ADIMLAR.md`.

## 4 · Doğrulama (Gün 7)

| Denetim | Sonuç |
|---|---|
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | 0 bulgu |
| `python3 araclar/kurulum_tablo_denetimi.py` | Tablo = paket (489 dosya, 43 satır); geri alma blokları ve SORUNLAR başvuruları tutarlı |
| `kaynak/` ve `plugins/` çıktısı | Gün 7'de değiştirilmedi |
| Oyun içi test | Yapılmadı (`00_KURULUM.md` §7 duman testi kullanıcıya bırakıldı) |

## 5 · Kararlar (26.11.2026)

`docs/SONRAKI_ADIMLAR.md` §1'deki önerilen seçenekler uygulandı; ayrıntı, gerekçe ve jar kanıtı: `docs/KARARLAR_UYGULAMA.md`.
Her satır `kaynak/denge.yml → kararlar` içinde tek başına geri alınır. Dokunulmayanlar: Geçiş, S25 (× 1,5), S47.

| Karar | Eski | Yeni | Dosya | Geri alma |
|---|---|---|---|---|
| S26 | `Starter-Money` açık | `options.enabled: false` | `CrazyVouchers/codes/Starter-Money.yml` | `S26_baslangic_kodu_acik: true` |
| S44 | `min-money: -10000` | `0`; `essentials.eco.loan false` (default) | `Essentials/config.YAMA.yml`, `kurulum/luckperms_komutlari.txt` | `S44_essentials_min_para: null` |
| S38 (b) | `/pay` Bakır Çağı'nda açık (20 ⛃, vergisiz) | `essentials.pay` hiçbir çağda yok; CE reddi "takas kullanın" | `kurulum/luckperms_komutlari.txt`, `ConditionalEvents/events/hs_mesajlar.yml`, `caglar.yml` | `S38_pay_kaldir: false` |
| S40 (a) | `sethome-multiple.default: 3` | `2` | `Essentials/config.YAMA.yml` | `S40_ev_varsayilan: null` |
| S43 | rütbe grupları Priority'siz | guardian 7, champion 8; Price 540 / 1 100 (W(3)) | `BetterRTP/config.YAMA.yml` | `S43_rtp_rutbe_oncelik: {}` |
| S39 | `GENERIC_ARMOR: 2` (şapka, emote) | `0` | `UltraCosmetics/config.yml` (yeni) | `S39_kozmetik_zirh: {EMOTES: 2, HATS: 2}` |
| S27 | boss 4 000 / 5 000 ✧ | 300 / 500 ✧ (son vuruşa) | `MythicMobs/mobs/bosses.yml` (yeni) | `S27_boss_ruh: {boss_1: 4000, boss_2: 5000}` |
| S30 | `hit-chance` 1,5 (oran 0,04) | 10,0 (oran 0,074); bütçe `pinata_gunluk` 1 → 0,5 | `AT-PinataParty/config.yml` | `S30_pinata_oran: 0.04` |
| S57 (b) | eklentinin genel izin metni | Bakır Çağı'na yönlendiren metin | `PlayerAuctions/lang/tr_TR.yml`, `NotBounties/language.yml` (yeni) | `S57_dil_kilit_mesaji: false` |
| Ek | — | `/rehber` yeni oyuncu rehberi (45 yuva) | `DeluxeMenus/gui_menus/hardsurvival/rehber.yml`, `config.YAMA.yml` | kaydı silmek |

Bütçe ve simülasyon: Çakıl ödül payı %14,2 → %14,1; statik ömür boyu oran 0,888 (aynı), Demir 0,80 → 0,79 (`/pay` ücreti yutaktan çıktı).
60 günlük simülasyon: son 10 gün oranı 0,563 → 0,565, haftalık büyüme %37,8 → %37,9, Kadim %1; boss Ruh payı %47 → %7, en zengin 10
oyuncunun Ruh payı %40 → %23. Doğrulama: üretici ve simülasyon deterministik, YAML / kurulum tablosu / Jobs karşılaştırma 0 bulgu,
metin denetimi yeni 0 hata. Oyun içi test yapılmadı (duman testi 41, 42, 45, 47, 51–53, 57–60).
