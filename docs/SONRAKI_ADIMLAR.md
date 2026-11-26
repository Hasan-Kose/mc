# Sonraki Adımlar

> Gün 7 teslimi · 25.11.2026. Bu belge, paket kurulduktan sonra **sizden** beklenenleri öncelik sırasıyla toplar.
> Kaynaklar: `SORUNLAR.md` ("Karar bekliyor"), `docs/GUN5_SIMULASYON.md` (simülasyon etkisi), `docs/GECIS.md`, `GELISTIRME_PLANI.md` ("Benzer iyileştirmeler"), `01_TASARIM_BELGESI.md` §10.
> Simülasyon sütunu model içi sonuçtur (60 gün, 400 oyuncu, tohum 7); varsayımlar canlı veriyle doğrulanmadı.

**Öncelik:** **P0** kurulumdan önce · **P1** kurulumu izleyen ilk hafta · **P2** ilk ay · **P3** sonra.

## 1 · Kararlar (önerilenler 26.11.2026'da uygulandı)

**26.11.2026: önerilen seçenekler paket içinde uygulandı** (Geçiş, S25 ve S47 hariç); her biri `kaynak/denge.yml → kararlar` içinde tek satır, ayrıntı ve etki `docs/KARARLAR_UYGULAMA.md`. Kararlar öncesi taban (simülasyon): startermoney açık 750 ⛃, boss 4 000 / 5 000 ✧ son vuruşa, rütbe × 1,5, piñata vuruş şansı %1,5; son 10 gün yutak/kaynak 0,563, haftalık büyüme %37,8, Kadim %1. Kararlar sonrası: 0,565, %37,9, Kadim %1; boss Ruh payı %47 → %7, en zengin 10'un Ruh payı %40 → %23.

