# UltimateClaims 3.9.0 — Proje Dökümü

> **Sunucu:** GRAINLORD / Hard Survival
> **Eklenti:** UltimateClaims 3.9.0 (Craftaro / Songoda çekirdeği gömülü)
> **Hazırlanma:** 13.10.2026
> **Kaynak:** `plugins/UltimateClaims/` klasöründeki tüm dosyalar ve `UltimateClaims-3.9.0.jar` içindeki derlenmiş kod. Davranışlar kodun kendisinden doğrulanmıştır. "Oyunda doğrulanmalı" işaretli maddeler yalnızca koddan çıkarılmıştır.
> **Not:** Bölüm 1–14 eklentinin fabrika durumunu anlatır. 13.10.2026'da uygulanan survival düzenlemesi Bölüm 15'tedir.

## İçindekiler

1. Genel Bakış
2. Kritik Bulgular
3. Çalışma Mantığı
4. config.yml — Tüm Ayarlar
5. items.yml — Yakıt ve Tarif
6. database.yml ve Veri Dosyaları
7. Komutlar
8. İzinler
9. PlaceholderAPI Değişkenleri
10. Dil Sistemi
11. Dil Anahtarları (162 anahtarın tamamı)
12. Menüler (GUI)
13. Survival Ayarları İçin Karar Listesi
14. Sonraki Aşamada Uygulanacak Çalışma Kuralları
15. Uygulanan Survival Düzenlemesi (13.10.2026)

---

## 1. Genel Bakış

| Bilgi | Değer |
|---|---|
| Eklenti | UltimateClaims 3.9.0 (yazar: Craftaro) |
| Ana sınıf | `com.songoda.ultimateclaims.UltimateClaims` |
| Derleme | Spigot 1.20.4 API, `api-version: 1.13` |
| Ana komut | `/c` (diğer adlar: `/ucl`, `/claims`, `/claim`, `/ultimateclaims`) |
| Kullanılan yüklü eklentiler | Vault (ekonomi), DecentHolograms (hologram), PlaceholderAPI, Essentials (uçuş uyumu) |
| Yüklü olmayan isteğe bağlı eklentiler | dynmap, WorldGuard, ItemsAdder, Oraxen, Slimefun, ItemBridge, PlayerPoints, CMI |
| Veri depolama | H2 (yerel dosya: `ultimateclaims.mv.db`) |
| Etkin dil | `en_US` (Türkçe dil dosyası yok) |
| Kurulum durumu | Veri klasörü 13.10.2026 19:58'de oluşturulmuş; tüm dosyalar fabrika ayarında |
| Sunucu dünyaları | `world`, `world_nether`, `world_the_end` |

**Temel mantık:** Oyuncu bulunduğu chunk'ı sahiplenir. Bölgeyi ayakta tutmak için bir sandığı **güç hücresine** (power cell) dönüştürür ve hücreyi eşya veya parayla besler. Yakıt biterse kısa bir bekleme süresinin ardından bölge kendiliğinden silinir.

### 1.1 Dosya Envanteri

| Dosya | Boyut | Görevi | Eklenti Okuyor mu? | Durum |
|---|---|---|---|---|
| `config.yml` | 6.628 B | Ana ayarlar | (✔) | Fabrika ayarı; eklenti koddan üretir |
| `items.yml` | 1.036 B | Yakıt eşyaları ve güç hücresi tarifi | (✔) | Fabrika ayarı; eklenti koddan üretir |
| `database.yml` | 484 B | Veritabanı bağlantısı | (✔) | .jar içindeki dosyayla birebir aynı |
| `locales/en_US.lang` | 8.788 B | İngilizce metinler | (✔) | .jar içindeki dosyayla birebir aynı |
| `ultimateclaims.mv.db` | 20.480 B | H2 veritabanı (bölgeler, üyeler, ayarlar) | (✔) | Elle düzenlenmez |
| `ultimateclaims.trace.db` | 200 B | H2 hata günlüğü | (✖) | İlk açılışta tek kayıt; normal |
| `gui/` klasörü | — | Menü özelleştirme dosyaları | (✔) | Henüz yok; bir menü ilk açıldığında oluşur |
| `UltimateClaims-3.9.0.jar` | 3.361.089 B | Eklentinin kendisi (`plugins/` kökünde) | — | Yalnızca `en_US.lang` ve `database.yml` şablonlarını içerir |

**Eski veya etkisiz içerik:**

- `config.yml` → `Main.PowerCell Recipe` ve `Main.PowerCell Item Values`: Eski sürümden kalan anahtarlar. Yalnızca `items.yml` hiç yoksa bir kez taşıma için okunur; boş kalmalıdır. Yanlarındaki `&id001` / `*id001` işaretleri kayıt sırasında oluşan YAML takma adıdır, zararsızdır.
- `config.yml` → `Dynmap` bölümü: dynmap yüklü olmadığından tamamen etkisizdir.
- `en_US.lang` içinde kodun hiç okumadığı 5 anahtar vardır (bkz. Bölüm 11).
- `plugin.yml` içindeki `ultimateclaims.bypass` izni kodda hiçbir yerde kontrol edilmez.
- `ultimateclaims.trace.db` içindeki `ultimateclaims_migrations not found` kaydı ilk açılışta tablo kontrolünden doğar; hata değildir.

---

## 2. Kritik Bulgular

| # | Önem | Bulgu | Bölüm |
|---|---|---|---|
| 1 | Kritik | Türkçe dil dosyası yok; oyuncunun gördüğü tüm metinler İngilizce. | 10 |
| 2 | Kritik | Tüm izinler `plugin.yml`'de yalnızca OP'ye açık. LuckPerms ile verilmedikçe oyuncular `/c claim` dahil hiçbir komutu kullanamaz. Mevcut LuckPerms durumu okunamadı (veritabanı sunucu açıkken kilitli). | 8 |
| 3 | Kritik | Hücre menüsünü açabilen herkes hücredeki parayı çekebilir. Üyeler sahibin yatırdığı parayı ve yakıt eşyalarını alabilir; `ultimateclaims.powercell.view` verilen bir yabancı da parayı çekebilir. | 3.4, 8 |
| 4 | Kritik | Türkçe sistem dili hatası: ziyaretçi yetkileri veritabanında `vısıtor` adıyla aranıyor. Sahip menüden ziyaretçi yetkilerini değiştirse de yeniden başlatmada eski hâline döner. Yalnızca Java'nın varsayılan dili Türkçeyse geçerlidir. | 3.6 |
| 5 | Önemli | Yakıt tüketimi 7/24 sürer: mevcut değerlerle bir bölge günde **12 elmas** veya **48 demir** ister; parayla chunk başına günde **144.000** harcar. | 3.2 |
| 6 | Önemli | Eşya yakıtı bölge büyüklüğüne göre ölçeklenmez, para ölçeklenir. Menü ise eşya süresini chunk sayısına bölerek gösterir; çok chunk'lı bölgelerde gösterilen süre gerçeğinden kısadır. | 3.2 |
| 7 | Önemli | Hücredeki her eşya yığınının son adedi boşa gider (oyunda doğrulanmalı). | 3.2 |
| 8 | Önemli | Bazı etkileşimler hiç korunmuyor: tasmayla hayvan kaçırma, koyun kırkma, hayvan besleme ve çiftleştirme, eşya çerçevesine eşya koyma, ok veya rüzgâr topuyla düğme ve kapı tetikleme. | 3.5 |
| 9 | Önemli | `/c home` bekleme süresi olmadan anında ışınlar; savaştan kaçmak için kullanılabilir (CombatLogX engellemiyorsa). | 7 |
| 10 | Önemli | TNT ayarı kapalı bölgelerde creeper dahil hiçbir patlama canlılara hasar vermez. | 3.5 |
| 11 | Önemli | Hostile Mob Spawn kapalıysa spawner'lar da çalışmaz; buna karşın phantom, slime, magma küpü, ghast, shulker ve hoglin engellenmez. | 3.5 |
| 12 | Önemli | Fire Spread kapalıysa bölge içinde çakmakla ateş ve nether portalı yakılamaz; bu sahip için de geçerlidir (oyunda doğrulanmalı). | 3.5 |
| 13 | Önemli | `/c dissolve` onay istemeden bölgeyi anında siler. | 7 |
| 14 | Bilgi | `/c addmember` davetsiz ve onaysız üye ekler, üye sınırını kontrol etmez; yalnızca yönetime verilmelidir. | 7 |
| 15 | Bilgi | `Max Regions`, `Chunks Must Touch: true` iken etkisizdir. | 4.1 |
| 16 | Bilgi | `Disabled Worlds` listesinde yalnızca yer tutucu `disabled_world` var. | 4.1 |
| 17 | Bilgi | Bazı metinler koda gömülü İngilizcedir; dil dosyasından değiştirilemez (yardım listesi, süre birimleri vb.). | 10.4 |
| 18 | Bilgi | Menülerde ve hologramlarda HEX/gradyan renkler 16 temel renge düşürülür. | 10.2 |

---

## 3. Çalışma Mantığı

### 3.1 Bölge Yaşam Döngüsü

1. **Sahiplenme:** `/c claim` ile durulan chunk alınır. Oyuncunun bölgesi yoksa yeni bölge oluşur ve `Starting Power` kadar (10 dk) güç verilir.
2. **Güç hücresi kurulumu:** Sahip, bölge içindeki **tek** bir sandığın orta 3×3 alanına tarifi dizer ve sandığı kapatır. Sandık güç hücresine dönüşür; sandıktaki **tüm** eşyalar (tarif dahil) yakıt olarak hücreye aktarılır.
3. **Genişleme:** Güç hücresi kurulmadan ikinci chunk alınamaz (`command.claim.nocell`).
4. **Hücresiz bölge:** Güç hücresi kurulmazsa bölge yaklaşık 11–12 dakika sonra silinir.
5. **Yakıtla yaşam:** Hücre kurulduktan sonra bölge yakıt tükettikçe ayakta kalır; güç biterse bekleme süresi başlar (Bölüm 3.3).
6. **Silinme:** Hücredeki eşyalar sandığın bulunduğu yere düşer, hücredeki para sahibine iade edilir.

Her oyuncunun sahip olarak tek bir bölgesi olabilir; başka bölgelere üye olarak katılabilir.

