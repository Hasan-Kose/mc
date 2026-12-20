# Haftalık ekonomi ölçümü (`araclar/ekonomi_olcum.py`)

> Tasarım §10 haftalık göstergelerini canlı sunucu verisinden hesaplar, hedefle karşılaştırır ve sapmada §10'daki ayar önerisini yazar.
> Kaynaklar: `01_TASARIM_BELGESI.md` §10, `docs/SONRAKI_ADIMLAR.md` §2 (ölçülecek değerler), `docs/GECIS.md` §1.2 (betik 1'in genişletilmiş hâli).
> Yalnızca okur; sunucuya ve eklenti dosyalarına yazmaz. Python 3.8+ standart kitaplığı yeter (PyYAML gerekmez). Windows'ta çalışır.

## 1 · Kullanım

**`ekonomi_olcum.py` ve `sans_spawner_olcum.py` dosyalarını aynı klasörde tutun.** Depodan çalıştırabilir ya da iki dosyayı birlikte sunucuya kopyalayabilirsiniz. `--sunucu` için `plugins/` ve dünya klasörünü içeren sunucu kökünü verin.

```bat
py -3 -I araclar\ekonomi_olcum.py --sunucu C:\sunucu --csv C:\sunucu\olcum\gecmis.csv --cikti C:\sunucu\olcum\rapor.md
```

| Seçenek | Anlamı |
|---|---|
| `--sunucu` | **Zorunlu.** Sunucu kökü (içinde `plugins/` olan klasör; doğrudan `plugins/` de verilebilir). |
| `--csv DOSYA` | Geçmiş CSV'si. Önceki satırı okur (haftalık değişim için), bu çalıştırmanın satırını ekler. Aynı gün yeniden çalıştırma satırı **değiştirir**, çoğaltmaz. Yeni sütunlar eski dosyaya otomatik eklenir. |
| `--cikti DOSYA` | Markdown rapor (UTF-8). Verilmezse ekrana yazar. Windows konsolunda `⛃ ✧ ⚜` bozuk görünebilir; dosyaya yazın. |
| `--gun N` | İşlem günlüğü (`operations.log`, AxTrade, Jobs ödeme günlüğü, Şans Spawner) penceresi. Varsayılan 7. |
| `--aktif-gun N` | Aktif oyuncu: son N günde giriş yapan. Varsayılan 30. |
| `--lp-export DOSYA` | LuckPerms dışa aktarımı (`.json` / `.json.gz`). Depolama H2 ise çağ dağılımı için gerekir (bkz. §3). |
| `--meslek-payi X` | Toplam kazançta meslek payı (varsayılan 0,37; §12.4: 0,35–0,39). Yalnızca kaynak tahminini etkiler. |
| `--kaynak-elle N` | Pencere içindeki toplam ⛃ kaynağını elle verir (Jobs ödeme günlüğü yoksa). |
| `--denge DOSYA` | `kaynak/denge.yml`; önerilerde güncel `capa_saatlik_emek` / `satis_orani` değerini yazmak içindir (isteğe bağlı). |
| `--simdi ZAMAN` | Sunucunun yerel zamanını saat dilimi eki olmadan verin (ör. `2026-11-26T12:00`). |

Çıkış kodu 0'dır (okunamayan kaynak hata sayılmaz, raporda "veri yok" yazar); yanlış argümanda 2.

**Kişisel veri:** rapor ve CSV yalnızca toplu sayı içerir. Oyuncu adı ve UUID yalnızca bellekte eşleştirme için kullanılır (ör. Essentials hesabı ile LuckPerms grubunu bağlamak), hiçbir yere yazılmaz.

## 2 · Ölçülen göstergeler ve hedefler

| Gösterge | Nasıl hesaplanır | Hedef (§10) | Sapmada öneri |
|---|---|---|---|
| Yutak / kaynak (⛃) | Kaynak = Jobs ödeme günlüğü ÷ meslek payı (ya da `--kaynak-elle`); yutak = kaynak − haftalık arz değişimi | 0,70–0,95 | < 0,6 → `yari_omur` −%15 · > 1,0 → `satis_orani` +0,05 · 0,60–0,70 ve 0,95–1,0 arası: izle |
| Kişi başı para büyümesi | Aktif oyuncu başına ortalama ⛃, önceki CSV satırına göre, `7 / gün farkı` ile haftaya çevrilir | < %12 / hafta | `capa_saatlik_emek` −%10 |
| Medyan saatlik kazanç | Haftalık kaynak ÷ haftalık oyun saati (`world/stats` farkı), çağ dağılımıyla ağırlıklı W(e) = 1 500 · 1,55^(e−1) ile karşılaştırılır | W(e) ± %20 | ilgili kategorinin T değerlerini güncelle |
| Çağ piramidi | Kadim (`cag-6`) payı, aktif oyuncular içinde | Kadim ≤ %8 | `saat_yuku` artır |
| Ruh: en zengin 10'un payı (bilgi) | `souls` sütunu | model %40 | > %50 ise boss Ruh değeri / Mühür (S27) |
| Şans Spawner harcaması | Ücretli denemelerin toplamı × 7 / pencere günü | Bilgi amaçlı | Toplam yutağa eklenmez |
| Ruh: alınan / verilen (bilgi) | `operations.log` `took` / `gave` | hedef yok | — |

Rapor ayrıca şunları verir: oyuncu sayısı (hesap, son 7 / 30 gün), bakiye medyan / P10–P99 / en yüksek (tüm hesaplar ve aktif), toplam para arzı ve haftalık değişim, çağ dağılımı, Ruh ve Parça dağılımı (çağ bedeli kovalarıyla), Jobs seviye dağılımı (çağ meslek kapısı kovalarıyla), AxTrade / trade.log / PlayerAuctions özeti, GECIS.md için K önerisi (`medyan / 15 000`).

**Sınırlar (bilerek dürüst):**
- Vault ⛃ işlemlerinin tamamını kapsayan bir günlük yoktur. Şans Spawner kendi işlemlerini kaydeder. Essentials üzerinden yapılan Vault çekimleri ExcellentEconomy `operations.log` dosyasına yazılmaz. Bu yüzden yutak / kaynak **tahmindir**; kaynak Jobs ödeme günlüğüne dayanır. Jobs'ta `generalConfig.yml → Logging.Use: true` açın (varsayılan kapalı). Açılmazsa `--kaynak-elle` verin ya da gösterge "veri yok" kalır.
- Arz değişimi yeni hesapların başlangıç parasını (`starting-balance`) ve pasif hesapları da içerir.
- "Medyan saatlik kazanç" oyuncu bazında geçmiş gerektirir (kişisel veri saklamamak için tutulmaz); betik **ortalama** saatlik kazancı tahmin eder ve yalnızca yön göstergesidir. Medyanı oyun içinde `/baltop` ve örnek oyuncularla doğrulayın.
- İlk çalıştırmada önceki satır olmadığından büyüme, arz değişimi, yutak / kaynak ve saatlik kazanç "veri yok" çıkar; ikinci çalıştırmadan itibaren dolar.
- Açılış döneminde (ilk 4–8 hafta) büyümenin yüksek ve ham yutak / kaynağın düşük çıkması model gereğidir (S47: %37 ve 0,56). Ayarı en az iki hafta üst üste sapma görünce yapın.
- Çevrimiçi oyuncuların bakiyesi diskte birkaç saniye geride olabilir (Essentials ve ExcellentEconomy `Scheduled_Save_Interval: 20`); sessiz bir saatte çalıştırın.

## 3 · Okunan kaynaklar ve biçim doğrulaması

Biçimler eklenti kaynak kodundan veya jar dosyalarından (`javap`, sabit dizeler) doğrulandı; doğrulanamayanlar aşağıda **belirtilmiştir** ve betikte esnek bırakıldı. Her kaynak yoksa atlanır.

| Kaynak | Yol | Okunan | Doğrulama |
|---|---|---|---|
| Essentials | `plugins/Essentials/userdata/<uuid>.yml` | `money`, `timestamps.login/logout`, `npc` (NPC'ler hariç) | EssentialsX 2.22.1 `UserData` sabit dizeleri. `money` değeri tırnaklı ya da tırnaksız, `1.0E10` gösterimi dahil okunur |
| Şans Spawner | `plugins/SansSpawner/logs/spawner-transactions.log` | Yerel tarih, `cost`, sonuç | `AuditLog.write` ve `SpawnerService.log` biçimleri ile `execute` ödeme akışı. Ayrıntılar §3.1 |
| ExcellentEconomy günlüğü | `plugins/ExcellentEconomy/operations.log` | `gave`, `gave … to all online players`, `took`, `set`, `reset`, `paid`, `exchanged` | 2.8.0 `CurrencyManager` biçim dizeleri: `[%s] %s gave %s to %s. New balance: %s`, `… took %s from %s's balance. New balance: %s`, `… set %s's balance to %s. New balance: %s` vb. Tarih biçimi `config.yml → Logs.DateFormat` (varsayılan `dd/MM/yyyy HH:mm:ss`). Miktarlar `currency.format()` çıktısıdır: `1,250`, `1.5k`, simgeli biçimler tolere edilir. Depodaki gerçek günlük (78 satır) doğru çözülür |
| ExcellentEconomy veritabanı | `plugins/ExcellentEconomy/<SQLite.FileName>` (varsayılan `data.db`) | tablo `<Table_Prefix>_users`; sütunlar `uuid`, `last_seen`, para birimi başına bir `double` sütun (adı `currencies/*.yml → Column_Name`: `coins`, `souls`, `parca`) | `DataHandler` (`\u0001_users`) ve `DataColumns` (`id`, `uuid`, `name`, `last_seen`, `settings`, `hiddenFromTops`). `parca` sütunu `parca.yml` yüklenince eklenir. MySQL ise okunamaz; betik günlükteki son `New balance` değerlerine döner (yalnızca günlükte işlemi olan oyuncular, raporda belirtilir) |
| Jobs | `plugins/Jobs/jobs.sqlite.db` | `<önek>users` (`id`, `player_uuid`, `seen`), `<önek>jobs` (`userid`, `job`, `level`, `jobid`), `<önek>jobNames` (`id`, `name`), `<önek>log` (`userid`, `time`, `money`, …) | Jobs 5.2.6.6 `JobsDAO` tablo ve sütun sabitleri; önek `generalConfig.yml → mysql.table-prefix` (varsayılan `jobs_`), bulunamazsa ada göre aranır. `log.time` CMILib `timeInInt` = `YYMMdd` tamsayısıdır (yyyymmdd ve epoch de tanınır). `log` tablosu yalnızca `Logging.Use: true` iken dolar. MySQL okunamaz |
| LuckPerms (yaml) | `plugins/LuckPerms/yaml-storage/users/<uuid>.yml` | `parents` / `permissions` içindeki `cag-1…6` ve `primary-group` | `AbstractConfigurateStorage` anahtarları (`uuid`, `name`, `primary-group`, `parents`, `permissions`, `group`). Liste öğesinin tam sözdizimi (`- group: cag-2` ya da `group.cag-2`) jar'dan satır satır doğrulanamadığı için iki biçim de regex ile aranır |
| LuckPerms (sqlite) | `plugins/LuckPerms/*.sqlite` ya da `*sqlite*.db` | `<önek>user_permissions` (`uuid`, `permission` = `group.cag-N`, `value`, `expiry`), `<önek>players` (`primary_group`) | `schema/sqlite.sql` (jar). **Dosya adı doğrulanamadı** (jar'da `luckperms.sqlite` geçiyor, 5.x varsayılanı `luckperms-sqlite.db`); iki desen de taranır. Önek `config.yml → data.table-prefix` |
| LuckPerms (dışa aktarım) | `--lp-export` ya da `plugins/LuckPerms/*.json[.gz]` | `users.<uuid>.nodes[]` (`type`, `key` = `group.cag-N`, `value`, `expiry`), `primaryGroup` | `Exporter` (jar): `metadata`, `groups`, `tracks`, `users`; her kullanıcıda `username`, `primaryGroup`, `nodes`. `new_ranks.json.gz` gibi `users` içermeyen dosyalar atlanır |
| AxTrade | `plugins/AxTrade/logs/yyyy-MM-dd.log` | `Started:`, `Aborted:` satırları; tamamlanan takasta `[Currencies: …] [Items: …]` ve `(+ tax: N)` | `HistoryUtils` (`%s.log`, `yyyy-MM-dd`, `[HH:mm:ss] …`), `Trade` ileti dizeleri; depodaki gerçek günlük `Started`/`Aborted` içerir. Para birimi etiketi biçimi **kısmen** doğrulandı |
| Essentials ticaret günlüğü | `plugins/Essentials/trade.log` | yalnızca satır sayısı | Dosya adı jar'da var; **sütun biçimi doğrulanamadı**. `economy-log-enabled: true` gerekir (varsayılan kapalı) |
| PlayerAuctions | `plugins/PlayerAuctions/**/*.db` (yedekler hariç) | tablo başına satır sayısı | Eklenti sınıfları gizlenmiş; **tablo ve sütun adları doğrulanamadı**, bu yüzden yalnızca sayılır |
| Oyun süresi | `<dünya>/stats/*.json` (`server.properties → level-name`) | `stats."minecraft:custom"."minecraft:play_time"` (tick; eski sürümde `play_one_minute`) | Oyunun kendi biçimi; jar'dan doğrulanamaz, 26.2'de anahtar adı canlıda denenmeli. Yoksa saatlik kazanç göstergesi "veri yok" kalır |

**LuckPerms H2 (varsayılan) okunamaz.** Depodaki `LuckPerms/config.yml` `storage-method: h2` diyor. Python standart kitaplığı H2 dosyasını açamaz. İki yol:
1. Konsolda `lp export cag` çalıştırın (dosya `plugins/LuckPerms/cag.json.gz`), sonra `--lp-export plugins\LuckPerms\cag.json.gz` verin. Zamanlanmış görevde önce bu komutu çalıştırmak için `rcon-cli`/konsol köprüsü gerekir; yoksa dışa aktarımı elle haftada bir yenileyin (betik dosyanın yaşını raporlar).
2. `storage-method`'u `sqlite` ya da `yaml` yapın (önce `lp export yedek`, `config.yml`'i değiştirip yeniden başlatın, sonra `lp import yedek`); betik doğrudan okur.

Çağ grubu olmayan oyuncular (ilk girişte `parent add cag-1` verilir) Çakıl sayılır; LuckPerms kullanıcı kaydı yoksa da bu geçerlidir.

### 3.1 · Şans Spawner harcaması

`plugins/SansSpawner/config.yml` içinde `audit-log.enabled` açık olmalıdır. Betik UTF-8 günlüğü satır satır okur. Raporun 6. bölümünde oyuncu adı, UUID, konum veya ödeme hatası metni bulunmaz. Günlük satırlarını paylaşmaya gerek yoktur.

| Kayıt | Harcama hesabı |
|---|---|
| `SUCCESS`, `FAIL_DESTROY`, `FAIL_COOLDOWN` | Ücret zar atılmadan önce çekilir. Her kaydın `cost` değeri bir kez toplanır. Sıfır bedel ücretli deneme sayısına girmez. |
| `NO_MONEY`, `ECONOMY_ERROR(…)` | Teklif bedeli kayıtta görünebilir. Ödeme gerçekleşmediğinden yalnızca adet tutulur. |
| `SUCCESS_BYPASS` | Ücretsiz başarılar ayrı sayılır. |

**Pencere.** Saat, sunucunun yerel saatidir. Başlangıç hariç, bitiş dahildir. Örneğin iki pazar saat 04.30 arasında yapılan ölçümde ilk pazarın tam 04.30.00 kaydı önceki haftaya aittir. Aynı saniyede gerçekleşen iki işlem birbirine benzeyebilir. İşlem kimliği bulunmadığından her tamamlanmış satır ayrı sayılır. Birbiriyle örtüşen kayan pencereleri toplamayın.

**Harcama.** Kayıttaki `cost` başarılı çekimin tutarı kabul edilir. Vault sağlayıcısının fiilî tahsilatı günlükten ayrıca doğrulanamaz. Tutarlar kuruş olarak toplanır. Haftalık eşdeğer hesaplanırken en yakın kuruşa yuvarlanır, yarım kuruş yukarı gider. Örneğin 14 günde 300 ⛃ harcama, haftalık 150 ⛃ eder. Adetler ve başarısız denemelerin maliyeti seçilen döneme aittir.

**Oranlar.** Ücretli başarı oranı, pozitif bedelli başarıların tüm ücretli denemelere oranıdır. Yetersiz bakiye yüzdesinin paydası ücretli denemeler ile `NO_MONEY` ve `ECONOMY_ERROR` adetlerinin toplamıdır. Payda sıfırsa oran boş kalır.

**Çift sayım.** Çekim Essentials bakiyesine zaten yansır. Kaynak 500 ⛃ ve arz artışı 100 ⛃ ise tahmini yutak 400 ⛃, yutak/kaynak oranı 0,80 olur. Bunun 25,75 ⛃ tutarındaki kısmı Şans Spawner günlüğünde gözlenirse pay %6,44 olur. Toplam yutak ve kaynak değişmez. Önceki arz ölçümü tam pencere başlangıcına denk gelmiyorsa, tahmini yutak pozitif ve sonlu değilse ya da bozuk/bilinmeyen kayıt saptandıysa pay boş kalır. Yutak tahmine dayandığı için pay %100'ü aşabilir. Böyle bir durumda kaynak tahminini ve dönem kapsamını denetleyin.

**Kapsam.** Betik yalnızca etkin dosyayı okur. Arşivleme, kapalı kayıt veya gecikmeli yazma ölçümü eksiltebilir. Bozuk ve yarım satırlar dosya genelinde, bilinmeyen sonuçlar pencere içinde sayılır. Dosya yoksa veya okunamıyorsa raporda “veri yok” görünür. Geçersiz satırlar varken pencere içinde tanınan kayıt yoksa da tutar boş kalır. Temiz ve boş bir günlükte gözlenen harcama sıfırdır. Bu değer tüm dönem boyunca günlüğün açık kaldığını kanıtlamaz.

**Kurulum kontrolü.** Testleri depo kökünde aşağıdaki komutla çalıştırın. Testler geçici klasörlerde sentetik veriler kullanır.

```bat
py -3 -I -m unittest discover -s araclar -p "test_sans_spawner_olcum.py" -v
```

Sunucuya geçmeden önce test ortamında bir ücretli deneme ve bir ücretsiz deneme yapın. Günlüğün yazılmasını bekleyin. Başka bakiye hareketi yokken toplam bakiye farkını rapordaki ücretle karşılaştırın. Ücretsiz deneme yalnızca kendi sayacını artırmalıdır.

## 4 · Windows Görev Zamanlayıcısı ile haftalık çalıştırma

1. İki Python dosyasını (`ekonomi_olcum.py`, `sans_spawner_olcum.py`) ve (varsa) `kaynak\denge.yml`'i sunucuya kopyalayın, `C:\sunucu\olcum\` klasörünü açın.
2. `C:\sunucu\olcum\haftalik.bat` dosyasını oluşturun:

```bat
@echo off
rem Haftalık ekonomi ölçümü: önceki hafta ile karşılaştırır, tarihli rapor yazar.
set SUNUCU=C:\sunucu
set OLCUM=%SUNUCU%\olcum
for /f %%i in ('powershell -NoProfile -Command "Get-Date -Format yyyy-MM-dd"') do set TARIH=%%i
py -3 -I "%SUNUCU%\araclar\ekonomi_olcum.py" --sunucu "%SUNUCU%" ^
  --csv "%OLCUM%\gecmis.csv" --cikti "%OLCUM%\rapor_%TARIH%.md" ^
  --lp-export "%SUNUCU%\plugins\LuckPerms\cag.json.gz" >> "%OLCUM%\olcum.log" 2>&1
```

   (`--lp-export` satırını LuckPerms yaml/sqlite kullanıyorsa silin. `py` yoksa `python.exe`'nin tam yolunu yazın.)
3. Görevi oluşturun (yönetici komut isteminde; pazar 04:30, sunucu sessizken):

```bat
schtasks /Create /TN "HardSurvival\EkonomiOlcum" /SC WEEKLY /D SUN /ST 04:30 /RL HIGHEST ^
  /TR "C:\sunucu\olcum\haftalik.bat"
```

   Oturum açık olmasa da çalışsın istiyorsanız `/RU SYSTEM` ekleyin (SYSTEM'in `C:\sunucu` okuma yetkisi olmalı). Denemek için `schtasks /Run /TN "HardSurvival\EkonomiOlcum"`; silmek için `schtasks /Delete /TN "HardSurvival\EkonomiOlcum" /F`.
4. Her pazartesi `rapor_<tarih>.md`'nin "Özet" ve "Ayar önerileri" bölümüne bakın. Önerilen ayar `denge.yml`'e girilir, ardından paket yeniden üretilir: `python kaynak/generator.py && python kaynak/egriler.py`.

`gecmis.csv` sütunları: `tarih, zaman, hesap, aktif7, aktif30, bakiye_medyan_*, bakiye_p90/p99_aktif, arz_toplam, kisi_basi_ort_aktif, *_yuzde_haftalik, cag_1…6, kadim_yuzde, ruh_*, parca_toplam, jobs_medyan_en_yuksek_seviye, meslek_geliri_haftalik, kaynak_haftalik, yutak_kaynak, sans_spawner_*, oyun_saati_toplam, saatlik_kazanc_tahmin, w_agirlikli`. Noktalı ondalık, virgül ayırıcı, UTF-8. İlk satırı bir hafta önceki gerçek veriyle başlatın; satırları silmeyin (silinirse bir sonraki hafta karşılaştırma önceki satıra göre yapılır).

Sürüm 2'de `sans_spawner_harcama` pencere toplamını, `sans_spawner_harcama_haftalik` haftalık eşdeğeri gösterir. `sans_spawner_*` sütunlarında ayrıca sonuçların adetleri, ücretli sonuçların harcaması, başarısız deneme maliyeti, oranlar ve atlanan satır sayıları bulunur. Eski satırlardaki yeni sütunlar boş kalır.

## 5 · Çıktı örneği

Sentetik veriyle (80 hesap, iki hafta; gerçek oyuncu verisi değildir) üretilmiş ikinci haftanın raporundan kısaltılmış parçalar:

```markdown
# Haftalık ekonomi ölçümü · 2026-11-26

## Özet: göstergeler ve tasarım hedefi (§10)

| Gösterge | Ölçülen | Hedef | Durum |
|---|---|---|---|
| Yutak / kaynak (⛃, tahmini) | 0,69 | 0,70–0,95 | İZLE |
| Kişi başı para büyümesi (haftalık) | %15,0 | < %12 | SAPMA |
| Saatlik kazanç / W(e) (ortalama tahmini) | 131 ⛃/sa, W ağırlıklı 3 170 (−%96) | W(e) ± %20 | SAPMA |
| Çağ piramidi: Kadim payı | %1,9 | ≤ %8 | TAMAM |
| Ruh: en zengin 10'un payı | %95 | model %40 (bilgi; §10'da hedef yok) | İZLE |
| Ruh: alınan / verilen (hafta) | 8,37 | bilgi (hedef yok) | BİLGİ |

## Ayar önerileri

- Yutak / kaynak 0,69 hedef bandının dışında ama ayar eşiğinde (0,60 / 1,0) değil: ayar yapmayın, bir hafta daha izleyin.
- Kişi başı büyüme %15,0 ≥ %12: `denge.yml → capa_saatlik_emek` −%10 (2 000 → 1 800) (§10); sonra `python kaynak/generator.py && python kaynak/egriler.py`. ...

## 2 · Para arzı ve haftalık değişim

| Gösterge | Değer |
|---|---|
| Toplam para arzı (tüm hesaplar) | 1 497 608 ⛃ |
| Kişi başı ortalama (aktif, son 30 gün) | 20 098 ⛃ |
| Önceki ölçüm | 2026-11-19 (7,0 gün önce) |
| Arz değişimi (ham) | +195 340 ⛃ |
| **Kişi başı büyüme (haftalık)** | **+%15,0** |

## 3 · Çağ dağılımı

| Çağ | Oyuncu (aktif) | Pay | Oyuncu (tüm) | Hedef W(e) |
|---|---|---|---|---|
| Çakıl (cag-1) | 22 | %41,5 | 32 | 1 500 ⛃/sa |
| ... | | | | |
| Kadim (cag-6) | 1 | %1,9 | 1 | 13 420 ⛃/sa |

## Veri kaynakları

| Kaynak | Durum | Not |
|---|---|---|
| Essentials userdata (⛃ bakiye) | okundu | 80 hesap okundu (1 NPC, 1 parasız, 0 okunamayan atlandı) |
| LuckPerms (çağ grubu) | okundu | luckperms-sqlite.sqlite: 80 kullanıcı |
| ExcellentEconomy operations.log | okundu | 94 satır (2026-11-18 – 2026-11-26), 1 satır tanınmadı |
| Jobs SQLite (seviyeler, ödeme günlüğü) | okundu | 158 meslek satırı, 80 oyuncu; ödeme günlüğü: var (Logging.Use açık) |
| Essentials trade.log | veri yok | Essentials/trade.log yok (economy-log-enabled kapalı olabilir) |
```

Depodaki mevcut klasörle denendiğinde (`--sunucu sunucu`) yalnızca `operations.log` ve AxTrade günlüğü okunur; Ruh `souls` 67 işlem / 191 toplam ve Altın son bakiye 2 060 (GECIS.md §1.1 ile aynı), diğer kaynaklar "veri yok" yazılır.

## 6 · Sorun giderme

| Belirti | Neden / çözüm |
|---|---|
| Her kaynak "veri yok" | `--sunucu` yanlış klasörü gösteriyor; içinde `plugins\` olmalı |
| "okunamadı (…)" SQLite | Dosya Windows'ta kilitli olabilir: sunucu kapalıyken deneyin ya da `robocopy` ile kopyasını alıp `--sunucu` ile kopya klasörü verin |
| ExcellentEconomy "para birimi sütunu yok" | `currencies\*.yml` içinde `Column_Name` yok ya da veritabanı farklı önekte; `engine.yml → Database.Table_Prefix`'i denetleyin |
| Çağ dağılımı yok | LuckPerms H2 (§3); `lp export` ya da `sqlite`/`yaml` |
| "satırda tarih çözülemedi" | `ExcellentEconomy/config.yml → Logs.DateFormat` betiğin bildiği harflerden (`dd MM yyyy HH mm ss`) farklı |
| Büyüme çok yüksek çıkıyor | İlk haftalarda beklenir (S47); iki gün arayla çalıştırdıysanız `7 / gün farkı` ölçeklemesi gürültüyü büyütür, haftada bir çalıştırın |
