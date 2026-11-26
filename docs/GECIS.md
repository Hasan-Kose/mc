# Geçiş Önerisi: Mevcut Oyuncular ve Hard Survival Paketi

**Karar kullanıcıda.** Bu belge bir öneridir; hiçbir sunucu dosyası değiştirilmedi, hiçbir komut çalıştırılmadı.
Kaynaklar: `01_TASARIM_BELGESI.md` §2 §4, `00_KURULUM.md`, `kurulum/luckperms_komutlari.txt`, `SORUNLAR.md`.
Komut sözdizimi jar'lardan doğrulandı (EssentialsX 2.22.1-dev+25, LuckPerms 5.5.85, ExcellentEconomy 2.8.0, AuraSkills 2.4.0, Jobs 5.2.6.6); doğrulanamayanlar ayrıca işaretli.

---

## 1. Mevcut durum envanteri

### 1.1 Depodan bilinebilenler ve bilinemeyenler

| Veri | Depoda | Ne çıkarılabildi |
|---|---|---|
| Essentials bakiyeleri (Vault ⛃) | **Yok** | `userdata/` klasörü depoda yok. `usermap.bin` (221 B) ve `uuids.bin` (144 B) birkaç kayıttan fazlasını taşıyamayacak kadar küçük, içeriği çözülemedi. `economy-log-enabled: false`, bakiye geçmişi de yok |
| Essentials ayarları | Var | `starting-balance: 1000`, `min-money: -10000` (S44), `max-money: 1e13` |
| ExcellentEconomy bakiyeleri (Altın `coins`, Ruh `souls`) | **Yok** | Veritabanı (`engine.yml`: SQLite `data.db`, tablo ön eki `coinsengine`) depoda yok |
| ExcellentEconomy `operations.log` | Var | 78 satır, 6–19 Kasım 2026, **tek hesap**. Altın: 11 işlem, son bakiye 2 060. Ruh: 67 işlemin tamamı `CONSOLE give` (2–6 arası, toplam 191, ortalama 2,85), yani Ruh şimdiden komutla/olayla veriliyor. Vault ⛃ işlemleri bu günlükte yok |
| Jobs seviyeleri | **Yok** | `jobs.sqlite.db` yok (`storage.method: sqlite`) |
| AuraSkills seviyeleri | Kısmen | Depolama dosya tabanlı (`sql.enabled: false`), `userdata/` yok. `backups/` altında 4 yedek var, her birinde **1 kullanıcı** (toplam seviye 5 → 9, en yüksek tek yetenek 3) |
| LuckPerms kullanıcı/grup verisi | **Yok** | `storage-method: h2` dosyası yok. `new_ranks.json.gz` yalnızca 12 rütbe grubu şablonu (owner … twitch, `weight` 8–50), **0 kullanıcı, 0 track**; `cag-*` grupları henüz yok |
| Oyun süresi (`world/stats`) | **Yok** | Dünya depoda yok |
| Oyuncu sayısı | **Yok** | `AuthMe/` klasörü, `usercache.json` ve `Essentials/userdata` depoda yok (AuthMe yalnızca jar olarak var; `online-mode=false`, `max-players=100`). Diğer oyuncu dosyaları (`CrazyVouchers/users.yml`, `Topper/top/playerkills.properties`, `ChatGames/pointsdata.yml` …) boş ya da tek kayıtlı |

**Sonuç:** Depodaki her iz tek bir hesabı gösteriyor ve çok büyük olasılıkla bir test/geliştirme hesabı. Canlı oyuncu sayısı, bakiye dağılımı, Ruh dağılımı ve seviyeler **depodan öğrenilemez**; karar için canlı sunucudan toplanacak veri §1.2'de. Bu belgeye kişisel veri (ad, UUID) yazılmadı, yalnızca toplu sayılar var.

### 1.2 Karardan önce canlıdan toplanacak (yalnızca istatistik)
Sunucu kökünde, salt okunur. Betik 1 isim ve UUID yazmaz.

