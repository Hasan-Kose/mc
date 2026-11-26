# Kendiliğinden Çalışma Protokolü

Zamanlanmış görev her gün bu oturumu uyandırır. Her çalışma bu adımları sırayla izler.

## 1. Her çalışmanın adımları

1. **Durumu oku:** `GELISTIRME_PLANI.md` (işaretsiz ilk maddeler), `GELISTIRME_GUNLUGU.md` (son giriş),
   `SORUNLAR.md`. Depoda yeni sunucu dosyası var mı bak (A yolu / B yolu).
2. **Push erişimini dene:** Önceki yerel commit'ler varsa önce onları gönder.
3. **Günün işini seç:** Planın sırasıyla; önceki günden kalan iş önce gelir.
4. **Uygula:** Her maddeyi zorluk etiketine göre doğru modele ver (§3).
5. **Denetle:** `araclar/` betikleri + `sunucu-metin-kontrolu` + tasarım belgesiyle sayı karşılaştırması.
6. **Bağlantıyı doğrula:** Yeni modül, bağımlı olduğu modüllerin fonksiyonlarını mı kullanıyor?
   Ekonomi sayısı config'e elle mi yazılmış (yasak), yoksa `denge.yml` + üretici mi?
7. **Kaydet:** Plan maddelerini işaretle, günlüğe yaz (yapılan, değişen değerler, açık kalan), commit, push.
8. **Not defteri:** Günün özetini GRAINLORD Not Defteri'ne yaz.
9. **Gün 7 sonunda:** Zamanlanmış görevi kapat, kullanıcıya teslim özeti ver.

## 1b. Değiştirme kuralları (Hard Survival paketi)

- Ekonomi sayıları **yalnızca** `sunucu/plugins/_HardSurvival-Paket/kaynak/denge.yml`'de değişir;
  ardından `generator.py` çalıştırılır. Üreticinin desteklemediği eklenti için `*.YAMA.yml` yazılır.
- Paket dışındaki canlı config'lere dokunulmaz; her şey paket içinde hazırlanır, kurulum kullanıcıdadır.
- Paketin tasarım belgesi (`01_TASARIM_BELGESI.md`) değişen her formül için güncellenir.
- Canlı sunucu dosyalarının asıl yedeği Google Drive'dadır; depodaki `sunucu/` bir çalışma kopyasıdır.

## 2. Durma ve sorma kuralları

- Tasarımda olmayan **büyük bir karar** (yeni para birimi, mevcut oyuncu bakiyelerine dokunmak,
  eklenti değiştirmek) → yapma, `SORUNLAR.md`'ye "Karar bekliyor" olarak yaz.
- Push 3 gün üst üste başarısızsa → çalışmaya devam et ama her özette uyar.
- Canlı sunucuya bağlanılmaz; tüm değişiklikler depoya gelir, kurulum kullanıcıdadır.

## 3. Model ve efor politikası (kredi yönetimi)

Ana oturum **orkestratördür**: planı okur, işi böler, sonucu denetler ve birleştirir. Uygulama işi
alt ajanlara verilir.

| Etiket | Model | Efor | Ne tür işler |
|---|---|---|---|
| 🔴 Zor | **Opus** | high | Üretici (`generator.py`) değişiklikleri, 26.2 şema uyumu, Vault/ödeme zinciri, denge ve simülasyon, zor hata ayıklama |
| 🟡 Orta | **Sonnet** | high | Uyumluluk tablosu, ödül/yutak yamaları, menüler, denetim betikleri |
| 🟢 Kolay | **Sonnet** | medium | Depo düzeni, belge, çeviri, lore biçimlendirme, metin denetimi, sohbet mesajları |
| Denetim | Orkestratör | — | Her alt ajan çıktısı birleştirmeden önce paket tasarım belgesi ve `denge.yml` ile karşılaştırılır |

**Çalışma temposu (25.11.2026 güncellemesi: kullanıcı daha bol kullanım istedi)**

- Zamanlanmış görev **3 saatte bir** çalışır; plan takvim gününe bağlı değildir, her çalışma sıradaki işi alır.
- Bağımsız işler paralel alt ajanlarda yürür; aynı dosyaya dokunan işler tek ajanda toplanır.
- Önceki çalışmanın ajanları hâlâ sürüyorsa yeni iş başlatılmaz.
- Plan bitince sıra: Benzer iyileştirmeler → SORUNLAR.md açık maddeleri → yeni bulunan iyileştirmeler.
- Başarısız iş en fazla 1 kez yeniden denenir; sonra `SORUNLAR.md`'ye yazılır.
- Anlamlı iş kalmadığında görev kendini kapatır.
