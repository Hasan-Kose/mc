# GRAINLORD / Hard Survival — 7 Günlük Geliştirme Planı

> Sürüm 3.0 · 24.11.2026 · Durum: [`docs/DURUM_ANALIZI.md`](docs/DURUM_ANALIZI.md) ·
> Kurallar: [`docs/CALISMA_PROTOKOLU.md`](docs/CALISMA_PROTOKOLU.md) · Günlük: [`GELISTIRME_GUNLUGU.md`](GELISTIRME_GUNLUGU.md)

**Ana tasarım:** `sunucu/plugins/_HardSurvival-Paket/01_TASARIM_BELGESI.md`.
**Tek doğruluk kaynağı:** `kaynak/denge.yml` → `kaynak/generator.py`. Config'ler elle değil, üreticiyle değiştirilir.

Hedef: Hard Survival paketini **26.2'de çalışır**, **tüm para kapıları bağlı** ve **kuruluma hazır** hâle getirmek.
Her gün bir öncekinin çıktısını kullanır. Biten iş `[x]`, kalan iş ertesi günün başına geçer.

Etiketler: 🔴 Zor (Opus) · 🟡 Orta (Sonnet, yüksek efor) · 🟢 Kolay (Sonnet, orta efor)

---

## Gün 1 — Uyumluluk ve üretici doğrulaması

Neden önce: üretici ve eklenti uyumu belli olmadan hiçbir değer değiştirilemez.

- [x] 🟡 Eklenti × 26.2 uyumluluk tablosu (`docs/UYUMLULUK.md`): her jar'ın `plugin.yml` `api-version`'ı, bilinen 26.2 durumu, risk
- [x] 🟡 S3: WorldGuard ↔ FAWE bağımlılığı (FAWE `provides: WorldEdit` mı, yükleme sırası) — çözüm önerisi
- [x] 🔴 `generator.py`'yi depoda çalıştır; çıktıyı paketteki config'lerle karşılaştır (üretici ile paket uyumlu mu?)
- [x] 🔴 Üretilen her config'i **canlı eklenti sürümünün** varsayılan şemasıyla karşılaştır (anahtar adları 1.21 → 26.2 değişmiş mi)
- [x] 🟢 `araclar/yaml_denetimi.py`: tüm `sunucu/**/*.yml` için söz dizimi + yinelenen anahtar denetimi
- [x] Çıktı: `SORUNLAR.md` (S1–S9 + yeni bulgular, önem sırasıyla)

## Gün 2 — Kritik düzeltmeler

Sıra (Gün 1 bulgularına göre): S10 DeluxeMenus yaması → S11/S12 Jobs → S13/S17 MythicMobs → S15 eksik dosyaları üreticiye taşı → S14 portal kilidi yedeği → S18 InteractionVisualizer. S2 analizle çözüldü (Essentials Vault sağlayıcı).

- [x] 🔴 S2: Vault sağlayıcısını kesinleştir (ExcellentEconomy `money.yml` oluştur **veya** Essentials'a bırak); `denge.yml → olum.komut` ve tüm ödeme komutlarını buna göre ayarla
- [x] 🔴 S5: 4 doğrulanmamış anahtarı eklenti kaynak/varsayılan config'iyle kontrol et ve düzelt (UltimateShop `buy-conditions`, CE `player_teleport`, EE placeholder, MythicMobs parametreleri)
- [x] 🟡 Gün 1'de bulunan şema farklarını `generator.py` şablonlarında düzelt (config'leri elle değil)
- [x] 🟡 YAML denetiminden çıkan hataları düzelt
- [x] Üreticiyi yeniden çalıştır, fark raporunu günlüğe ekle

## Gün 3 — Açık para kapılarını bağla (gelir tarafı)

Hepsi aynı çapa: `W(e)` saatlik kazanç ve `V` emek değeri. Yeni sayılar `denge.yml`'e girer.

- [x] 🔴 `denge.yml`'e `oduller:` bölümü: VotingPlugin, ODailyQuests, Quests, ExcellentCrates, CrazyVouchers, EvenMoreFish, NotBounties ödüllerini `W(e)` cinsinden sınırla (ör. günlük görev = 0,15 saatlik kazanç)
- [x] 🔴 Mevcut ödül config'lerini tara: çağı atlatan / dengeyi bozan ödülleri (elmas zırh, büyük para, Ruh/Parça) listele
- [x] 🟡 Üreticiye bu eklentiler için çıktı ekle (veya güvenli değilse elle yama listesi `*.YAMA.yml`)

## Gün 4 — Açık para kapılarını bağla (gider tarafı)

