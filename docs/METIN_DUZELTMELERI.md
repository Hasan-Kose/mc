# Canlı metin düzeltmeleri (S59)

Kaynak: `SORUNLAR.md` S59 (canlı metinde 126 hata / 210 uyarı) ve `docs/GUN6_MENU_METIN.md`. Canlı dosyalara dokunulmadı; düzeltilmiş kopyalar
`sunucu/plugins/_HardSurvival-Paket/duzeltmeler/<aynı göreli yol>` altındadır. Sayılar `araclar/metin_denetimi.py` kurallarıyla
(`lib` yardımcısı: aynı `kontrol.check_line`), canlı dosya ile düzeltilmiş kopya karşılaştırılarak alındı.

Not: `metin_denetimi.py` yalnızca `lore`, `display_name`, `name`, `title`, `[message]` gibi anahtarlara bakar. S59'daki 126 sayısı yalnızca
paketle karşılaştırılan dosyalar içindi; canlı klasörün tamamı taranınca çok daha fazla bulgu çıktı (aşağıda "kapsam").

## Yapılan düzeltmeler

Sütunlar: dosya | önce hata / uyarı | sonra hata / uyarı | anahtar kümesi ve yer tutucular canlıyla aynı mı.

| Dosya | Önce | Sonra | Aynı yapı |
|---|---|---|---|
| `AT-PinataParty/config.yml` | 0 / 0 | 0 / 0 | evet |
| `AT-PinataParty/lang/tr_TR.yml` | 1 / 0 | 0 / 0 | evet |
| `AuraSkills/menus/abilities.yml` | 31 / 21 | 17 / 21 | evet |
| `AuraSkills/menus/leaderboard.yml` | 5 / 0 | 4 / 0 | evet |
| `AuraSkills/menus/level_progression.yml` | 78 / 26 | 58 / 26 | evet |
| `AuraSkills/menus/skills.yml` | 33 / 10 | 17 / 10 | evet |
| `AuraSkills/menus/sources.yml` | 11 / 4 | 6 / 4 | evet |
| `AuraSkills/menus/stat_info.yml` | 47 / 10 | 37 / 10 | evet |
| `AuraSkills/menus/stats.yml` | 15 / 5 | 11 / 5 | evet |
| `AuraSkills/messages/messages_tr.yml` | 75 / 0 | 5 / 0 | evet |
| `AxAFKZone/zones/afk.yml` | 8 / 0 | 1 / 0 | evet |
| `AxTrade/guis.yml` | 28 / 10 | 1 / 10 | evet |
| `BackpackPlus/localization/tr.yml` | 27 / 28 | 2 / 23 | evet |
| `Bloons/balloons/color_pack_example.yml` | 11 / 6 | 5 / 6 | evet |
| `Bloons/config.yml` | 2 / 0 | 0 / 0 | evet |
| `ChatColor2/gui.yml` | 15 / 17 | 1 / 17 | evet |
| `ChatColor2/old-gui.yml` | 24 / 36 | 7 / 36 | evet |
| `ChatGames/games/multiple-choice-orta.yml` | 0 / 0 | 0 / 0 | evet |
| `ChatGames/games/multiple-choice-zor.yml` | 0 / 0 | 0 / 0 | evet |
| `ChatGames/games/multiple-choice.yml` | 0 / 0 | 0 / 0 | evet |
| `ChatGames/games/trivia-orta.yml` | 0 / 0 | 0 / 0 | evet |
| `ChatGames/games/trivia-zor.yml` | 0 / 0 | 0 / 0 | evet |
| `ChatGames/games/trivia.yml` | 0 / 0 | 0 / 0 | evet |
| `DeluxeMenus/gui_menus/coinshop/tags.yml` | 6 / 34 | 2 / 38 | evet |
| `DeluxeMenus/gui_menus/tags/tags_texts_1.yml` | 20 / 187 | 8 / 199 | evet |
| `DeluxeMenus/gui_menus/warps/warps.yml` | 38 / 14 | 0 / 14 | evet |
| `EternalTags/tags.yml` | 75 / 0 | 0 / 0 | evet |
| `EvenMoreFish/gui/journal/fish.yml` | 19 / 0 | 3 / 0 | evet |
| `EvenMoreFish/gui/sell/confirm.yml` | 12 / 4 | 10 / 4 | evet |
| `Jobs/locale/messages_tr.yml` | 0 / 1 | 0 / 1 | evet |
| `LagFixer/config.yml` | 0 / 0 | 0 / 0 | evet |
| `LagFixer/modules/LagShield.yml` | 0 / 0 | 0 / 0 | evet |
| `NotBounties/settings/databases.yml` | 0 / 0 | 0 / 0 | HAYIR |
| `ODailyQuests/quests/easy.yml` | 40 / 0 | 0 / 0 | evet |
| `ODailyQuests/quests/hard.yml` | 40 / 0 | 0 / 0 | evet |
| `ODailyQuests/quests/medium.yml` | 40 / 0 | 0 / 0 | evet |
| `PlayerWarps/categories.yml` | 16 / 0 | 0 / 0 | evet |