### 3.2 Güç ve Yakıt Hesabı

- Güç görevi her **60 saniyede** (1200 tick) bir, sunucudaki **tüm** bölgeler için çalışır. Sahibin çevrim içi olması gerekmez.
- Her çalışmada güç 1 azalır (1 güç = 1 dakika).
- Güç 0'a indiğinde sırasıyla: önce hücredeki ilk eşya yığınından 1 adet tüketilir ve `value` kadar dakika eklenir; eşya yoksa hücredeki paradan 1 dakikalık bedel düşülür.

| Yakıt Türü | Değer | Bölge Büyüklüğüne Bağlı mı? |
|---|---|---|
| Elmas | 1 adet = 120 dk | Hayır |
| Demir külçe | 1 adet = 30 dk | Hayır |
| Para | 1 dk = 100 × chunk sayısı | Evet (`Cost Equation: DEFAULT`) |

**Günlük ve haftalık ihtiyaç** (1 gün = 1.440 dk):

| Bölge | Elmasla | Demirle | Parayla |
|---|---|---|---|
| 1 chunk | 12/gün (84/hafta) | 48/gün (336/hafta) | 144.000/gün |
| 5 chunk | 12/gün (84/hafta) | 48/gün (336/hafta) | 720.000/gün |
| 10 chunk | 12/gün (84/hafta) | 48/gün (336/hafta) | 1.440.000/gün |

Hesap: 1.440 ÷ 120 = 12 elmas; 1.440 ÷ 30 = 48 demir; 100 × 1.440 = 144.000 (chunk başına).

**Menüde gösterilen süre ile gerçek süre farkı:** Hücre menüsündeki "Items stored" süresi, eşya değerlerinin toplamını chunk sayısına bölerek hesaplanır. Gerçek tüketim ise bölmez.
Örnek: 10 chunk'lık bölgede 10 elmas menüde `2h` görünür; gerçekte yaklaşık 18 saat yeter (yığın kaybıyla 9 × 120 = 1.080 dk).

**Yığın sonu kaybı (oyunda doğrulanmalı):** Kod bir eşya tükettikten sonra yığında 1 adet kaldıysa yığını tamamen siler. Bu nedenle 2 ve üzeri adetlik her yığın, adedinin 1 eksiği kadar yakıt verir; tek adetlik yığın tam değer verir. Hücre eşyaları otomatik birleştirdiği için pratikte her eşya türünde 1 adet boşa gider.

**Kurulum tarifinin yakıt değeri:** Tarif 5 demir ve 4 elmastan oluşur ve hücreye yakıt olarak girer.

| Hesap | Süre |
|---|---|
| Kâğıt üzerinde (4 × 120 + 5 × 30) | 630 dk (10 sa 30 dk) |
| Yığın kaybıyla (3 × 120 + 4 × 30) | 480 dk (8 sa) |

**Kapasite:** Hücrede 28 yakıt yuvası (4 satır × 7 sütun) vardır.

**Para yatırma ve çekme:** Hücre menüsündeki ayçiçeğine sol tıklanınca yatırma, sağ tıklanınca çekme istemi açılır; miktar sohbete yazılır ve yalnızca tam sayı kabul edilir.

### 3.3 Güç Bitince (Bekleme Süresi)

`Minimum PowerCell power: -30` ile, toplam güç 0'ın altına indikten sonra:

| Güç Değeri | Olay | Mesaj |
|---|---|---|
| −1 | Hücresi olmayan bölge hemen silinir; hücresi olanın üyelerine uyarı gider | `event.powercell.lowpower` |
| −20 (Minimum + 10) | Son uyarı | `event.powercell.superpower` |
| −30 (Minimum) | Bölge silinir | `general.claim.dissolve` |

Bu, güç bittikten sonra yaklaşık **31 dakikalık** bir kurtarma süresi demektir. Bu süre içinde her dakika yakıt tüketilmeye çalışılır; yakıt eklenirse bölge kurtulur ve eksiye düşen dakikalar yeni yakıttan düşülür.

### 3.4 Roller ve Yetki Modeli

| Rol | Nasıl Olunur | Not |
|---|---|---|
| Sahip | Bölgeyi kurar | Her şeye yetkili. Yasaklar, Ayarlar ve Üyeler düğmelerini yalnızca sahip görür |
| Üye | `/c invite` + `/c accept` (veya `/c addmember`) | Üye yetkileri geçerli. Hücreye yakıt koyup alabilir, para çekebilir |
| Ziyaretçi | Bölgeye giren herkes otomatik | Ziyaretçi yetkileri geçerli. Hücre menüsünü açamaz |
| Yasaklı | `/c ban` | Bölgeye giremez; içerideyse son konumuna veya `/c setspawn` noktasına atılır |

- **Rol yetkileri (7):** Break, Place, Interact, Mob Kill, Redstone, Doors, Trade. Üye ve ziyaretçi için ayrı ayrı açılıp kapatılır.
- **Bölge ayarları (7):** Hostile Mob Spawn, Fire Spread, Mob Griefing, Leaf Decay, PvP, TNT, Fly. Sahip, yalnızca ilgili `ultimateclaims.toggle.<ayar>` iznine sahipse menüde o düğmeyi görür.
- **Kilit:** `/c lock` ile kilitli bölgeye üye olmayan giremez.
- **Para çekme açığı:** Para çekme düğmesi, menüyü açabilen herkese çalışır (yetki kontrolü yok).

### 3.5 Koruma Kapsamı

| Olay | Kontrol Eden | Ayrıntı |
|---|---|---|
| Blok kırma | Break | Hücre sandığını yalnızca sahip (veya `admin.removeclaim`) kırabilir; kırılınca hücre dağılır |
| Blok koyma | Place | Hücre sandığının yanına sandık konamaz |
| Kova doldurma ve boşaltma | Place | — |
| Tarla ezme, kaplumbağa yumurtasına basma | Place | — |
| Basınç plakası, tetik teli | Redstone | — |
| Düğme, şalter ve diğer kızıltaş blokları | Redstone | — |
| Kapı, tuzak kapı, çit kapısı | Doors | Pale oak ve cilalı bakır türleri listede yok; bunlar Interact sayılır |
| Diğer blok sağ tıklamaları (sandık, fırın, örs, çalışma masası, yatak vb.) | Interact | — |
| Köylüyle ticaret | Trade | — |
| Binek hayvana veya tekneye binme, tasma kazığı, tasmalı hayvan | Interact | — |
| Zırh askısı düzenleme, eşya çerçevesi ve tablo kırma | Place | — |
| Canlıya vurma (hayvan ve canavar) | Mob Kill | Zırh askısı dahil |
| Canlı olmayan varlığa vurma (eşya çerçevesinden eşya alma, maden arabası, tekne, end kristali) | Break | — |
| Oyuncuya vurma (ok dahil) | PvP ayarı | — |
| Patlamanın canlılara hasarı | TNT ayarı | Kapalıysa creeper dahil hiçbir patlama hasar vermez |
| Creeper, ghast, ateş topu, wither patlaması (bloklar) | Mob Griefing | Hücre sandığı her zaman korunur |
| TNT, TNT'li maden arabası, end kristali patlaması (bloklar) | TNT ayarı | Hücre sandığı her zaman korunur |
| Diğer patlamalar, yatak ve respawn anchor patlaması (bloklar) | Her zaman engelli | — |
| TNT ateşleme ve end kristali oluşması | Hostile Mob Spawn | Ayar kapalıyken bunlar da engellenir |
| Canavar doğması | Hostile Mob Spawn | Yalnızca "Monster" sınıfı (zombi, iskelet, creeper, örümcek, enderman, cadı vb.). Spawner'dan doğanlar da engellenir |
| Eklenti veya komutla doğan canavar | `Allow Third Party Plugin and Command Spawn` | `true` iken izinlidir |
| Mobların blok değiştirmesi (enderman, kuşatıcı, kapı kıran zombi, çim yiyen koyun, çiftçi köylü) | Mob Griefing | Kapalıyken çiftçi köylüler de hasat yapamaz |
| Ateş yayılması, blok yanması, ateş yakma | Fire Spread | Kapalıyken çakmakla ateş yakmak da engellenir |
| Yaprak çürümesi | Leaf Decay | — |
| Bölge dışından sıvı akışı, piston itme ve çekme, fırlatıcı | Her zaman engelli | — |
| Kilitli veya yasaklı bölgeye yürüme, araçla girme, ışınlanma (ender incisi dahil) | Kilit / Yasak | — |
| Uçuş | Fly ayarı + `ultimateclaims.fly` | Üye olmayanların uçuşu bölgede kapatılır; bölgeden çıkınca uçuş kapanır |

**Korunmayan durumlar** (kodda bunlar için dinleyici yok):

- Tasmayla hayvan bağlayıp bölge dışına götürme (inek, koyun, tavuk gibi binilemeyen hayvanlar)
- Koyun kırkma, hayvan besleme ve çiftleştirme, boyama, isim etiketi takma
- Eşya çerçevesine eşya koyma ve çerçevedeki eşyayı döndürme
- Ok veya rüzgâr topuyla düğme, hedef bloğu, kapı ve tuzak kapı tetikleme
- Phantom, slime, magma küpü, ghast, shulker ve hoglin doğması
- Bölgeler arası mesafe: başka bir bölgenin hemen yanındaki chunk sahiplenilebilir

### 3.6 Türkçe Sistem Dili (İ/ı) Riskleri

Sunucu Türkçe sistem dilinde çalıştığı için Java'nın varsayılan dili Türkçe olabilir. Bu durumda koddaki büyük-küçük harf dönüşümleri `I` harfini `ı`'ya çevirir:

| Yer | Sonuç |
|---|---|
| Ziyaretçi yetkilerinin kaydı | `VISITOR` → `vısıtor` olur; veritabanındaki `visitor` kaydı bulunamaz, değişiklik kaydedilmez. Üye (`member`) yetkileri etkilenmez |
| Rol yetkileri menüsünün başlığı | `%role%` değeri `Vısıtor` olarak görünür |
| Malzeme adları | `items.yml` ve `config.yml`'deki malzeme adları büyük harfle (ör. `IRON_INGOT`) yazılmalıdır |

**Kontrol yöntemi:** Sunucu başlatma dosyasında `-Duser.language` parametresinin olup olmadığına bakılmalı veya oyunda bir ziyaretçi yetkisi değiştirilip sunucu yeniden başlatılarak kalıcı olup olmadığı denenmelidir.

