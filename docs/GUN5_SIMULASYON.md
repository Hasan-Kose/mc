# Gün 5: Simülasyon ve denge

> **Güncelleme (Açık sorunlar 3, S49):** Jobs saatlik limit eğimi 15 → 21. Taban sonuçlar: son 10 gün oran 0,563, haftalık
> büyüme %37,8, Kadim %1,0, piramit aynı, 60. gün ortalama bakiye 237 823 ⛃, limitin kestiği meslek geliri %5,1 → %2,0
> (çağ başına `simulasyon_ozeti.yml → jobs_limiti_kesinti_payi_cag`). Aşağıdaki tablolar Gün 5 değerleridir; ayrıntı
> `docs/ACIK_SORUNLAR_3.md`.

**Tarih:** 2026-11-25
**Kapsam:** `sunucu/plugins/_HardSurvival-Paket/`. Değişen kaynaklar: `kaynak/egriler.py` (yeniden yazıldı),
`kaynak/denge.yml` (yeni `simulasyon:` bölümü ve Kadim `saat_yuku` 80 → 66). Üretici çalıştırıldı; değişen çıktılar
`plugins/DeluxeMenus/gui_menus/hardsurvival/caglar.yml`, `veri/caglar.csv`, `veri/yutak_butcesi.csv`. Canlı config'lere
(`sunucu/plugins/<Eklenti>/`) dokunulmadı. Belgeler: tasarım `01_TASARIM_BELGESI.md §8` (ayrıca §4, §13.5),
`SORUNLAR.md` S36, S42, S46 ve S47–S50.

## Doğrulama

