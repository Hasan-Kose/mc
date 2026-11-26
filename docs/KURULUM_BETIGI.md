# Kurulum betiği (`araclar/kurulum.ps1`)

`sunucu/plugins/_HardSurvival-Paket/00_KURULUM.md` belgesinin otomatikleştirilebilen kısmını yapar: §0.2 tam yedek,
§3.1 kopyalama tablosu, yamaların hedefin yanına konması, doğrulama ve en sonda **ELLE YAPILACAKLAR** listesi.
Windows PowerShell 5.1 ile çalışır, ek kurulum gerektirmez. Ağa çıkmaz. Sunucuyu **başlatmaz**.

| Dosya | Görev |
|---|---|
| `araclar/kurulum.ps1` | Betiğin kendisi. Üstteki `param(...)` bloğu tek ayar bloğudur |
| `araclar/kurulum.bat` | Çift tıklama ve Görev Zamanlayıcı için başlatıcı. Argümanları betiğe aktarır |
| `araclar/geri_al.bat` | Geri alma. `kurulum.ps1 -Uygula` her çalıştığında bu dosyayı ve kendisini yedek klasörüne kopyalar |

## 1 · Ayarlar

`kurulum.ps1` dosyasının başındaki **AYARLAR** bölümünü düzenleyin (aynı adlarla komut satırından da verilebilir):