---

## 4. config.yml — Tüm Ayarlar

Eklenti bu dosyayı her açılışta kendi yorumlarıyla yeniden yazar; elle eklenen yorumlar silinir, değerler korunur. `/c reload` dosyayı yeniden okur. "Yeniden başlatma" yazan ayarlar yalnızca sunucu açılışında okunur. `Default Settings` yalnızca **yeni kurulan** bölgelere uygulanır.

### 4.1 `Main`

| Anahtar | Mevcut Değer | Ne Yapar | Uygulanma |
|---|---|---|---|
| `PowerCell Recipe` | `[]` | Eski anahtar; tarif artık `items.yml`'de | Kullanılmıyor |
| `PowerCell Item Values` | `[]` | Eski anahtar; yakıt değerleri artık `items.yml`'de | Kullanılmıyor |
| `Economy` | `Vault` | Ekonomi eklentisi | Yeniden başlatma |
| `Hologram` | `DecentHolograms` | Hologram eklentisi (kod varsayılanı `HolographicDisplays`) | Yeniden başlatma |
| `PowerCell Economy Value` | `100` | 1 dakikalık gücün para karşılığı; `Cost Equation` ile çarpılır | `/c reload` |
| `Minimum PowerCell power` | `-30` | Güç bittikten sonra silinmeye kadar geçen dakika (eksi değer). Son uyarı bu değerin 10 üstünde gider | `/c reload` |
| `Set Home Automatically` | `true` | Hücre kurulunca sandığın üstünü bölge evi yapar. **Oyuncuda `ultimateclaims.home.auto` izni olmalıdır** | `/c reload` |
| `Powercell Holograms` | `true` | Hücre sandığının üstünde kalan süre hologramı | `/c reload` |
| `Claims Use Boss Bar` | `false` | `true`: bölgedeyken boss bar'da bölge adı. `false`: giriş ve çıkışta alt başlık | `/c reload` |
| `Chunks Must Touch` | `true` | Yeni chunk mevcut bölgeye bitişik olmalı | `/c reload` |
| `Invite Timeout` | `30` | Davet geçerlilik süresi (**saniye**) | `/c reload` |
| `Starting Power` | `10` | Yeni bölgenin başlangıç gücü (dakika); hücre bu sürede kurulmalı | `/c reload` |
| `Name Character Limit` | `25` | Bölge adının en fazla karakter sayısı | `/c reload` |
| `Max Chunks` | `10` | Bir bölgenin en fazla chunk sayısı. `ultimateclaims.maxclaims.<sayı>` izni bunu ezer | `/c reload` |
| `Max Regions` | `2` | Birbirinden ayrı parça sayısı. `Chunks Must Touch: true` iken yeni parça açılamadığı için **etkisiz** | `/c reload` |
| `Max Members` | `10` | En fazla üye. Yalnızca `/c accept` sırasında kontrol edilir; `/c addmember` bu sınırı atlar | `/c reload` |
| `Disabled Worlds` | `- disabled_world` | Bölge kurulamayan dünyalar (büyük-küçük harf duyarlı). Yalnızca `/c claim`'i engeller | `/c reload` |
| `Cost Equation` | `DEFAULT` | `NONE`: chunk sayısı etkilemez. `DEFAULT`: chunk sayısıyla çarpar. `LINEAR <x>`: chunk sayısı × x ile çarpar. **Yalnızca para bedelini ve menüdeki gösterimi etkiler; eşya tüketimini etkilemez** | `/c reload` |
| `Purge Audit Log After` | `15` | Denetim kaydının tutulacağı gün sayısı (temizlik her 12,5 saatte bir çalışır) | `/c reload` |
| `Powercells Require Fuel` | `true` | `true`: yakıt gerekir. `false`: bölgeler hiç silinmez ve menüde yakıt göstergeleri gizlenir. Dosyadaki açıklama ters yazılmıştır | Yeniden başlatma |
| `Enable Hoppers` | `true` | Huniyle hücreye yakıt aktarımı (deneysel) | `/c reload` |
| `Enable Audit Log` | `true` | Hücre menüsünü kimin açtığının kaydı; Bilgi kitabına tıklanınca açılır | `/c reload` |
| `Enable Chunk Animation` | `true` | Chunk alınıp bırakılırken blok animasyonu | `/c reload` |
| `Allow Third Party Plugin and Command Spawn` | `true` | Hostile Mob Spawn kapalı bölgede eklenti veya komutla canavar doğmasına izin | `/c reload` |

### 4.2 `Default Settings` (yalnızca yeni bölgeler)

**Bölge ayarları (`Claim`):**

| Anahtar | Mevcut Değer | Ne Yapar |
|---|---|---|
| `Hostile Mob Spawn` | `true` | Canavar doğması (spawner dahil) |
| `Fire Spread` | `true` | Ateş yayılması, yanma ve ateş yakma |
| `Mob Griefing` | `true` | Mobların blok kırması ve değiştirmesi |
| `Leaf Decay` | `true` | Yaprak çürümesi |
| `Pvp` | `true` | Oyuncular arası hasar |
| `Tnt` | `false` | TNT ve end kristali patlamalarının blok kırması; tüm patlamaların canlılara hasarı |
| `Fly` | `false` | Bölgede uçuş (oyuncuda `ultimateclaims.fly` da olmalı) |

**Üye yetkileri (`Member`) ve ziyaretçi yetkileri (`Visitor`):**

| Anahtar | Üye | Ziyaretçi | Ne Yapar |
|---|---|---|---|
| `Break` | `true` | `false` | Blok kırma, canlı olmayan varlıklara vurma, araç kırma |
| `Interact` | `true` | `false` | Blok sağ tıklama (sandık, fırın vb.), binme, tasma |
| `Place` | `true` | `false` | Blok koyma, kova, tarla ezme, zırh askısı, çerçeve ve tablo kırma |
| `Mob Kill` | `true` | `false` | Hayvan ve canavarlara vurma |
| `Redstone` | `true` | `false` | Düğme, şalter, basınç plakası vb. |
| `Doors` | `true` | `false` | Kapı, tuzak kapı, çit kapısı |
| `Trade` | `true` | `false` | Köylüyle ticaret |

### 4.3 `Interfaces`

| Anahtar | Mevcut Değer | Kullanıldığı Yer |
|---|---|---|
| `Glass Type 1` | `GRAY_STAINED_GLASS_PANE` | Tarif menüsünün arka planı |
| `Glass Type 2` | `BLUE_STAINED_GLASS_PANE` | Diğer menülerin köşe süsü |
| `Glass Type 3` | `LIGHT_BLUE_STAINED_GLASS_PANE` | Diğer menülerin arka plan dolgusu |

### 4.4 `System`

| Anahtar | Mevcut Değer | Ne Yapar |
|---|---|---|
| `Language Mode` | `en_US` | `locales/` klasöründen yüklenecek dil dosyası (`/c reload` ile uygulanır) |

### 4.5 `Dynmap` (etkisiz)

dynmap yüklü olmadığından bu bölüm okunsa da hiçbir etkisi yoktur: `Enabled: true`, `Colors: false`, `Label: Claimed Chunks`, `Bubble`, `BubbleUnClaimed`, `UpdateInterval: 60`.

---

## 5. items.yml — Yakıt ve Tarif

### 5.1 Yakıt Eşyaları (`items`)

| Sıra | Tür | Eşya | Değer (dk) |
|---|---|---|---|
| `0` | `vanilla` | `DIAMOND` | `120` |
| `1` | `vanilla` | `IRON_INGOT` | `30` |

### 5.2 Güç Hücresi Tarifi (`recipe`)

Tarif, tek sandığın (27 yuva) orta 3×3 alanına dizilir:

```
Yuva numaraları                 Tarif
 0  1  2 [ 3  4  5]  6  7  8    Demir  Elmas  Demir
 9 10 11 [12 13 14] 15 16 17    Elmas  Demir  Elmas
18 19 20 [21 22 23] 24 25 26    Demir  Elmas  Demir
```

| Sıra | Eşya | Yuva |
|---|---|---|
| `0` | `IRON_INGOT` | 3 |
| `1` | `DIAMOND` | 4 |
| `2` | `IRON_INGOT` | 5 |
| `3` | `DIAMOND` | 12 |
| `4` | `IRON_INGOT` | 13 |
| `5` | `DIAMOND` | 14 |
| `6` | `IRON_INGOT` | 21 |
| `7` | `DIAMOND` | 22 |
| `8` | `IRON_INGOT` | 23 |

**Toplam maliyet:** 5 demir külçe + 4 elmas (yakıta dönüşür; bkz. Bölüm 3.2).

### 5.3 Kurallar

- Desteklenen türler: `vanilla`, `slimefun`, `itembridge`, `itemsadder`, `oraxen` (dosya başlığında `oraxen` yazmasa da kod destekler). Sunucuda yalnızca `vanilla` geçerlidir.
- `value` tam sayıdır ve dakika cinsindendir; en az 1 olmalıdır.
- Malzeme adları büyük harfle yazılmalıdır (`IRON_INGOT`).
- Listede olmayan eşyalar hücreden dışarı atılır (yere düşer).
- Hücre eşyaları sırayla tüketir; hangi eşyanın önce yanacağı yuva sırasına bağlıdır.

---

## 6. database.yml ve Veri Dosyaları

| Anahtar | Mevcut Değer | Not |
|---|---|---|
| `Type` | `H2` | `H2`, `MYSQL`, `MARIADB` desteklenir |
| `Hostname` | `localhost` | Yalnızca uzak veritabanında |
| `Port` | `3306` | Yalnızca uzak veritabanında |
| `Username` | `username` | Yalnızca uzak veritabanında |
| `Password` | `password` | Yalnızca uzak veritabanında |
| `Database` | `database` | Yalnızca uzak veritabanında |
| `Pool Size` | `5` | Bağlantı havuzu |
| `Use SSL` | `false` | Yalnızca uzak veritabanında |

**Tablolar** (`ultimateclaims_` önekiyle): `claim`, `member`, `ban`, `chunk`, `claimed_regions`, `settings`, `permissions`, `audit_log`, `plugin_settings`, `migrations`.