| Denetim | Sonuç |
|---|---|
| Üreticiyi iki kez çalıştırma | 486 çıktı dosyasının (`plugins/`, `veri/`, `kurulum/`) sha256 listesi aynı |
| Simülasyonu iki kez çalıştırma | `egriler/` altındaki 10 dosya (9 PNG + `simulasyon_ozeti.yml`) sha256 düzeyinde aynı (PNG'ye zaman damgası yazılmıyor) |
| `python3 araclar/yaml_denetimi.py sunucu/plugins/_HardSurvival-Paket` | **0 bulgu** |
| Üretici çıktısındaki fark | Yalnızca Kadim bedeli: `caglar.yml` (lore 690.000 → 570.000 ⛃, `has money` 690000 → 570000), `caglar.csv`, `yutak_butcesi.csv`. Diğer 483 dosya aynı |
| Statik bütçe (üretici) | Ömür boyu yutak/kaynak 0,899 → 0,888 (bant 0,70–0,95). Netherit satırı: bedel bağlayıcı değil, T = 90,0 sa |
| Canlı değer denetimi | `denge.yml → simulasyon` içindeki VoteParty eşiği (200), ChatGames aralığı (600 sn), boss Ruh'u (4 000 / 5 000) ve boss yeniden doğma (14 400 sn) canlı dosyalarla aynı; farklı olursa simülasyon durur |

## Yöntem

Ajan tabanlı, günlük adımlı model. 400 oyuncu, 60 gün, katılım ilk 30 günde. Bütün rastgele sayılar tek tohumdan
(`simulasyon.tohum: 7`) baştan çekilir. Senaryo ve duyarlılık koşuları aynı sayıları kullanır (ortak rastgele sayılar);
iki koşu arasındaki fark yalnızca değişen parametreden gelir.

**Parametrelerin kaynağı.** egriler.py'de denge sayısı yok:

| Girdi | Nereden |
|---|---|
| W(e), çağ bedeli (`yuvarla_guzel`), ücret yuvarlama (`yuvarla_odul`), `yutak()`, eşya S0/H, elit dünya eşlemesi, Jobs XP | `generator.py` içe aktarılır (içe aktarma dosya yazmaz) |
| Ödüllerin gerçekleşen değeri: görev 134, giriş 86,9, sohbet oyunu 15, piñata 58,5 (canlı 263,3), AFK 5,8/sa, Quests 43 860 ve payı 0,0238, vote kasası EV (çağ başına) | `veri/odul_butcesi.csv`, `veri/kasa_degerleri.csv` (önce üretici çalışır) |
| Ödül ve gider oranları, kullanım varsayımları, ölüm cezası, mezat/takas vergisi, ticaret kilidi çağı, Mühür, Tezgâh, elitler | `denge.yml → oduller, yutaklar, olum, muhur, kadim_tezgah, elitler` |
| Model varsayımları (tipler, Ruh/avlanma, boss, otomasyon, tampon, hedefler, senaryolar, duyarlılık listesi) | `denge.yml → simulasyon` (yeni) |
| Piñata vuruş/ölüm ödülü ayrımı | Canlı `AT-PinataParty/config.yml` (hits-multiplier 50, hit-chance 35) ve paketteki hit-chance 1,5 ile iki bilinmeyen çözülür: vuruş EV 12,2, ölüm EV 49,3 ⛃ |

**Oyuncu.** Oynanan günde süre lognormal (medyan 2,2 sa, σ 0,55, gün içi ×U(0,6; 1,4)); verim lognormal (σ 0,35);
meslek/güç kapısı hızı lognormal (σ 0,2). Tipler (`simulasyon.tipler`):

| Tip | Pay | Süre çarpanı | Oynama olasılığı | AFK | Avlanma | Ölüm | Mezat satış | Özel |
|---|---|---|---|---|---|---|---|---|
| Çiftçi/otomasyoncu | %25 | 1,0 | 0,90 | 0,5 | 0,5 | 0,8 | 1 | Otomatik çiftlik |
| Savaşçı | %20 | 1,3 | 0,90 | 0,5 | 3,0 | 2,5 | 1 | Zindan boss grubu |
| Tüccar | %10 | 1,1 | 0,90 | 1,0 | 0,7 | 0,7 | 6 | Kozmetik ×1,5 |
| AFK'cı | %15 | 0,6 | 0,85 | 2,5 | 0,4 | 0,5 | 0,5 | |
| Gündelik | %30 | 0,6 | 0,55 | 0,3 | 0,8 | 1,0 | 0,5 | |

Süre çarpanından sonra bütün oyuncuların medyanı yeniden 2,2 saate ölçeklenir.

**Kaynaklar (günlük).**
- Emek: W(e) × verim × saat. Meslek payı %40, Jobs saatlik limitiyle kesilir: `800 + 15 × toplam seviye`. Seviye,
  çağ kapılarının (süre, meslek) noktalarından doğrusal ara değerlenir. Satış payı %60.
- Otomatik çiftlik (çiftçi): `urunler` (şeker kamışı 1 500, demir 300, kemik 250 adet / çevrimiçi saat), 60 oyun
  saatinde tam kapasite, günde 3 saat çiftlik başında AFK. Gelir `S0·H·F(n/H)`, `F(x) = ∫ max(0,5^u; 0,30) du`:
  çürüyen satış ve taban fiyatta doğrusal kuyruk.
- Ödüller: oy = site × tip oy olasılığı × vote EV(e); görev × tamamlama olasılığı; giriş; rütbe ödülü (rütbeli %10,
  giriş × `rutbe_carpani`); sohbet oyunu (günde 144 oyun, kazanan çevrimiçi süreyle orantılı); piñata (VoteParty =
  toplam oy / 200, katılım = saat/24); AFK saati × 5,8; Quests payı (toplam 43 860'a kadar); başlangıç kodu (750, bir kez).

**Yutaklar (günlük).** Komut ücretleri (kullanım/saat × Essentials ücreti; `/pay` yalnızca Bakır+), tamir, RTP (çağ
fiyatı), claim (sahiplere çevrimdışı dahil 24 saat), meslek vergisi %8, dükkân alışı %5, kozmetik payı(e) × tip
çarpanı. Bakiye yetmezse orantılı kesilir. Mezat ve takas: Bakır+ alıcı gelirinin %10 / %3'ünü harcar, para Bakır+
satıcılara (mezat satış ağırlığıyla) geçer; yalnızca kesinti yakılır (%5 + %1 ilan; takas %5). **Ticaret kilidi:**
Çakıl Çağı alamaz, satamaz. Ölüm: Poisson(0,1 × tip × saat); her ölümde bakiye ≥ 1 000 ise %3, tavan 30 000.

**İlerleme.** Ruh ve parça: saatte `elit_saatlik` (4) × avlanma çarpanı elit; çağa göre dünya payı (Nether Demir'de,
End Netherit'te açılır); elit karışımı `spawn_sans` ağırlıklı, Ruh = ruh_taban + L, parça = parca_sans (+ Çürük Lord
garantisi, avın %30'u uzakta). Çakıl/Bakır 6,1 Ruh ve 0,037 parça / öldürme; Demir/Elmas 8,05 ve 0,048;
Netherit/Kadim 9,0 ve 0,059. Boss: her 4 saatte bir doğar; uygun savaşçılardan (Elmas+ / Netherit+) en az 2'si çevrimiçi
olma olasılığıyla kesilir; Ruh son vuruşa (çevrimiçi süreyle ağırlıklı seçim). Çağ yükseltme: bakiye ≥ bedel × 1,15,
Ruh, parça, toplam oyun süresi ve çağda geçen süre ≥ (süre(e+1) − süre(e)) × `zaman_carpani` × bireysel hız. Her kapının
en son sağlandığı an tutulur; en son sağlanan kapı "bağlayıcı" sayılır. Kadim'de önce Tezgâh eşyaları (ucuzdan
pahalıya), sonra Mühür.

**Ölçütler.**
- Son 10 gün yutak/kaynak (ham): son 10 günün toplam yutağı / toplam kaynağı.
- Ayrılan birikim düzeltmeli oran: yutağa, oyuncuların bir sonraki hedefe (çağ bedeli × 1,15, Kadim'de Tezgâh/Mühür)
  kadar biriktirdiği paranın 10 günlük artışı eklenir. Hedefin üstündeki para "serbest fazla"dır.
- Haftalık büyüme: aktif oyuncu başına ortalama bakiye, 32. → 60. gün, 4 haftanın geometrik ortalaması. Reel büyüme:
  bakiye / W(çağ), yani kazanç saati cinsinden birikim.
- Piramit sağlıklı: en kalabalık çağdan yukarı doğru her çağ bir öncekinden küçük ve Kadim ≤ %8.

## Sonuçlar

| Gösterge | Hedef | Sonuç |
|---|---|---|
| Son 10 gün yutak / kaynak (ham) | 0,70–0,95 | **0,565** ✘ |
| Ayrılan birikim düzeltmeli oran | — | 0,860 |
| Serbest fazlanın kaynağa oranı (son 10 gün) | — | 0,140 |
| Kişi başı bakiye büyümesi | < %12 / hafta | **%37,7** ✘ (haftalar %53,6 · %43,1 · %29,9 · %25,9) |
| Reel büyüme (kazanç saati cinsinden) | — | %24,7 (son hafta %16,6) |
| 60. günde Kadim | ≤ %8 | **%1,0** ✔ (4 oyuncu, hepsi savaşçı; 3 Mühür) |
| Piramit | sağlıklı | ✔ Çakıl %0 · Bakır %10,8 · Demir %35,2 · Elmas %40,0 · Netherit %13,0 · Kadim %1,0 |
| S42: Netherit → Kadim (statik bütçe) | ~90 sa | **90,0 sa** ✔, bedel bağlayıcı değil (Gün 4: 110,1 sa) |
| S42: Netherit → Kadim (simülasyon) | — | medyan 108,5 sa (4 geçiş); bağlayıcı kapı: 3'ünde meslek/güç, 1'inde akçe |
| 60. gün bakiye ortalama / medyan / toplam arz | — | 233 983 / 148 017 / 93,6 milyon ⛃ |
| Eski sistem (varsayım modeli) | — | 639 775 ⛃, oran 0,08 |

**Kalemler (60 gün, toplam kaynağa oran).** Kaynak: satış %55,3, meslek %35,0, otomatik çiftlik %5,7, Quests %1,9,
görev %0,6, giriş %0,6, oy %0,4, diğer ödüller %0,1'er. Yutak: çağ bedeli 0,231, ölüm 0,135, dükkân 0,050, kozmetik
0,036, meslek vergisi 0,028, claim 0,020, RTP 0,013, Mühür 0,012, ulaşım 0,010, devir 0,007, Tezgâh 0,004, tamir 0,003.
Toplam 0,549.

**Tipler (60. gün).** Ortalama bakiye / ortalama çağ: çiftçi 361 525 / 3,84; savaşçı 249 191 / 4,25; tüccar 490 159 /
4,10; AFK'cı 177 471 / 3,33; gündelik 60 422 / 2,88.

**Etkin zaman çarpanı** (çağda geçen medyan süre / kapı süresi; varsayım 1,5): Çakıl→Bakır 2,04, Bakır→Demir 1,78,
Demir→Elmas 1,65, Elmas→Netherit 2,20, Netherit→Kadim 1,81. Bağlayıcı kapı Çakıl→Bakır'da çoğunlukla akçe (281/400),
Bakır→Demir ve Demir→Elmas'ta meslek/güç. Elmas'ta Ruh (1 277 / 2 500 medyan) ve parça (8,2 / 16) savaşmayan
oyuncuları tutar.

**S36 ve S46 ölçümleri (model içi).**

| Varsayım | Bütçedeki değer | Simülasyonda |
|---|---|---|
| Oy / kişi / gün | 2 (site sayısı) | 1,32 |
| Piñata / kişi / gün | 1 | 0,22 (günde 1,55 VoteParty × çevrimiçi payı) |
| Sohbet oyunu kazanma / kişi / gün | 1 | 0,61 (sunucuda günde en çok 144 oyun) |
| AFK saati / gün | 4 | 3,35 |
| Oyun saati / oynanan gün | 2,2 (medyan) | 2,86 (ortalama) |
| PvE ölümü / saat | 0,1 | 0,128 (savaşçı ağırlığıyla) |
| Zaman çarpanı | 1,5 | 1,65–2,20 |
| Jobs limitinin kestiği meslek geliri | — | %5,1 |
| Boss öldürme (60 gün) / boss Ruh'unun toplam Ruh'taki payı | — | 340 / %47 |

Ödül bütçesi (§12.4) üst sınır olarak kalıyor: piñata ve sohbet oyunu sunucu düzeyinde sınırlı.

### Ham oran neden bandın altında?

1. **Açılış birikimi.** Bütün oyuncular aynı 30 günde başlar ve bir sonraki, çağ başına ×2,9 büyüyen bedele biriktirir.
   10 günlük pencerede ödenen bedeller, biriktirilenden küçük kalır. Hedefe ayrılan birikim artışı yutak sayılınca oran
   0,86 olur. Ufuk 120 güne uzatılınca haftalık büyüme %10,4'e iner (hedefin altında), ham oran 0,605'e çıkar, Kadim %12
   olur.
2. **Kapılar birlikte bağlar.** Çağda geçen süre kapı süresinin 1,65–2,2 katı. Bu sürede kazanılıp hemen harcanmayan
   para birikir. Statik bütçe (0,888) oyuncunun bedeli kapı süresinde ödediğini varsayar; bu yüzden üst sınırdır.
3. **Serbest fazla (%14).** Ruh ve parça bekleyen çiftçi ve tüccar, bedelden fazla parayla bekler (S48).

**Denenen ayarlar** (hiçbiri `denge.yml`'e yazılmadı):

| Ayar | Ham oran | Düzeltmeli | Haftalık büyüme % | Kadim % | Netherit→Kadim sa |
|---|---|---|---|---|---|
| Taban (Kadim saat_yuku 66) | 0,565 | 0,860 | 37,7 | 1,0 | 109 |
| Kadim saat_yuku 80 (Gün 4 değeri) | 0,579 | 0,877 | 37,7 | 1,0 | 118 |
| `olum.yuzde` 3 → 5 | 0,597 | 0,872 | 37,0 | 0,8 | 132 |
| `kozmetik_payi` × 2 | 0,603 | 0,878 | 36,6 | 1,0 | 109 |
| `saat_yuku` Netherit 45 → 60, Kadim 66 → 90 | 0,599 | 0,915 | 37,2 | 0,8 | 135 |
| Netherit kapısı 1 500 Ruh / 8 parça | 0,569 | 0,867 | 37,8 | 1,0 | 109 |
| `simulasyon.fazla_harcama` 0 → 0,02 | 0,611 | 0,899 | 36,4 | 1,0 | 109 |
| Ölüm %5 + kozmetik × 2 + fazla 0,02 birlikte | 0,677 | 0,919 | 35,6 | 0,8 | 157 |
| Taban, 120 gün | 0,605 | 0,725 | 10,4 | 12,0 | 131 |

En güçlü birleşim bile ham oranı 0,68'de bırakıyor, haftalık büyümeyi değiştirmiyor ve S42'yi bozuyor (157 sa). Ölüm
yüzdesini ve kozmetik payını yükseltmek statik bütçeyi de yukarı iter (Elmas zaten 0,948). En az değişiklik ilkesiyle
bu iki hedef için katsayı değiştirilmedi. Karar ve öneri: S47.

## Duyarlılık

Her parametre ×0,5 ve ×1,5 (`simulasyon.duyarlilik`). Taban son 10 gün oranı 0,565. Grafik: `egriler/9_duyarlilik.png`.

**En hassas 5 parametre:**

| # | Parametre | ×0,5 oran | ×1,5 oran | En büyük kayma | ×0,5 / ×1,5 Kadim | ×0,5 / ×1,5 haftalık büyüme |
|---|---|---|---|---|---|---|
| 1 | PvE ölüm sıklığı (`olum`) | 0,511 (−0,054) | 0,625 (+0,060) | **0,060** | %1,8 / %1,0 | %39,2 / %36,7 |
| 2 | Zaman çarpanı (meslek/güç kapısı) (`zaman_carpani`) | 0,597 (+0,032) | 0,565 (+0,000) | **0,032** | %1,8 / %0,5 | %39,9 / %35,0 |
| 3 | Dükkân alış payı (`dukkan`) | 0,538 (−0,027) | 0,579 (+0,014) | **0,027** | %1,0 / %1,0 | %37,7 / %37,7 |
| 4 | Kozmetik harcama payı (`kozmetik`) | 0,540 (−0,025) | 0,577 (+0,012) | **0,025** | %1,0 / %1,0 | %38,1 / %37,1 |
| 5 | Elit öldürme hızı (Ruh/parça) (`elit_saatlik`) | 0,543 (−0,022) | 0,583 (+0,018) | **0,022** | %1,0 / %1,5 | %36,2 / %37,4 |

**Tüm parametreler:**

| # | Parametre | ×0,5 oran | ×1,5 oran | En büyük kayma | ×0,5 / ×1,5 Kadim | ×0,5 / ×1,5 haftalık büyüme |
|---|---|---|---|---|---|---|
| 1 | PvE ölüm sıklığı (`olum`) | 0,511 (−0,054) | 0,625 (+0,060) | **0,060** | %1,8 / %1,0 | %39,2 / %36,7 |
| 2 | Zaman çarpanı (meslek/güç kapısı) (`zaman_carpani`) | 0,597 (+0,032) | 0,565 (+0,000) | **0,032** | %1,8 / %0,5 | %39,9 / %35,0 |
| 3 | Dükkân alış payı (`dukkan`) | 0,538 (−0,027) | 0,579 (+0,014) | **0,027** | %1,0 / %1,0 | %37,7 / %37,7 |
| 4 | Kozmetik harcama payı (`kozmetik`) | 0,540 (−0,025) | 0,577 (+0,012) | **0,025** | %1,0 / %1,0 | %38,1 / %37,1 |
| 5 | Elit öldürme hızı (Ruh/parça) (`elit_saatlik`) | 0,543 (−0,022) | 0,583 (+0,018) | **0,022** | %1,0 / %1,5 | %36,2 / %37,4 |
| 6 | Claim sahibi payı (`claim_sahip`) | 0,557 (−0,008) | 0,571 (+0,006) | **0,008** | %1,0 / %1,0 | %37,5 / %37,6 |
| 7 | Mezat cirosu payı (`mezat_ciro`) | 0,558 (−0,007) | 0,561 (−0,004) | **0,007** | %1,0 / %1,0 | %37,6 / %37,7 |
| 8 | Otomatik çiftlik üretimi (`otomasyon`) | 0,572 (+0,007) | 0,559 (−0,006) | **0,007** | %1,0 / %1,0 | %37,6 / %37,8 |
| 9 | Oy sitesi sayısı (gerçek / varsayım) (`oy_sitesi`) | 0,567 (+0,002) | 0,561 (−0,004) | **0,004** | %1,0 / %1,0 | %37,7 / %37,7 |
| 10 | /home sıklığı (`home`) | 0,561 (−0,004) | 0,567 (+0,002) | **0,004** | %1,0 / %1,0 | %37,6 / %37,8 |
| 11 | AFK havuzu saati (`afk_saat`) | 0,565 (+0,000) | 0,563 (−0,002) | **0,002** | %1,0 / %1,0 | %37,7 / %37,7 |
| 12 | Piñata sıklığı (VoteParty) (`pinata`) | 0,565 (+0,000) | 0,563 (−0,002) | **0,002** | %1,0 / %1,0 | %37,7 / %37,7 |
| 13 | Sohbet oyunu sıklığı (`chatgames`) | 0,565 (+0,000) | 0,563 (−0,002) | **0,002** | %1,0 / %1,0 | %37,7 / %37,7 |

Okuma: S36'nın ödül varsayımları (oy sitesi, AFK saati, piñata, sohbet oyunu) oranı 0,005'ten az kaydırır; ödüller
kaynağın %4'ü. Oranı taşıyan, oyuncu davranışından gelen yutaklardır: ölüm sıklığı, dükkân ve kozmetik harcaması.
Zaman çarpanının etkisi asimetrik: kapılar hızlanırsa (×0,5) bedeller pencereye girer, oran +0,03; yavaşlarsa oran
değişmez, Kadim %0,5'e düşer.

## Karar bekleyen seçenekler (yalnızca etki)

Taban = paketin şu anki hâli: startermoney açık (750 ⛃), boss 4 000 / 5 000 ✧ son vuruşa (canlı), rütbe × 1,5,
piñata vuruş şansı %1,5. Karar verilmedi.

| Karar | Seçenek | Son 10 gün oran | Ayrılan birikim düzeltmeli | Haftalık büyüme | Kadim | Netherit+ | 60. gün bakiye ⛃ | Kalemin kaynaktaki payı | Boss Ruh payı | İlk 10 oyuncunun Ruh payı |
|---|---|---|---|---|---|---|---|---|---|---|
| S26 | startermoney kapalı | 0,567 | 0,861 | %37,9 | %1,0 | %14,0 | 232.925 | %0,0 | %47,3 | %40,3 |
| S26 | startermoney açık (taban, 750 ⛃) | 0,565 | 0,860 | %37,7 | %1,0 | %14,0 | 233.983 | %0,1 | %47,2 | %40,1 |
| S27 | boss 4000/5000 ✧ son vuruşa (taban, canlı) | 0,565 | 0,860 | %37,7 | %1,0 | %14,0 | 233.983 | %0,0 | %47,2 | %40,1 |
| S27 | boss 300/500 ✧ son vuruşa | 0,565 | 0,860 | %37,7 | %1,0 | %14,0 | 233.983 | %0,0 | %7,1 | %22,6 |
| S27 | boss 300/500 ✧ grupça bölüşülür | 0,565 | 0,860 | %37,7 | %1,0 | %14,0 | 233.983 | %0,0 | %7,1 | %22,9 |
| S27 | Ruh kıt (elit hızı 2): boss 4000/5000 ✧ | 0,543 | 0,791 | %36,2 | %1,0 | %8,3 | 233.340 | %0,0 | %64,2 | %46,4 |
| S27 | Ruh kıt (elit hızı 2): boss 300/500 ✧ | 0,543 | 0,791 | %36,2 | %1,0 | %8,3 | 233.297 | %0,0 | %13,4 | %23,4 |
| S25 | rütbe ödülü × 1,5 (taban) | 0,565 | 0,860 | %37,7 | %1,0 | %14,0 | 233.983 | %0,1 | %47,2 | %40,1 |
| S25 | rütbe ödülü yalnızca kozmetik (× 0) | 0,565 | 0,860 | %37,6 | %1,0 | %14,0 | 233.635 | %0,0 | %47,2 | %40,1 |
| S25 | rütbe ödülü × 3 | 0,564 | 0,860 | %37,7 | %1,0 | %14,0 | 234.316 | %0,1 | %47,2 | %40,1 |
| S30 | piñata vuruş şansı %1,5 (taban) | 0,565 | 0,860 | %37,7 | %1,0 | %14,0 | 233.983 | %0,1 | %47,2 | %40,1 |
| S30 | piñata vuruş şansı %10 | 0,563 | 0,860 | %37,7 | %1,0 | %14,0 | 234.392 | %0,2 | %47,2 | %39,8 |
| S30 | piñata vuruş şansı %35 (canlı) | 0,562 | 0,860 | %37,7 | %1,0 | %14,0 | 235.454 | %0,4 | %47,2 | %39,5 |

Bağlam:
- **S26:** başlangıç kodu oyuncu başına bir kez 750 ⛃ (60 günde kaynağın %0,1'i). Kapatmak oranı 0,002 değiştirir.
- **S27:** bu modelde boss Ruh'u parayı ve 60 günlük ilerlemeyi değiştirmiyor: savaşçılar Ruh kapısını elit avıyla zaten
  geçiyor; onları parça, akçe ve meslek/güç kapısı tutuyor. Değişen Ruh'un dağılımı: canlı değerle Ruh'un %47'si
  bosslardan gelir ve en zengin 10 oyuncu Ruh'un %40'ını tutar (300/500 ile %7 ve %23). Elit avı yarıya inse de (Ruh kıt)
  sonuç aynı. Etkinin görüleceği yer Mühür'dür (Ruh 6 000 – 89 000); 60 günde yalnızca 3 Mühür kırıldı.
- **S25:** rütbe ödülü rütbeli oyuncuya günde giriş × çarpan (× 1,5 = 130 ⛃). Kaynağın %0,1'i; × 0 ile × 3 arasındaki
  fark oranda 0,001.
- **S30:** katılımcı başına piñata %1,5'te 58,5 ⛃, %10'da 110,5, %35'te 263,3. Kişi başı günde 0,22 katılımla kaynağın
  %0,1 – %0,4'ü; oran en çok 0,003 düşer. Bütçe varsayımı (günde 1 piñata) gerçekleşen katılımın 4,6 katı olduğu için
  %35'e dönüş bile ödül tavanını (§12.4) pratikte aşmıyor.

## `denge.yml` eski → yeni

| Anahtar | Eski | Yeni | Gerekçe |
|---|---|---|---|
| `caglar.liste[6].saat_yuku` (Kadim) | 80 | **66** | S42. Bedel W(5) × 66 = 571 428 → 570 000 ⛃ (eski 690 000). Statik bütçede Netherit'te bedel bağlayıcı değil, geçiş 110,1 → 90,0 sa (hedef ~90); Netherit oranı 1,00 → 0,99, ömür boyu 0,899 → 0,888. 67'de T = 90,1 sa ve bedel hâlâ sınırda bağlayıcı (580 000); 66 hedefe ulaşan en küçük değişiklik. Kadim payı değişmedi (%1) |
| `simulasyon:` | — | yeni bölüm | Model varsayımları (tohum, oyuncu, tipler, Ruh/avlanma, boss, otomasyon, `fazla_harcama: 0`, eski sistem eğrisi, hedefler, duyarlılık listesi, 13 senaryo). Üretici bu bölümü okumaz |

Başka denge katsayısı değişmedi. Eski egriler.py'deki gömülü sayılar (harcama %22, ödül ×1,10, Kadim Tezgâh 155 000,
eski sistem 2 500 ⛃/sa, %6, %8) kaldırıldı; ilk üçü artık kalem kalem modelleniyor, eski sistem sayıları
`simulasyon.eski_sistem`'de.

## Üretici çıktısında değişenler

| Dosya | Eski | Yeni |
|---|---|---|
| `plugins/DeluxeMenus/gui_menus/hardsurvival/caglar.yml` | Kadim lore "Bedel 690.000 ⛃", `has money` 690000 | 570.000 ⛃, 570000 |
| `veri/caglar.csv` | Kadim bedeli 690000 | 570000 |
| `veri/yutak_butcesi.csv` | Netherit: ölüm 1 035, Y/S 0,307, bedel 690 000, T 110,1, bağlayıcı, r 1,0; ömür boyu 0,899 | ölüm 855, Y/S 0,287, bedel 570 000, T 90,0, bağlayıcı değil, r 0,987; ömür boyu 0,888 |

`docs/GECIS.md` (başka çalışma) Kadim bedelini 690 000 olarak kullanıyor; 570 000'e güncellenmeli.

## `egriler.py`

- Grafik 1–5 korunuyor; "yeni" eğrilerin başlık ve etiketlerindeki sayılar `denge.yml`'den. 9 grafik: 6 para arzı
  (ortalama/medyan bakiye, ham ve düzeltmeli oran, bant), 7 çağ dağılımı ve piramit, 8 kaynak/yutak kalemleri,
  9 duyarlılık.
- `canli_dogrula`, `sabitler`, `parametreler`, `rastgele` (tek tohum, önbellekli), `simule`, `eski_sistem`,
  `metrikler`, `calistir` (taban + 26 duyarlılık + 13 senaryo koşusu), `ozet_yaz`.
- Çalışma sırası: `python kaynak/generator.py && python kaynak/egriler.py` (~6 sn). Gerekli: numpy, PyYAML,
  matplotlib (bu ortama `pip install matplotlib` ile kuruldu).

## Doğrulanamayanlar ve sınırlar

- **Model varsayımları ölçülmedi.** Tip payları, elit öldürme hızı (saatte 4), otomasyon üretimi, rütbeli oyuncu payı,
  boss grubunun en az 2 kişi olması, ihtiyaç fazlası harcama (0) tahmindir. S36 ve S46'daki "ölçümler" model
  içidir; canlı veri (ExcellentEconomy `operations.log`, Jobs SQLite, VotingPlugin) depoda yok.
- W(e) bir hedef olarak alınır: emek geliri fiyatlardan (çürüme, `capa_saatlik_emek`) türetilmez. Bu yüzden §10'daki
  "yari_omur %15 düşür" ve "capa −%10" ayarları bu modelde yalnızca otomasyon gelirini etkiler.
- Jobs seviyesi çağ kapılarından ara değerlenir (gerçek XP birikimi modellenmedi); bu varsayım limiti iyimser tutar.
- Simülasyondaki Netherit → Kadim süresi yalnızca 4 geçişe dayanıyor; S42 hükmü statik bütçeye göre verildi.
- Boss Ruh'unun son vuruşa gitmesi bosses.yml'deki `<trigger.name>`'den; grup davranışı oyunda denenmedi.
- Oyun içi test yapılmadı.
