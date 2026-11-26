# Geliştirme Günlüğü

## 24.11.2026 — Gün 0 (hazırlık)

- Depo boştu; sunucu dosyaları henüz yok.
- `GELISTIRME_PLANI.md` oluşturuldu: ekonomi, hata giderme, eksik tamamlama odaklı 7 günlük plan.
- `.gitignore` eklendi (dünyalar, jar, log, şifre ve oyuncu verisi depoya girmez).
- Bekleyen: sunucu yapılandırma dosyaları ve ekonomi eklentisinin adı.

## 24.11.2026 — Gün 0 (tasarım)

- Kullanıcı isteği: Hard Survival'a göre zor, birbirine bağlı ekonomi; detaylı plan; kendiliğinden geliştirme;
  zor işte Opus, basit işte Sonnet.
- `docs/EKONOMI_TASARIMI.md` yazıldı: 3 para birimi (⛃ Akçe, ✧ Öz, ⚜ Şan), 6 çağ omurgası, musluk/gider
  tabloları, dinamik fiyat, sözleşme, meslek, tehdit, banka, bağlantı haritası, veri şeması, 12 modül.
- `GELISTIRME_PLANI.md` v2: bağımlılık sırasına göre 7 gün, A/B yolu, zorluk etiketleri.
- `docs/CALISMA_PROTOKOLU.md`: her çalışmanın adımları, durma kuralları, model/efor politikası.
- Engel: GitHub push 403 (Claude GitHub uygulaması depoda kurulu değil). Commit'ler yerelde.

## 24.11.2026 — Gün 0 (sunucu dosyaları geldi)

- Google Drive klasörü indirildi (4.592 dosya); yapılandırma `sunucu/` altına alındı (1.713 dosya).
  Hariç: jar, dünya, kütüphane, log, Votifier RSA anahtarları, NotBounties secret, yedek klasörleri.
- Bulgu: Sunucuda olgun bir **Hard Survival v1.0** ekonomi paketi var (`_HardSurvival-Paket`) ama **canlıya kurulmamış**.
- Önceki bağımsız tasarım (`docs/EKONOMI_TASARIMI.md`) paketle çeliştiği için **geri çekildi**.
- `docs/DURUM_ANALIZI.md`: sunucu, paket durumu, S1–S9 sorunları (kritik: 26.2 uyumu, Vault sağlayıcısı).
- `GELISTIRME_PLANI.md` v3: paketi 26.2'ye uyarlama, açık para kapılarını bağlama, simülasyon, kurulum.
- Ağ: Google Drive için `Bruilsioz` ortamı oluşturuldu.

## 25.11.2026 — Gün 1 (uyumluluk ve üretici doğrulaması)

- 85 eklenti jar'ı geçici olarak indirildi (depoya alınmadı); `plugin.yml`'ler incelendi.
- `docs/UYUMLULUK.md` (Sonnet): risk Düşük 56 / Orta 18 / Yüksek 2 / Bilinmiyor 9; eksik zorunlu bağımlılık yok; WorldGuard hatası FAWE'nin o açılışta olmamasından; 8 gruplu açılış test planı.
- `docs/URETICI_VE_SEMA_RAPORU.md` (Opus): üretici çıktısı paketle birebir aynı; Vault sağlayıcı Essentials (S2 çözüldü, `money.yml` oluşturulmamalı); DeluxeMenus config üzerine yazma riski (kritik); Jobs ve MythicMobs anahtar hataları; §11'in 3/4 noktası doğrulandı.
- `araclar/yaml_denetimi.py` + `docs/YAML_DENETIMI.md` (Sonnet): 1.574 dosya, 40 bulgu (5 söz dizimi, 35 renk kodu).
- Orkestratör doğrulaması: DeluxeMenus ve çiftçi bulguları elle doğrulandı; Jobs `Taxes.Use` harf iddiası tutarsız → doğrulanacak.
- `SORUNLAR.md` oluşturuldu. Değişen ekonomi değeri yok (yalnızca analiz).
- Engel: GitHub push 403 sürüyor.

## 25.11.2026 — Tempo değişikliği