- `ultimateclaims.mv.db` sunucu açıkken düzenlenmemeli, taşınmamalı ve silinmemelidir.
- Silinirse tüm bölgeler, üyeler ve yasaklar kaybolur.

---

## 7. Komutlar

Tüm alt komutlar yalnızca oyun içinden kullanılır (konsoldan çalışmaz). `/claim` de `/c`'nin diğer adı olduğu için `/claim claim` ile `/c claim` aynıdır.

| Komut | İzin | Ne Yapar | Not |
|---|---|---|---|
| `/c` | — | Yardım listesi | Yalnızca izni olunan komutlar listelenir. Başlık ve satır biçimi koda gömülü İngilizcedir; her satırın sonunda izin adı da yazar |
| `/c claim` | `ultimateclaims.claim` | Durulan chunk'ı sahiplenir | İlk kullanımda bölge kurulur |
| `/c unclaim` | `ultimateclaims.unclaim` | Durulan chunk'ı bırakır | Hücrenin bulunduğu chunk bırakılamaz; son chunk bırakılırsa bölge silinir |
| `/c show` | `ultimateclaims.show` | Çevredeki bölge sınırlarını parçacıkla gösterir (aç/kapat) | — |
| `/c invite <oyuncu>` | `ultimateclaims.invite` | Üyeliğe davet eder | Davet 30 saniye geçerli |
| `/c accept` | `ultimateclaims.accept` | Son daveti kabul eder | `Max Members` burada kontrol edilir |
| `/c addmember <oyuncu>` | `ultimateclaims.addmember` | Oyuncuyu doğrudan üye yapar | Davet ve onay yok, üye sınırı kontrolü yok |
| `/c kick <üye>` | `ultimateclaims.kick` | Üyeyi çıkarır | — |
| `/c ban <üye>` | `ultimateclaims.ban` | Oyuncuyu bölgeden yasaklar | Kendini yasaklama denemesinde `command.kick.notself` gösterilir |
| `/c unban <üye>` | `ultimateclaims.unban` | Yasağı kaldırır | Yasaklar menüsünden de yapılır |
| `/c leave <bölge>` | `ultimateclaims.leave` | Üyesi olunan bölgeden ayrılır | Sahip ayrılamaz |
| `/c lock` | `ultimateclaims.lock` | Bölgeyi kilitler veya kilidi açar | — |
| `/c home <bölge>` | `ultimateclaims.home` | Bölge evine ışınlar | Bekleme süresi ve savaş kontrolü yok |
| `/c sethome` | `ultimateclaims.sethome` | Bölge evini durulan yere koyar | Kendi bölgesinde |
| `/c name <ad>` | `ultimateclaims.name` | Bölgeye ad verir | En fazla `Name Character Limit` karakter |
| `/c recipe` | `ultimateclaims.recipe` | Güç hücresi tarifini menüde gösterir | — |
| `/c dissolve` | `ultimateclaims.dissolve` | Bölgeyi tamamen siler | Onay sormaz |
| `/c settings` | `ultimateclaims.admin` | Oyun içi ayar düzenleyiciyi açar | Yönetim |
| `/c reload` | `ultimateclaims.admin` | Ayarları, dili ve `items.yml`'yi yeniden yükler | Yönetim |
| `/c setspawn` | `ultimateclaims.admin` | Bölgeden atılan oyuncuların gideceği noktayı belirler | Yönetim |
| `/c admin lock` | `ultimateclaims.admin.lock` | Durulan bölgeyi kilitler veya açar | Yönetim |
| `/c admin name <ad>` | `ultimateclaims.admin.name` | Durulan bölgenin adını değiştirir | Yönetim |
| `/c admin removeclaim` | `ultimateclaims.admin.removeclaim` | Durulan bölgeyi siler | Yönetim |
| `/c admin transferownership <oyuncu>` | `ultimateclaims.admin.transferownership` | Durulan bölgeyi başka oyuncuya devreder | Yönetim |
| `/songoda` | `songoda.admin` | Songoda çekirdek menüsü | Yönetim |

---

## 8. İzinler

`plugin.yml`'de tanımlı izinlerin tamamı `default: op` olarak ayarlıdır. Tanımsız izinler de Bukkit kuralı gereği yalnızca OP'ye açıktır. Yani varsayılan oyuncu grubu hiçbir izne sahip değildir; tüm izinler LuckPerms ile verilmelidir.

**LuckPerms durumu:** Veritabanı (`luckperms-h2-v2.mv.db`) sunucu açıkken kilitli olduğu için okunamadı. Oyunda `/lp group default permission info` ile kontrol edilebilir.

### 8.1 Oyuncu Komutları

| İzin | Ne Sağlar | plugin.yml'de |
|---|---|---|
| `ultimateclaims.claim` | `/c claim` | (✔) |
| `ultimateclaims.unclaim` | `/c unclaim` | (✔) |
| `ultimateclaims.invite` | `/c invite` | (✔) |
| `ultimateclaims.accept` | `/c accept` | (✔) |
| `ultimateclaims.kick` | `/c kick` | (✔) |
| `ultimateclaims.ban` | `/c ban` | (✔) |
| `ultimateclaims.unban` | `/c unban` | (✔) |
| `ultimateclaims.leave` | `/c leave` | (✔) |
| `ultimateclaims.lock` | `/c lock` | (✔) |
| `ultimateclaims.home` | `/c home` | (✔) |
| `ultimateclaims.sethome` | `/c sethome` | (✔) |
| `ultimateclaims.recipe` | `/c recipe` | (✔) |
| `ultimateclaims.dissolve` | `/c dissolve` | (✔) |
| `ultimateclaims.name` | `/c name` | (✖) |
| `ultimateclaims.show` | `/c show` | (✖) |
| `ultimateclaims.addmember` | `/c addmember` (yönetime önerilir) | (✖) |
| `ultimateclaims.home.auto` | Hücre kurulunca otomatik bölge evi | (✖) |

### 8.2 Bölge Ayarı Düğmeleri

Bu izinler olmadan sahip, Ayarlar menüsünde ilgili düğmeyi göremez.

| İzin | Düğme | plugin.yml'de |
|---|---|---|
| `ultimateclaims.toggle.hostilemobspawning` | Hostile Mob Spawn | (✔) |
| `ultimateclaims.toggle.firespread` | Fire Spread | (✔) |
| `ultimateclaims.toggle.pvp` | PvP | (✔) |
| `ultimateclaims.toggle.mobgriefing` | Mob Griefing | (✔) |
| `ultimateclaims.toggle.leafdecay` | Leaf Decay | (✔) |
| `ultimateclaims.toggle.tnt` | TNT | (✖) |
| `ultimateclaims.toggle.fly` | Fly | (✖) |

### 8.3 Sınır, Uçuş ve Hücre

| İzin | Ne Sağlar | Not |
|---|---|---|
| `ultimateclaims.maxclaims.<sayı>` | Bölge başına chunk sınırı | En yüksek sayı geçerlidir. `.*` verilirse `Max Chunks` kullanılır. Sayısız (`ultimateclaims.maxclaims`) verilirse hata oluşur. LuckPerms'te `false` olarak eklenen düğüm de sayılır; geri almak için silinmelidir |
| `ultimateclaims.fly` | Fly ayarı açık bölgede uçma | Hard survival için önerilmez |
| `ultimateclaims.powercell.view` | Üye olmadan hücre menüsünü açma | **Oyunculara verilmemeli:** menüyü açan para çekebilir |
| `ultimateclaims.powercell.edit` | Üye olmadan hücreye yakıt koyma ve alma | Yalnızca yönetim |

### 8.4 Yönetim ve Atlatma

| İzin | Ne Sağlar |
|---|---|
| `ultimateclaims.admin` | `/c settings`, `/c reload`, `/c setspawn` |
| `ultimateclaims.admin.lock` | `/c admin lock` |
| `ultimateclaims.admin.name` | `/c admin name` |
| `ultimateclaims.admin.removeclaim` | `/c admin removeclaim`; herhangi bir hücre sandığını kırabilme |
| `ultimateclaims.admin.transferownership` | `/c admin transferownership` |
| `ultimateclaims.admin.invisible` | Bölgelere girince ziyaretçi olarak kaydedilmez, yasak kontrolüne takılmaz ve dışarı atılmaz (kilit yine geçerlidir) |
| `ultimateclaims.admin.nolog` | Hücre menüsünü açınca denetim kaydına yazılmaz |
| `ultimateclaims.bypass.perms` | Tüm bölgelerde rol yetkilerini atlar (kırma, koyma vb.) |
| `ultimateclaims.bypass.home` | Tüm bölgelerin evine ışınlanabilir |
| `ultimateclaims.bypass.ban` | Bölge yasaklarını atlar |
| `ultimateclaims.bypass.lock` | Kilitli bölgelere girebilir |
| `ultimateclaims.bypass.fly` | Her bölgede uçabilir |
| `ultimateclaims.bypass` | `plugin.yml`'de var ama kod kontrol etmez (etkisiz) |
| `ultimateclaims.*` | `plugin.yml` tanımı yalnızca orada listelenen alt izinleri kapsar (`name`, `show`, `addmember`, `home.auto`, `fly`, `toggle.tnt`, `toggle.fly`, `powercell.*`, `admin.*`, `bypass.*` dışarıda kalır). LuckPerms'in joker desteği (`apply-wildcards`) açıksa ise atlatma izinleri dahil tüm `ultimateclaims.` izinlerini verir; yönetim dışındaki gruplara verilmemelidir |

---

## 9. PlaceholderAPI Değişkenleri

Değerler, oyuncunun sahibi veya üyesi olduğu bölgelerden hesaplanır.

| Değişken | Döndürdüğü Değer |
|---|---|
| `%ultimateclaims_claims%` | Bölge adları (virgülle) veya `general.word.none` |
| `%ultimateclaims_remainingpower%` | Hologram metniyle aynı, renk kodlu (`general.claim.powercell`); sayı değildir |
| `%ultimateclaims_totalpower%` | `remainingpower` ile birebir aynı |
| `%ultimateclaims_totalchunks%` | `kullanılan/sınır` (ör. `3/10`); oyuncu çevrim dışıysa `0/0` |
| `%ultimateclaims_owner%` | Bölge sahiplerinin adları |
| `%ultimateclaims_members%` | Sahip ve üyelerin adları (o an bölgede bulunan ziyaretçiler de listeye karışabilir) |
| `%ultimateclaims_bans%` | Yasaklı oyuncuların adları |