Toplam (bu tablodaki 35 dosya): hata 717 -> 195, uyarı 413 -> 424 (uyarı artışı açıklaması aşağıda). `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket/duzeltmeler` -> 0 bulgu.
Her dosyada anahtar kümesi (yol + liste uzunluğu) ve yer tutucu çokluğu (`%..%`, `{..}`, `<..>`) canlıyla aynıdır; satır sonları (CRLF/LF) korunmuştur.
`Jobs/locale/messages_tr.yml` için `metin_denetimi` bu anahtarları okumadığından sayı değişmez; düzeltme aşağıdaki "örnek" satırındadır.

## Örnek düzeltmeler

| Düzeltme türü | Önce | Sonra | Dosyalar |
|---|---|---|---|
| Yasak small caps glifi | `ᴠᴇʀɪᴍʟɪ ʜᴀꜱᴀᴛ` / `ᴀꜰᴋ ʜᴀᴠᴜᴢᴜ` | `ᴠᴇʀɪᴍʟɪ ʜᴀsᴀᴛ` / `ᴀғᴋ ʜᴀᴠᴜᴢᴜ` (`ꜱ`->`s`, `ꜰ`->`ғ`) | AuraSkills messages_tr + menüler, AxAFKZone, AxTrade, ChatColor2, DeluxeMenus tag önizlemeleri, AT-PinataParty, Bloons, ChatGames, Jobs |
| Yasak glif `ᴡ` (başlıkta) | `ᴀʀᴇɴᴀ ᴡᴀʀᴘɪ` | `ᴀʀᴇɴᴀ ɴᴏᴋᴛᴀsı` (sözlük: warp = ışınlanma noktası; ortalama için 1 baştaki boşluk silindi) | DeluxeMenus warps.yml |
| Başlıkta `â` | `ᴅüᴋᴋâɴʟᴀʀ` | `ᴅüᴋᴋᴀɴʟᴀʀ` | PlayerWarps categories.yml |
| Başlık satırı noktasız | `· Kolay Görev ·` | `Kolay Görev.` (süs noktaları kaldırıldı) | ODailyQuests (30), PlayerWarps, warps |
| `❖` başlığında `·` | `· ❖ ɢöʀᴇᴠ ʜᴇᴅᴇғɪ ❖ ·` | `❖ ɢöʀᴇᴠ ʜᴇᴅᴇғɪ ❖` (iki yan simetrik) | ODailyQuests (60), PlayerWarps, warps |
| Tırnaklı özdeyiş | `&o"Sabırlı balıkçı sepetini doldurur."` | `&oSabırlı balıkçı sepetini doldurur.` (italik kaldı, tırnak çıktı; cümle `.` ile bitiyor) | ODailyQuests (30), PlayerWarps, warps |
| Cümle sonu noktası | `Tutulan: {times-caught}x` / `Yok` | `…x.` / `Yok.` | EvenMoreFish, EternalTags (75 etiket açıklaması), AxTrade, AuraSkills, BackpackPlus |
| Sembol yeri | `Onay › (⌛) Bekleniyor.` | `Onay › Bekleniyor. (⌛)` | AxTrade guis.yml |
| Sen -> siz | `sol tıkla` / `SHIFT + sağ tıkla` | `sol tıklayın` / `SHIFT + sağ tıklayın` | BackpackPlus tr.yml |
| Kaldırılan sembol | `❌` | `✘` | BackpackPlus tr.yml |
| Çevrilmemiş İngilizce | `ʏᴏᴜ ᴄᴀɴ ᴊᴏɪɴ ᴍᴀxɪᴍᴜᴍ ᴏꜰ ᴏɴʟʏ 3 ᴊᴏʙꜱ` / `ᴄᴀɴ'ᴛ ʀᴇᴊᴏɪɴ ᴛʜɪꜱ ᴊᴏʙ. ᴡᴀɪᴛ [time]` | `En fazla 3 mesleğe katılabilirsiniz.` / `Bu mesleğe şu an yeniden katılamazsınız. Beklemeniz gereken süre: [time]` | Jobs locale/messages_tr.yml |

