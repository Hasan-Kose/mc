# Kararların uygulanması (26.11.2026)

Kullanıcı "devam" dedi: `docs/SONRAKI_ADIMLAR.md` §1'deki **önerilen** seçenekler paket içinde uygulandı. Canlı config'lere
(`sunucu/plugins/<Eklenti>/`) dokunulmadı, `araclar/` altına betik yazılmadı. Her karar `kaynak/denge.yml → kararlar` içinde
tek satırdır; satırı "eski" değerine çevirip `python kaynak/generator.py` (ve `python kaynak/egriler.py`) çalıştırmak eski
hâli geri getirir (aşağıdaki geri alma denemesine bakın). Dokunulmayanlar: Geçiş (`docs/GECIS.md`), S25 (rütbe ödülü × 1,5
kalır), S47.

Kanıt: jar bayt kodu (`javap`, `scratchpad/jars/`): UltraCosmetics 3.16, PlayerAuctions 1.34.2, NotBounties 1.22.37,
BetterRTP 3.6.13. Oyun içi test yapılmadı; duman testi adımları `00_KURULUM.md` §7 (41, 42, 45, 47, 51–53, 57–60).

## Özet tablo

| Karar | Uygulanan | Geri alma anahtarı (`denge.yml → kararlar`) | Etki |
|---|---|---|---|
| **S26** | `CrazyVouchers/codes/Starter-Money.yml → voucher-code.options.enabled: false` (canlıdan türetilir, yalnızca bu anahtar ve önceki ödül ölçeklemesi) | `S26_baslangic_kodu_acik: false` → `true` | Alt hesapla kod tekrarı kapandı. Simülasyon: başlangıç kodu kaynağın %0,1'i → 0; son 10 gün oranı +0,004 (senaryo) |
| **S44** | `Essentials/config.YAMA.yml → min-money: 0` (değiştir notuyla); LuckPerms `lp group default permission set essentials.eco.loan false`; kurulumda `lp search essentials.eco.loan` adımı | `S44_essentials_min_para: 0` → `null` (yamaya yazılmaz, canlı -10000 kalır) | Borçlanma ile para basma (10 000 ⛃/hesap) kapandı. Modellenmedi |
| **S38 (b)** | LuckPerms: `cag-2`'ye `essentials.pay` verilmez, `unset` satırı eklenir (default'ta `false` kalır). CE: `/pay` ve `/epay` reddi iki olay: Bakır+ "Para aktarımı için takas kullanın: /takas." · Çakıl "/pay kapalı; takas ◈ Bakır Çağı ile açılır." (yalnızca `essentials.pay` izni olmayanlar; yetkili kullanabilir, ücret bildirimi yalnızca ona). Çağ menüsü ve rehber metni "takas, mezat ve kelle ödülü" | `S38_pay_kaldir: true` → `false` | Vergisiz büyük aktarım yolu kapandı (takas %5). Statik bütçe: `/pay` sabit ücreti (saatte 0,1 × 20 ⛃) yutaktan çıktı, Demir oranı 0,80 → 0,79. Simülasyon: aktarım hacmi modellenmediği için yalnızca ücret kalkar; büyüme 0,380 → 0,379 (senaryo) |
| **S40 (a)** | `Essentials/config.YAMA.yml → sethome-multiple.default: 2` ("DEĞİŞTİRİN" notuyla; guardian/champion/warlord korunur) | `S40_ev_varsayilan: 2` → `null` | Çakıl ev sınırı (2) etkili olur; mevcut 3. ev silinmez, yenisi kurulamaz. `/home` ücreti ev sayısından bağımsız |
| **S43** | `BetterRTP/config.YAMA.yml`: canlı `guardian` / `champion` grupları Cooldown'ları korunarak `Priority` 7 / 8 ve `Price` (W(3): `world` 540, `world_nether` 1 100) ile yeniden yazılır; çağ grupları değişmedi. `world_the_nether` girdileri (fiyat oranı yok) olduğu gibi | `S43_rtp_rutbe_oncelik: {guardian: 7, champion: 8}` → `{}`; fiyat çağı `S43_rtp_rutbe_fiyat_cagi: 3` | Rütbeli oyuncunun kısa bekleme süresi korunur. Grup oyuncunun çağını bilemez: rütbeli oyuncu her çağda referans çağ (Demir) fiyatını öder (Çakıl'da 230 yerine 540, Netherit'te 1 300 yerine 540 ⛃). RTP kaynağın %1,3'ü; etki önemsiz |
| **S39** | `UltraCosmetics/config.yml` (yeni çıktı, canlıdan türetilir): `Attribute-Bonus.EMOTES.GENERIC_ARMOR` ve `HATS.GENERIC_ARMOR` 2 → 0 | `S39_kozmetik_zirh: {EMOTES: 0, HATS: 0}` → `{EMOTES: 2, HATS: 2}` | Para ile satılan şapka/emote +2 zırh vermez (§1 ilke 3). **`Attribute-Bonus: {}` bilerek yazılmadı**, aşağıya bakın |
| **S27** | `MythicMobs/mobs/bosses.yml` (yeni çıktı, `canli_yol` ile temel): `souls give <trigger.name>` 4 000 → **300** (boss_1), 5 000 → **500** (boss_2); son vuruşa | `S27_boss_ruh: {boss_1: 300, boss_2: 500}` → `{boss_1: 4000, boss_2: 5000}` | Para ve ilerleme değişmez. Simülasyon: boss Ruh payı %47,2 → %7,1; en zengin 10 oyuncunun Ruh payı %40,1 → %22,7 |
| **S30** | `AT-PinataParty/config.yml → pinata.hit-chance` 1,5 → **10,0**; katılımcı başına beklenen değer 58,5 → 110,4 ⛃. Bütçe varsayımı `oduller.butce.pinata_gunluk` 1 → **0,5** (aşağıya bakın) | `S30_pinata_oran: 0.074` → `0.04` | Simülasyon: piñata kaynağın %0,1'i → %0,2'si, oran −0,001. Çakıl ödül payı %14,2 → %14,1 (tavan 15) |
| **S57 (b)** | PlayerAuctions `lang/tr_TR.yml`: `lang.no-permission.pa.purchase` / `pa.bid` (izne özel metin: "Mezattan satın almak, ◈ Bakır Çağı ile açılır." / "Mezatta teklif vermek, …"); NotBounties `language.yml → no-permission`: "Yetkiniz yok; kelle ödülü koymak ◈ Bakır Çağı ile açılır." (kaynak paketi simgesi U+E00F korunur) | `S57_dil_kilit_mesaji: true` → `false` (canlı metin aynen) | Yalnızca mesaj. PlayerAuctions genel `errors.no-permission` metni değişmedi |
| **Ek: `/rehber`** | `DeluxeMenus/gui_menus/hardsurvival/rehber.yml` (45 yuva) + `config.YAMA.yml → gui_menus.rehber` | — (menü kaydını silmek) | Değerler `denge.yml`'den; ekonomiyi etkilemez |