---

## 10. Dil Sistemi

### 10.1 Türkçe Dile Geçiş

1. `locales/tr_TR.lang` dosyası oluşturulur (UTF-8, YAML düzeni `en_US.lang` ile aynı).
2. `config.yml` → `System.Language Mode: tr_TR` yapılır.
3. `/c reload` yazılır.

- Dosya **eksiksiz** olmalıdır: eklenti eksik anahtar için İngilizceye dönmez, ekranda anahtar adını (ör. `command.claim.success`) gösterir.
- Eklenti güncellendiğinde yeni anahtarlar yalnızca `en_US.lang`'a otomatik eklenir; `tr_TR.lang` elle güncellenmelidir.
- Dosyada YAML hatası varsa dil yüklenmez, eklenti `en_US` ile devam eder ve konsola hata yazar.

### 10.2 Biçim Kuralları (koddan doğrulandı)

| Özellik | Destek | Not |
|---|---|---|
| `&0`–`&f` renk kodları | (✔) | — |
| `&l` `&o` `&n` `&m` `&k` `&r` | (✔) | `&l` kalınlığı sonraki renk koduyla **kapanmaz**; kapatmak için `&r` veya `</b>` gerekir |
| HEX `<#RRGGBB>` veya `<color:#RRGGBB>` | (✔) | Yalnızca sohbette ve giriş/çıkış alt başlığında tam renk görünür |
| HEX `&x&R&R&G&G&B&B` | (✔) | Aynı kısıt |
| HEX `&#RRGGBB` | (✖) | Metin olarak görünür |
| Gradyan `<gradient:#…:#…>` | (✔) | Aynı kısıt |
| Menü adları ve açıklamaları, hologram, para istemi, yardım listesi | (✖) HEX | HEX ve gradyan en yakın 16 renge düşürülür; buralarda `&` kodları kullanılmalı |
| `;` karakteri | (✖) | Dosya okunurken silinir |
| Emoji ve temel Unicode düzlemi dışındaki karakterler | (✖) | `?` olarak görünür |
| Small caps harfler ve `❖ ✦ ◆ ▪ ▸ ⬥ » ✔ ✖ ⌛` sembolleri | (✔) | Hepsi temel Unicode düzleminde |
| `<` karakteri | Dikkat | MiniMessage etiketi sanılır; düz metinde kullanılmamalı |
| Değişken biçimi | `%ad%` | Her anahtarın değişkenleri Bölüm 11'de |
| Tek tırnaklı YAML metinde kesme işareti | `''` | Ör. `'Oyuncu''nun'` |

**Açıklama (lore) satırları:**

- Çoğu açıklamada satır ayırıcı `|` karakteridir.
- `interface.powercell.banslore`, `interface.powercell.memberslore` ve `interface.powercell.settingslore` anahtarlarında satır ayırıcı **yeni satırdır** (YAML listesi veya çift tırnak içinde `\n`).
- Her satır kendi renk koduyla başlamalıdır; renk bir satırdan diğerine taşınmaz, kodsuz satır Minecraft'ın varsayılan mor rengiyle görünür.

**Önek:** `general.nametag.prefix` tüm sohbet mesajlarının başına bir boşlukla eklenir. Alt başlıklarda, menülerde ve hologramda önek yoktur.

### 10.3 Metinlerin Göründüğü Yerler

| Yer | Anahtar Grubu | HEX |
|---|---|---|
| Sohbet mesajları | `command.*`, `event.*`, `general.*` | (✔) |
| Bölgeye giriş ve çıkış (ekran ortası alt başlık; 0,5 sn giriş, 1,5 sn bekleme, 0,5 sn çıkış) | `event.claim.enter`, `event.claim.exit`, `event.claim.locked` | (✔) |
| Menüler | `interface.*`, `general.interface.*`, `general.status.*` | (✖) |
| Hologram ve PAPI | `general.claim.powercell`, `general.claim.powercell.low` | (✖) |
| Para istemi | `interface.powercell.addfunds`, `interface.powercell.takefunds` | (✖) |
| Yardım listesi | `commands.*` | (✖) |
| Varsayılan bölge adı ve boss bar | `general.claim.defaultname` | (✖) |

### 10.4 Koda Gömülü (Dil Dosyasından Değiştirilemeyen) Metinler