- Kullanıcı isteği: sürekli güncelleme, daha bol kullanım.
- Zamanlanmış görev "GRAINLORD sürekli geliştirme" adıyla 3 saatte bir çalışacak şekilde güncellendi; plan takvim gününe bağlı değil, plan bitince iyileştirme listesinden devam.
- Gün 2 hemen başlatıldı: üretici düzeltmeleri (Opus: S10, S11, S12, S13, S15) ve bağımsız düzeltmeler (Sonnet: S14, S17, S18, S19).

## 25.11.2026 — Gün 2 (kritik düzeltmeler) tamamlandı

- Üretici (Opus): DeluxeMenus artık yalnızca 2 kayıt ekleyen `config.YAMA.yml` (survivalmenu1 korunuyor); `kadim_tezgah.yml` ve MythicMobs elit dosyaları üreticiye taşındı; çiftçi anahtarları olgunluk sonekli; Jobs yaması Jobs 5.2.6.6 anahtarlarıyla doğrulandı (`Taxes.use` küçük harf, yok olan anahtarlar kaldırıldı, blok zamanlayıcı 900/60 sn); MythicMobs `height{h=<40}`, `healthpercent{p=<50%}`; souls.yml ve config-mobs.yml canlıdan türetiliyor. Üretici canlıda olmayan anahtar yazarsa duruyor. Ayrıntı: `docs/GUN2_URETICI_DEGISIKLIKLERI.md`.
- Bağımsız (Sonnet): `duzeltmeler/` — bosses.yml sekme, InteractionVisualizer `"*"`, Topper prefix, Multiverse `enforce-access` + `multiverse.access.<dünya>` izinleri (Nether cag-3, End cag-5, zindanlar cag-4/cag-5).
- Orkestratör doğrulaması: Jobs harf durumu, DeluxeMenus yaması, wheat-7, MythicMobs koşulları, bosses.yml ve MV izin adı kontrol edildi. Dünkü "canlı config Use kullanıyor" notum yanlıştı, düzeltildi.
- Paket YAML denetimi: 0 bulgu. Ekonomi değeri değişmedi.

## 25.11.2026 — Gün 3 (gelir kapıları) tamamlandı

- Opus: ödül envanteri (`docs/ODUL_ENVANTERI.md`); `denge.yml`'e `oduller:` bölümü (her ödül W(e) oranıyla); üretici Quests (417 dosya), ODailyQuests, 5 ExcellentCrates kasası, DeluxeMenus ödül menüleri, EvenMoreFish, piñata, ChatGames, AFK ve kupon kodu ödüllerini canlıdan türetip ölçekliyor (554 değişiklik, `veri/odul_degisiklikleri.csv`).
- Etki: ödüllerin saatlik kazanca katkısı Çakıl'da %174 → %14,2 (tavan %15); Demir %7,3, Kadim %3,7; meslek payı en kötü 0,35.
- Çağ atlatan kasa/AFK eşyaları `hs.cag.N` izniyle kilitlendi; piñata ve kuponda Akçe karşılığına çevrildi.
- Bulunan hatalar: oceanic kasası her açılışta sabit oyuncuya (`Shanvir`) 250 Altın veriyordu (elle doğrulandı); ChatGames ödülü var olmayan kasaya gidiyordu.
- Karar bekleyenler: SORUNLAR.md S24–S37 (rütbe/battlepass parası, startermoney kodu, boss Ruh değerleri, piñata şansı, balık çiftliği, köylü zümrüdü).
- Doğrulama: üretici deterministik (474 dosya sha256 aynı), paket YAML denetimi 0 bulgu, canlı config'ler değişmedi.

## 25.11.2026 — Gün 4 (gider kapıları) tamamlandı