## Ayrıntılar ve sapmalar

### S39: `Attribute-Bonus: {}` neden çalışmaz

UltraCosmetics 3.16 `UltraCosmetics.loadConfig`, jar'daki `config.yml`'yi okuyup `getKeys(true)` ile her yolu gezer ve
`CustomConfiguration.addDefault(yol, değer, yorum)` çağırır; bu yöntem `contains(yol)` değilse `set` eder (bayt kodu:
`addDefault` → `contains` → `set`). Jar varsayılanında `Attribute-Bonus.EMOTES.GENERIC_ARMOR: 2` ve `HATS.GENERIC_ARMOR: 2`
var; bölüm boş bırakılırsa ilk açılışta geri yazılır. `ArmorCosmetic.loadAttributes` her anahtarı `getDouble` ile okur;
0 değeri bonus vermez. Bu yüzden var olan iki anahtara 0 yazıldı (canlıda olmayan anahtar yazılmadı).

### S27: duzeltmeler kopyası

Görevde "duzeltmeler/'de sekme düzeltilmiş kopyası var, kaynak/temel/'e taşı" deniyordu. Sekme düzeltmesi (S17)
`duzeltmeler/MythicMobs/skills/bosses.yml` dosyasındadır; boss Ruh'u ise **`mobs/bosses.yml`**'dedir (canlıda geçerli YAML,
sekme yok). İki dosya farklı yollardadır, çakışma yoktur. `skills/bosses.yml` `kaynak/temel/`'e taşınsaydı kurulumda
kopyalanmaz ve S17 düzeltmesi kaybolurdu; bu yüzden taşınmadı. Üretici `mobs/bosses.yml`'yi `canli_yol` ile okur
(duzeltmeler → temel → canlı), her bossta tam bir `souls give <trigger.name> N` arar ve sonucu YAML olarak doğrular.

