# Gün 6: Menü, lore ve mesaj değişiklikleri

**Tarih:** 2026-11-25
**Kapsam:** `sunucu/plugins/_HardSurvival-Paket/`. Değişiklikler yalnızca `kaynak/generator.py`, yeni `kaynak/menu_sablon.py`
ve `kaynak/denge.yml` (tek alan: Netherit çağ sembolü) üzerinden yapıldı. Paket çıktıları üretici çalıştırılarak oluştu;
hiçbiri elle düzenlenmedi. Canlı config'lere (`sunucu/plugins/<Eklenti>/`) dokunulmadı.
**Kanıt kaynakları:** DeluxeMenus 1.14.1 ve UltimateShop 5.0.2 jar'ları (`javap -c -p -constants`), ConditionalEvents 4.80.1
jar'ı, EssentialsX plugin.yml, canlı config'ler, Paper 26.2 öğe ve ses kayıtları (`kaynak/mc_26_2_esya.txt`,
`kaynak/mc_26_2_ses.txt`, jar'dan çıkarıldı).
**Skill'ler:** `sunucu-metin-kontrolu`, `sunucu-lore-tasarimi`, `sunucu-renk-paleti`, `sunucu-sembol-sozlugu`,
`sunucu-ses-sozlugu`, `sunucu-menu-duzeni`, `sunucu-sohbet-simetri`, `minecraft-piksel-ortalama`. Skill'lerin betikleri
depoya `araclar/` altına olduğu gibi kopyalandı (`kontrol.py`, `px.py`, `slot_kontrol.py`).

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üreticiyi iki kez çalıştırma | `plugins/`, `veri/`, `kurulum/` altındaki 493 dosyanın sha256 listesi aynı: deterministik |
| Temiz üretim (yalnızca `kaynak/` kopyalanıp `SUNUCU_PLUGINS` ile) | Paketle byte düzeyinde aynı |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | 490 dosya, **0 bulgu** |
| `python3 araclar/metin_denetimi.py` (yeni, bu belge §Denetim) | Üreticinin yazdığı dosyalar: **0 hata, 0 uyarı**. Canlıdan türetilen dosyalar: canlıya göre yeni **0 hata, 0 uyarı** |
| `kontrol.py` (skill) `caglar.yml`, `kadim_tezgah.yml` | 0 hata, 0 uyarı |
| `slot_kontrol.py` aynı iki menü | 0 hata, 0 uyarı |
| `px.py blok` `caglar.yml`, `hs-carsi.yml`, 6 dükkân şablonu, `sell_sticks/A.yml` | 0 uyarı. Çağ menüsünde ana öğe blok genişliği 233-250 px (fark 17, tolerans 20); Kadim Tezgâh 235-247 px |
| Gün 2–5 çıktıları | Önceki çıktıdan yalnızca Gün 6 kapsamındaki 14 dosya değişti, 8 dosya eklendi (6 şablon, `hs_mesajlar.yml`, `veri/menu_simetri.csv`) ve 1 dosya silindi (`hs-sablon.yml`). Quests, kasalar, battlepass, ödül menüleri, yutak yamaları, LuckPerms, veri CSV'leri byte düzeyinde aynı. 6 dükkân dosyasındaki 104 ürünün fiyat ve koşul alanları aynı (yalnızca `display-name`, `placeholder` rengi ve `add-lore` değişti) |
| `denge.yml` | Tek değişiklik: `caglar.liste[4].sembol` `✦` → `⬢`. Hiçbir ekonomi değeri değişmedi |
| Canlıda olmayan anahtarda durma | Canlı `tr_TR.yml` içindeki `Satış Fiyatı` çapa satırı silinmiş bir kopyayla denendi: üretici hata verdi, hiçbir dosya yazılmadı |

## Değişiklikler

| Dosya | Ne değişti | Kanıt |
|---|---|---|
| `kaynak/menu_sablon.py` (yeni) | Palet, sembol, ses, small caps, piksel ölçümü, dengeli bölme, lore parçaları, sohbet bloğu, yuva iskeleti, simetri denetimi, 26.2 malzeme ve ses doğrulaması. Deterministik | Skill betiklerinin (`px.py`, `kontrol.py`, `slot_kontrol.py`) kural karşılığı |
| `kaynak/generator.py` (genel) | `Yaz.ignore_aliases` (aynı liste iki yerde kullanılsa da `&id001` yazılmaz); `Kot` (yerleşim satırları her zaman tırnaklı); `yaz(..., genislik)`; `CANLI_GEREKLI` + `UltimateShop/languages/tr_TR.yml`, `AxTrade/config.yml`; `menu_simetri_yaz` (uyarı varsa üretim durur) | — |
| `plugins/DeluxeMenus/gui_menus/hardsurvival/caglar.yml` | 54 yuvalık şablon: bilgi 4, kapat 49, çerçeve ve zemin `priority: 100`, çağlar satır 3'te simetrik (19-21, 23-25), ortada çağ sırası (22), Mühür 40, rehber 38, çarşı 42. Her çağ beş durumla (aşağıda). Skill paleti, sembolleri ve sesleri. Kadim bedeli 570 000 ⛃ `denge.yml`'den | Aşağıdaki DeluxeMenus tablosu |
| `plugins/DeluxeMenus/gui_menus/hardsurvival/kadim_tezgah.yml` | 45 yuvalık şablon: bilgi 4, kapat 40, eşyalar 20, 21, 23, 24. Her eşya hazır (✔) ve yetersiz (✘) olarak iki durumlu; büyü listesi `Enchantments` alanından türetilir | — |
| `plugins/UltimateShop/shop_menu_templates/hs-sablon-hs_*.yml` (6, yeni) | Dükkân sayfası başına şablon; 54 yuvalık iskelet (bilgi 4, geri 45, önceki 48, kapat 49, sonraki 50); boş yuvalar zemin camı, dolmayan son satır ortalı; sayfa okları yalnızca komşu sayfa varsa. Eski `hs-sablon.yml` silindi | UltimateShop eylemleri: `sound`, `open_menu`, `shop_menu`, `close`, `player_command` (jar `objects/actions`) |
| `plugins/UltimateShop/menus/hs-carsi.yml` | Kategori başına bir düğme (5), ortalı; bilgi, geri (`/cag`), kapat; ses her tıklamada önce çalar | — |
| `plugins/UltimateShop/shops/hs_*.yml` | `placeholder` rengi `#FFC94D` (palet `akce`); ürün adı palet vurgusu; **ürün başına `add-lore`** (aşağıda) | `ObjectItem.getAddLore` |
| `plugins/UltimateShop/sell_sticks/A.yml` | Palet, `· ❖ ▸ ➥` düzeni, "sağ tıkla" yerine "sağ tıklayın" (siz hitabı), sondaki boşluk dolgusu kaldırıldı | — |
| `plugins/ConditionalEvents/events/hs_sistem.yml` | Karşılama ortalı iki cümle; ölüm cezası mesajı palet ve uyarı sesiyle; kapı mesajları `(⛓)` ve red sesiyle | — |
| `plugins/ConditionalEvents/events/hs_mesajlar.yml` (yeni) | Bakır Çağı ticaret kilidi reddi (`/pay`, `/axtrade /takas /trade`) ve 12 komut ücreti bildirimi | Aşağıdaki mesaj tablosu |
| `plugins/MythicMobs/mobs/hs_elitler.yml`, `skills/hs_elitler.yml` | Elit adları tehdit rengi ve sözlük sembolleriyle (`♨` Kül Muhafız, `◎` Hiçlik Gezgini, `♛` Çürük Lord); Çürük Lord doğma duyurusu ortalı iki cümle; ölüm ve çağırma mesajları | Sembol sözlüğü katman 7 |
| `plugins/MythicMobs/items/hs_kadim.yml` | Kadim eşya lore'u `· ▸` düzeniyle, sondaki boşluk dolgusu kaldırıldı | — |
| `kaynak/denge.yml` | Netherit çağ sembolü `⬢` | Sembol sözlüğü katman 6 (`✦` kaldırıldı) |
| `01_TASARIM_BELGESI.md`, `00_KURULUM.md` | Netherit sembolü; §14 (menü ve metin); kurulum tablosunda yeni şablon ve CE dosyası | — |

## DeluxeMenus 1.14.1 anahtar doğrulaması (jar)

| Eski kullanım (Gün 2) | Jar kanıtı | Yeni kullanım |
|---|---|---|
| `enchantment_glow: true` | Menü yükleyicisinde böyle bir anahtar **yok** (anahtar listesi: `enchantment_glint_override`, `hide_tooltip`, `item_flags`, `rarity`, `tooltip_style`, `item_model` …). Sessizce yok sayılıyordu | `enchantment_glint_override: true` |
| `hide_attributes: true` | `Option '%s' of item '%s' in menu '%s' is deprecated … Replace it with item_flags: [%s]` | `item_flags: [HIDE_ATTRIBUTES]` (canlı menüler de böyle) |
| `data: basehead-%player_name%` | `basehead-` oyuncu adı değil doku verisi ister (rapor D2). Canlı menüler `head-%player_name%` kullanıyor | `material: head-%player_name%` |
| `open_command` (liste) | `advanced_menu.yml` örneğinde liste var; `register_command` yoksa komut `PlayerCommandPreprocessEvent` ile yakalanıyor (`PlayerListener.onCommandExecute`) | Değişmedi |
| Menü açılış sesi yok | `open_commands` anahtarı yükleyicide var | `open_commands: [[sound] BLOCK_ENDER_CHEST_OPEN]` |
| `[message]`/`[broadcast]` metni | `DeluxeMenusConfig` komut metnini `String.trim()` ile işliyor: **baştaki boşluklar silinir** | Ortalı satırlar `&r` ile başlar (`menu_sablon.sohbet_satiri`); skill'deki "boşluklar renk kodunun önüne" kalıbı DeluxeMenus'te çalışmaz |
| Gereksinimler | `RequirementType` listesi: `has permission`, `has money`, `>=` (`input`, `output`) mevcut | Değişmedi |

## Çağ menüsü: durum varyantları

Her çağ (2-6) aynı yuvada beş öğedir; DeluxeMenus en küçük `priority`'si `view_requirement`'ı sağlayanı gösterir
(son durum koşulsuzdur). Çakıl yalnızca "ulaşıldı" durumundadır.

| priority | Durum | Sembol | Malzeme | `view_requirement` | Tıklama |
|---|---|---|---|---|---|
| 1 | Ulaşıldı | (✔) | `LIME_STAINED_GLASS_PANE` (Kadim: `NETHER_STAR`) | `hs.cag.N` | yok |
| 2 | Hazır | (✔) | `LIME_CONCRETE` | önceki çağ izni + bedel, Ruh, Parça, süre, güç, meslek | Yükselt (ses `ENTITY_PLAYER_LEVELUP`) |
| 3 | Yetersiz | (✘) | `RED_STAINED_GLASS_PANE` | önceki çağ izni + oyun süresi | yok |
| 4 | Bekliyor | (⌛) | `YELLOW_STAINED_GLASS_PANE` | önceki çağ izni | yok |
| 5 | Kilitli | (⛓) | `IRON_BARS` | yok | yok |

"Yetersiz" ile "Bekliyor" ayrımı: süre dolmuşsa eksik olan bedel, güç veya meslektir (✘); süre dolmamışsa beklemek
gerekir (⌛). Kilitli durumda sembol (⛓) çağ kilididir. Reddedilen tıklama `ENTITY_VILLAGER_NO` çalar. `CHAIN` 26.2 öğe
kaydında olmadığı için kilit için `IRON_BARS` seçildi. Kadim satırı: `Yakılır: 570.000 ⛃, 8.000 ✧ ve 48 ⚜.`

Mühür (yuva 40): her kademe için hazır (✔) ve yetersiz (✘), en üstte tamamlandı (✔), en altta Kadim Çağ kilidi (⛓).

## UltimateShop 5.0.2: lore ve yer tutucular

Jar'da doğrulanan lore yer tutucuları (`ModifyDisplayItem`): `{buy-price}`, `{sell-price}`, `{buy-times-player}`,
`{buy-times-server}`, `{sell-times-player}`, `{sell-times-server}`, `{buy-limit-*}`, `{sell-limit-*}`, `{buy-refresh-*}`,
`{sell-refresh-*}`, `{buy-next-*}`, `{sell-next-*}`, `{buy-total-*}`, `{sell-total-*}`, `{last-buy-*}`, `{last-sell-*}`,
`{buy-click}`, `{sell-click}`, `{item-name}`, `{amount}`.

- **Anlık fiyat:** `{buy-price}` ve `{sell-price}` işlem anındaki fiyatı gösterir (canlı genel lore'da zaten var, korundu).
- **Kalan tam fiyat adedi:** böyle bir yer tutucu **yok** (listede kalan adet, ağırlık ya da "sonraki eşik" yok). Ürün
  lore'una bunun yerine üç bilgi yazıldı: yarı ömür (`Her 512 adette fiyat yarıya iner`), taban adedi
  (`0.5 ⛃, 890 adetten sonra`: `H × log2(1 / 0,30)`) ve bugün satılan adet (`{sell-times-player}`). Kalan adet
  oyuncu bu üçünden okuyabilir; dinamik "kalan" satırı UltimateShop'ta mümkün değil. Yer tutucu uydurulmadı.
- **Çağ kilidi:** çağ kilitli ürünlerde `Alış Kilidi › ◆ Demir Çağı ile açılır. (⛓)` satırı ürün lore'unda. Satır herkese
  görünür (jar'da kilit durumuna bağlı etiket yok); alım koşulu sağlanmayınca canlı lore zaten `Alım koşulu karşılanmıyor. (✘)` yazar.
- **Ürün `add-lore`, genel lore'un yerine geçer:** `ObjectItem.getAddLore` öğe düzeyindeki listeyi boş değilse döndürür,
  boşsa `display-item.add-lore` (canlıda `{lang}` → `override-lang.display-item.add-lore`) kullanılır. Bu yüzden
  üretici canlı `languages/tr_TR.yml` satırlarını okur, olduğu gibi korur ve yalnızca ürüne özgü satırları araya ekler.
  Çapa satırı (`Alış Fiyatı`, `Satış Fiyatı`) yoksa üretim durur. Canlı `tr_TR.yml` değişirse üreticiyi yeniden çalıştırın.
- **Free sürüm:** jar'ın `StaticPlaceholder`, özel ve rastgele yer tutucu sınıfları `ERROR: Free Version` döndürüyor;
  `/shop givesellstick` premium işaretli. `sell_sticks/A.yml` free sürümde kullanılamayabilir (SORUNLAR S55).

## Mesajlar (Türkçe, ses sözlüğüne uygun)

| Mesaj | Biçim | Metin | Ses |
|---|---|---|---|
| Karşılama (ilk giriş) | Ortalı, 5 satır (154 px merkez, cümle farkı 8 px) | `ʜᴀʀᴅ sᴜʀᴠɪᴠᴀʟ` / Burada her eşyanın bir emek bedeli vardır. / İlerlemenizi görmek için /cag komutunu yazın. | `BLOCK_NOTE_BLOCK_PLING` |
| Çürük Lord doğdu | Ortalı, 5 satır (fark 11 px) | `çüʀüᴋ ʟᴏʀᴅ` / Gecenin içinden Çürük Lord yükseldi. / Eşyalarınızı toplayıp savaşa hazırlanın. | — |
| Çağ atladı (herkese) | Sola hizalı, tek satır (oyuncu adı değişken) | ▸ Oyuncu artık ◈ Bakır Çağı mensubu. (✔) | `ENTITY_PLAYER_LEVELUP` (atlayana) |
| Bakır Çağı kilidi, para | Sola hizalı, prefix | [ᴇᴋᴏɴᴏᴍɪ] › Para göndermek, ◈ Bakır Çağı ile açılır. (⛓) | `ENTITY_VILLAGER_NO` |
| Bakır Çağı kilidi, takas | Sola hizalı, prefix | [ᴇᴋᴏɴᴏᴍɪ] › Oyuncu takası, ◈ Bakır Çağı ile açılır. (⛓) | `ENTITY_VILLAGER_NO` |
| Komut ücreti | Sola hizalı, prefix, 5 dakikada bir | [ᴇᴋᴏɴᴏᴍɪ] › /home komutunun ücreti 20 ⛃. (ℹ) (12 komut: home, warp, pay, ptime 20; tpa, tpahere, back, hat, enderchest 35; feed 70; repair, heal 360) | — |
| Ölüm bedeli | Sola hizalı, prefix | [ᴇᴋᴏɴᴏᴍɪ] › Ölüm bedeli olarak bakiyenizin %3'ü yandı. (⚠) | `BLOCK_BELL_USE` |
| Çağ kapıları | Eylem çubuğu | Nether kapısı, ◆ Demir Çağı ile açılır. (⛓) | `ENTITY_VILLAGER_NO` |
| Çağ ve tezgâh reddi | Sola hizalı, prefix | [ᴇᴋᴏɴᴏᴍɪ] › Gereksinimler karşılanmıyor. (✘) / Kadim Tezgâh, ⚜ Kadim Çağ ile açılır. (⛓) | `ENTITY_VILLAGER_NO` |

- Oyuncu adı içeren herkese açık satırlar ortalanmaz (ad 3-16 karakter, ortalama kayar); en uzun 16 karakterlik adla ölçülür
  ve 320 px'i geçerse üretim durur.
- Komut ücretlerinin tutarı `denge.yml → yutaklar.essentials.komut_oran × W(3)` hesabından gelir (Gün 4 yamasıyla aynı sayı).
  Komut adları EssentialsX plugin.yml'den, AxTrade takma adları canlı `config.yml`'den okunur.
- **Atlanan kilitler:** `pa.purchase`, `pa.bid`, `notbounties.set`, `notbounties.whitelist`. Bu izinler `/pauction` ve
  `/bounty` alt komutlarına bağlı, ana komut serbest olduğu için ConditionalEvents ile engellenemez; eklentilerin kendi
  Türkçe izin mesajı çıkar (SORUNLAR S57).
- `/repair all` ücreti (1 100 ⛃) ayrıca bildirilmez; komut argümanı değişken adının jar'da doğrulanmadığı için yazılmadı.

## Denetim (`sunucu-metin-kontrolu`)

Skill'in betiği yalnızca menü dosyalarını (`lore`, `display_name`, `menu_title`, `[message]`) ve `--tum` kipinde bütün
metin değerlerini okur; `--tum` formül, komut ve ayar değerlerini de cümle saydığı için paket config'lerinde yüzlerce
yanlış alarm veriyor (ör. `eco give {player} 20` "nokta yok"). Bu yüzden **`araclar/metin_denetimi.py`** yazıldı: aynı
`kontrol.check_line` kurallarını yalnızca oyuncu metni anahtarlarına uygular (`lore`, `add-lore`, `display-name`, `name`,
`Display`, `title`, `[message]`/`[broadcast]`, ConditionalEvents mesaj eylemleri, MythicMobs `message{m=…}`).

| Grup | Dosya | Hata | Uyarı |
|---|---|---|---|
| Üreticinin yazdığı (DeluxeMenus `hardsurvival/`, UltimateShop, ConditionalEvents, MythicMobs, Jobs meslekleri) | tamamı | **0** | **0** |
| Canlıdan türetilen (Quests, ExcellentCrates, battlepass, ödül menüleri, ODailyQuests, AxAFKZone, ChatGames …) | tamamı | canlıya göre yeni **0** | yeni **0** |

Canlıdan türetilen dosyalarda üretici yalnızca sayıları değiştirir; canlı metin biçimi bu denetimin konusu değildir ve
değiştirilmedi (kural: canlı dosyaya yalnızca değişen yapraklar yazılır). Canlı metinde zaten bulunan bulgular
(**126 hata, 210 uyarı**), gerekçeleriyle:

| Bulgu | Sayı | Gerekçe |
|---|---|---|
| ODailyQuests `description` satırları: "cümle sonunda nokta yok", başlıkta `·` | 120 hata | Canlı görev açıklamaları; üretici yalnızca `reward.amount` ve ⛃ lore satırını değiştirir |
| AxAFKZone `ꜱ`, `ꜰ` small caps glifleri | 6 hata | Canlı `afk.yml` metni; üretici yalnızca ödül miktarını değiştirir |
| Battlepass ve ödül menüleri: palet dışı `#F7B450` ("Ödül N") | 176 uyarı | Canlı menü başlıkları; üretici yalnızca `&#FF77FF<N> &#FFC94D⛃` satırlarını eşler |
| ExcellentCrates önizleme adları | 33 uyarı | Canlı kasa metni |
| AxTrade `currencies.yml` | 1 uyarı | Canlı |

Ayrıca bilerek bırakılanlar: menü başlığı `&8Çağlar` normal harflidir (izinli small caps kümesinde `ğ` yok); `souls.yml`
ve `parca.yml` `Format` değerleri renk kodu içermez (`%amount% ✧`): başka eklentiler bu biçimi kendi renkleriyle
kullandığı için değiştirilmedi (denetim bu anahtarı oyuncu metni saymaz).

## Doğrulanamayanlar

- **Oyun içi test yapılmadı.** DeluxeMenus ve UltimateShop davranışları jar bytecode'undan ve canlı dosyalardan.
- UltimateShop koşul etiketlerinin (`@a`, `@b` …) anlamı canlı dil dosyasındaki kullanımdan çıkarıldı (`@a` alış fiyatı
  var, `@b` satış fiyatı var); eklenen satırlar yalnızca bu iki etiketi kullanır. Lambda gövdeleri çözülmedi.
- ConditionalEvents: `%main_command%` ve `player_command` olay türü jar örnek dosyasından; `%player_has_permission_…%`
  ve `%vault_eco_balance%` PlaceholderAPI `Player` ve `Vault` ekspansiyonlarını ister (mevcut `hs_sistem.yml` zaten
  kullanıyordu). Bildirimin `cooldown: 300` ile 5 dakikada bir çıktığı oyunda denenmedi. CE `message:` eyleminin baştaki
  `&r` + boşluğu koruduğu ve MythicMobs `message{m="…"}` içindeki boşlukların silinmediği denenmedi.
- Ortalama ±3 px kayabilir; small caps ve `⛃ ✧ ⚜ ⛓ ⌛` gibi glifler 6 px varsayımıyla ölçülür; yer tutucu 30 px sayılır
  (gerçek değer oyuncuya göre değişir). Bedrock (Geyser) ve sohbet genişliğini değiştirmiş oyuncularda ortalama kayar.
- `⛃ ✧ ⚜ ⛓ ⌛ ⬢ ♨ ◎ ♛` glifleri oyunda `/tellraw @s "…"` ile görünürlük testinden geçmedi (sözlük onaylı, yeni sembol yok).
- Çağ yükseltme düğmesi `has money` ve `>=` gereksinimlerini aynı anda sınar; `[takemoney]` Vault gerektirir (mevcut).

## Elle uygulanacaklar

- Paketten kopyalama: `00_KURULUM.md` §3 tablosu güncellendi (6 şablon, `hs_mesajlar.yml`). Eski `hs-sablon.yml`'i silin.
- `/dm reload`, `/shop reload`, `/ce reload`.
- Karar bekleyen: `pa.purchase`/`pa.bid`/`notbounties.*` için özel mesaj (S57); `sell_sticks` free sürümde (S55).