| Metin | Nerede |
|---|---|
| `UltimateClaims » Version 3.9.0 Created with <3 by Songoda` | `/c` yardım başlığı |
| `- /songoda - Opens the Songoda plugin GUI` | `/c` yardım listesi |
| `Shows the command help page for /c` | `/c` yardım listesi |
| Komut sözdizimleri (`claim`, `invite <player>`, `<member>`, `<claim>`, `<name>`) | `/c` yardım listesi |
| `You must be a player to use this command.` | Konsoldan komut |
| `You do not have permission to do that.` | İzinsiz komut |
| `The command you entered does not exist or is spelt incorrectly.` | Hatalı alt komut |
| `Invalid Syntax!` / `The valid syntax is: …` | Eksik argüman |
| `Configuration and Language files reloaded.` | `/c reload` (önekli) |
| `Edit canceled` | Para istemi iptali |
| Süre birimleri `d`, `h`, `m`, `s` (ör. `1d 4h 30m`) | Tüm `%time%` ve `%playtime%` değerleri |
| `Member` / `Visitor` (Türkçe Java'da `Vısıtor`) | Rol yetkileri menüsü başlığındaki `%role%` |
| Oyuncu kafası adları açık mavi (`&b`) | Üyeler ve Yasaklar menüsü |
| Üyelik tarihi `gg/AA/yyyy` | Üye açıklaması (Türkçeye uygundur) |
| Hücre menüsü başlığı = bölge adı (ilk harf büyütülür) | Hücre menüsü |
| Boss bar renkleri (ziyaretçi sarı, üye yeşil) | Boss bar açıksa |
| `Gui keys enabled.` / `Gui keys disabled.` | Yalnızca `songoda.admin` |

---

## 11. Dil Anahtarları (162 anahtarın tamamı)

Dosya: `locales/en_US.lang`. Kodun kullandığı 157 anahtar ve kullanmadığı 5 anahtar aşağıdadır. "Görünüm" sütunu metnin oyunda nerede çıktığını gösterir.

#### `general`

| Anahtar | Mevcut Metin | Görünüm | Değişkenler | Not |
|---|---|---|---|---|
| `general.nametag.prefix` | `&8[&6UltimateClaims&8]` | Tüm sohbet mesajlarının öneki | — | — |
| `general.word.none` | `none` | PAPI (boş değer) | — | — |
| `general.status.true` | `true` | Menü (açık/kapalı değeri) | — | — |
| `general.status.false` | `false` | Menü (açık/kapalı değeri) | — | — |
| `general.claim.defaultname` | `%name%'s claim` | Varsayılan bölge adı | `%name%` | — |
| `general.claim.powercell.low` | `&cLow Power!` | Hologram, PAPI | `%time%` | `%time%` hatalı (negatif) değer verir |
| `general.claim.powercell.message` | `&6%time% &7Remaining.` | Hologram, PAPI | `%time%` | Kod `general.claim.powercell` olarak çağırır |
| `general.claim.dissolve` | `&7Your claim &6%claim% &7has been dissolved.` | Sohbet | `%claim%` | — |
| `general.notanumber` | `&cThe entry &4%value% &cis not a number` | Sohbet | `%value%` | — |
| `general.notenoughfunds` | `&cYou do not have enough funds.` | Sohbet | — | — |
| `general.notenoughfundspowercell` | `&cThis power cell does not have enough funds. %balance% is available to be withdrawn.` | Sohbet | `%balance%` | — |
| `general.powercellrecipe` | `&6Powercell Recipe` | — | — | Kod okumuyor |
| `general.interface.exit` | `&cExit` | Menü eşya adı | — | — |
| `general.interface.back` | `&cBack` | Menü eşya adı | — | — |
| `general.interface.next` | `&cNext Page` | Menü eşya adı | — | — |
| `general.interface.previous` | `&cPrevious Page` | Menü eşya adı | — | — |
| `general.interface.current` | `&7Current: &6%current%&7.` | Menü açıklaması | `%current%` | Satır ayırıcı: `\|` |

#### `command`

| Anahtar | Mevcut Metin | Görünüm | Değişkenler | Not |
|---|---|---|---|---|
| `command.general.notapartclaim` | `&cYou are not apart of that claim or it does not exist.` | Sohbet | — | — |
| `command.general.noclaim` | `&cYou need to be in a claim to do this.` | Sohbet | — | — |
| `command.general.noplayer` | `&cThat player does not exist or is not online.` | Sohbet | — | — |
| `command.general.notinclaim` | `&cThat player is not in your claim.` | Sohbet | — | — |
| `command.general.claimed` | `&cThis chunk is already claimed.` | Sohbet | — | — |
| `command.general.notclaimed` | `&cThis chunk isn't claimed.` | Sohbet | — | — |
| `command.general.notyourclaim` | `&cThis chunk is claimed by someone else.` | Sohbet | — | — |
| `command.invite.invited` | `&7You have been invited to join &6%claim%&7. Use &6/c accept &7to accept the invitation.` | Sohbet | `%claim%` | — |
| `command.invite.invite` | `&7You have invited &6%name% &7to join your claim&7.` | Sohbet | `%name%` | — |
| `command.invite.notself` | `&cYou cannot invite yourself.` | Sohbet | — | — |
| `command.invite.already` | `&cThis player is already a member.` | Sohbet | — | — |
| `command.invite.alreadyinvited` | `&cThis player already has an active invite.` | Sohbet | — | — |
| `command.addmember.added` | `&7You have been added to &6%claim%&7.` | Sohbet | `%claim%` | — |
| `command.addmember.add` | `&7You have added &6%name% &7to your claim&7.` | Sohbet | `%name%` | — |
| `command.kick.kicked` | `&cYou have been kicked from &4%claim%&c.` | Sohbet | `%claim%` | — |
| `command.kick.kick` | `&7You kicked &6%name% &7from &6%claim%&7.` | Sohbet | `%claim%`, `%name%` | — |
| `command.kick.notself` | `&7You cannot kick yourself.` | Sohbet | — | /c ban için de bu kullanılır |
| `command.ban.notself` | `&7You cannot ban yourself.` | — | — | Kod okumuyor |
| `command.ban.banned` | `&cYou have been banned from &4%claim%&c.` | Sohbet | `%claim%` | — |
| `command.ban.ban` | `&7You banned &6%name% &7from &6%claim%&7.` | Sohbet | `%claim%`, `%name%` | — |
| `command.unban.unbanned` | `&cYou have been unbanned from &4%claim%&c.` | Sohbet | `%claim%` | — |
| `command.unban.unban` | `&7You unbanned &6%name% &7from &6%claim%&7.` | Sohbet | `%claim%`, `%name%` | — |
| `command.unban.notself` | `&7You cannot unban yourself.` | Sohbet | — | — |
| `command.accept.none` | `&cYou do not currently have any invites to accept.` | Sohbet | — | — |
| `command.accept.success` | `&7You are now a member of %claim%&7.` | Sohbet | `%claim%` | — |
| `command.accept.accepted` | `&6%name% &7accepted your invitation.` | Sohbet | `%name%` | — |
| `command.accept.maxed` | `&7This claim is at their max capacity.` | Sohbet | — | — |
| `command.claim.success` | `&7You claimed this chunk for your claim.` | Sohbet | — | — |
| `command.claim.newregion` | `&aYou created a new region successfully.` | — | — | Kod okumuyor |
| `command.claim.maxregions` | `&cYou cannot create anymore regions...` | Sohbet | — | — |
| `command.claim.nocell` | `&cYou need to create a powercell before you can claim more land...` | Sohbet | — | — |
| `command.claim.noregion` | `&cYou cannot claim a protected region!` | Sohbet | — | — |
| `command.claim.info` | `&cYou have &4%time% &cto create a powercell before your claim is dissolved... To create one you need to construct the recipe which you can find at &6/c recipe&7. Form it in the center of a single chest within your claim.` | Sohbet | `%time%` | — |
| `command.claim.nottouching` | `&cYou can only claim chunks that are touching each other.` | Sohbet | — | — |
| `command.claim.toomany` | `&cYou can only claim &4%amount% &cchunks.` | Sohbet | `%amount%` | — |
| `command.claim.disabledworld` | `&cYou cannot do that in this world.` | Sohbet | — | — |
| `command.unclaim.success` | `&7You unclaimed this chunk.` | Sohbet | — | — |
| `command.unclaim.powercell` | `&cYou cannot unclaim the chunk holding your powercell... Please move it first.` | Sohbet | — | — |
| `command.removeclaim.success` | `&7You removed claim %claim%.` | Sohbet | `%claim%` | — |
| `command.transferownership.success` | `&7You transferred ownership of %claim% successfully.` | Sohbet | `%claim%` | — |
| `command.transferownership.failed` | `&7You failed to transferred ownership of %claim%.` | Sohbet | `%claim%` | — |
| `command.leave.youleft` | `&7You left &6%claim%&7.` | Sohbet | `%claim%` | — |
| `command.leave.left` | `&6%player% &7left &6%claim%&7.` | Sohbet | `%claim%`, `%player%` | — |
| `command.leave.owner` | `&cYou cannot leave your own claim.` | Sohbet | — | — |
| `command.lock.locked` | `&7You locked your claim.` | Sohbet | — | — |
| `command.lock.unlocked` | `&7You unlocked your claim.` | Sohbet | — | — |
| `command.lock.lockedother` | `&7You locked the claim.` | Sohbet | — | — |
| `command.lock.unlockedother` | `&7You unlocked the claim.` | Sohbet | — | — |
| `command.sethome.set` | `&7You set the home for your claim.` | Sohbet | — | — |
| `command.name.set` | `&7The name for your claim changed to %name%` | Sohbet | `%name%` | — |
| `command.name.toolong` | `&cThat name is too long. The maximum character count is &9%max%&c.` | Sohbet | `%max%` | — |
| `command.home.none` | `&cThat claim doesn't have a home set...` | Sohbet | — | — |
| `command.home.success` | `&7You teleported to your claims home.` | Sohbet | — | — |
| `command.show.start` | `&7Claim visualizer &2enabled.` | Sohbet | — | — |
| `command.show.stop` | `&7Claim visualizer &cdisabled.` | Sohbet | — | — |

#### `commands`

| Anahtar | Mevcut Metin | Görünüm | Değişkenler | Not |
|---|---|---|---|---|
| `commands.accept` | `Accept the latest claim invitation.` | Yardım listesi (/c) | — | — |
| `commands.addmember` | `Add a player to access your claim.` | Yardım listesi (/c) | — | — |
| `commands.ban` | `Ban a member from your claim.` | Yardım listesi (/c) | — | — |
| `commands.claim` | `Claim the land you are currently standing in for your claim.` | Yardım listesi (/c) | — | — |
| `commands.dissolve` | `Dissolve your claim.` | Yardım listesi (/c) | — | — |
| `commands.home` | `Go to a claims home.` | Yardım listesi (/c) | — | — |
| `commands.invite` | `Invite a player to join your claim.` | Yardım listesi (/c) | — | — |
| `commands.kick` | `Kick a member from your claim.` | Yardım listesi (/c) | — | — |
| `commands.leave` | `Leave a claim that you are a member of.` | Yardım listesi (/c) | — | — |
| `commands.lock` | `Lock or unlock your claim.` | Yardım listesi (/c) | — | — |
| `commands.name` | `Set the display name for your claim.` | Yardım listesi (/c) | — | — |
| `commands.recipe` | `View the recipe for a powercell.` | Yardım listesi (/c) | — | — |
| `commands.reload` | `Reload the Configuration and Language files.` | Yardım listesi (/c) | — | — |
| `commands.sethome` | `Set the home for your claim.` | Yardım listesi (/c) | — | — |
| `commands.setspawn` | `Set the spawn point for varies use such as ejecting and banning.` | Yardım listesi (/c) | — | — |
| `commands.settings` | `Edit the UltimateClaims Settings.` | Yardım listesi (/c) | — | — |
| `commands.show` | `Visualize claims around you` | Yardım listesi (/c) | — | — |
| `commands.unban` | `Unban a member from your claim.` | Yardım listesi (/c) | — | — |
| `commands.unclaim` | `Unclaim land from your claim.` | Yardım listesi (/c) | — | — |
| `commands.admin.lock` | `Lock or unlock the claim you are standing in.` | Yardım listesi (/c) | — | — |
| `commands.admin.name` | `Set the display name for the claim you are standing in.` | Yardım listesi (/c) | — | — |
| `commands.admin.removeclaim` | `Remove a claim you're standing in.` | Yardım listesi (/c) | — | — |
| `commands.admin.transferownership` | `Transfer the claim your are standing in to another player.` | Yardım listesi (/c) | — | — |

#### `interface`

| Anahtar | Mevcut Metin | Görünüm | Değişkenler | Not |
|---|---|---|---|---|
| `interface.powercell.economytitle` | `&7Economy stored: &6%time%&7.` | Menü eşya adı | `%balance%`, `%time%` | — |
| `interface.powercell.economylore` | `&7Left Click to deposit funds.\|&7Right Click to withdraw funds.\|&7Stored Funds: &6%balance%` | Menü açıklaması | `%balance%` | Satır ayırıcı: `\|` |
| `interface.powercell.valuablestitle` | `&7Items stored: &6%time%&7.` | Menü eşya adı | `%time%` | — |
| `interface.powercell.totaltitle` | `&7Total Power: &6%time%&7.` | Menü eşya adı | `%time%` | — |
| `interface.powercell.addfunds` | `&7Enter an amount to deposit.` | Sohbet istemi | — | — |
| `interface.powercell.takefunds` | `&7Enter an amount to withdraw.` | Sohbet istemi | — | — |
| `interface.powercell.infotitle` | `&5&lInfo` | Menü eşya adı | — | — |
| `interface.powercell.infolore` | `&7You have &6%chunks% &7claimed\|&7chunks and &6%members% &7members.\|\|&7Click to open the audit log.` | Menü açıklaması | `%chunks%`, `%members%` | Satır ayırıcı: `\|` |
| `interface.powercell.banstitle` | `&c&lBans` | Menü eşya adı | — | — |
| `interface.powercell.banslore` | `&7View your claims bans.` | Menü açıklaması | — | Satır ayırıcı: yeni satır |
| `interface.powercell.memberstitle` | `&9&lMembers` | Menü eşya adı | — | — |
| `interface.powercell.memberslore` | `&7View your claims members.` | Menü açıklaması | — | Satır ayırıcı: yeni satır |
| `interface.powercell.settingstitle` | `&6&lSettings` | Menü eşya adı | — | — |
| `interface.powercell.settingslore` | `&7Change your claims settings.` | Menü açıklaması | — | Satır ayırıcı: yeni satır |
| `interface.members.title` | `Members` | Pencere başlığı | — | — |
| `interface.members.statslore` | `&7Total Members: &6%totalmembers%&7.\|&7Max Members: &6%maxmembers%&7.\|&7Members: &6%members%&7.` | Menü açıklaması | `%maxmembers%`, `%members%`, `%totalmembers%` | Satır ayırıcı: `\|` |
| `interface.members.skulllore` | `&7Role: &a%role%\|&7Playtime: &b%playtime%\|&7Member Since: &d%membersince%` | Menü açıklaması | `%membersince%`, `%playtime%`, `%role%` | Satır ayırıcı: `\|` |
| `interface.members.changetypetitle` | `&7Change Type` | Menü eşya adı | — | — |
| `interface.members.changetypelore` | `&7Currently: &d%current%\|&7Click to change type.` | — | — | Kod okumuyor |
| `interface.members.statstitle` | `&7Stats` | Menü eşya adı | — | — |
| `interface.members.changesorttitle` | `&7Change Sorting` | Menü eşya adı | — | — |
| `interface.members.changesortlore` | `&7Currently: &d%current%\|&7Click to change sort.` | — | — | Kod okumuyor |
| `interface.members.visitorsettingstitle` | `&9&lVisitor Settings` | Menü eşya adı | — | — |
| `interface.members.visitorsettingslore` | `&7Edit settings for visitors.` | Menü açıklaması | — | Satır ayırıcı: `\|` |
| `interface.members.membersettingstitle` | `&5&lMember Settings` | Menü eşya adı | — | — |
| `interface.members.membersettingslore` | `&7Edit settings for members.` | Menü açıklaması | — | Satır ayırıcı: `\|` |
| `interface.permsettings.title` | `%role% Settings` | Pencere başlığı | `%role%` | `%role%` İngilizce enum adı |
| `interface.permsettings.breaktitle` | `&7Block Break` | Menü eşya adı | — | — |
| `interface.permsettings.placetitle` | `&7Block Place` | Menü eşya adı | — | — |
| `interface.permsettings.interacttitle` | `&7Interact` | Menü eşya adı | — | — |
| `interface.permsettings.mobkilltitle` | `&7Mob Killing` | Menü eşya adı | — | — |
| `interface.permsettings.redstonetitle` | `&7Redstone` | Menü eşya adı | — | — |
| `interface.permsettings.doorstitle` | `&7Doors` | Menü eşya adı | — | — |
| `interface.permsettings.tradingtitle` | `&7Trading` | Menü eşya adı | — | — |
| `interface.bans.title` | `Bans` | Pencere başlığı | — | — |
| `interface.bans.infotitle` | `&7Info` | Menü eşya adı | — | — |
| `interface.bans.skulllore` | `&7Click to unban.` | Menü açıklaması | — | Satır ayırıcı: `\|` |
| `interface.bans.infolore` | `&7Ban count: &6%bancount%&7.` | Menü açıklaması | `%bancount%` | Satır ayırıcı: `\|` |
| `interface.settings.title` | `Settings` | Pencere başlığı | — | — |
| `interface.settings.hostilemobspawningtitle` | `&6&lHostile Mob Spawning` | Menü eşya adı | — | — |
| `interface.settings.firespreadtitle` | `&6&lFire Spread` | Menü eşya adı | — | — |
| `interface.settings.pvptitle` | `&6&lPVP` | Menü eşya adı | — | — |
| `interface.settings.mobgriefingtitle` | `&6&lMob Griefing` | Menü eşya adı | — | — |
| `interface.settings.leafdecaytitle` | `&6&lLeaf Decay` | Menü eşya adı | — | — |
| `interface.settings.tnttitle` | `&6&lTNT Griefing` | Menü eşya adı | — | — |
| `interface.settings.flytitle` | `&6&lFly` | Menü eşya adı | — | — |
| `interface.recipe.title` | `Powercell Recipe` | Pencere başlığı | — | — |
| `interface.role.all` | `All` | Menü (değer) | — | — |
| `interface.role.owner` | `Owner` | Menü (değer) | — | — |
| `interface.role.member` | `Member` | Menü (değer) | — | — |
| `interface.role.visitor` | `Visitor` | Menü (değer) | — | — |
| `interface.sortingmode.default` | `DEFAULT` | Menü (değer) | — | — |
| `interface.sortingmode.playtime` | `PLAYTIME` | Menü (değer) | — | — |
| `interface.sortingmode.membersince` | `MEMBER SINCE` | Menü (değer) | — | — |
| `interface.audits.title` | `Audit Log` | Pencere başlığı | — | — |
| `interface.audits.entryname` | `&6%who%` | Menü eşya adı | `%when%`, `%who%` | — |
| `interface.audits.entrylore` | `&7When: &6%when% ago` | Menü açıklaması | `%when%`, `%who%` | Satır ayırıcı: `\|` |

#### `event`

| Anahtar | Mevcut Metin | Görünüm | Değişkenler | Not |
|---|---|---|---|---|
| `event.general.nopermission` | `&cYou do not have permission to do that.` | Sohbet | — | — |
| `event.invite.expired` | `&cYour invitation has expired...` | Sohbet | — | — |
| `event.claim.enter` | `&7You have entered &6%claim%&7.` | Alt başlık (ekran ortası) | `%claim%` | — |
| `event.claim.exit` | `&7You have exited &6%claim%&7.` | Alt başlık (ekran ortası) | `%claim%` | — |
| `event.claim.locked` | `&cA magical force prevents you from entering...` | Alt başlık (ekran ortası) | — | — |
| `event.powercell.success` | `&7You created a powercell. Fill it up with fuel to keep your land claimed.` | Sohbet | — | — |
| `event.powercell.failopen` | `&cYou need to be the owner of this claim to open its powercell.` | Sohbet | — | — |
| `event.powercell.lowpower` | `&cYour claim &4%claim% &cis out of power!` | Sohbet | `%claim%` | — |
| `event.powercell.superpower` | `&cYour claim &4%claim% &cis still out of power and at risk of dissolution!` | Sohbet | `%claim%` | — |
| `event.powercell.destroyed` | `&cPower cell destroyed. You have gained %balance% from its money storage.` | Sohbet | `%balance%` | — |

---

## 12. Menüler (GUI)

Menüler `gui/<anahtar>.yml` dosyalarıyla özelleştirilebilir. Dosya, ilgili menü ilk açıldığında oluşur. Desteklenen alanlar: `overrides.<düğme>.item` (ikon), `position` veya `row` + `col` (konum), `title`, `lore`, `mirrorrow` / `mirrorcol` (cam süsleri), `disabled` (gizlenecek düğmeler), `overrides.__ROWS__` (satır sayısı), `overrides.__DEFAULT__` (arka plan eşyası). Dinamik düğmelerin adı ve açıklaması her yenilemede dil dosyasından yeniden yazıldığı için metinler dil dosyasından yönetilmelidir; ikon ve konum için bu dosyalar güvenlidir.

### 12.1 Hücre Menüsü (`powercell`, 6 satır)

- **Başlık:** Bölge adı
- **Üst sıra** (yalnızca `Powercells Require Fuel: true` iken): sütun 2 Ekonomi (ayçiçeği; sol tık yatır, sağ tık çek), sütun 4 Toplam süre (saat ikonu), sütun 6 Eşya süresi (elmas ikonu)
- **Satır 1–4, sütun 1–7:** 28 yakıt yuvası (yalnızca üyeler ve `powercell.edit` düzenleyebilir)
- **Alt sıra:** sütun 2 Yasaklar (demir balta), sütun 3 Ayarlar (kızıltaş), sütun 5 Bilgi (kitap; sahip değilse sütun 4), sütun 6 Üyeler (tablo)
- Yasaklar, Ayarlar ve Üyeler yalnızca sahibe görünür. Bilgi kitabı denetim kaydını açar.
- Arka plan `Glass Type 3`, köşe süsleri `Glass Type 2`

### 12.2 Ayarlar (`settings`, 3 satır)

- **Satır 1:** sütun 1 Hostile Mob Spawn (zombi yumurtası), 2 Fire Spread (çakmak), 3 PvP (elmas kılıç), 4 Mob Griefing (barut), 5 Leaf Decay (meşe yaprağı), 6 TNT (TNT), 7 Fly (elytra ikonu)
- Her düğme yalnızca ilgili `toggle` izni varsa görünür.
- **Satır 2:** sütun 3 Ziyaretçi Ayarları (meşe tabela), sütun 5 Üye Ayarları (tablo)
- Yuva 0 Geri, yuva 8 Çıkış (çit kapısı)
- **Kod hatası:** Ziyaretçi ve Üye düğmeleri aynı `visitors` anahtarını, Fly düğmesinin güncellemesi `tnt` anahtarını kullanır; `gui/settings.yml` ile bu düğmelerden biri değiştirilirse diğeri de etkilenir.

### 12.3 Rol Yetkileri (`membersettings`, 3 satır)

- **Satır 1:** sütun 1 Break (demir kazma), 2 Place (taş), 3 Interact (şalter), 4 Trade (zümrüt), 5 Doors (meşe kapı), 6 Mob Kill (elmas kılıç), 7 Redstone (kızıltaş)
- Yuva 0 Geri
- Başlık: `interface.permsettings.title` (`%role%` sorunu için bkz. Bölüm 3.6)

### 12.4 Üyeler (`members`, 6 satır)

- Yuva 0 Geri, 3 Rol filtresi (huni), 4 İstatistik (tablo), 5 Sıralama (huni)
- Satır 1–4: oyuncu kafaları
- **Alt sıra:** sütun 2 Önceki sayfa, 3 Ziyaretçi Ayarları, 5 Üye Ayarları, 6 Sonraki sayfa
- İstatistikteki `%maxmembers%` her zaman `Max Members` değeridir.

### 12.5 Yasaklar (`bans`, 6 satır)

- Yuva 0 Geri, 4 Bilgi (tablo)
- Oyuncu kafaları (tıklanınca yasak kalkar)
- Alt sıra: sütun 2 Önceki sayfa, sütun 6 Sonraki sayfa

### 12.6 Denetim Kaydı (`audits`, 6 satır)

- Hücre menüsünü açan oyuncuların kafaları (kim, ne kadar önce)
- Alt sıra: sütun 1 Önceki sayfa, sütun 7 Sonraki sayfa, yuva 8 Çıkış (meşe kapı)

### 12.7 Tarif (3 satır)

- Arka plan `Glass Type 1`; tarif eşyaları `items.yml`'deki yuvalarda gösterilir.
- Bu menü `gui/` dosyasıyla özelleştirilemez.

---

## 13. Survival Ayarları İçin Karar Listesi

Aşağıdakiler bir sonraki aşamada birlikte karar verilecek konulardır; bu belgede hiçbiri uygulanmamıştır.

| # | Konu | Mevcut Durum | Karar Gereken Nokta |
|---|---|---|---|
| 1 | Dil ve tasarım | İngilizce, varsayılan renkler | `tr_TR.lang`, önek, eklentinin renk kimliği |
| 2 | Yakıt eşyaları | Elmas 120 dk, demir 30 dk | Değerler, kademeli ek yakıtlar (ör. kömür/bakır → demir → elmas) |
| 3 | Para yakıtı | 100/dk × chunk | Sunucunun para akışına göre değer, `Cost Equation` |
| 4 | Kurulum tarifi | 5 demir + 4 elmas | Başlangıç maliyeti |
| 5 | Bölge büyüklüğü | `Max Chunks: 10` | Temel sınır ve rütbelere göre `maxclaims.<sayı>` |
| 6 | Varsayılan bölge ayarları | PvP, canavar, ateş, mob griefing açık; TNT ve uçuş kapalı | Hard survival dengesi |
| 7 | Varsayılan rol yetkileri | Üye her şeye açık, ziyaretçi her şeye kapalı | Örn. ziyaretçiye kapı veya ticaret izni |
| 8 | İzin dağıtımı | Hiçbir izin verilmemiş olabilir | Default grubu izinleri; `toggle` izinleri; `fly`, `powercell.view`, `powercell.edit`, `addmember` verilmemeli |
| 9 | Süreler | Başlangıç 10 dk, bekleme 30 dk | `Starting Power`, `Minimum PowerCell power` |
| 10 | Dünyalar | Yer tutucu | Nether ve End'de bölge olacak mı? |
| 11 | Exploit kapatma | `/c home` anında, `/c dissolve` onaysız | CombatLogX komut engeli, izin kısıtı |
| 12 | Türkçe Java dili | Bilinmiyor | Başlatma dosyası kontrolü ve gerekirse `-Duser.language=en -Duser.country=US` |
| 13 | Görsel tercihler | Hologram açık, boss bar kapalı, animasyon açık | Alt başlık mı boss bar mı |
| 14 | Huni beslemesi ve denetim kaydı | Açık, 15 gün | Korunacak mı? |

---

## 14. Sonraki Aşamada Uygulanacak Çalışma Kuralları

- Her değişiklikten önce mevcut dosyaların yedeği `plugins/_duzenleme-yedekleri/UltimateClaims_<açıklama>_<tarih>/` klasörüne alınır.
- YAML geçerliliği, malzeme adları ve tüm hesaplanabilir değerler yazmadan önce doğrulanır.
- Malzeme adları büyük harf ASCII yazılır; dil dosyası UTF-8 kaydedilir.
- `tr_TR.lang` 162 anahtarın tamamını içerir (kullanılmayan 5 anahtar da uyumluluk için korunur).
- Değişiklikten sonra `/c reload` (veya Bölüm 4'te belirtilen ayarlar için yeniden başlatma) yapılır.
- `ultimateclaims.mv.db` hiçbir koşulda elle düzenlenmez.

---

## 15. Uygulanan Survival Düzenlemesi (13.10.2026)

Bölüm 1–14 eklentinin fabrika durumunu anlatır. Bu bölüm, onaylanan kararlarla yapılan değişiklikleri içerir.

**Onaylanan kararlar:** günde 2 elmas bakım maliyeti, yalnızca Overworld, sahibin yalnızca güvenli ayarları değiştirmesi, arazi başına 16 bölge (chunk).

**Yedek:** `plugins/_duzenleme-yedekleri/UltimateClaims_survival-duzenleme_2026-10-13/` (`config.yml`, `items.yml`, `database.yml`, `locales/en_US.lang`)

### 15.1 config.yml

| Ayar | Eski | Yeni | Gerekçe |
|---|---|---|---|
| `PowerCell Economy Value` | `100` | `0.25` | Günde 1.440 × 0,25 = 360 para. 0,2 ikilik sistemde tam yazılamadığı için bakiye `287.6000000001` gibi görünürdü; 0,25 tam yazılır |
| `Cost Equation` | `DEFAULT` | `NONE` | Para bedeli de eşya gibi bölge sayısından bağımsız olur; menüdeki Yakıt Gücü artık gerçek süreyi gösterir |
| `Max Chunks` | `10` | `16` | Onaylanan sınır |
| `Max Regions` | `2` | `1` | `Chunks Must Touch: true` iken zaten etkisizdi; niyeti açık göstermek için |
| `Disabled Worlds` | `disabled_world` | `world_nether`, `world_the_end` | Kale, bastion ve End şehirleri herkese açık kalır |
| `Invite Timeout` | `30` | `60` | Davete yanıt vermek için 1 dakika |
| `Enable Hoppers` | `true` | `false` | Huniyle otomatik besleme, AFK demir çiftliğiyle arazinin süresiz korunmasını sağlıyordu |
| `Glass Type 1` | `GRAY_STAINED_GLASS_PANE` | `BLACK_STAINED_GLASS_PANE` | Tarif menüsü arka planı |
| `Glass Type 2` | `BLUE_STAINED_GLASS_PANE` | `LIME_STAINED_GLASS_PANE` | Köşe süsleri (eklentinin yeşil kimliği) |
| `Glass Type 3` | `LIGHT_BLUE_STAINED_GLASS_PANE` | `BLACK_STAINED_GLASS_PANE` | Menü arka planı |
| `Language Mode` | `en_US` | `tr_TR` | Türkçe dil dosyası |
| `Dynmap` metinleri | İngilizce | Türkçe | dynmap yüklü değil; ileride kurulursa hazır |

**Bilerek değiştirilmeyenler:** `Default Settings` (PvP ve canavar doğması açık, TNT ve uçuş kapalı; ateş, yaratık tahribatı ve yaprak çürümesi açık ama sahip değiştirebilir), `Starting Power: 10`, `Minimum PowerCell power: -30`, `Max Members: 10`, `Name Character Limit: 25`, hologram açık, boss bar kapalı, denetim kaydı 15 gün.

### 15.2 items.yml

| Yakıt | Kademe | Değer | Günlük İhtiyaç | Haftalık İhtiyaç |
|---|---|---|---|---|
| Demir külçe | Kolay | 90 dk (1,5 sa) | 16 | 112 |
| Elmas | Orta | 720 dk (12 sa) | 2 | 14 |
| Netherit külçe | Zor | 5.760 dk (4 gün) | 0,25 | 1,75 |
| Para | — | 0,25 / dk | 360 | 2.520 |

Oranlar: 1 elmas = 8 demir, 1 netherit = 8 elmas.

**Yeni tarif** (kolay kademe, yeni oyuncular için erişilebilir):

```
Demir  Demir  Demir
Demir  Elmas  Demir
Demir  Demir  Demir
```

Tarif yakıta dönüşür: 8 × 90 + 720 = 1.440 dk (24 sa); yığın sonu kaybıyla 7 × 90 + 720 = 1.350 dk (22,5 sa).

### 15.3 locales/tr_TR.lang

- 162 anahtarın tamamı Türkçe; resmî dil; kullanılmayan 5 anahtar da çevrildi.
- Önek: `ᴀʀᴀᴢɪ ┃` (kalın, `#43B047 → #A8E063` gradyan). Sohbette vurgular `#A8E063`.
- Durum işaretleri: (✔) başarılı, (✖) hata, (⌛) bekleme ve uyarı.
- Menüler yalnızca adlandırılmış renklerle yazıldı (HEX menüde 16 renge düşer). Pencere başlıkları açık gri zemine uygun koyu tonda: `ᴀʀᴀᴢɪ ┃ Ayarlar`.
- Açıklamalarda ayırıcı çizgi 44 boşluk (176 px); en geniş içerik satırı 168 px olduğundan ayırıcılı tüm açıklamalar eşit genişliktedir.
- Terimler: arazi = claim, bölge = chunk, güç çekirdeği = power cell.
- `%role%` kullanan başlık, Türkçe sistem dilindeki `Vısıtor` sorunu nedeniyle sabit metne çevrildi.

### 15.4 LuckPerms İzinleri (konsoldan çalıştırılacak)

```
lp group default permission set ultimateclaims.claim true
lp group default permission set ultimateclaims.unclaim true
lp group default permission set ultimateclaims.show true
lp group default permission set ultimateclaims.invite true
lp group default permission set ultimateclaims.accept true
lp group default permission set ultimateclaims.kick true
lp group default permission set ultimateclaims.ban true
lp group default permission set ultimateclaims.unban true
lp group default permission set ultimateclaims.leave true
lp group default permission set ultimateclaims.lock true
lp group default permission set ultimateclaims.home true
lp group default permission set ultimateclaims.home.auto true
lp group default permission set ultimateclaims.sethome true
lp group default permission set ultimateclaims.name true
lp group default permission set ultimateclaims.recipe true
lp group default permission set ultimateclaims.dissolve true
lp group default permission set ultimateclaims.toggle.firespread true
lp group default permission set ultimateclaims.toggle.mobgriefing true
lp group default permission set ultimateclaims.toggle.leafdecay true
```

**Oyunculara verilmeyecekler:** `addmember`, `fly`, `toggle.pvp`, `toggle.hostilemobspawning`, `toggle.tnt`, `toggle.fly`, `powercell.view`, `powercell.edit`, `admin.*`, `bypass.*`. Chunk sınırı `config.yml`'den (16) gelir; rütbe için `ultimateclaims.maxclaims.<sayı>` verilebilir.

### 15.5 Uygulanmayan veya Sınırlı Kalanlar

- **Menü ikonları (`gui/*.yml`):** Uygulanmadı. Kodda, özelleştirilen sabit düğmelerin menü açılırken adsız eşyaya dönüştüğü ve aynı anahtarı paylaşan düğmelerin (`back`, `visitors`, `tnt`) çakıştığı görüldü.
- **Geri düğmesi:** Eklenti, Geri Dön düğmesinin açıklamasına Çıkış metnini koyar; dil dosyasıyla düzeltilemez.
- **Koda gömülü metinler:** Süre birimleri (`d`, `h`, `m`, `s`), `/c` yardım başlığı ve komut sistemi hataları İngilizce kalır (Bölüm 10.4).
- **Mağaza:** EconomyShopGUI elması 52,5'e satıyor; günde 2 elmas 105 para eder ve para yakıtından (360) ucuzdur. Mağaza dengesi ayrıca ele alınmalıdır.
- **Savaştan kaçış:** CombatLogX'te komut engelleme eklentisi (Cheat Prevention) yüklü değil ve Essentials ışınlanma gecikmesi 0. `/c home` dahil tüm ışınlanmalar savaşta kullanılabilir.
- **Netherit:** Aynı anda 2 veya daha fazla netherit konursa yığın sonu kaybı 1 külçe (4 gün) olur; tek tek koymak kaybı önler (oyunda doğrulanmalı).

### 15.6 Geri Alma

1. Yedek klasöründeki `config.yml` ve `items.yml` dosyalarını `plugins/UltimateClaims/` içine kopyalayınız.
2. `locales/tr_TR.lang` dosyasını siliniz (veya yalnızca `Language Mode: en_US` yapınız).
3. `/c reload` yazınız.
4. İzinleri geri almak için aynı komutları `permission unset` ile çalıştırınız.