### S30: pay tavanı ve bütçe varsayımı

`S30_pinata_oran: 0.074` ile üretici `hit-chance: 10.0` üretir, fakat eski bütçe varsayımıyla (günde 1 piñata)
yinelenen + tek seferlik ödüllerin Çakıl payı **0,158 > 0,15** olur ve üretici durur (istenen denetim çalıştı). Ödülleri
kesmek yerine bütçe varsayımı `oduller.butce.pinata_gunluk` 1 → 0,5 yapıldı: simülasyon kişi başı günde 0,22 piñata ölçüyor
(VoteParty 200 oyda bir), 0,5 bunun 2,3 katıdır. Sonuç: pay 0,141. Bu varsayım değişikliği tek başına S30'u geri almayı
engellemez (0,04'e dönünce pay 0,133). Canlı veride piñata katılımı 0,5'i aşarsa varsayım ve oran birlikte gözden geçirilmeli.

### S43: fiyat seçimi

"Çağ grubuyla aynı Price" tek grupta yapılamaz: BetterRTP oyuncunun izni olan gruplardan en yüksek `Priority`'yi seçer,
LuckPerms'te "rütbe VE çağ" kesişimine izin verilemez. Tasarımın çağı bilmeyen eklentiler kuralı (§13, `referans_cag`)
uygulandı: rütbe grubu W(3) fiyatını alır (`economy.yml` varsayılanıyla aynı). Fiyat `S43_rtp_rutbe_fiyat_cagi` ile değişir.
Canlı rütbe gruplarında `world_the_end` girdisi yok; End'de rütbeli oyuncuya çağ grubu uygulanır (bekleme süresi orada
kısalmaz). `Price` tamsayı olmalı (WorldPermissionGroup `Integer` sınıf denetimi); üretici tamsayı yazar.

### S57: istisna ve dil algılama

PlayerAuctions 1.34.2 (`b.d`): izin reddinde önce `lang.no-permission.<izin>` okunur, yoksa `lang.errors.no-permission`.
Bu bölüm eklentinin belgelediği isteğe bağlı bölümdür ve canlıda yoktur; "canlıda olmayan anahtarda dur" kuralının tek
istisnası olarak yalnızca bu yol ve yalnızca `pa.purchase`, `pa.bid` için yazılır (`generator.PA_IZIN_METNI`); bölüm canlıda
zaten varsa üretici durur. `config.yml → attempt-detect-lang: true` olduğu için İngilizce istemcili oyuncu `en_US.yml`
metnini görür (değiştirilmedi). NotBounties `Commands` yalnızca genel `no-permission` anahtarını kullanır; metin bütün
izin retlerinde çıkar, bu yüzden "Yetkiniz yok;" ile başlar.

### S38: kapsam

`essentials.pay` rütbe ya da yetkili gruplarında veriliyorsa onlarda açık kalır (CE reddi izni olanı etkilemez). Kurulum
§4 notu ve duman testi 60 bunu denetler. Essentials `command-costs.pay` (20 ⛃) yamada kalır; yalnızca izinli yetkiliye uygulanır.

## Yeni oyuncu rehberi (`/rehber`)