```python
#!/usr/bin/env python3   # istatistik.py  (kullanım: python3 -I istatistik.py plugins/Essentials/userdata)
import re, sys, glob, time, statistics as st
d = sys.argv[1] if len(sys.argv) > 1 else "plugins/Essentials/userdata"
para, son = [], []
for f in glob.glob(d + "/*.yml"):
    t = open(f, encoding="utf8", errors="ignore").read()
    m = re.search(r"^money:\s*'?\"?(-?[\d.]+(?:E\d+)?)", t, re.M)
    if m: para.append(float(m.group(1)))
    l = re.search(r"^\s+logout:\s*(\d+)", t, re.M)
    if l: son.append(int(l.group(1)) / 1000)
if not para: sys.exit("money alanı bulunamadı")
para.sort(); n = len(para); q = lambda p: para[min(n - 1, int(p * n))]
now = time.time()
print("hesap:", n, "| son 30 günde görülen:", sum(1 for s in son if now - s < 30 * 86400),
      "| son 7 gün:", sum(1 for s in son if now - s < 7 * 86400))
print("toplam ⛃: %.0f  medyan: %.0f  ortalama: %.0f" % (sum(para), st.median(para), sum(para) / n))
print("P10 %.0f  P25 %.0f  P75 %.0f  P90 %.0f  P99 %.0f  maks %.0f" % (q(.1), q(.25), q(.75), q(.9), q(.99), para[-1]))
print("1 500 ⛃ altı: %d  100 000 ⛃ üstü: %d  1 000 000 ⛃ üstü: %d" % (
    sum(p < 1500 for p in para), sum(p > 1e5 for p in para), sum(p > 1e6 for p in para)))
```

Ruh ve Altın dağılımı için sunucu **kapalıyken** `plugins/ExcellentEconomy/data.db` kopyasında (`sqlite3`; tablo adı büyük olasılıkla `coinsengine_users`, sütunlar `coins` ve `souls`; `.schema` ile doğrulayın, burada doğrulanamadı) `select count(*), avg(souls), max(souls) …`. Oyun içinde alternatif: `/souls top`, `/coins top`.

Betik 1'in çıktısı yoksa bu belgedeki K ve tavan değerleri **yer tutucudur**.

### 1.3 Geçişten bağımsız, her seçenekte korunacaklar
- **Altın (`coins`) bakiyesine dokunulmaz.** `lang_en.yml` mesajı "Altın satın almak için mağaza" diyor: gerçek parayla alınmış olabilir. Sıfırlama, bölme ya da `resetall coins` iade/itiraz konusu olur. Paket de Altın'ı değiştirmiyor (tasarım §12: Altın kasa anahtarlarının para birimi).
- Envanter, sandık, ev, claim, dünya, Altın, kozmetik, kasa anahtarları, tag'ler.
- Rütbe/staff grupları (`owner` … `twitch`): çağ atamasında `parent set` **kullanılmaz** (§4.2).

---

## 2. Üç seçenek

Ortak ölçüler (tasarım §4): `W(e) = 1500 · 1,55^(e−1)`. Çağ bedelleri: Bakır 7 500, Demir 28 000, Elmas 86 000, Netherit 250 000, Kadim 570 000, Mühür I 750 000 ⛃. Ruh: 150 / 600 / 2 500 / 8 000. Parça: 4 / 16 / 48. Kapılar: oyun süresi 4 / 15 / 40 / 80 / 140 sa, AuraSkills gücü 20 / 60 / 130 / 230 / 380, Jobs toplam seviye 10 / 35 / 80 / 140 / 220.

### A. Tam sıfırlama (sezon başlangıcı)

Ekonomi ve ilerleme sıfırlanır; envanter, claim ve dünya kalır (dünyayı da silen "A2" bu belgenin kapsamı dışında). Altın korunur.

**Artı**
- En temiz denge: kimsenin eski zenginliği yeni piramidi bozmaz; tasarımın 60 günlük simülasyonuyla (§8) birebir örtüşür.
- Adil görünür ("herkes aynı çizgide"), veri taşıma betiği gerekmez.

**Eksi**
- Emek kaybı hissi: haftalarca oynayan ile dün gelen aynı çizgiye düşer, en çok kayıp aktif oyuncuda. Terk riski.
- Envanter/dünya kalıyorsa tutarsızlık sürer: eski netherit donanım ve elmas yığınları yeni ekonomide durur (satış çürümesi günlük gelirini sınırlar: elmasta hızlı gelir bölümü ≈ 2 000 ⛃/gün, sonra taban 9,17 ⛃/adet; netheritte ≈ 9 400 ⛃, sonra 350 ⛃/adet).
- Oyun süresi sayacı (`world/stats`) sıfırlanmaz; süre kapıları baştan açık olur (yalnızca Jobs/AuraSkills ve para kapıları tutar). Silinirse başarım/istatistikler de gider.