| Ayar | Varsayılan | Açıklama |
|---|---|---|
| `$SunucuYolu` | `C:\sunucu` | İçinde `plugins\` ve `server.properties` bulunan klasör. **Kendi yolunuzu yazın.** Yol yoksa betik hata verip çıkar |
| `$PaketYolu` | boş | Bu deponun klonu. Boş bırakılırsa betiğin bir üst klasörü kullanılır (`<klon>\araclar\..`). `...\_HardSurvival-Paket` klasörü de verilebilir |
| `$PaperJarDeseni` | `paper[^\\/"]*\.jar` | `java`/`javaw` komut satırında aranır; eşleşen süreç "Paper çalışıyor" sayılır |
| `$DurdurmaBeklemeSn` | `300` | `-SunucuyuDurdur` verildiğinde Paper'ın kapanması için beklenecek en uzun süre |
| `$EkBosAlanMB` | `1024` | Yedek ve kopya için gereken alanın üstüne diskte boş kalması istenen pay |
| `$PythonKomutu` | `py -3` | YAML denetimi için. Python ya da PyYAML yoksa denetim atlanır ve günlüğe yazılır |
| `$RiskliKokDosyalari` | `start.bat`, `server.properties` | Sunucu kökünde hiçbir zaman üzerine yazılmaz, yalnızca `<ad>.YENI` olarak yanına konur |

Komut satırında sondaki `\` işaretini yazmayın: `-SunucuYolu "D:\Mc Sunucu"`. Sonda `\` olursa Windows tırnağı kaçış karakteri gibi okur.

## 2 · Nasıl çalıştırılır (önce kuru çalıştırma)

1. **Kuru çalıştırma** (varsayılan). Hiçbir sunucu dosyası değişmez, yedek alınmaz. Betik yapılacakları listeler.
   Günlük `%TEMP%\hs-kurulum-KURU-<tarih>.log` dosyasına yazılır:
   ```
   C:\mc\araclar\kurulum.bat
   ```
   Şunları okuyun: `Plan özeti` satırı (556 dosya: kaç tanesi oluşturulacak, kaç tanesi üzerine yazılacak, kaç tanesi aynı), `ATLANACAK` uyarıları,
   `Ön koşul` hataları ve ELLE YAPILACAKLAR listesi. Çıkış kodu 0 değilse `-Uygula` ile de aynı yerde durur.
2. **Uygulama** (sunucu kapalıyken):
   ```
   C:\mc\araclar\kurulum.bat -Uygula
   C:\mc\araclar\kurulum.bat -Uygula -SunucuyuDurdur     (Paper açıksa Ctrl+C ile kapatmayı dener)
   ```
3. Bittiğinde ekrandaki ve günlükteki ELLE YAPILACAKLAR listesini sırayla uygulayın (§6).

Çıkış kodları: **0** başarılı · **1** hata oldu, değişiklikler otomatik geri alındı · **2** ön koşul sağlanmadı, hiçbir sunucu dosyası değişmedi ·
**3** otomatik geri alma da tam yapılamadı (günlüğe bakın, tam yedek yerinde).

### Betiğin sırası

1. **Ön koşullar.** Bunlardan biri sağlanmazsa betik durur (çıkış 2): `plugins\` ve `server.properties` var; `plugins\FastAsyncWorldEdit*.jar` var;
   `plugins\` içinde ayrı bir `*worldedit*.jar` yok (§0.1, S3); kurulum tablosu paketle tutarlı (adet, hedef, tekrar);
   paketteki YAML dosyaları geçerli; disk yeterli (tam `plugins\` yedeği + yazılacak dosyalar + pay); hedeflerin hiçbiri korunan bir yolda değil.
   `ExcellentEconomy/currencies/money.yml` varsa uyarı verir (S2), ama dosyaya dokunmaz.
2. **Paper süreci.** `java`/`javaw` süreçleri komut satırında Paper jar'ı var mı diye taranır. Komut satırı okunamayan java süreci de güvenlik için
   "çalışıyor olabilir" sayılır. FAWE jar'ı ve kökteki Paper jar'ı başka bir süreç tarafından kilitliyse de betik durur. Süreç varsa:
   `-SunucuyuDurdur` yoksa betik durur. Varsa §3'teki zarif durdurma denenir.
3. **Tam yedek:** `<sunucu>\_duzenleme-yedekleri\hs-oncesi-<yyyy-MM-dd_HHmmss>\`. İçeriği: `plugins\` klasörünün tamamı (robocopy `/E /COPY:DAT /XJ`),
   kökteki `server.properties`, `bukkit.yml`, `spigot.yml`, `start.bat` (varsa), `config\*.yml` ve önceki çalıştırmadan kalan, üzerine yazılacak `*.YENI` dosyaları.
   **Doğrulama:** her dosya yedekte var ve boyutu aynı mı; üzerine yazılacak her dosya ve kök dosyaları SHA-256 ile karşılaştırılır.
   Yedek doğrulanmazsa kopyalamaya geçilmez (çıkış 2).
4. **Kopyalama.** `00_KURULUM.md` dosyasındaki tablo her çalıştırmada yeniden **ayrıştırılır**. Betikte sabit bir dosya listesi yoktur.
   Ayrıştırma kuralları `araclar/kurulum_tablo_denetimi.py` ile aynıdır: `{a,b}` ve `*` açılır; kaynak paket köküne, hedef `plugins\` klasörüne göredir;
   `duzeltmeler/_sunucu_koku/` sunucu köküdür.
   | Tür | Betik ne yapar |
   |---|---|
   | `yeni` | Dosyayı kopyalar. Hedefte aynı içerik varsa atlar. Farklı bir içerik varsa uyarır ve üzerine yazar (eski hâli yedektedir) |
   | `üzerine yaz` | Dosyayı kopyalar. Hedefte aynı içerik varsa atlar |
   | `yama` | **Birleştirmez.** Yalnızca hedefin yanına koyar: `*.YAMA*.yml` kendi adıyla (`DeluxeMenus\config.YAMA.yml`), sunucu kökü dosyaları `<ad>.YENI` olarak (`bukkit.yml.YENI`, `server.properties.YENI`, `config\paper-global.yml.YENI` …) |
   | `konsol` | Kopyalamaz. LuckPerms dosyalarının yolunu ELLE listesine yazar |
   | `_sunucu_koku` | Sunucu köküne gider, `plugins\` içine **gitmez** (S68 dersi). `start.bat` ve `server.properties` (riskli liste) yalnızca `.YENI` olarak yanına konur |
   Her yazımdan **önce** manifeste bir satır eklenir: `ESKI` dosyanın önceden var olduğunu ve yedekte bulunduğunu, `YENI` dosyayı betiğin oluşturduğunu gösterir.
5. **"DEGISTIR" koruması** (§4).
6. **Doğrulama.** Kaynakla aynı kopyalanan dosyalar için SHA-256 karşılaştırılır. DEGISTIR satırı düzeltilen dosyalarda satır satır bakılır:
   DEGISTIR satırları dışındaki her satır kaynakla aynı olmalı, DEGISTIR satırları da canlı satırla aynı olmalı. Ardından yazılan her dosyada `DEGISTIR` aranır
   ve yazılan YAML dosyalarının söz dizimi denetlenir (`py -3` + PyYAML; yoksa bu adım atlanır). Herhangi bir sorunda §5'teki otomatik geri alma çalışır (çıkış 1).
7. **Fark raporu.** Tablonun her satırı için adet, yazılan, aynı ve atlanan dosya sayısı yazılır. Pakette olup tabloda olmayan dosyalar da listelenir.
8. **ELLE YAPILACAKLAR** listesi (§6).

## 3 · Sunucuyu önceden durdurmak

**Önerilen yol: 18:00'den önce elle durdurun.** 00_KURULUM §0.2 ve kurulum sırası 1–2. adımlar, sunucu açıkken yapılacak işler içerir.
Betik bunları yapamaz:
```
lp export hs-oncesi
lp group default permission info      (çıktıyı bir not dosyasına kaydedin)
say Sunucu bakim icin kapaniyor
whitelist on
save-all
stop
```
Sunucu kapalıysa betik bunu görür ve doğrudan devam eder. `-SunucuyuDurdur` verilmesi zararsızdır.

**`-SunucuyuDurdur` ne yapar.** Konsola `stop` komutu gönderilemez. Bunun yerine betik, Paper sürecinin konsoluna **Ctrl+C** gönderir:
ayrı, gizli bir PowerShell süreci `AttachConsole` + `GenerateConsoleCtrlEvent` ile bunu yapar. Minecraft sunucusu Ctrl+C aldığında kapanma kancasıyla dünyaları kaydedip kapanır.
Pencere kapatmanın aksine Ctrl+C için Windows'un 5 saniyelik süre sınırı yoktur. Süreç konsolsuzsa (`javaw` + Paper GUI) pencereye kapatma isteği gönderilir.
Ardından en çok `$DurdurmaBeklemeSn` saniye beklenir. Süreç kapanmazsa betik **HATA verip durur**. Süreç **asla zorla öldürülmez**; o noktada karar sizindir.
- Oyun içi uyarı gönderilemez, `whitelist on` yapılamaz.
- Canlı `start.bat` dosyası `durdur.txt` destekliyorsa (paketteki `start.bat` gibi) betik kapatmadan önce `durdur.txt` oluşturur, böylece döngü sunucuyu yeniden başlatmaz.
  Bu dosya ELLE listesine eklenir: sunucuyu açmadan önce silin. Ayrıca manifeste `YENI` olarak yazılır ve geri almada kenara alınır.
- Ctrl+C sonrasında `start.bat` penceresinde "Toplu işi sonlandırmak istiyor musunuz (E/H)?" sorusu kalabilir. Bu soruyu E ile kapatın.
- Konsola bağlanmak için görev, sunucuyu çalıştıran kullanıcıyla **aynı oturumda ve aynı yetki düzeyinde** çalışmalıdır.
  Sunucu "Yönetici olarak" açıldıysa ve görev sınırlı yetkiyle çalışıyorsa bağlantı reddedilir. Bu durumda betik hata verip durur ve hiçbir dosya değişmez.

## 4 · "DEGISTIR" koruması

Depodaki dosyalarda şifre ve sır değerleri `DEGISTIR` yer tutucusuyla değiştirilmiştir. Böyle bir dosya olduğu gibi kopyalanırsa canlıdaki gerçek şifre ezilir.
Pakette bu dosyalar şunlardır: UltraCosmetics, EvenMoreFish ve PlayerAuctions `config.yml`; InteractionVisualizer `config.yml` ve üç `Language_Repo` kopyası;
`_sunucu_koku/server.properties` (`management-server-secret`); `_sunucu_koku/config/paper-global.yml` (`secret`).

- Kaynakta `DEGISTIR` geçen her satırın **anahtar yolu** girintiye göre çıkarılır. Örnek: `MySQL > password`.
  `.properties` dosyalarında anahtar yolu `=` işaretinden önceki addır. Canlı dosyada bu yola karşılık gelen satır **tam olarak bir tane** olmalıdır.
  Öyleyse kaynak satırın yerine canlı satır (gerçek değerle) yazılır; satır sonu (CRLF/LF) ve BOM kaynaktaki gibi kalır.
- Canlı dosya yoksa, eşleşme sıfır ya da birden fazlaysa, DEGISTIR bir anahtar satırında değilse ya da canlı değer de yer tutucuysa dosya **ATLANIR**.
  Canlı dosyaya dokunulmaz ve dosya ELLE listesinin "ELLE BİRLEŞTİR" maddesine nedeniyle birlikte yazılır.
- `.YENI` ve `.YAMA` yan dosyalarına da aynı düzeltme uygulanır. Örneğin `server.properties.YENI` dosyasına sizin `management-server-secret` değeriniz yazılır.
- Güvenlik ağı: kopyadan sonra yazılan her dosya `DEGISTIR` için yeniden taranır. Bulunursa o dosya hemen yedekten geri yüklenir, hata verilir ve tüm kurulum geri alınır.

## 5 · Günlük, manifest ve geri alma

- **Günlük:** `-Uygula` ile `<sunucu>\_duzenleme-yedekleri\kurulum-<tarih>.log`, kuru çalıştırmada `%TEMP%\hs-kurulum-KURU-<tarih>.log` (UTF-8).
  Dosya bazında her işlem günlüktedir. Ekranda yalnızca özet, uyarılar ve ELLE listesi görünür.
- **Manifest:** `hs-oncesi-<tarih>\manifest.tsv`. Başlıkta sunucu yolu ve paket yolu bulunur. Satırlar `ESKI|YENI <TAB> göreli yol <TAB> yazılan dosyanın SHA-256 özeti` biçimindedir.
- **Otomatik geri alma:** kopyalama ya da doğrulama sırasında bir hata olursa manifest ters sırayla işlenir. `ESKI` dosyalar yedekten geri kopyalanır ve özetleri denetlenir.
  `YENI` dosyalar **silinmez**, `hs-oncesi-<tarih>\geri-alma-<tarih>-kaldirilanlar\` klasörüne taşınır.
- **Elle geri alma:** `hs-oncesi-<tarih>\geri_al.bat` dosyasını çift tıklayın ya da `araclar\geri_al.bat "<yedek klasörü>"` komutunu çalıştırın.
  Önce kuru liste gösterilir, ardından E/H sorusu gelir. Onay sormadan çalıştırmak için ikinci argüman olarak `/evet` verin.
  Sunucu kapalı olmalıdır. PowerShell ile doğrudan:
  `powershell -NoProfile -ExecutionPolicy Bypass -File "<yedek>\kurulum.ps1" -GeriAl -YedekKlasoru "<yedek>" [-Uygula]`.
- Geri alma **seçicidir**: yalnızca manifestteki dosyalar geri yüklenir. Oyuncu verisi, bakiyeler ve LuckPerms verisi etkilenmez (00_KURULUM §9 ile aynı yaklaşım).
  Tam dönüş isterseniz `hs-oncesi-<tarih>\plugins` klasörünü elle geri kopyalayın; bu, kurulumdan sonraki oyuncu verisini de geri alır.
  LuckPerms grupları ve `enforce-access` için 00_KURULUM §9.3 ve §9.4'e bakın.

## 6 · ELLE YAPILACAKLAR (betik sonunda yazar, 00_KURULUM sırasıyla)

1. YAMA birleştirmeleri (§3.2): yanına konan `*.YAMA*.yml` dosyalarının listesi.
   Multiverse yaması bu adımda değil, LuckPerms'ten sonra uygulanır; ViaVersion yamalarından yalnızca biri kullanılır.
2. Sunucu kökü `.YENI` dosyaları: `bukkit.yml`, `spigot.yml`, `server.properties`, `config\paper-global.yml`, `paper-world-defaults` (ikisinden biri), `start.bat`.
3. DEGISTIR nedeniyle atlanan dosyalar (varsa) ve `durdur.txt` (betik oluşturduysa).
4. Sunucuyu whitelist açık başlatma, açılış logunun denetimi (§7 adım 1–5). Kurulumdan önce `lp export` alınmadıysa şimdi alınmalı.
5. PlaceholderAPI genişletmeleri (§1).
6. LuckPerms (§4): ÖNCE `kurulum/luckperms_komutlari.txt` (çağ grupları), `lp sync`, sonra `duzeltmeler/luckperms_portal_izinleri.txt` (`multiverse.access.*`),
   EN SON Multiverse `enforce-access` + `/mv reload`. **`bulkupdate` yasaktır.**
7. Dünya ayarları (§5).
8. **Mevcut oyuncuların geçişi (§8, `docs/GECIS.md`) kapsam dışıdır.** Betik oyuncu verisine hiç dokunmaz.
9. Yeniden yükleme sırası (§6). ExcellentEconomy'nin yeni `parca` birimi ve UltimateClaims için **tam yeniden başlatma** gerekir.
10. Duman testi (§7, 60 adım) ve en sonda `whitelist off`.

## 7 · Görev Zamanlayıcı (bu akşam 18:00, tek seferlik)

Önce elle **kuru çalıştırma** yapın (§2) ve sonucun temiz olduğunu görün. Sonra, sunucuyu çalıştıran kullanıcıyla **normal (yönetici olmayan)** bir komut isteminde
aşağıdaki komutu çalıştırın (`C:\mc` yerine klonunuzun yolunu yazın):
```
schtasks /Create /TN "HardSurvival-Kurulum" /TR "\"C:\mc\araclar\kurulum.bat\" -Uygula -SunucuyuDurdur" /SC ONCE /ST 18:00 /RL LIMITED /IT /F
```
- `/SC ONCE /ST 18:00`: tarih verilmediği için bugün 18:00'de bir kez çalışır. Saat geçmişse schtasks uyarır ve görev çalışmaz.
- `/RL LIMITED`: en yüksek ayrıcalık **gerekmez** ve istenmez. Betik yalnızca sunucu klasörüne yazar.
  Sunucu "Yönetici olarak" çalışıyorsa §3'teki not geçerlidir; en basiti sunucuyu önceden elle durdurmaktır.
- `/IT`: görev yalnızca siz oturum açıkken, masaüstünüzde görünür bir pencerede çalışır (Ctrl+C göndermek için gerekir). Oturum kapalıysa görev çalışmaz.
  `/RU` verilmediği için görev mevcut kullanıcı adına oluşturulur.
- Pencere iş bitince 120 saniye açık kalır, sonra kapanır. Sonuç günlükte kalır.
- Denetim: `schtasks /Query /TN "HardSurvival-Kurulum" /V /FO LIST` (Last Result = çıkış kodu) · Silme: `schtasks /Delete /TN "HardSurvival-Kurulum" /F`.
- Sunucuyu 18:00'den önce elle durduracaksanız `-SunucuyuDurdur` argümanını kaldırabilirsiniz. O zaman sunucu açık kalmışsa betik dokunmadan durur (çıkış 2).

## 8 · Yapmadıkları ve bilinen sınırlar

- Hiçbir **ağ** erişimi yoktur: `papi ecloud`, indirme ya da RCON kullanılmaz.
- Hiçbir şey **silinmez**. Değiştirilen dosyalar yedekten geri dönebilir. Geri almada betiğin oluşturduğu dosyalar silinmez, kenara taşınır.
  Silinen tek dosyalar betiğin `%TEMP%` altına yazdığı kendi geçici Python dosyalarıdır.
- **Korunan yollar:** `Votifier\rsa`, `userdata`, `playerdata`, dünya klasörleri (`level.dat` içeren her kök klasör), `*.db`, `*.sqlite`, `*.mv.db`, `*.dat`, `*.mca`.
  Bunlara hiçbir zaman yazılmaz. Tabloda böyle bir hedef çıkarsa betik başlamadan durur. Yedek bunları yalnızca **okur** (tam `plugins\` yedeği).
- Sunucu **başlatılmaz**, whitelist açılmaz, LuckPerms ve PlaceholderAPI komutları çalıştırılmaz, YAMA'lar birleştirilmez.
  00_KURULUM §3'teki isteğe bağlı "üreticiyi canlı config'lerle yeniden çalıştırma" adımı da yapılmaz.
- Betik, makinedeki **herhangi bir** Paper java sürecini "sunucu çalışıyor" sayar (aynı bilgisayarda ikinci bir sunucu varsa o da durdurma kapsamına girer).
- Anahtar yolu eşleştirmesi girintiye dayalı bir sezgiseldir. Liste öğeleri (`- key:`) ve aynı yolun tekrarı belirsiz sayılır, dosya atlanır.
  Bu tasarım gereği tutucudur: yanlış eşleştirme yerine elle birleştirmeyi seçer.
- Geri almadan sonra betiğin oluşturduğu **boş klasörler** (örn. `DeluxeMenus\gui_menus\hardsurvival`, `MythicMobs\randomspawns`) yerinde kalır. Zararsızdırlar.
- Klasör bağlantıları (junction/symlink) yedeklenmez (robocopy `/XJ`); bulunduğunda günlüğe uyarı yazılır.
  260 karakteri aşan yollarda Windows PowerShell 5.1 hata verebilir. Bu hata kopyalamadan önce olur, betik durur (çıkış 2).
- Her `-Uygula` çalıştırması yeni bir tam yedek alır. Eski `hs-oncesi-*` klasörlerini disk dolmadan önce elle temizleyin.
- `HS_TEST` ortam değişkeni yalnızca testler içindir: `YEDEK_BOZ` yedek doğrulamasını bilerek başarısız sayar, `DEGISTIR_ON_DENETIM_YOK` DEGISTIR ön denetimini kapatır.
  Gerçek çalıştırmada bu değişkeni tanımlamayın.

## 9 · Test durumu

Linux'ta PowerShell 7.4.6 (`dotnet tool install PowerShell`) ile, `scratchpad` içindeki sentetik bir sunucuda denendi.
Sentetik sunucu bu deponun `sunucu/` kopyasıdır; her `DEGISTIR` yerine dosyaya özgü sahte bir "canlı şifre" konuldu.
Ayrıca sahte FAWE ve Paper jar'ları, `world/level.dat`, `playerdata`, `Votifier/rsa`, `data.db` ve `userdata` eklendi. Paket olarak deponun kendisi kullanıldı.

**Denendi ve geçti:**
- **Kuru çalıştırma:** sunucu ağacının SHA-256 dökümü önce ve sonra aynı, yedek klasörü oluşmadı.
- **`-Uygula`:**
  - 72 tablo satırı ayrıştırıldı; 556 dosya planlandı (518 üzerine yaz, 38 yeni), 2 konsol dosyası atlandı.
  - 1663 dosyalık yedek doğrulandı.
  - 556 dosya yazıldı ve SHA-256 ya da satır karşılaştırmasıyla doğrulandı. 549 YAML dosyası PyYAML ile hatasız.
  - Canlı şifrelerin hepsi korundu; yedek dışında hiçbir dosyada `DEGISTIR` yok.
  - Kök dosyalar (`server.properties`, `bukkit.yml`, `spigot.yml`, `config\*.yml`) değişmedi. `start.bat` yalnızca `.YENI` olarak yazıldı.
  - Korunan dosyalara dokunulmadı.
  - DEGISTIR satırları dışında her kopya paketle bayt bayt aynı (541 dosya bağımsız Python karşılaştırmasıyla).
- **İkinci `-Uygula`:** 556 dosyanın hepsi "aynı", hiçbir dosya yazılmadı.
- **Geri alma (`-GeriAl`, kuru ve `-Uygula`):** ağaç kurulum öncesiyle bayt bayt aynı. Oluşturulan 38 dosya kenar klasörüne taşındı.
- **DEGISTIR eşleşmesi yok** (canlıda anahtar yok) ve **belirsiz** (canlıda aynı yol iki kez): iki dosya da atlandı, canlı dosyalar değişmedi,
  "ELLE BİRLEŞTİR" listesine yazıldı, kurulumun geri kalanı sürdü.
- **CRLF + BOM'lu kaynak:** BOM ve 7389 CRLF satır sonu korundu, yalnızca şifre satırı değişti.
- **Güvenlik ağı** (`HS_TEST=DEGISTIR_ON_DENETIM_YOK`): `DEGISTIR` canlıya yazıldı, son doğrulama yakaladı, dosya yedekten geri geldi,
  tüm kurulum geri alındı (çıkış 1, ağaç aynı).
- **Kopyalamanın ortasında gerçek hata** (hedef klasör yolunda bir dosya var): 41 yazılmış dosya otomatik geri alındı (çıkış 1, ağaç aynı).
- **Yedek hatası:**
  - Gerçek koşul: 3 MB'lık tmpfs `_duzenleme-yedekleri` olarak bağlandı, kopyalama "No space left on device" ile düştü.
  - Test kancası: `HS_TEST=YEDEK_BOZ`.
  - İkisinde de kopyalamaya geçilmedi, çıkış 2, sunucu dosyaları değişmedi.
- **Ön koşullar:**
  - Hepsinde çıkış 2 ve hiçbir değişiklik yok: sunucu yolu yok, paket yolu yanlış, FAWE yok, ayrı WorldEdit jar'ı var, `server.properties` yok, disk yetersiz.
  - Tabloyla paket tutarsızken (silinmiş `hs_odun.yml`) betik `adet '6' ama pakette 5` hatasıyla durdu.
- **Paper süreci** (adı `java`, komut satırında `-jar paper.jar` olan sahte süreç):
  - `-SunucuyuDurdur` yokken betik durdu.
  - Kuru çalıştırmada süreç durdurulmadı.
  - `-Uygula -SunucuyuDurdur` ile süreç SIGINT ile kapandı ve kurulum sürdü.
  - SIGINT'i yok sayan süreçte 8 saniye sonra hata verildi ve süreç **öldürülmedi**.
  - `durdur.txt` destekli bir `start.bat` için `durdur.txt` oluşturuldu, manifeste yazıldı ve geri almada kenara alındı.
- **Python yok:** YAML denetimi atlandı, günlüğe ve rapora yazıldı, kurulum sürdü.
- **PS7'ye özgü sözdizimi:** PowerShell AST taramasında üçlü işleç, `??`, `?.`, `&&`, `||` bulunmadı. Kullanılan cmdlet'lerin hepsi 5.1'de de var. Dosya UTF-8 BOM'lu, CRLF.
- `araclar/kurulum_tablo_denetimi.py`: bulgu 0 (depo dosyaları değiştirilmedi).

**Denenmedi** (bu ortamda Windows yok):
- **Windows PowerShell 5.1 ile gerçek çalıştırma.** 5.1 uyumluluğu yalnızca statik olarak gözden geçirildi (sözdizimi, `.Count` ve StrictMode kullanımı, .NET Framework API'leri).
  PSScriptAnalyzer kurulamadı.
- **`kurulum.bat` ve `geri_al.bat`** (cmd yok): yalnızca okunarak gözden geçirildi. ASCII ve CRLF oldukları denetlendi.
- **Windows'ta Ctrl+C gönderimi** (`AttachConsole`/`GenerateConsoleCtrlEvent` alt süreci) ve `CloseMainWindow` yedeği.
  Paper'ın Ctrl+C ile kaydedip kapanması bilinen Minecraft davranışıdır, ama burada gerçek Paper ile denenmedi.
  Linux'ta bunun yerine `kill -s INT` yolu denendi.
- **Windows'a özgü yollar:** `Get-CimInstance Win32_Process` ile süreç tanıma, jar kilidi denetimi, robocopy ile yedek (Linux'ta dosya dosya kopyalama yolu denendi),
  `py -3` başlatıcısı (Linux'ta `python3` ile denendi), 260 karakteri aşan yollar, Türkçe konsol kod sayfasında ekran çıktısı.
- **`schtasks` komutu** ve Görev Zamanlayıcı'dan `/IT` ile çalıştırma.
- **Gerçek sunucu dosyaları:** test, deponun temizlenmiş kopyasıyla yapıldı; canlı sunucunuzdaki şifre satırlarının girinti ve anahtar yapısı farklıysa
  ilgili dosya atlanır ve "ELLE BİRLEŞTİR" listesine düşer.