| Öncelik | Madde | Soru | Seçenekler | Simülasyon etkisi | Önerilen |
|---|---|---|---|---|---|
| P0 | **Geçiş** (`docs/GECIS.md`) | Mevcut oyuncuların bakiye, Ruh ve çağlarına ne olsun? | A tam sıfırlama · B dönüşüm (bakiye ÷ K, `CAP_E` = 4, Ruh `min(eski, Ruh(e+2))`, Parça 0) · C dokunmadan | Modellenmedi (60 günlük model sıfırdan başlar = A). C'de zengin veteranlar Bakır + Demir bedelini (35 500 ⛃) bir dakikada öder, ticaret kilidi delinir | **B**, K = medyan / 15 000. Canlıda aktif oyuncu < 10 ise **A**. Önce `docs/GECIS.md` §1.2 betik 1 ile bakiye dağılımını ölçün |
| P0 | **S26** | `Starter-Money` kodu kapatılsın mı? | (a) `options.enabled: false` · (b) 450 ⛃ olarak açık bırak | Kapatmak oranı 0,002 değiştirir (kaynağın %0,1'i) | **Uygulandı (a)**, geri almak için: `denge.yml → kararlar.S26_baslangic_kodu_acik: true` |
| P0 | **S44** (karar değil, eylem) | `essentials.eco.loan` ve `min-money: -10000` | izni kaldır · `min-money: 0` | — | **Uygulandı** (`min-money: 0` yamada, LuckPerms `essentials.eco.loan false`, kurulum §4 `lp search`), geri almak için: `kararlar.S44_essentials_min_para: null` |
| P1 | **S38** | `/pay` yüzde vergi desteklemiyor (sabit 20 ⛃); büyük aktarım vergisiz `/pay`'e kayar | (a) kabul · (b) `essentials.pay` kaldırılır, aktarım yalnızca AxTrade takasıyla (%5 vergili) · (c) `/pay` ücreti yükseltilir | Devir kalemi kaynağın %0,7'si; modelde `/pay` kaçağı ayrı modellenmedi | **Uygulandı (b)** (LuckPerms, CE reddi "takas kullanın", çağ menüsü), geri almak için: `kararlar.S38_pay_kaldir: false` |
| P1 | **S57** | `pa.purchase`, `pa.bid`, `notbounties.*` kilidinde özel mesaj yok (alt komutlar) | (a) CE ile alt komut yakalama (argüman değişken adı jar'da doğrulanmadı) · (b) eklentilerin kendi dil dosyasındaki "izin yok" metnini Türkçeleştirip Bakır Çağı'na yönlendirmek · (c) olduğu gibi | Yok (yalnızca mesaj) | **Uygulandı (b)** (PlayerAuctions `lang.no-permission.pa.{purchase,bid}`, NotBounties `no-permission`), geri almak için: `kararlar.S57_dil_kilit_mesaji: false` |
| P1 | **S40** | Essentials `default: 3` Çakıl ev sınırını (2) geçersiz kılıyor | (a) yamaya `default: 2` ekle (mevcut 3. ev kalır, yenisi kurulamaz) · (b) `ev_siniri` Çakıl'ı 3 yap (menü metni değişir) | `/home` ücreti ev sayısından bağımsız; etki önemsiz | **Uygulandı (a)** (Essentials yaması `default: 2`), geri almak için: `kararlar.S40_ev_varsayilan: null` |
| P1 | **S43** | BetterRTP çağ grupları rütbe gruplarından önce seçilir; rütbeli oyuncunun kısa bekleme süresi kaybolur | rütbe gruplarına Priority 7+ ve aynı Price ekle · olduğu gibi | RTP kaynağın %1,3'ü; etki önemsiz | **Uygulandı** (guardian/champion Priority 7/8, fiyat W(3)), geri almak için: `kararlar.S43_rtp_rutbe_oncelik: {}` |
| P1 | **S39** | UltraCosmetics `HATS` ve `EMOTES` `GENERIC_ARMOR: 2` veriyor (para ile güç) | `Attribute-Bonus: {}` · olduğu gibi | Kozmetik payı kaynağın %3,6'sı; bonus modellenmedi | **Uygulandı** (`GENERIC_ARMOR: 0`; `{}` eklenti varsayılanlarıyla geri gelir), geri almak için: `kararlar.S39_kozmetik_zirh: {EMOTES: 2, HATS: 2}` |
| P2 | **S25** | Rütbe ve battlepass premium para ve anahtar versin mi? (§1 ilke 3: güç satın alınamaz) | × 0 (yalnızca kozmetik) · × 1,5 (taban) · × 3 | × 0: haftalık büyüme %37,6, bakiye 233 635; × 1,5: 233 983; × 3: 234 316. Fark oranda 0,001 | **× 0**: ekonomik fark yok, ilke net. Rütbe satışı varsa gelirinizi etkilemesin diye × 1,5 de savunulabilir |
| P2 | **S27** | Boss Ruh değeri (4 000 / 5 000 ✧; tek boss Netherit bedelini (2 500 ✧) karşılıyor) | 300 / 500 son vuruşa · 300 / 500 grupça bölüşülür · olduğu gibi | Para ve ilerlemeyi değiştirmiyor. Boss Ruh payı %47 → %7, en zengin 10'un Ruh payı %40 → %23; bölüşüm farkı %0,3. Etki Mühür'de (Ruh 6 000 – 89 000) | **Uygulandı** (300 / 500 ✧ son vuruşa, `mobs/bosses.yml` üreticiden), geri almak için: `kararlar.S27_boss_ruh: {boss_1: 4000, boss_2: 5000}` |
| P2 | **S30** | Piñata vuruş şansı bütçeye sığsın diye %35 → %1,5 | %1,5 · %10 · %35 | Katılımcı başına 58,5 / 110,5 / 263,3 ⛃; oran 0,565 / 0,563 / 0,562; kaynağın %0,1 – %0,4'ü. Günde 1 piñata varsayımı gerçekleşen katılımın (0,22) 4,6 katı | **Uygulandı (%10)**; pay tavanı için bütçe varsayımı `pinata_gunluk` 1 → 0,5 (S73), geri almak için: `kararlar.S30_pinata_oran: 0.04` |
| P2 | **S47** | 60 günlük açılışta son 10 gün oran 0,565 (hedef 0,70–0,95) ve haftalık büyüme %37,7 (hedef < %12) | (a) §10 hedefleri açılışta "ayrılan birikim düzeltmeli oran" ve reel büyümeyle izlensin · (b) bedel dışı, güç vermeyen yeni bir yutak · (c) olduğu gibi | Hiçbir `denge.yml` ayarı ham oranı 0,68'in üstüne çıkarmadı (ölüm %5, kozmetik × 2, bedel artışı, kapı gevşetme). Düzeltmeli oran 0,86; 120 günde büyüme %10,4, Kadim %12 | **(a)**; ayrıca (b) için §4'teki "güç vermeyen yutak" adayını değerlendirin |

**Kullanıcı eylemi bekleyen açık maddeler (karar değil):**

| Öncelik | Madde | Eylem |
|---|---|---|
| ~~P0~~ | S55 | **Yapıldı (Açık sorunlar 2):** free sürümde çubuk verilemez ve çalışmaz (jar); A/B/C paketten ×0,9 gelir (S66). Premium'a geçerseniz paketteki üç çubuğu kurun |
| P0 | S3, S16 | Kurulumdan önce FAWE jar'ının klasörde ve ayrı WorldEdit'in olmadığını doğrulayın; açılış testini (`docs/UYUMLULUK.md` §5) yapın, Orebfuscator ve ExcellentEnchants 26.2'de açılmazsa kaldırın |
| P1 | S29 | Battlepass `rewards_2` premium 12. kademe: lore ile komut uyuşmuyor (180 / 120 ⛃); menü sahibi hangisinin doğru olduğuna karar versin |
| P1 | S41 | UltimateClaims `Minimum PowerCell power` uzun süre girmeyen oyuncular için gözden geçirilsin (güç −30'da claim dağılır) |
| ~~P1~~ | S31 | **Yapıldı (Açık sorunlar 2):** üretici `exploits.afk-fishing.enabled: true` yazıyor; oyunda meşru balıkçıya etkisini izleyin |
| ~~P2~~ | S32 | **Yapıldı (Açık sorunlar 2):** zümrüt satılamaz (21 takasın hepsinde arbitraj; `veri/koylu_arbitraji.csv`, tasarım §3.6) |

## 2 · Canlı veriyle ölçülmesi gerekenler

Hepsi model varsayımıdır; ilk 2–4 haftanın verisiyle `denge.yml` güncellenir, sonra `python kaynak/generator.py && python kaynak/egriler.py` çalıştırılır.
Veri kaynakları: `ExcellentEconomy/operations.log`, Essentials `userdata/*.yml`, Jobs SQLite, `VotingPlugin`, `AuraSkills` yedekleri, UltimateShop işlem sayaçları.

| Öncelik | Ölçüm | Modeldeki değer | Duyarlılık (son 10 gün oranı) | Değişecek anahtar | Madde |
|---|---|---|---|---|---|
| P1 | Haftalık gösterge: yutak/kaynak, kişi başı büyüme, medyan saatlik kazanç, çağ piramidi | 0,70–0,95 · < %12/hafta · W(e) ± %20 · Kadim ≤ %8 | — | §3'teki tablo | tasarım §10 |
| P1 | PvE ölüm sıklığı (saatte) | 0,1 (simülasyonda 0,128) | **0,060** (en hassas) | `yutaklar.butce.olum_saatlik`, `olum.yuzde` | S46 |
| P1 | Zaman çarpanı (çağda geçen süre / kapı süresi) | 1,5 (simülasyonda 1,65–2,20) | 0,032 | `yutaklar.butce.zaman_carpani` | S46 |
| P2 | Dükkân alış payı, kozmetik harcaması | %5 · %0–8 | 0,027 · 0,025 | `dukkan_alis_payi`, `kozmetik_payi` | S46 |
| P2 | Elit öldürme hızı (Ruh ve Parça) | saatte 4 | 0,022 | `simulasyon.ruh.elit_saatlik` | S48 |
| P2 | Oy, piñata, sohbet oyunu, AFK saati | 2 site, 1, 1, 4 sa (bütçe); simülasyonda 1,32 / 0,22 / 0,61 / 3,35 | < 0,005 | `oduller.butce.*` | S36 |
| P2 | Ruh ve Parça bekleyen oyuncuların serbest fazla parası; Ruh eşitsizliği | kaynağın %14'ü; en zengin 10'un Ruh payı %40 | — | gerekirse `yari_omur`, Mühür | S48 |
| P2 | Jobs saatlik limitin kestiği meslek geliri | %2,0 (çağ başına %1,6–3,7; eğim 21, önce %5,1) | — | `meslek.limit_egim` (21) | S49 |
| P3 | Otomatik çiftlik gelirinin payı (taban fiyat sonrası doğrusal) | kaynağın %5,7'si | 0,007 | `taban_orani`, UltimateShop `sell-limit` | S50 |
| P3 | Rütbeli oyuncu payı, boss grubu (en az 2 savaşçı) | %10, 2 | önemsiz | `simulasyon.odul.rutbe_orani`, `boss.grup_min` | S25, S27 |
| P0 | Mevcut bakiye dağılımı (medyan, P90, P99), Ruh dağılımı, oyuncu sayısı | bilinmiyor (depoda tek hesap görünüyor) | — | K ve `CAP_E` | `docs/GECIS.md` §1.2 |

**Sapma olursa (tasarım §10):** yutak/kaynak < 0,6 → `yari_omur` %15 düşür; > 1,0 → `satis_orani` +0,05; büyüme > %12 → `capa_saatlik_emek` −%10; Kadim > %8 → `saat_yuku` artır.
(Simülasyonda `yari_omur` ve `capa` ayarları yalnızca otomasyon gelirini etkiliyor, gerçek etki canlıda görülür.)

## 3 · Sonraki iyileştirme önerileri (öncelik sırasıyla)

Plandaki "Benzer iyileştirmeler" (1–5) ve Gün 1–7 bulguları birleştirildi.

| Sıra | Öncelik | Öneri | Neden | Kaynak |
|---|---|---|---|---|
| 1 | P0 | **Oyun içi duman testi** (`00_KURULUM.md` §7, 56 adım) ve `docs/UYUMLULUK.md` §5 açılış turları | Paketteki her davranış jar bytecode'una dayanıyor, oyunda hiçbiri denenmedi; açık maddeler (S14, S22, S35, S58 …) yalnızca burada kapanır | S58 |
| 2 | P1 | **Haftalık ölçüm betiği** (`araclar/`): `operations.log` ve Essentials `userdata` okuyup §10 göstergelerini (yutak/kaynak, büyüme, medyan bakiye) tablo olarak yazar | Yukarıdaki §2 elle yapılırsa ihmal edilir; `docs/GECIS.md` betik 1 temel alınabilir | tasarım §10 |
| 3 | P1 | **Yeni oyuncu rehberi menüsü**: "Çağlar ve ekonomi nasıl işler?" (`/rehber`, DeluxeMenus) | Çağ, Ruh, Parça ve ticaret kilidi yeni oyuncuya anlatılmıyor; Çakıl'da ilk saatte terk riski | plan 4 |
| 4 | P1 | **AuthMe `protectInventory` + packetevents** ve ViaVersion `block-versions` | `online-mode=false` olduğundan hesap güvenliği ekonomi güvenliğinin parçası; AuthMe logda packetevents uyarısı veriyor | S7, S8, plan 1 |
| 5 | P1 | **Varsayılan veri tabanı şifreleri** | Açık güvenlik maddesi | S9 |
| 6 | P2 | **`paper-world-defaults.yml` performans** (varlık sınırı, hopper, redstone), LagFixer ile çakışmadan | MythicMobs elitleri ve REPLACE spawn varlık sayısını artırır | plan 2 |
| 7 | P2 | **Orebfuscator ve dupe ile ilgili Paper ayarları** (S16 sonucuna göre) | X-ray ve dupe, emek çapasını (`capa_saatlik_emek`) en hızlı bozan istismarlardır | plan 3, S16 |
| 8 | P2 | **Üreticiden yorumlu `bulkupdate` satırını kaldırın** (`kurulum/luckperms_komutlari.txt` son satırı; üreticinin `luckperms_uret` fonksiyonu) ve yerine `parent settrack` notu koyun | Satır `default` grubunu siler, yanlışlıkla açılırsa ticaret kilidi kaybolur (`docs/GECIS.md` §4.2) | GECIS |
| 9 | P2 | **Canlı metin düzeltmesi** (ODailyQuests açıklamaları, AxAFKZone small caps, palet dışı `#F7B450`, kasa önizlemeleri) ayrı yama olarak | Canlı metinde 126 hata, 210 uyarı; üretici bu metinlere dokunmuyor | S59 |
| 10 | ~~P2~~ | ~~**Jobs meslek dosyalarının tümü** (J6), %9/%10 sell stick yuvarlaması, oyuncu kafası~~ Yapıldı (Açık sorunlar 3): 12 meslek canlıdan türetilir, bilgi menüleri güncel. Kalan: Builder/Explorer döngüleri tavanla sınırlı (bilgi) | Rapordan ertelenen maddeler | S23 |
| 11 | P2 | **Sunucu içi kalan adet göstergesi**: UltimateShop premium ise yer tutucu ara; değilse yarı ömür + taban adedi satırları kalır | "Kalan tam fiyat adedi" yer tutucusu yok | S54, S55 |
| 12 | P3 | **Güç vermeyen yeni yutak** (ör. çağa bağlı kozmetik kasa ya da claim vergisi kademesi) ile S47 (b) | Ham oranı 0,70'e yaklaştırmanın tek denenmemiş yolu | S47 |
| 13 | P3 | **Etkin olmayan / kullanılmayan eklenti listesi** (sadeleştirme): çakışma adayları (iki ekonomi sağlayıcı, ProtocolLib + packetevents, 3 sohbet eklentisi, UltimateShop + AxSellwands) | 85 eklenti, bunların 9'u 26.2'de "Bilinmiyor" | S20, plan 5 |
| 14 | P3 | **`restrictedBlocks.yml → blocksTimer`** ile blok bazında uzun koruma; Jobs sınırı 900 sn | Tasarımdaki 1 saatlik yerleştir-kır koruması genel ayarla mümkün değil | S21 |
| 15 | P3 | **`sunucu-sohbet-simetri` skill'ine not**: DeluxeMenus `[message]` baştaki boşlukları siliyor, ortalı satırlar `&r` ile başlamalı | Aynı hatanın başka eklentide tekrarını önler | S52 |
| 16 | P3 | **PlayerWarps dil dosyalarında `&)`** (9 dil, kullanılmıyor) ve `tr_TR.yml` değişince üreticinin yeniden çalıştırılması | Kozmetik / bakım | S19, S56 |

**Zamanlanmış görev:** kullanıcı sürekli geliştirme istedi, görev açık kalıyor (`GELISTIRME_PLANI.md` Gün 7). Plan bitti; sıradaki işler yukarıdaki §1–§3'tür.
