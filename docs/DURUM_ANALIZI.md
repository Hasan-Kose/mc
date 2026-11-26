# Durum Analizi — 24.11.2026

Kaynak: Google Drive sunucu kopyası → `sunucu/` (jar, dünya, log, Votifier anahtarı, NotBounties
secret ve `_yedek`/`_duzenleme-yedekleri` hariç).

## 1. Sunucu

| Konu | Değer |
|---|---|
| Sürüm | **Paper 26.2-129** (MC 26.2), Java 25, Windows 11 |
| Paper güncelliği | Log: "2 sürüm, 6 build geride" |
| Mod | `online-mode=false` + AuthMe (çevrim dışı sunucu, giriş AuthMe ile) |
| Eklenti | 85 jar (ekonomi: ExcellentEconomy, EssentialsX, Vault, UltimateShop, Jobs, AxSellwands, PlayerAuctions, AxTrade, NotBounties, VotingPlugin, ExcellentCrates, CrazyVouchers, ODailyQuests, Quests, AuraSkills, UltimateClaims, PlayerWarps) |
| Skript | 2.17.1 + SkBee; yalnızca `sohbetsil (1).sk` etkin |

## 2. Hard Survival paketi (`plugins/_HardSurvival-Paket/`)

Sunucunun **asıl ekonomi tasarımı budur** ve olgun bir sistemdir:

- Emek çapalı değer motoru: `V = T × 2000/3600`, `S0 = 0,5V`, `B0 = 1,6V` (al-sat imkânsız)
- Oyuncu başına çürüyen satış `P(n) = S0 × 0,5^(n/H)`, taban %30, kategoriye göre yarı ömür
- Talep duyarlı alış, 6 çağ (Çakıl → Kadim), Kadim Mühür prestiji
- Para birimleri: ⛃ Akçe (Vault), ✧ Ruh, ⚜ Kadim Parça (son ikisi devredilemez)
- Jobs ve AuraSkills eğrileri, MythicMobs elitleri, %3 PvE ölüm cezası
- Tek doğruluk kaynağı: `kaynak/denge.yml` → `kaynak/generator.py` → eklenti config'leri
- 60 gün / 400 oyuncu simülasyonu: yutak/kaynak 0,75

### Kurulum durumu: **KURULMAMIŞ**

| Paket dosyası | Canlıda |
|---|---|
| UltimateShop `hs_*` dükkânları, `hs-carsi`, `hs-sablon` | Yok |
| MythicMobs `hs_*` (mob, skill, item, randomspawn) | Yok |
| DeluxeMenus `hardsurvival/caglar.yml`, `kadim_tezgah.yml` | Yok |
| ConditionalEvents `hs_sistem.yml` | Yok |
| ExcellentEconomy `parca.yml` | Yok |
| Jobs 5 meslek, AuraSkills XP, AxSellwands fiyat, sell stick A, souls.yml, config-mobs | Eski hâlinde (paket sürümü kopyalanmamış) |

## 3. Bulunan sorunlar

| # | Önem | Sorun | Not |
|---|---|---|---|
| S1 | **Kritik** | Paket Paper **1.21.x** için yazıldı, sunucu **26.2** | Eklenti sürümleri ve config anahtarları 26.2'de doğrulanmalı |
| S2 | **Kritik** | Vault sağlayıcısı belirsiz: ExcellentEconomy `EconomyCurrency: money` diyor ama `currencies/money.yml` yok (yalnızca `coins`, `souls`) | Ölüm cezası komutu, dükkân ve Jobs ödemeleri buna bağlı |
| S3 | Yüksek | Son logda WorldGuard yüklenemiyor: **WorldEdit yok** (FAWE jar'ı var ama o açılışta yüklü değildi); WorldGuardEvents ve ExtraFlags de düşüyor | Bölge korumaları ve spawn güvenliği yok olur |
| S4 | Yüksek | Son log yalnızca 14 eklentiyle açılmış (85 jar var) | Muhtemelen 26.2 için ikiye bölme testi; hangi eklentilerin 26.2'de çalıştığı bilinmiyor |
| S5 | Orta | Paketin kendi "doğrulanması gereken 4 nokta"sı (UltimateShop `buy-conditions`, CE `player_teleport`, ExcellentEconomy placeholder adı, MythicMobs parametreleri) test edilmemiş | Tasarım §11 |
| S6 | Orta | Paket ekonomisinde bağlanmamış para kapıları: PlayerAuctions vergisi, AxTrade, UltimateClaims bakım, PlayerWarps/ev ücreti, VotingPlugin, ExcellentCrates, CrazyVouchers, ODailyQuests/Quests ödülleri, NotBounties | Bunlar `denge.yml` dışında kalırsa yutak/kaynak hesabı eksik |
| S7 | Düşük | AuthMe `protectInventory` PacketEvents olmadan kapanıyor (o açılışta PacketEvents yüklü değildi) | |
| S8 | Düşük | ViaVersion: 1.20.5–1.21.4 protokol açığı uyarısı | `block-versions` önerisi |
| S9 | Bilgi | Birçok eklentide varsayılan veritabanı şifreleri (varsayılan değerler) duruyor | Hepsi yerel/H2 ise sorun değil; MySQL'e geçilirse değiştirilmeli |

## 4. Sonuç

Yeni bir ekonomi tasarlamaya gerek yok. Doğru iş: **mevcut Hard Survival paketini 26.2'ye uyarlamak,
açık kalan para kapılarını aynı formüllere bağlamak, kuruluma hazır hâle getirmek.**
Önceki oturumda yazılan bağımsız tasarım (`docs/EKONOMI_TASARIMI.md`) bu yüzden geri çekildi.