**Uygulanış**
1. Duyuru (§5), bakım penceresi, `whitelist on`, tam yedek (§6).
2. Paketi kurun (`00_KURULUM.md` §3–§6). `hs_ilk_giris` olayı, çağı olmayan herkese ilk girişte `cag-1` verir; LuckPerms'te ayrıca adım gerekmez.
3. Sunucu kapalıyken: `plugins/Jobs/jobs.sqlite.db` ve `plugins/AuraSkills/userdata/` yedeğe taşınır (Jobs/AuraSkills yeniden oluşturur). AuraSkills yolu dosya sağlayıcıdan çıkarıldı, doğrulayın.
4. Sunucu açıkken konsol: `eco reset **` (Essentials bakiyeleri `starting-balance` olan 1 000 ⛃'ye) ve `coe resetall souls` (Ruh, `Start_Value` 0'a). `coe resetall coins` **ÇALIŞTIRMAYIN**.
5. Duman testi (`00_KURULUM.md` §7), `whitelist off`.

### B. Dönüşüm (bakiye ÷ K, çağ ataması)

Para, tek bir bölenle yeni ölçeğe çekilir; çağ, mevcut oyun süresi / yetenek / meslek verisinden atanır; Ruh tavanlanır, Parça sıfırdan başlar.

**Artı**
- Emek tanınır (seviyeler, süre, sıralama korunur), terk riski en düşük.
- Eski zenginlik yeni piramidi bozmaz; çağ kapıları gerçek ilerlemeye denk gelir.
- Betikle önizleme (kuru çalıştırma) ve geri alma tablosu üretilir.

**Eksi**
- Veri toplamak ve betiği doğrulamak gerekir; K ve eşikler yargı gerektirir (aşağıda).
- Eski seviyeler hızlı eğrilerle kazanıldı (Jobs eski eğri `10L+4L²`, AuraSkills `100(L−2)²+100`; yeni eğriler daha yavaş), seviyeler şişkin olabilir: süre kapısı bu yüzden üçlü kapıdan biri sayılır ve atama Elmas'la sınırlanır.
- Açık ilanlar, ödüller (NotBounties), warp giriş ücretleri eski ölçeklidir; dönüşümden önce temizlenmeli (aşağıda).

**K önerisi.** Hedef: medyan oyuncunun dönüşüm sonrası bakiyesi, yeni Çakıl hedef kazancı `W(1) = 1 500 ⛃/sa`'in **H saatlik** karşılığı olsun:
```
K = medyan_bakiye / (H · W(1)) = medyan_bakiye / (H · 1 500)          önerilen H = 10  →  K = medyan / 15 000
```
Neden H = 10: (i) Bakır bedeli 7 500 = 5 saatlik kazanç; 15 000 ⛃ bir çağ atlatıp bir bedellik tampon bırakır, Demir'e (28 000) yine çalışmak gerekir. (ii) Tasarım §8'e göre 60. gün kişi başı bakiye ≈ 176 000 ⛃ (≈ 117 sa); dönüşüm bunun %8,5'i, ilerleme atlatmaz. (iii) Medyan oyuncu günde 2,2 sa oynar: 10 sa ≈ 4,5 günlük kazanç, geçişin bir haftalık hediyeyi aşmaması için H ≤ 15 tutun (makul aralık 5–15).

| Medyan bakiye (⛃) | K (H = 10) | En yakın "yuvarlak" K |
|---|---|---|
| 30 000 | 2 | 2 |
| 75 000 | 5 | 5 |
| 150 000 | 10 | 10 |
| 300 000 | 20 | 20 |
| 600 000 | 40 | 40 |
| 1 500 000 | 100 | 100 |

