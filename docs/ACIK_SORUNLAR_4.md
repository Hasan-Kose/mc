# Açık sorunlar 4: J7, bilgi menüsü girdileri, Jobs small caps `ğ`, ExcellentCrates `messages_tr.yml`

Tarih: 2026-11-26. Canlı config'lere (`sunucu/plugins/<Eklenti>/`) dokunulmadı. Ekonomi değişikliği yalnızca
`kaynak/deger_kayit.yml`, `kaynak/generator.py` ve `kaynak/tr_isimler.py` üzerinden yapıldı; üretici yeniden çalıştırıldı.
Kanıt: jar bayt kodu (`javap`, `scratchpad/jars/`: Jobs 5.2.6.6, CMILib 1.6.0.1, nightcore 2.16.6, ExcellentCrates 6.6.1),
ViaVersion 5.12.2 varlık listesi (`identifiers-26.2.nbt`). Oyun içi test yapılmadı.

## Özet tablo

| Madde | Ne yapıldı | Sonuç |
|---|---|---|
| J7 | `deger_kayit.yml → yaratik_emek` içine 5 yaratık eklendi; Hunter `Kill` bölümüne emek çapası formülüyle (`meslek_degeri`) yazılır | `creaking`, `parched`, `camel_husk`, `zombie_nautilus`, `sulfur_cube` (`breeze`, `bogged` zaten vardı) |
| Bilgi menüleri | Tasarımla eklenen 39 girdi + J7'nin 5'i = 44 satır, üreticiden menülere eklendi | 5 menü değişti (hunter, miner, digger, farmer, lumberjack); öğe anahtarları ve yuvalar yeniden sıralandı |
| Jobs small caps `ğ` | Sözcük düz harfe çevrildi (önceki turun kuralı) | 4 sözcük, 6 yer (aşağıda) |
| ExcellentCrates `messages_tr.yml` | Mekanik düzeltmeler: 183 nokta/iki nokta + 1 emoji | `metin_denetimi` hatası 578 → 395; kalan 395 mekanik ve güvenli değil (aşağıda) |

## J7: 26.x yaratıkları

**Varlık listesi.** ViaVersion 5.12.2 `identifiers-26.2.nbt` (158 varlık). 1.21.9 listesine göre 26.1'de eklenenler:
`camel_husk`, `nautilus`, `parched`, `zombie_nautilus`; 26.2'de eklenen: `sulfur_cube`. `breeze`, `bogged`, `creaking`
daha eskiden var. `nautilus` (düşman değil) eklenmedi.