- Opus: gider envanteri (`docs/GIDER_ENVANTERI.md`); `denge.yml`'e `yutaklar:` bölümü. Üretici: PlayerAuctions vergi %5 + ilan %1, AxTrade vergi 10 → 5, NotBounties ödül vergisi %5, PlayerWarps oluşturma 1.800 ⛃, BetterRTP çağa göre 230–6.050 ⛃, UltimateClaims chunk bakımı. Essentials ücretleri (tek fiyat): /home 20, /tpa 35, /repair 360 ⛃.
- Ticaret kilidi: /pay, takas, mezat alım/teklif/ilan, ödül koyma → Bakır Çağı izni (jar'da doğrulandı).
- Ömür boyu yutak/kaynak 0,899 (hedef 0,70–0,95); çağ başına 0,80–0,95, Netherit 1,00 (ilerleme hızı sorunu, S42 → Gün 5).
- Karar bekleyenler S38–S43; yeni açık S44: Essentials `min-money: -10000` (elle doğrulandı).
- Doğrulama: deterministik (486 dosya), YAML 0 bulgu, Gün 2–3 çıktıları korunmuş, canlıya dokunulmadı.

## 25.11.2026 — Gün 5 (simülasyon ve geçiş) tamamlandı

- Kullanım sınırı (17:50 UTC sıfırlama) iki ajanı yarıda kesti; sıfırlamadan sonra kaldıkları yerden devam ettirildi.
- Opus: `kaynak/egriler.py` ajan tabanlı, tohumlu simülasyon (5 oyuncu tipi, ödüller, yutaklar, ölüm, ticaret kilidi, çürüme, Ruh/Parça, boss); parametreler `denge.yml → simulasyon:`. 9 grafik, `docs/GUN5_SIMULASYON.md`.
- Sonuç: Kadim %1, piramit sağlıklı. Son 10 gün yutak/kaynak 0,565, haftalık büyüme %37,7 → hedef dışı; neden: oyuncuların bir sonraki çağ bedeline biriktirmesi (birikim yutak sayılırsa 0,86; 120 günde %10,4). Katsayı değiştirilmedi, karar S47.
- Tek denge değişikliği (S42): Kadim `saat_yuku` 80 → 66, bedel 690.000 → 570.000 ⛃; Netherit → Kadim 110 → 90 sa.
- Bekleyen kararların (S25, S26, S30) para dengesine etkisi önemsiz (< 0,003); S27 boss Ruh, Ruh eşitsizliğini artırıyor (en zengin 10'un payı %23 → %40).
- Sonnet: `docs/GECIS.md` (A sıfırlama / B dönüşüm / C dokunmadan; karar kullanıcıda). Kadim bedeli 570.000 olarak güncellendi.
- Doğrulama: üretici ve simülasyon deterministik, YAML 0 bulgu, Kadim değişikliği denge.yml'de kontrol edildi.

## 25.11.2026 — Gün 6 (menüler ve metin) tamamlandı

- Yeni `kaynak/menu_sablon.py`: palet, sembol, ses, small caps, piksel ölçümü, dengeli bölme, lore parçaları, sohbet bloğu, yuva iskeleti, 26.2 malzeme/ses doğrulaması. Üretici menü, lore ve mesajları buradan üretir; çıktı elle düzenlenmez.
- `/cag` (54 yuva): her çağ beş durumlu (✔ ulaşıldı, ✔ hazır, ✘ yetersiz, ⌛ bekliyor, ⛓ kilitli; `view_requirement` + `priority`); Kadim bedeli 570 000 ⛃ `denge.yml`'den. Kadim Tezgâh (45 yuva) hazır/yetersiz. Mühür 10 kademe.
- DeluxeMenus 1.14.1 jar bulguları: `enchantment_glow` anahtarı yok, `hide_attributes` kullanımdan kalkmış, `basehead-` yanlıştı (S51); `[message]` metni trim ediliyor, ortalı satırlar `&r` ile başlamalı (S52).
- UltimateShop: dükkân sayfası başına şablon, `hs-carsi` yenilendi, ürün lore'u (anlık fiyat, yarı ömür, taban adedi, bugün satılan, çağ kilidi). "Kalan tam fiyat adedi" yer tutucusu jar'da yok (S54). Jar free sürüm (S55).
- Yeni mesajlar: `ConditionalEvents/events/hs_mesajlar.yml` (Bakır Çağı ticaret kilidi reddi, 12 komut ücreti bildirimi); karşılama ve Çürük Lord duyurusu piksel ortalı iki cümle.
- `araclar/metin_denetimi.py` (+ skill betikleri `kontrol.py`, `px.py`, `slot_kontrol.py`): üretici dosyaları 0 hata, 0 uyarı; canlıdan türetilen dosyalarda canlıya göre yeni bulgu yok (canlı metindeki 126 hata / 210 uyarı S59).
- Doğrulama: üretici deterministik (493 dosya), temiz üretim = paket, YAML 0 bulgu, ekonomi çıktıları byte aynı, canlıya dokunulmadı. Oyun içi test yok (S58).

## 25.11.2026 — Gün 7 (kurulum paketi ve teslim) tamamlandı

- `00_KURULUM.md` baştan yazıldı: ön koşullar (FAWE, Vault = Essentials, `money.yml` oluşturulmaz), yedek, 43 satırlık kopyalama tablosu (kaynak, adet, hedef, tür), yamalar, LuckPerms sırası (çağ grupları → portal izinleri → `enforce-access`; `bulkupdate` yasak, `parent settrack`), yeniden yükleme tablosu, 56 adımlık duman testi, geri alma.
- Yeni `araclar/kurulum_tablo_denetimi.py`: tablo ile paket dosyalarını karşılaştırır (489 dosya, fark 0), yeni/üzerine yaz türlerini canlıyla denetler, geri alma betiğini ve LuckPerms geri alma satırlarını tablodan üretip belgedeki bloklarla karşılaştırır, SORUNLAR başvurularını doğrular.
- Eski kurulum metnindeki eksikler düzeltildi: Jobs `generalConfig.YAMA.yml` ve LuckPerms portal dosyası tabloda yoktu, "64 kömür satın" yanlıştı (satış çürümesi), geri alma iki satırdı.
- `DEGISIKLIKLER.md` (7 gün, `denge.yml` eski → yeni, düzeltilen hatalar) ve `docs/SONRAKI_ADIMLAR.md` (karar tablosu, ölçümler, iyileştirmeler) yazıldı. Ekonomi değeri değişmedi.
- Zamanlanmış görev kapatılmadı: kullanıcı sürekli geliştirme istedi.
- Doğrulama: paket YAML denetimi 0 bulgu, tablo denetimi 0 bulgu. Oyun içi test yok.

## 25–26.11.2026 — Benzer iyileştirmeler

- Kullanım sınırı Gün 7 ve iyileştirme ajanlarını 23:10 UTC'ye kadar durdurdu; sıfırlamadan sonra devam ettirildi.
- Sonnet: `docs/IYILESTIRMELER.md` + `duzeltmeler/`: ViaVersion iki seçenekli yama (S8), AuthMe için yalnızca packetevents jar'ı gerekli (S7), performans yamaları (view 8, simulation 6, birleştirme, hopper, patlama), Paper anti-xray yaması (Orebfuscator ile birlikte açılmamalı), dupe ayarları güvenli, etkin MySQL yok (S9), sadeleştirme adayları.
- Orkestratör: ViaVersion yaması ve packetevents adı kontrol edildi. `management-server-secret` depodaki iki kopyadan çıkarıldı (S62); geçmişteki ilk commit'te duruyor. Üreticideki `bulkupdate` örnek satırı güvenli `parent settrack` notuyla değiştirildi.
- Yeni: S61–S65.

## 26.11.2026 — Açık sorunlar, tur 1

- Sonnet (ayar): start.bat önerisi (8 GB, Aikar bayrakları, Java 25'te kaldırılan bayraklar çıkarıldı, yeniden başlatma döngüsü), spigot restart-script → start.bat, LagShield entity_spawn 19 → 15, LagFixer errors_reporter kapalı, Paper/Spigot mesajları Türkçe, NotBounties example-sql bloğu yorumlandı (gerçek bağlantı kuruyordu). `docs/ACIK_SORUNLAR_1.md`.
- Sonnet (metin): S59 — 35 dosya, hata 717 → 195, anahtar kümesi ve yer tutucular canlıyla aynı (orkestratör betikle doğruladı). `docs/METIN_DUZELTMELERI.md`.
- Yeni: S66 (sell stick B/C ×1,3/×1,5 para basıyor), S67.

## 26.11.2026 — Açık sorunlar, tur 2

- Opus: satış çubukları A/B/C üreticide, çarpan 1,2/1,3/1,5 → 0,9 (S66; free sürümde çubuk zaten çalışmıyor); EvenMoreFish afk-fishing koruması açık (S31); köylü zümrüdü arbitrajı (21 takasın hepsi, en kötüsü ×19,4) → zümrüt satılamaz (S32); LagShield'de neden filtresi yok, boss/spawner zindanlarda olduğundan yalnız survival elitleri etkileniyor (S63). Simülasyon tabanı değişmedi. `docs/ACIK_SORUNLAR_2.md`.
- S68: 5 dosya (piñata, AFK bölgesi, 3 ODailyQuests) hem duzeltmeler/ hem üretici çıktısında; metin kopyası ekonomi değerlerini eziyordu (ör. piñata hit-chance 1,5 → 35). Kurulum tablosu ve rsync dışlamaları düzeltildi; kalıcı çözüm sıradaki iş.
- Sonnet: S59 2. tur (ExcellentCrates lang_tr 224 → 34, small caps ğ/x, Jobs siz hitabı).

## 26.11.2026 — S68 kalıcı çözüm

- Üretici (`generator.py`) temel dosyayı `canli_yol` ile `duzeltmeler/<yol>` → `kaynak/temel/<yol>` → canlı sırasıyla okur; `kaynak/temel/` yalnızca üretici girdisidir, kurulumda kopyalanmaz. Anahtar denetimi (`canli_anahtar_denetle`) artık düzeltilmiş temele karşı çalışır, ayrıca `temel_denetle` temel kopyaların anahtar kümesini canlıyla karşılaştırır.
- Piñata, AFK bölgesi ve ODailyQuests (easy/medium/hard) düzeltmeleri `duzeltmeler/`den `kaynak/temel/`e taşındı: paket çıktısı artık metin düzeltmesi + ekonomi değerlerini birlikte taşır; `duzeltmeler/` ile `plugins/` arasında ortak dosya kalmadı. 00_KURULUM tablosu, rsync dışlamaları ve `duzeltmeler/BENIOKU.md` güncellendi.
- Doğrulama: üretici iki kez aynı sha256; yalnızca bu beş çıktı (metin satırları) ve `veri/odul_degisiklikleri.csv`'deki iki AFK satırı (metin) değişti; yaml denetimi ve kurulum tablo denetimi 0 bulgu.

## 26.11.2026 — Açık sorunlar, tur 3 (J6, S49, S60)

- J6 (S23): üretici 12 Jobs meslek dosyasını canlıdan türetir; yalnızca ödeme/XP (girdi değerleri, ilerleme denklemleri, `max-level`) yazılır, ad/açıklama/renk/GUI/bütün eylem bölümleri korunur. Yeni `araclar/jobs_meslek_karsilastir.py`: 76 bulgu → 0. Tasarım dışı 7 meslek (canlı tabanı çapanın 2,7 katı, eski denklem) aynı formüle bağlandı (`denge.yml → meslek.canli_kalibrasyon` 0,50, `odemesiz`); canlı meslek bilgi menüleri (622 `%math%` satırı) yeni değerleri gösterir. Tasarım girdileri eski çıktıyla aynı.
- S49: limit sözdizimi jar'dan; `limit_egim` 15 → 21 (çağ kapısında limit ≥ hedef). Simülasyon: kesinti %5,1 → %2,0, oran 0,565 → 0,563, büyüme %37,7 → %37,8, piramit aynı.
- S60: CE `/repair all` bildirimi (`%arg_1%`, jar'dan); çağ menüsü başlığı `ɪʟᴇʀʟᴇᴍᴇ`.
- Yeni: S69 (seviyesi 100'ü aşan oyuncular, kullanıcı testi). Belge: `docs/ACIK_SORUNLAR_3.md`.
- Doğrulama: üretici iki kez aynı, temiz üretim = paket, simülasyon deterministik; YAML, kurulum tablosu, metin denetimi 0 bulgu. Canlıya dokunulmadı, commit yok.

## 26.11.2026 — Açık sorunlar, tur 4 (J7, bilgi menüsü, metin)

- J7: `deger_kayit.yml → yaratik_emek` +5 yaratık (creaking 30, parched 13, camel_husk 20, zombie_nautilus 16, sulfur_cube 8 sn); Jobs adı CMILib 1.6.0.1 `CMIEntityType`ten çözülüyor (jar), ViaVersion 26.2 varlık listesinde hepsi var. Hunter `Kill` +5 girdi.
- Bilgi menüleri: tasarımla eklenen 39 girdi + J7 5 = 44 satır üreticiden 5 menüye eklendi (`menu_yeni_girdileri_ekle`, `MENU_ESLEME`, `tr_isimler.MENU_AD`); öğe anahtarları ve yuvalar yeniden numaralandı, değişmeyen 7 menü aynı.
- Jobs `messages_tr.yml`: 4 small caps `ğ` sözcüğü düz harfe (6 yer). ExcellentCrates `messages_tr.yml` (etkin değil, legacy): 183 nokta/iki nokta + 1 emoji, hata 578 → 395; `duzeltmeler/` ve kurulum tablosuna eklendi.
- Yeni: S70–S72. Belge: `docs/ACIK_SORUNLAR_4.md`.
- Doğrulama: üretici iki kez aynı sha256 (516 dosya), yalnızca hedeflenen 7 çıktı değişti; YAML, kurulum tablosu, Jobs karşılaştırma 0 bulgu; metin denetimi yazar 0, canlıdan türetilenlerde yeni 0 hata. Canlıya dokunulmadı, commit yok.

## 26.11.2026 — Zamanlanmış görev kapatıldı

- Kullanıcı kararı veya oyun içi test gerektirmeyen anlamlı iş kalmadı (kalanlar: oyunda okunmayan ExcellentCrates messages_tr, yer tutucudan ibaret 34 satır, para vermeyen 6 yaratığın Avcı'ya eklenmesi).
- "GRAINLORD sürekli geliştirme" görevi devre dışı bırakıldı. Devam için gerekenler: GitHub gönderme kararı, docs/SONRAKI_ADIMLAR.md ve S64 kararları, test sunucusunda 00_KURULUM.md duman testi.

## 26.11.2026 — Kararlar uygulandı (S26, S27, S30, S38, S39, S40, S43, S44, S57) ve /rehber

- Kullanıcı "devam" dedi; `docs/SONRAKI_ADIMLAR.md` §1'deki önerilen seçenekler paket içinde uygulandı. Yeni `denge.yml → kararlar` bölümü: her karar tek satır, "eski" değeriyle geri alınır (paket kopyasında denendi: ekonomi değerleri önceki çıktıya döndü).
- Üretici: Starter-Money `enabled: false`; Essentials yaması `min-money: 0`, `sethome-multiple.default: 2`; LuckPerms `essentials.pay` cag-2'de yok (+ `unset`), `essentials.eco.loan false`; CE `/pay` reddi takasa yönlendirir; BetterRTP rütbe grupları Priority 7/8 + Price W(3); yeni çıktılar `UltraCosmetics/config.yml` (`GENERIC_ARMOR: 0`; `{}` jar'daki `addDefault` yüzünden geri gelir), `MythicMobs/mobs/bosses.yml` (300/500 ✧), `PlayerAuctions/lang/tr_TR.yml` (`lang.no-permission.pa.*`, jar: izne özel metin), `NotBounties/language.yml`; piñata `hit-chance` 10.
- S30 pay tavanını aştı (0,158 > 0,15): bütçe varsayımı `pinata_gunluk` 1 → 0,5 (simülasyon 0,22), pay 0,141. S27'deki `duzeltmeler/MythicMobs/skills/bosses.yml` taşınmadı (boss Ruh'u `mobs/bosses.yml`'de; çakışma yok, taşınsa S17 kaybolurdu).
- Yeni oyuncu rehberi `/rehber` (DeluxeMenus, 45 yuva, üreticiden; `config.YAMA.yml` kaydı): para birimleri, çağlar, ticaret kilidi, meslekler, ölüm cezası, çürüyen satış; değerler `denge.yml`'den, piksel/palet/ses/sembol `menu_sablon`'dan.
- Simülasyon: oran 0,563 → 0,565, büyüme %37,8 → %37,9, Kadim %1; boss Ruh payı %47 → %7, en zengin 10'un Ruh payı %40 → %23. `egriler.py` boss Ruh'unu paket çıktısıyla karşılaştırır, S38 senaryosu eklendi.
- Yeni: S73 (piñata bütçe varsayımı), S74 (oyun testi bekleyenler). Belge: `docs/KARARLAR_UYGULAMA.md`. 00_KURULUM: tablo +4 satır, §3.2/§4 notları, geri alma blokları, duman testi 57–60.
- Doğrulama: üretici iki kez aynı (521 dosya), simülasyon iki kez aynı; YAML, kurulum tablosu, Jobs karşılaştırma 0 bulgu; metin denetimi yeni 0 hata; `duzeltmeler/` ∩ `plugins/` boş. Canlıya dokunulmadı, commit yok.