## Düzeltilmeyenler ve nedenleri

| Konu | Neden |
|---|---|
| ExcellentCrates `lang/lang_tr.yml` (224 hata / 225 uyarı) ve `messages_tr.yml` (578 / 423) | Hataların neredeyse tamamı yalnızca yöneticinin gördüğü Editor arayüzü (`Editor.*`): değer satırları (`» Durum: %x%`), `%costs%` gibi tek yer tutucu satırları ve iki satıra sarılmış cümle parçaları. Parça sonuna nokta eklemek cümleyi bozar. `engine.yml` `Language: tr` olduğundan etkin dosya `lang_tr.yml`; `messages_tr.yml` büyük olasılıkla eski/yedek kopyadır (doğrulanmadı). Oyuncuya görünen kısım (`UI.Costs…`) yalnızca yer tutucu satırlarıdır. Mekanik düzeltme önerilmez. |
| ExcellentCrates diğer dosyalar (`milestones`, `previews`, `ui/…`, `openings`, `_lore-yedek-*`), kullanılmayan diller (`lang_en/cn/tw/es/fr/it/pl`) | Aynı gerekçe (`%empty-if-above%` gibi satırlar) ya da kullanılmayan dil: dokunulmadı. |
| UltimateShop `menus/*.yml`, `search_menus`, `buy_more_menus`, `item_sell_menus` | Lore satırları `{lang:...}` yer tutucusu; gerçek metin `languages/tr_TR.yml` içinde ve o dosyada bulgu yok. `languages/en_US` vb. kullanılmıyor (`language: tr_TR`). |
| ConditionalEvents `config.yml` (8 hata) | Komut çıktıları (`&bEmojiler: &e1/4`, `%rp_store%`, `ʀᴜʜ: %…%` değer satırı); cümle değil. |
| AuraSkills menüleri: kalan hatalar | Çoğu `{{back}}` (AuraSkills şablon yer tutucusu, rol etiketi değil) ve satırlara bölünmüş cümle parçaları. Parça sonuna nokta eklenmedi. |
| AuraSkills `messages_tr.yml` kalan 5 | `ğ` içeren (`ʙᴀğışıᴋʟıᴋ`, `sᴀğʟıᴋ`, `ᴅᴇğᴇʀɪ`, `ᴀğᴀç`) ve `x` içeren (`xᴘ`) küçük büyük harf sözcükleri: small caps karşılığı yok; `ɢ` kullanımı kuralca hata. İsimlerin görünümü bozulmasın diye bırakıldı (karar gerekir). Aynı neden: ChatColor2 `ʜᴇx`, `ᴇğɪᴋ`, `ɢöᴋᴋᴜşᴀğı`. |
| DeluxeMenus etiket önizlemeleri: `✦`, `♣`, `⛧` vb. | Etiketin kendi süsü (kozmetik); önizleme gerçek etiketle (EternalTags `tags.yml`) aynı olmalı. `✦` değişikliği iki yerde birlikte yapılmalı (karar gerekir). `ꜱ`->`s` değişikliğinin yan etkisi: gradyan etiketlerde her harf ayrı renkte olduğundan harf renkleri artık "palet dışı" uyarısı sayılıyor (+12 uyarı); bu yanlış alarmdır. |
| BackpackPlus kalan 2 hata | `%[(isCraftable == true)…]%` ifade satırı (`Üretilebilir: [✔]`); ifade içine nokta eklenemez, `(✔)` biçimi için sözdizimi denenmedi. |
| ChatColor2 `old-gui` tek kelimelik etiketler (`ᴋᴜʟʟᴀɴıʟᴀᴍᴀᴢ`, `ꜱᴇçɪʟɪ`) | Düğme durum adı; nokta konmadı. |
| EvenMoreFish `gui/main.yml`, `journal/fish.yml`, `sell/confirm.yml` kalan hatalar | Satırlara bölünmüş cümle parçaları ve başlıklar (`Balık Dükkânı`). |
| Renk/kontrast, palet dışı renk, `➠ ♣ ✦` sembol uyarıları, piksel uyarıları | Menü renk tasarımı değişikliği gerektirir; anlam koruma ve "yalnızca görünen değerler" kuralıyla bırakıldı. BackpackPlus `tıklayın` uzunluğu nedeniyle 3 satırın piksel uyarısı biraz arttı. |
| Jobs `messages_tr.yml` geri kalanı | `sen` hitabı (`mesleğindesin`, `tıkla`) çok sayıda; `metin_denetimi` bu anahtarları okumuyor. Ayrı yama olarak yapılabilir. |
| Essentials `messages_tr.properties`, CombatLogX `tr_tr.lang.yml` | `kontrol.py --tum`: Essentials 0 hata (28 uyarı: çok satırlı iletiler tek satır ölçüldüğü için yanlış piksel alarmı), CombatLogX 0 hata/0 uyarı. Değişiklik gerekmedi. AuthMe klasörü yok. |
| AxSellwands, LagFixer, NotBounties, kaynak/, paket plugins/, sunucu kökü | Görev kuralı gereği dokunulmadı (başka ajan). |