**Jobs adı tanıyor mu.** Jobs `ConfigManager`, `Kill` anahtarını `CMIEntityType.getByName` ile çözer (küçük harf, `_`
atılır) ve Jobs ölüm anında ada `CMIEntityType.toString()` ile bakar (`Util.getRealType`). CMILib 1.6.0.1
`CMIEntityType` sabitleri: `CREAKING`, `CAMEL_HUSK`, `PARCHED`, `ZOMBIE_NAUTILUS`, `SULFUR_CUBE` beşi de var
(`getType()` çalışma zamanında Paper `EntityType` ile eşleşir, 26.2'de hepsi mevcut). Canlı `Jobs/TranslatableWords/Words_tr.yml`
(Jobs'un çalışma zamanında yazdığı) da beşini listeler. Tanınmayan ad olsaydı Jobs girdiyi atlardı.

**Değerler** (`meslek_degeri(T)`, gelir payı %40, doygun seviye çarpanı; ⛃ / puan / XP, 1. seviye):

| Yaratık | T (sn) | Dayanak | Gelir | Puan | XP |
|---|---|---|---|---|---|
| creaking | 30 | witch / vindicator / zoglin düzeyi | 5,56 | 1,39 | 90,94 |
| parched | 13 | stray / bogged ile aynı (çöl iskeleti türevi) | 2,41 | 0,60 | 39,41 |
| camel_husk | 20 | zombi 12 × ~1,6 (deve türevi) | 3,70 | 0,93 | 60,63 |
| zombie_nautilus | 16 | drowned 12 + su altı payı | 2,96 | 0,74 | 48,50 |
| sulfur_cube | 8 | magma_cube ile aynı | 1,48 | 0,37 | 24,25 |

**Doğrulanamayanlar (oyun testi):** T değerleri analojidir; yaratıkların can ve davranışı jar'dan okunamaz (`camel_husk`
canı yaklaşık 32 varsayıldı). `sulfur_cube`un düşman mı yoksa pasif mi olduğu bilinmiyor; pasifse emek değeri hayvanlarla
(inek 8) uyumlu. `creaking` kalbe bağlıyken hasar almayabilir; ölümün oyuncuya yazılıp Jobs ödemesini tetiklemesi oyunda
denenmeli. Doğal doğum yerleri ve otomatik çiftlik olasılığı ölçülmedi (S63'teki gibi `jobs.nearspawner` izni
spawner kaynaklı ödemeyi zaten kısar).

Değişen çıktılar: `plugins/Jobs/jobs/hunter.yml` (+5 girdi), `veri/meslek_eylemleri.csv` (+5 satır).

## Bilgi menülerine 39 girdi

Önceki turda "tasarımla eklenen 39 girdi menüde gösterilmez" diye belgelenmişti (40 A+ girdisinden `nether_wart-3`, canlıdaki
`nether_wart` satırının yerine geçtiği ve menüde yeni değerle zaten göründüğü için sayılmaz). J7'nin 5 yaratığıyla 44 satır:

| Menü | Eklenen satır | Öğe sayısı |
|---|---|---|
| hunter | 27 (16 Kill, 5 J7, 6 elit) | 3 → 6 |
| miner | 4 (tuff, nether altın, kadim enkaz, ametist kümesi) | 6 → 7 |
| digger | 6 (çamur, miselyum, podzol, kar bloğu, ruh kumu, ruh toprağı) | 1 → 2 |
| farmer | 2 (bambu, tatlı orman meyvesi çalısı-3) | 9 → 10 |
| lumberjack | 5 (mangrov, kiraz, soluk meşe, kızıl gövde, çarpık gövde) | 2 → 3 |

**Yöntem (`generator.menu_yeni_girdileri_ekle`).** `meslek_turet` A+ girdilerini `MESLEK_YENI`e yazar. Menü öğesi
`MENU_ESLEME` ile (başlık + malzeme) bulunur, o türün son sayfası 10 satıra tamamlanır, taşan satırlar aynı biçimde yeni
öğeye gider (kopyası: malzeme, bayraklar, başlık, üç giriş satırı). Yeni satır, canlı satırlarla aynı kalıptadır
(`%math_2_B*(1+0.6*L/(L+40))*(1-0.1*(n-1))%`); mevcut satırlar bu kalıba uymuyorsa üretim durur. Görünen ad
`kaynak/tr_isimler.py → MENU_AD` (eksik ad üretimi durdurur); elitler `ELIT_GORUNUM` adı + "(elit)". Ardından `infoN`
anahtarları ve yuvalar 10–16, 19–25, 28–34 ızgarasında baştan numaralanır (21 yuvadan fazlası üretimi durdurur; en çok
10 öğe kullanıldı). Değişmeyen 7 menünün çıktısı birebir aynı kaldı.

**Adlandırma:** MC resmî Türkçe dil dosyasıyla karşılaştırılmadı. Canlı menüdeki biçim izlendi (cümle başı büyük); canlıda
Guardian "Gardiyan" olduğundan Vindicator "Savunucu", Warden "Warden" yazıldı. `Gıcırdayan`, `Kavrulmuş`, `Deve kurusu`,
`Kükürt küpü` benim seçimimdir, oyunda gözden geçirilmeli.

**Not:** lumberjack'te yeni sayfada tek satır var (kızıl gövde 10. satıra, çarpık gövde taştı). `metin_denetimi.py`
canlıya göre "yeni" 25 uyarı sayar; 15'i yalnızca `infoN` numaraları kaydığı için (anahtar konumuyla karşılaştırır) eski
uyarıların yeri değişmesidir. Anahtardan bağımsız sayımla 10 yeni uyarı, 0 hata: 7 `#8F96AB` öğe adı rengi (canlıdaki
renk kopyalandı, palet dışı) ve 3 uzun satır pikseli (305 / 323 / 340 px, `%math%` yer tutucu 30 px sayılıyor).

## Jobs `messages_tr.yml`: small caps `ğ`

Small caps alfabesinde `ğ` yoktur; sözcük düz harfe çevrildi (`duzeltmeler/Jobs/locale/messages_tr.yml`, CRLF korundu):

| Önce | Sonra | Yer |
|---|---|---|
| `ᴍᴇsʟᴇğɪɴᴇ` | `mesleğine` | `command.join.success` (satır 355) |
| `ᴍᴇsʟᴇğɪɴᴅᴇɴ` | `mesleğinden` | `command.leave.success` (361) |
| `ᴍᴇsʟᴇğɪɴᴅᴇ` | `mesleğinde` | `message.levelup.nobroadcast` (781) |
| `çᴜʙᴜğᴜ` | `çubuğu` | `command.toggle.output.{Rapid,Batched,Off}` (625–627) |

Görev metninde üç sözcük deniyordu; taramada dördüncü (`çubuğu`, 3 yerde) de çıktı, onu da çevirdim. Anahtar kümesi ve yer
tutucular canlıyla aynı; `kontrol.py --tum`: 134 → 128 hata (kalanı `sen`/nokta türü, bu dosyada zaten vardı).

## ExcellentCrates `messages_tr.yml`

**Önemli bulgu: dosya etkin değil.** nightcore 2.16.6 `LangRegistry.updateLegacy`: `messages_<kod>.yml` eski biçimi,
yalnızca `lang_<kod>.yml` yoksa `lang_<kod>.yml`e dönüştürülür; dosya varsa hemen çıkılır. Canlıda `lang_tr.yml` var
(`engine.yml` `Language: tr`), bu yüzden `messages_tr.yml` oyunda okunmaz. Düzeltme yine de yapıldı (istendi, riski yok);
kurulum tablosuna "okunmaz" notuyla eklendi. Yöneticiye görünen metin `lang_tr.yml`dedir (önceki turda 224 → 34).

**Yapılanlar** (`duzeltmeler/ExcellentCrates/lang/messages_tr.yml`, yeni kopya; değişen 184 satır, hepsi tek karakter
ekleme ya da emoji çıkarma):

| Kural | Adet | Örnek |
|---|---|---|
| Tıklama ipucu: nokta `</u>` öncesine | 56 | `→ <u>Düzenlemek için tıklayın.</u>` |
| Tuş ipucu satırı sonuna nokta | 67 | `Gezinmek için &fSol-Tık.`, `... &7(Geri Alınamaz).` |
| Cümle sonu (sonraki satır boş ya da yok) | 41 | `(Gezinmek için Sol-Tık).`, `Sol-Tık: Aç/Kapat.` |
| Madde satırı (`✔ ● ▪ →`), yer tutucusuz | 17 | `✔ Özel Eşyalar.` |
| `Adım #N` başlığına iki nokta (cümle sayılmaz) | 2 | `Adım #1:` |
| Yasak emoji | 1 | `Costs.Key.Name`: `[🔑] Anahtar` → `Anahtar` (sözlükte anahtar simgesi yok; BMP dışı) |

Nokta, satırın kendi renginde ve kapanış etiketlerinin içine konur (önceki turla aynı). Bozuk renk kodu ve yasak small caps
bulgusu bu dosyada yoktu (578 hatanın 577'si nokta, 1'i emoji). Anahtar kümesi (2154) ve yer tutucular aynı (betikle).

**Kalan 395 hata, neden bırakıldı:**
- 198 satır cümlenin ortasında bölünmüş parça (`Oyuncu kasayı açamadığında` / `kasa bloğundan geriye itilip` ...). Nokta anlamı
  bozar; çözüm cümleyi satırlar arası yeniden kurmaktır (önceki turda `lang_tr.yml` için yapıldı), mekanik değil.
- 198 satır `%yer_tutucu%` ile ya da `%` ile biter (`Etkin: %crate_..._enabled%`, `Şans: %reward_chance%%`). Değer kimlik,
  yetki düğümü ya da çok satırlı liste olabilir; sonuna nokta değeri okunur kılmaz. Önceki turda "tek yer tutucu" satırları
  da bırakılmıştı.
- Kalan: tek öğe `- HolographicDisplays`, `(SAND)`, `(255,0,0)` gibi örnek/biçim satırları, `[prefix="false"]` direktifleri,
  `&m` ayırıcı başlığı (nokta konmadı, doğru).

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üretici iki kez | `plugins/`, `veri/`, `kurulum/` sha256 ve günlük birebir aynı (516 dosya) |
| Önceki çıktıyla fark | Yalnızca hedeflenenler: `Jobs/jobs/hunter.yml`, `veri/meslek_eylemleri.csv`, 5 bilgi menüsü; diğer 511 dosya aynı |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` (ve `duzeltmeler`) | 0 bulgu |
| `python3 araclar/kurulum_tablo_denetimi.py` | 0 bulgu (553 dosya; geri alma bloğu betikten) |
| `python3 araclar/jobs_meslek_karsilastir.py` | 0 bulgu (tasarımdan eklenen eylem girdisi 40 → 44) |
| `python3 araclar/metin_denetimi.py` | yazar 0 hata 0 uyarı; canlıdan türetilenlerde yeni 0 hata (25 uyarı, yukarıdaki nota bakın) |
| `kontrol.py --tum` | Jobs `messages_tr`: 134 → 128 hata; Crates `messages_tr`: 622 → 442 hata |
| Oyun içi test | Yapılmadı |

## Kalan (kullanıcı kararı ya da oyun testi gerektirmeyenler)

1. `lang_tr.yml` (etkin Crates dili) kalan 34 hata ve `messages_tr.yml`deki 198 bölünmüş cümle: cümleleri satırlar arası
   yeniden kurmak (metin işi, karar gerekmez; `messages_tr.yml` etkin olmadığından düşük öncelik).
2. Hunter'da hâlâ ödemesiz düşman yaratıklar (J7 kapsamı dışı, eski sürümlerden): `zombified_piglin`, `piglin`,
   `zombie_villager`, `endermite`, `vex`, `illusioner`. `yaratik_emek`e eklenip menüye otomatik düşer (kararı gerektirmez,
   yalnız emek değeri seçilir).
3. Canlı `Jobs/TranslatableWords/Words_tr.yml` adları noktasız `ı` ile bozuk (`Cave Spıder`, `Chıcken`); Jobs bunu
   üretir, oyuncuya yalnızca Jobs kendi GUI'sinde görünür (bu sunucuda DeluxeMenus menüleri kullanılıyor). Bilgi.
4. Oyun testi bekleyenler: J7 emek değerleri ve yaratık davranışı, menü adları, lumberjack tek satırlı sayfa.