(Tasarım §8'deki eski sistem varsayımı 60. günde ~605 000 ⛃; gerçek bakiyeler bilinmediği için yalnızca ölçek göstergesi.)

Ek kurallar:
```
bakiye < 1 500      →  değişmez                       (yeni oyuncunun başlangıcı: 1 000 + 450 + ~300 ≈ 1 750, kimse ondan kötü başlamasın)
bakiye ≥ 1 500      →  yeni = max(eski / K, 1 500)
tavan               →  yeni ≤ 2 · Bedel(e+1)           Çakıl 15 000 · Bakır 56 000 · Demir 172 000 · Elmas 500 000
negatif bakiye      →  aynen kalır                     (S44: essentials.eco.loan'ı ayrıca kapatın)
```
Tavan, bir çağ satın alıp bir bedellik tampon bırakır; fazlası yanar. Çakıl tavanı H = 10 ile aynı sayıya (15 000) denk gelir.

**Çağ ataması.** `e = en yüksek k ≤ CAP_E` öyle ki oyun süresi ≥ süre(k), AuraSkills gücü ≥ güç(k) ve Jobs toplam seviye ≥ meslek(k) (üçü birden, `/cag` menüsündeki kapılarla aynı eşikler; seviyeler `%auraskills_power%`, `%jobsr_user_totallevels%`, `%statistic_hours_played%` ile aynı büyüklükler). **Öneri `CAP_E = 4` (Elmas):**
- Parça kapıları (4 / 16 / 48) kimsede yok; Elmas'tan yukarısı atamayla verilirse "üst çağ anahtarı" anlamını yitirir.
- Tasarım piramidi (60. gün: Bakır %3, Demir %25, Elmas %42, Netherit %25, Kadim %5) ilk günden Netherit/Kadim'i doldurmamalı. Kadim ≤ %8 hedefi (§10).
- Bedel: End ve Zindan II'ye girmiş veteranlar Netherit'i (250 000 ⛃ + 2 500 ✧ + 16 ⚜) kazanmak zorunda kalır. Bu bir tasarım sonucudur, yumuşatmak için `CAP_E = 5` seçilebilir (karar sizde).

Betik çıktısındaki çağ dağılımını kontrol edin: Elmas'ta toplanma > %50 ise süre eşiğini yükseltin.

**Ruh / Parça.**
- Ruh (`souls`) para birimi canlıda var; eski Ruh hak edilmiş sayılır, ancak eski boss ödülleri (S27: boss_1 4 000 ✧, boss_2 5 000 ✧) tek seferde birkaç çağ bedelini karşılar. Öneri: `ruh_yeni = min(ruh_eski, Ruh(e+2))` yani Çakıl 150, Bakır 600, Demir 2 500, Elmas 8 000. Atanan çağın bedeli ödenmiş sayılır, iade yok.
- Kadim Parça (`parca`) yeni birim; **herkes 0 ile başlar** (başlangıç bakiyesi verilmez).
- Altın değişmez (§1.3).

**Uygulanış**
1. Duyuru (§5); en az 48 saat önce.
2. Bakım penceresi: `whitelist on`, `save-all`, **tam yedek** (§6).
3. Temizlik (komutları bu belge doğrulamadı, eklenti menülerinden/dokümantasyondan bakın): açık PlayerAuctions ilanlarını iptal/iade edin, NotBounties'deki açık ödülleri iade/iptal edin (eski ölçekli parayı yeni ölçekte ödememek için), kupon/para eşyaları (banknot) varsa duyurun.
4. Sunucu açıkken ya da kapalıyken paketi kurun (`00_KURULUM.md` §3–§6) ve LuckPerms satırlarını yapıştırın. Sunucuyu bu sırayla açın.
5. `/skills backup save` çalıştırın (jar: `backup save`); en yeni dosya AuraSkills gücü için girdidir.
6. Betik 2'yi **kuru** çalıştırın, `gecis_plan.csv` ve ekran özetini onaylayın (çağ dağılımı, medyan, yakılan oran). Dosya isim/UUID içerir, **depoya koymayın**.
7. `gecis_komutlari.txt` satırlarını konsola verin (çok satır: rcon / `mcrcon` ya da parça parça yapıştırma; yüzlerce hesapta saniyede onlarca satır yeterlidir).
8. Ruh tavanı için betiğin yazmadığı `souls set` satırlarını (§4.3) uygulayın.
9. Duman testi (`00_KURULUM.md` §7), `whitelist off`, duyuru (§5).

### C. Dokunmadan kur

Paket kurulur, `hs_ilk_giris` herkese ilk girişte `cag-1` verir; bakiyeler, Ruh, seviyeler olduğu gibi kalır.

**Artı**: sıfır emek, sıfır risk teknik olarak; oyuncu "bir şey kaybetmedi".

**Eksi (eski zenginlik yeni ekonomiyi nasıl bozar)**
- **Üst çağ bedelleri anında ödenir.** Eski bakiye ≥ 35 500 ⛃ ise Bakır + Demir'in toplam bedeli (7 500 + 28 000) bir dakikada yanar; ≥ 121 500 ise Elmas'a kadar. Süre/güç/meslek kapıları eski ilerlemeyle zaten geçilir (seviyeler korunuyor), Demir için yalnızca 150 ✧ yeter. Fiilen duran tek kapı Parça (kimsede yok): zengin veteranlar Elmas kapısında toplanır. Netherit 371 500, Kadim 1 061 500 ⛃ kümülatif; Mühür I–X toplam ~40,7 milyon.
- **Kapıdan geçemeyen para birikir.** Elmas kapısında bekleyen yüz binlerce ⛃ (W(4) = 5 586 ⛃/sa) dükkâna akar. Alış fiyatı `B(n) = B0 · (1 + 0,5 · n/D)` **sunucu geneli** sayaçla hesaplanır: birkaç zengin oyuncu birçok eşyayı tavana (2 · B0) iter ve yeni oyuncunun fiyatını da şişirir.
- **Ticaret kilidi delinir.** Bakır'a ilk gün geçen zengin oyuncular `/pay`, takas ve mezatla yeni oyunculara para aktarır (S38: `/pay` yüzde vergi yok); "alt hesap kalkanı" ve emek çapası anlamını yitirir.
- **Yutaklar yetmez.** Ölüm cezası %3 (tavan 30 000 ⛃/ölüm): 5 milyonluk bakiyeyi eritmek yüzlerce ölüm sürer. Piramit hedefi (Kadim ≤ %8) ilk haftada aşılabilir.
- **Eski ölçekli açık kayıtlar** (ilanlar, ödüller, warp ücretleri, banknotlar) yeni ekonomide olduğundan büyük görünür.
- **Kapıdaki oyuncular:** End/Nether'e girmiş veteranlar `cag-1` oldukları için portal kilitlenir (`hs_kapi_nether` Demir, `hs_kapi_end` Netherit), memnuniyetsizlik doğurur.

---

## 3. Önerilen seçenek ve gerekçe

**Karar sizde.** Benim önerim: **B (dönüşüm)**, `K = medyan / 15 000`, `H = 10`, `CAP_E = 4`, Ruh `min(eski, Ruh(e+2))`, Parça 0, Altın dokunulmaz.

Gerekçe:
1. Paketin üç ilkesinden "kazanılmış ilerleme" (§1) emeği tanımayı gerektirir; A bunu siler, C emeği para olarak serbest bırakır.
2. B, C'nin üç somut bozulmasını (anında çağ satın alma, dükkân talep sayacı, ticaret kilidi) tek bir bölen ve bir tavanla keser; Çakıl'da bile kimse yeni oyuncudan kötü başlamaz.
3. Betik önizlemeyi ve geri alma tablosunu üretir; tek yönlü işlem yoktur (yedek + `gecis_plan.csv`).

Koşullu not: depodaki veri tek hesabı gösteriyor. Canlıda gerçekten **birkaç aktif oyuncu** (kabaca < 10) varsa A daha basittir: B'nin veri/betik masrafına değmez. Bakiyeler zaten küçükse (medyan < 15 000, K < 1) B'nin gerekmediğini, C'nin de "tavan" kuralı olmadan bile güvenli olduğunu betik özeti gösterir.

Karar için sizden gerekenler: (1) seçenek, (2) K (betik 1 çıktısından), (3) `CAP_E` (4 mü 5 mi), (4) Altın'ın korunması (öneri: evet), (5) bakım tarihi ve duyuru süresi, (6) açık ilan/ödüllerin iptali.

---

## 4. Uygulama komutları taslağı

### 4.1 Essentials (`eco`)
Sözdizimi (`plugin.yml`): `/eco <give|take|set|reset> <oyuncu> [miktar]`. `Commandeco`/`EssentialsLoopCommand` jar'da: `*` = çevrimiçiler, **`**` = tüm kayıtlı oyuncular (çevrimdışı dahil)**.
```
eco set <isim> <miktar>          # tek oyuncu (çevrimdışıysa isimle çalışır)
eco give <isim> <miktar>
eco take <isim> <miktar>
eco reset **                     # A: herkes starting-balance'a (1 000)
eco reset <isim>
```
Toplu bölme komutu **yoktur**: B için oyuncu başına `eco set` satırı betikle üretilir (§4.4). Essentials'ın kendi `starting-balance`'ı (1 000) A sonrası yeni oyuncuların da başlangıcıdır.

### 4.2 LuckPerms (çağ ataması)
`parent set` **kullanmayın**: oyuncunun *tüm* gruplarını (rütbe, staff, `default`) siler. Doğrusu `parent settrack` (jar: "track'teki diğer grupları kaldırır, yalnızca verileni ekler"; grup adı ya da track sırası numarası):
```
lp user <uuid|isim> parent settrack cag cag-3        # Demir Çağı; track dışındaki gruplar korunur
lp user <uuid|isim> parent settrack cag 3            # aynı, sıra numarasıyla
lp user <uuid|isim> parent info                      # doğrulama
lp user <uuid|isim> promote cag                      # normal yükselme (menü bunu kullanır)
lp export gecis-oncesi                               # yedek: plugins/LuckPerms/gecis-oncesi.json.gz
```
`cag-N`, `cag-(N−1)`'i miras aldığından yalnızca en yüksek çağ gruba yazılır (`hs.cag.1..N` izinleri zincirle gelir). `online-mode=false` olduğundan UUID yerine kesin kimlik için betik **UUID** kullanır.

**Bulgu (dosyaya dokunulmadı):** `kurulum/luckperms_komutlari.txt` son satırı (yorumlu)
`lp bulkupdate users update permission "group.cag-1" "permission == group.default"` söz dizimi açısından geçerli (bulkupdate yalnızca konsoldan, `disable-bulkupdate: false`, onay adımı var), fakat `group.default` düğümünü `group.cag-1` ile **değiştirir**: oyuncu `default` grubunu (örn. `essentials.pay false`, `jobs.max.2`, `jobs.nearspawner.-0.85` kısıtları ve olası temel izinler) yitirir. `hs_ilk_giris` olayı ise `parent add cag-1` ile `default`'u korur. Satır **kullanılmamalı**; zaten gerekmez, çünkü ilk girişte olay herkese `cag-1` verir.

### 4.3 ExcellentEconomy (Ruh, Parça, Altın)
Kök komut takma adları `engine.yml`: `coinsengine`, `coe`. Para birimi komutları `commands.yml` takma adlarıyla (`souls`, `coins`; paket menüsü `souls take <oyuncu> 150` kullanıyor):
```
souls give <isim> <miktar> [-s]        # [-s] sessiz
souls take <isim> <miktar> [-s]
souls set  <isim> <miktar> [-s]        # B: Ruh tavanı
parca give|take|set <isim> <miktar>    # yeni birim, kurulumdan sonra (yeniden başlatma ister)
coe reset <isim>                       # oyuncunun TÜM birimlerini (Altın dahil!) sıfırlar: dikkat
coe resetall <birim>                   # A: örn. souls. coins için KULLANMAYIN
```
`reset <oyuncu>` Altın'ı da siler; Altın'a dokunmamak için bu komutu kullanmayın. `reset`/`resetall`/`set` jar'da (`ResetCommand`, `ResetAllCommand`, `SetCommand`) ve `lang_en.yml`'de doğrulandı; kök komutun oyuncu içi yazımı Tab tamamlama ile bir kez denenmeli.

Betik 2 Ruh'a dokunmaz; Ruh dağılımı bilinince şu satırlar elle türetilir (`ruh_eski > Ruh(e+2)` olanlar için):
```
souls set <isim> <Ruh(e+2)> -s         # Çakıl 150 · Bakır 600 · Demir 2500 · Elmas 8000
```

### 4.4 Betik 2: dönüşüm planı (kuru çalışır, sunucuya yazmaz)
Çalıştırma: sunucu kapalı ya da yedek kopya üzerinde, çıktılar çalışma klasörüne yazılır.
```
SERVER=/yol/sunucu ASK=/yol/plugins/AuraSkills/backups/backup-....yml K=30 H=10 CAP_E=4 python3 -I gecis_plan.py
```
Girdiler: Essentials `userdata/*.yml` (`money`, `last-account-name`), `world/stats/<uuid>.json` (`minecraft:play_time`, tick; 72 000 = 1 sa), Jobs `jobs.sqlite.db` (`users.player_uuid`, `jobs.userid`, `jobs.level`; jar'dan doğrulandı), AuraSkills yedeği (`level: N` satırları toplamı = güç). Sentetik veriyle denendi (40 hesap); gerçek dosya biçimleriyle bir kez **kuru çalıştırıp CSV'yi elle kontrol edin**.

```python
#!/usr/bin/env python3   # gecis_plan.py
import re, sys, glob, os, sqlite3, json, statistics as st
K      = float(os.environ.get("K", 30))
H      = float(os.environ.get("H", 10))      # bilgi amaçlı: K = medyan / (H * 1500)
CAP_E  = int(os.environ.get("CAP_E", 4))
TABAN  = 1500
SERVER = os.environ.get("SERVER", ".")
ASK    = os.environ.get("ASK")
SURE  = {1: 0, 2: 4, 3: 15, 4: 40, 5: 80, 6: 140}
GUC   = {1: 0, 2: 20, 3: 60, 4: 130, 5: 230, 6: 380}
MES   = {1: 0, 2: 10, 3: 35, 4: 80, 5: 140, 6: 220}
BEDEL = {2: 7500, 3: 28000, 4: 86000, 5: 250000, 6: 570000, 7: 750000}

def oku(p): return open(p, encoding="utf8", errors="ignore").read()

hesap = {}
for f in glob.glob(f"{SERVER}/plugins/Essentials/userdata/*.yml"):
    t = oku(f); u = os.path.basename(f)[:-4]
    m = re.search(r"^money:\s*'?\"?(-?[\d.]+(?:E\d+)?)", t, re.M)
    n = re.search(r"^last-account-name:\s*'?(\S+?)'?\s*$", t, re.M)
    if m and n: hesap[u] = dict(isim=n.group(1), para=float(m.group(1)), saat=0.0, meslek=0, guc=0)
for u, h in hesap.items():
    p = f"{SERVER}/world/stats/{u}.json"
    if os.path.exists(p):
        h["saat"] = json.load(open(p)).get("stats", {}).get("minecraft:custom", {}).get("minecraft:play_time", 0) / 72000
db = f"{SERVER}/plugins/Jobs/jobs.sqlite.db"
if os.path.exists(db):
    for u, s in sqlite3.connect(f"file:{db}?mode=ro", uri=True).execute(
            "select u.player_uuid, coalesce(sum(j.level),0) from users u left join jobs j on j.userid=u.id group by u.id"):
        if u in hesap: hesap[u]["meslek"] = int(s)
if ASK:
    for blok in re.split(r"^    (?=[0-9a-f]{8}-)", oku(ASK), flags=re.M)[1:]:
        u = blok[:36]
        if u in hesap: hesap[u]["guc"] = sum(int(x) for x in re.findall(r"level:\s*(\d+)", blok))

def cag(h):
    e = 1
    for k in range(2, CAP_E + 1):
        if h["saat"] >= SURE[k] and h["guc"] >= GUC[k] and h["meslek"] >= MES[k]: e = k
        else: break
    return e

satir, kom, dag, once, sonra = [], [], {}, [], []
for u, h in hesap.items():
    e = cag(h); eski = h["para"]
    yeni = eski if eski < TABAN else max(eski / K, TABAN)
    yeni = round(min(yeni, 2 * BEDEL[e + 1]))
    if eski < 0: yeni = round(eski)
    dag[e] = dag.get(e, 0) + 1; once.append(eski); sonra.append(yeni)
    satir.append(f"{u},{h['isim']},{eski:.0f},{yeni},{e},{h['saat']:.1f},{h['guc']},{h['meslek']}")
    kom.append(f"eco set {h['isim']} {yeni}")
    kom.append(f"lp user {u} parent settrack cag cag-{e}")
open("gecis_plan.csv", "w", encoding="utf8").write("uuid,isim,eski,yeni,cag,saat,guc,meslek\n" + "\n".join(satir) + "\n")
open("gecis_komutlari.txt", "w", encoding="utf8").write("\n".join(kom) + "\n")
n = len(hesap) or 1
print("hesap:", len(hesap), "| K =", K, "| çağ dağılımı:", {k: f"{v} (%{100 * v / n:.0f})" for k, v in sorted(dag.items())})
print("medyan: %.0f -> %.0f | toplam: %.0f -> %.0f (yakılan %%%.0f)" % (
    st.median(once), st.median(sonra), sum(once), sum(sonra), 100 * (1 - sum(sonra) / max(sum(once), 1))))
```

Bilinen sınırlar: oyun süresi `world/stats` ana dünyadan okunur (dünya adı farklıysa `SERVER` yolunu uyarlayın); çevrimdışı hesaplar `last-account-name` ile adreslenir (ad değişimi/çakışma CSV'de görülür); `parent settrack` UUID ile, `eco set` isimle çalışır.

### 4.5 Sıra özeti (B)
```
(kapalı) yedek → paket kopyala → (aç) lp komutları → lp sync → papi reload → /skills backup save
→ gecis_plan.py (kuru) → onay → gecis_komutlari.txt → souls set satırları → duman testi → whitelist off
```
Yeniden yükleme sırası ve `parca` birimi için sunucu yeniden başlatma: `00_KURULUM.md` §6.

---

## 5. Duyuru metni taslağı

Her ileti iki dengeli cümle; sembol ve renk için `sunucu-sembol-sozlugu` / `sunucu-renk-paleti`, 154 px merkeze ortalama için `sunucu-sohbet-simetri` kullanılıp son hâli verilmelidir. `{K}`, `{tarih}`, `{saat}` doldurulacak.

**B: ön duyuru (48 saat önce)**
> Ekonomi {tarih} günü yenileniyor; Akçe bakiyeleri {K} bölenle yeni fiyatlara çevrilecek, Altın'ına dokunulmayacak.
> Oyun süren ve seviyelerin korunacak; çağın bunlara göre atanacak, kimse sıfırdan başlamayacak.

**B: bakım, çıkış mesajı**
> Ekonomi geçişi sürüyor, sunucu kısa süre kapalı.
> Yaklaşık {saat} dakika sonra yeni çağda görüşürüz.

**B: ilk giriş**
> Bakiyen yeni ekonomiye çevrildi, çağın oyun süren ve seviyelerinle belirlendi.
> Ayrıntıları görmek için /cag yaz, bakiyen için /bal kullan.

**A: ön duyuru**
> Ekonomi {tarih} günü yeni sezonla baştan başlıyor; Akçe, Ruh ve seviyeler sıfırlanacak.
> Eşyaların, claim'in, evlerin ve Altın'ın olduğu gibi kalacak.

**C: ön duyuru**
> Yeni çağ sistemi {tarih} günü açılıyor; bakiyen ve seviyelerin olduğu gibi kalacak.
> Çağ yükseltmeleri artık para, Ruh ve Kadim Parça ister, ayrıntılar için /cag yaz.

---

## 6. Geri alma adımları

**Önce (zorunlu yedek, sunucu kapalıyken kopya):**
```
plugins/  →  _duzenleme-yedekleri/gecis-oncesi-<tarih>/                   (tam kopya: Essentials/userdata, ExcellentEconomy/data.db, Jobs/jobs.sqlite.db, AuraSkills/userdata, LuckPerms H2 dosyası)
world*/stats/                                                              (oyun süresi)
lp export gecis-oncesi                                                     (plugins/LuckPerms/gecis-oncesi.json.gz)
/skills backup save                                                        (AuraSkills yedeği)
```

**Geri alma (sunucu kapalı, en güvenli):**
1. Sunucuyu durdurun, `whitelist on` bırakın.
2. Yedekten geri kopyalayın: `Essentials/userdata`, `ExcellentEconomy/data.db`, `Jobs/jobs.sqlite.db`, `AuraSkills/userdata`, LuckPerms veritabanı. Paket dosyalarını (`00_KURULUM.md` §3 tablosu) yedekteki hâlleriyle değiştirin.
3. Çağ grupları: LuckPerms eski veriyle geldiyse `cag-*` zaten yoktur; kalmışsa `lp deletetrack cag` ve `lp deletegroup cag-1` … `cag-6` (`00_KURULUM.md` "Geri alma").
4. Açın, `lp sync`, duman testi.

**Sunucu açıkken (yalnızca B, hızlı geri):** `gecis_plan.csv` (eski sütunu) kaydedilmişse
```
awk -F, 'NR>1{print "eco set "$2" "$3}' gecis_plan.csv > geri_bakiye.txt
awk -F, 'NR>1{print "lp user "$1" parent clear-track cag"}' gecis_plan.csv > geri_cag.txt
```
`geri_bakiye.txt` konsola verilir (bakiyeler dönüşüm anındaki eski değere döner; **dönüşümden sonra kazanılan/harcanan para kaybolur**, bu yüzden en geç ilk birkaç saatte uygulanır). `parent clear-track cag` oyuncuyu çağ track'inden çıkarır; `default` ve rütbe grupları korunur. Ruh için `souls set` ile eski değer (betik kaydetmez; yedeğin `data.db`'sinden okunmalı).

**A için:** yalnızca yedekten geri kopyalama (adım 2); `eco reset **` geri alınamaz, `starting-balance` bakiyeleri eski değerlerin üstüne yazar.

**Kural:** geri alma kararı oyuncu etkinliği başlamadan verilir; ilk saatlerden sonra yedekten dönüş, aradaki kazançları silmek anlamına gelir. Hiçbir adım Altın (`coins`) bakiyesine dokunmaz.