## Kapsam ve kalanlar

Canlı klasörün tamamı (paket hariç) taranınca 3.280 hata ve 3.643 uyarı çıktı (SORUNLAR.md S59 yalnızca paketle eşleşen dosyaları saymıştı); bunların büyük kısmı kullanılmayan dil dosyaları (ExcellentCrates `lang_*`, UltimateShop
dil dosyaları, AuraSkills `messages_en`, UltraCosmetics `messages_en`, BackpackPlus `eng.yml`) ve yukarıdaki yöneticiye dönük Editor metinleridir.
Ele alınmayan, ilerde bakılabilecekler: `ExcellentCrates/_lore-yedek-20261119/` (yedek), Jobs `sen` hitabı, VotingPlugin ve ChatGames `messages.yml`
(`--tum` kipinde yanlış alarmlı), Skript dosyaları, MiniMOTD `main.conf` (YAML değil).

Uygulama: ilgili eklentiyi durdurun veya yeniden yükleyin, dosyayı `plugins/<aynı göreli yol>` üzerine kopyalayın (`/dm reload`, `/aureliumskills reload` vb.).
Oyun içinde denenmedi.

## 2. tur

Kapsam: önceki turda "bırakılanlar" olan ExcellentCrates `lang_tr.yml`, `ğ`/`x` içeren small caps sözcükler ve Jobs `sen` hitabı. Canlı dosyalara dokunulmadı; düzeltmeler `duzeltmeler/<aynı göreli yol>` altındadır. Etiket önizlemelerindeki `✦` kararı kullanıcıda olduğundan değişmedi.