45 yuvalık şablon (`sunucu-menu-duzeni`): bilgi 4, kapat 40, geri yok (ana menü), sayfa yok. İçerik simetrik:
11 · 13 · 15 (⛃ Akçe, ✧ Ruh, ⚜ Kadim Parça), 20 · 22 · 24 (Çağlar, Ticaret Kilidi, Meslekler), 30 · 32 (Ölüm Cezası,
Çürüyen Satış). Çağlar → `[openguimenu] caglar`, Çürüyen Satış → `[player] shop menu hs-carsi` (`UI_BUTTON_CLICK`); açılış
`BLOCK_ENDER_CHEST_OPEN`. Palet rolleri (akçe `#FFC94D`, ruh `#7FDBFF`, kadim `#E8C46A`, tehdit `#FF6B6B`), çağ sembolleri ve
renkleri `menu_sablon`'dan. Değerler: W(1) 1 500 / W(6) 13 420 ⛃, Bakır 7 500 / Kadim 570 000 ⛃, elit Ruh en az 2 ✧, boss
300 / 500 ✧, Ruh Demir Çağı'ndan, Parça Elmas Çağı'ndan, parça şansı %2,5–%8, Çürük Lord 2 ⚜ + %50, ticaret Bakır Çağı'nda,
vergi %5, ilan hakkı 3–12, meslek 2 → 3 yuva, tavan 100, saatlik sınır 800 + 21 × seviye, vergi %8, ölüm %3 / 30 000 ⛃ /
1 000 ⛃ altı muaf, yarılanma 2 304 / 64 adet, taban %30, sıfırlama 00:00, alış / satış 3,2.
Piksel: giriş farkı ≤ 12 px, madde grubu ≤ 20 px, ana öğe blok genişliği 235–249 px (fark ≤ 20); uygun aday yoksa üretim durur.
`slot_kontrol.py`: 0 hata, 0 uyarı. `metin_denetimi.py` ve `kontrol.py`: 0 hata, 0 uyarı.

## Simülasyon (60 gün, 400 oyuncu, tohum 7)

| Gösterge | Önce (kararlar öncesi taban) | Sonra (kararlar uygulandı) |
|---|---|---|
| Son 10 gün yutak/kaynak | 0,563 | **0,565** |
| Ayrılan birikim düzeltmeli oran | 0,86 | 0,86 |
| Haftalık büyüme (son 4 hafta) | %37,8 | **%37,9** |
| Reel haftalık büyüme | %24,7 | %24,9 |
| Kadim payı (60. gün) | %1 | %1 |
| Netherit → Kadim medyan | 108,5 sa | 108,5 sa |
| 60. gün ortalama / medyan bakiye | 237 823 / 148 065 ⛃ | 237 346 / 148 378 ⛃ |
| Ömür boyu (60 gün) / statik bütçe | 0,547 / 0,888 | 0,547 / 0,888 |
| Boss Ruh payı | %47,2 | **%7,1** |
| En zengin 10 oyuncunun Ruh payı (eşitsizlik) | %40,1 | **%22,7** |
| Kaynak payları | piñata %0,1, başlangıç kodu %0,1 | piñata %0,2, başlangıç kodu 0 |

Para göstergelerindeki değişim gürültü düzeyinde (oran +0,002, büyüme +0,1 puan); S47 hedefleri hâlâ dışarıda (bilerek
dokunulmadı). Belirgin etki Ruh dağılımındadır (S27). Senaryolar (`egriler/simulasyon_ozeti.yml → senaryolar`) artık
"eski" seçenekleri ölçer: başlangıç kodu açık 0,561, boss 4 000/5 000 Ruh eşitsizliği %39,9, piñata %1,5 0,566, `/pay` açık 0,565.

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üretici iki kez | `plugins/`, `veri/`, `kurulum/` sha256 ve günlük birebir aynı (521 dosya) |
| Simülasyon iki kez | `egriler/` sha256 aynı |
| Geri alma denemesi (paket kopyasında bütün kararlar "eski") | Ekonomi değerleri önceki çıktıyla aynı; yalnızca üretici başlık yorumları ve yeni dosyalar (canlı içerik + başlık) farklı |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | 0 bulgu |
| `python3 araclar/kurulum_tablo_denetimi.py` | 0 bulgu (558 dosya, 72 satır; geri alma blokları betikten) |
| `python3 araclar/jobs_meslek_karsilastir.py` | 0 bulgu |
| `python3 araclar/metin_denetimi.py` | yazar 0 hata 0 uyarı; canlıdan türetilenlerde yeni 0 hata (25 uyarı, önceki turla aynı) |
| `kontrol.py --tum` (PlayerAuctions `tr_TR`, NotBounties `language`) | hata/uyarı sayısı canlıyla aynı (yeni satırlarda bulgu yok) |
| `duzeltmeler/` ∩ paket `plugins/` | ortak dosya yok |
| Oyun içi test | Yapılmadı |