- [x] 🔴 `denge.yml`'e `yutaklar:` bölümü: PlayerAuctions satış vergisi ve ilan ücreti, AxTrade ücreti, UltimateClaims bakım/genişletme, PlayerWarps oluşturma/kira, Essentials `/home` ve `/tpa` ücreti, BetterRTP ücreti, tamir ücreti
- [x] 🟡 Her yutağın çağa göre ölçeklenmesi (`W(e)` oranı) ve Bakır Çağı ticaret kilidiyle tutarlılığı (AxTrade, PlayerAuctions, `/pay`)
- [x] 🟡 Üretici çıktısı + LuckPerms izin satırları (`kurulum/luckperms_komutlari.txt`)

## Gün 5 — Simülasyonu güncelle ve dengele

- [x] 🔴 `kaynak/egriler.py` simülasyonuna Gün 3–4'teki yeni musluk ve yutakları ekle
- [x] 🔴 Hedef: yutak/kaynak 0,70–0,95, kişi başı para büyümesi < %12/hafta, Kadim ≤ %8; dışındaysa `denge.yml` ayarla, yeniden çalıştır (Kadim %1 ✔, S42 çözüldü; oran ve büyüme açılışta tutmuyor → S47, `docs/GUN5_SIMULASYON.md`)
- [ ] 🟡 Mevcut oyuncu bakiyeleri için geçiş önerisi (ör. dönüşüm oranı, çağ ataması) → `docs/GECIS.md` (**karar kullanıcıda**)
- [x] 🟢 `egriler/simulasyon_ozeti.yml` ve tasarım belgesi §8'i güncelle

## Gün 6 — Menüler ve metin

- [x] 🟡 `/cag` ve Kadim Tezgâh menüleri: 26.2 eşya/bileşen adları, DeluxeMenus 1.14.1 uyumu (`enchantment_glow` yok → `enchantment_glint_override`, `item_flags`; çağ ✔/✘/⌛/⛓ varyantları; Kadim 570.000 ⛃; S51–S53)
- [x] 🟡 Dükkân menülerinde (hs-carsi) lore: anlık fiyat, kalan tam fiyat adedi, çağ kilidi (anlık fiyat ve çağ kilidi var; "kalan adet" yer tutucusu yok → yarı ömür + taban adedi + `{sell-times-player}`, S54)
- [x] 🟢 Yeni yutak/ödül mesajlarının Türkçesi; sohbet duyuruları (piksel ortalı) (`ConditionalEvents/events/hs_mesajlar.yml`; karşılama ve Çürük Lord duyurusu ortalı; S57)
- [x] 🟢 Tüm paket menü/lore/dil dosyalarında `sunucu-metin-kontrolu`; renk, sembol, ses sözlüğü uyumu (`araclar/metin_denetimi.py`: yazar 0 hata/0 uyarı; canlı metin bulguları S59; `docs/GUN6_MENU_METIN.md`)

## Gün 7 — Kurulum paketi ve teslim

- [x] 🟡 `00_KURULUM.md`'yi 26.2 ve yeni bölümlerle güncelle (kopyalama tablosu, yükleme sırası) (tablo `araclar/kurulum_tablo_denetimi.py` ile paketle karşılaştırılıyor: 489 dosya, 43 satır; LuckPerms sırası, Multiverse yaması, yeniden yükleme tablosu)
- [x] 🟡 Genişletilmiş duman testi (ödül ve yutaklar dahil), adım adım (56 adım, açık S maddeleri adımlara bağlı)
- [x] 🟢 `DEGISIKLIKLER.md`: 7 günün özeti, `denge.yml` eski → yeni değerler
- [x] 🟢 Geri alma talimatı (`00_KURULUM.md` §9, betik tablodan üretilir) ve `docs/SONRAKI_ADIMLAR.md`
- [ ] Zamanlanmış görevi kapat (kullanıcı sürekli geliştirme istedi, görev açık kalıyor)

---

## Benzer iyileştirmeler (zaman kalırsa, sırayla tek madde)

1. ViaVersion `block-versions` (S8), AuthMe + PacketEvents (S7)
2. `paper-world-defaults.yml` performans (varlık sınırı, hopper, redstone) — LagFixer ile çakışmadan
3. Orebfuscator ayarı (x-ray), dupe ile ilgili Paper ayarları
4. Yeni oyuncu rehberi: "Çağlar ve ekonomi nasıl işler?" menüsü
5. Etkin olmayan / kullanılmayan eklenti listesi (sadeleştirme önerisi)

## Başarı ölçütleri

| Ölçüt | Hedef |
|---|---|
| Üretici çıktısı = paket config'leri | Fark yok |
| 26.2 şema uyumsuzluğu | 0 bilinen |
| `denge.yml` dışında para veren/alan eklenti ayarı | 0 |
| Simülasyon yutak/kaynak | 0,70–0,95 |
| YAML + metin denetimi hatası | 0 |