| Dosya | Hata önce / sonra | Uyarı önce / sonra | Not |
|---|---|---|---|
| `ExcellentCrates/lang/lang_tr.yml` (yeni kopya) | 224 / 34 | 225 / 225 | etkin dil dosyası (`engine.yml` `Language: tr`) |
| `AuraSkills/messages/messages_tr.yml` | 5 / 0 | 0 / 0 | `ğ`/`x` içeren 5 ad |
| `ChatColor2/gui.yml` | 1 / 0 | 17 / 17 | `ʜᴇx` |
| `ChatColor2/old-gui.yml` | 7 / 0 | 36 / 38 | `ᴅᴇğɪşᴛɪʀᴍᴇᴋ`, `ʜᴇx`, `ᴇğɪᴋ`, `ɢöᴋᴋᴜşᴀğı` (2), nokta |
| `Jobs/locale/messages_tr.yml` | (denetim bu anahtarları okumaz) | 1 / 1 | `sen` -> `siz`, yaklaşık 110 satır |

`metin_denetimi.py` paket toplamı: canlıya göre yeni hata 1 -> 0. `yaml_denetimi.py duzeltmeler` -> 0 bulgu. Beş dosyada da anahtar kümesi ve yer tutucular (`%..%`, `{..}`, `<key:..>`, `[..]`) canlıyla aynıdır (betikle). Satır sonları korunmuştur (`ChatColor2/gui.yml` CRLF).

### ExcellentCrates `lang_tr.yml`

- Değer satırlarının sonuna nokta kondu (`» Durum: %inspection%.`, `● Etkin: %x%.`). Nokta rengi satırın kendi rengindedir, yer tutucunun içine girmez. Tuş/kimlik değerleri (`Kimlik`, `Yetki`) editörde noktayla görünür; yalnızca yöneticinin gördüğü Editor arayüzüdür. `UI.Costs.Option.Unavailable` (oyuncuya görünür) `BU BEDELİ KARŞILAYAMIYORSUNUZ.` oldu.
- Satırlara bölünmüş cümle parçaları, anlamı koruyarak iki ayrı cümleye çevrildi. Örnek: `Bir eşyayı bu düğmeye bırakarak` / `kasa eşyasını değiştirin.` -> `Bir eşyayı bu düğmeye bırakın.` / `Kasa eşyasını değiştirebilirsiniz.` Beş listede satır sayısı azaldı (`CostOptions` x2, `MassMode`, `Milestones`, `SetPlaceholders`).
- `(geri alınamaz)` ve `(belgelere bakın)` ekleri: nokta ya içeriğe (`işlem geri alınamaz.`) ya da parantezin sonuna taşındı. `Adım 1` başlıkları `Adım 1:` oldu. `✔` madde satırlarına nokta kondu.
- `Editor.Item.Reward.Weight.Lore` satır 4 `nadirliği ayarlar.` önceki satırın kopyasıydı (çeviri hatası); `Ağırlık arttıkça çıkma şansı da artar.` yapıldı (kaynak: `lang_en.yml`'deki aynı anahtar).
- Kalan 34 hata yalnızca tek yer tutucudan oluşan satırlardır (`%crate_description%`, `%empty-if-above%`, `%costs%`, `%inspection_*%`, `%crate_key_ids%` ...): eklenti bunları çok satırlı içerikle değiştirir veya siler, nokta eklenemez. Bunlar dışında hata kalmadı.
- `messages_tr.yml` (578 hata) ve kullanılmayan diller yine dokunulmadı.

### Small caps ve `ğ`

Small caps alfabesinde `ğ` ve `x` yoktur; sembol sözlüğünde karşılığı bulunmaz. `ɢ` kullanımı "ğ -> ɢ" hatasıdır (betik: karışık yazı). Bu yüzden sözcüğün tamamı düz harfe çevrildi, çevresindeki small caps korundu:

| Önce | Sonra | Yer |
|---|---|---|
| `ʙᴀğışıᴋʟıᴋ`, `sᴀğʟıᴋ`, `ᴀğᴀç ᴅᴇᴠɪʀɪᴄɪ`, `şᴀɴs ᴅᴇğᴇʀɪ`, `xᴘ ᴅöɴüşᴛüʀüᴄü` | `bağışıklık`, `sağlık`, `ağaç ᴅᴇᴠɪʀɪᴄɪ`, `şᴀɴs değeri`, `xp ᴅöɴüşᴛüʀüᴄü` | AuraSkills messages_tr |
| `ʜᴇx ʀᴇɴᴋʟᴇʀɪ ɢösᴛᴇʀ` / `ʜᴇx ʀᴇɴᴋʟᴇʀ ʏᴀʟɴıᴢᴄᴀ` | `hex ...` | ChatColor2 gui, old-gui |
| `ᴇğɪᴋ` | `eğik` | old-gui |
| harf harf renkli `ɢöᴋᴋᴜşᴀğı` (2 yer) | `gökkuşağı` düz harf, her harfin rengi aynı kaldı | old-gui |
| `ᴅᴇğɪşᴛɪʀᴍᴇᴋ ɪçɪɴ ᴛıᴋʟᴀʏıɴ.` | `ᴇᴛᴋɪɴʟᴇşᴛɪʀᴍᴇᴋ ɪçɪɴ ᴛıᴋʟᴀʏıɴ.` (`ğ`'siz eşanlamlı; `ᴇᴛᴋɪɴ.` durumunun karşıtı) | old-gui |
| `ᴅᴇᴠʀᴇ ᴅışı` | `ᴅᴇᴠʀᴇ ᴅışı.` | old-gui |

Görünüm notu: düz harfli sözcük small caps adın içinde biraz büyük durur. Alternatif, adın tamamını düz harfe çevirmektir (karar gerekir). Sözlükte `ğ` karşılığı eklenirse bu satırlar yeniden ele alınabilir. `ChatColor2` `title: '%hotʜᴇx ʀᴇɴᴋʟᴇʀ'` yalnızca glif denetimine tabidir, bulgu yok, değişmedi.

### Jobs `sen` -> `siz`

`locale/messages_tr.yml` içindeki ikinci tekil kişi kipleri ikinci çoğul kişiye çevrildi (sunucu hitap kuralı `siz`, bkz. betikteki `SEN_HITAP`): `tıkla` -> `tıklayın` (12), `katılamazsın` -> `katılamazsınız`, `kazandın` -> `kazandınız`, `emin misin?` -> `emin misiniz?`, `yetkin/puanın/paran/seviyen/Envanterin` -> `yetkiniz/puanınız/paranız/seviyeniz/Envanteriniz`, `XP'n` -> `XP'niz`, `gir/bas/yaz/seç` emirleri -> `girin/basın/yazın/seçin` vb. Komut yardım satırları (`Baktığınız bloğun...`) da aynı biçime çekildi. `her mesleğin neyin karşılığında` gibi tamlayan `-in` ekleri değiştirilmedi. Üç small caps başarı iletisi (`ᴋᴀᴛıʟᴅıɴıᴢ`, `ᴀʏʀıʟᴅıɴıᴢ`, `ᴜʟᴀşᴛıɴıᴢ`) de `siz` oldu; bunlardaki `ğ` (`ᴍᴇsʟᴇğɪ...`) betik tarafından okunmadığı için bırakıldı. İşaretçi anahtar ve `%..%`/`[..]` yer tutucularına dokunulmadı.

Uyarı sayısı notu: `metin_denetimi.py` canlıya göre farkı konum anahtarıyla eşlediği için `lang_tr.yml` (liste uzunlukları değişti) ve `old-gui.yml` (düz harfli sözcükler gradyan dışı renk sayıldı, +2) uyarı sayısını biraz artırmış gösterir (62 -> 75); `lang_tr.yml` toplam uyarısı 225'te aynı kalmıştır.
