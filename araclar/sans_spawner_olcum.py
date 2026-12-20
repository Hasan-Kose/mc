# -*- coding: utf-8 -*-
"""Şans Spawner AuditLog kayıtlarından kimliksiz Akçe harcaması.

Java AuditLog yerel sunucu saati kullanır. Pencere (simdi-gun, simdi]
(kayan gün penceresi); yalnızca tek, aktif UTF-8 işlem günlüğü okunur.
Harcama toplamları kuruş (1/100 Akçe) olarak hesaplanır, Decimal döner.
"""
import datetime as dt
import os
import re
from decimal import Decimal

UCRET_SONUCLARI = ("SUCCESS", "FAIL_DESTROY", "FAIL_COOLDOWN")
UCRETSIZ_SONUCLAR = ("NO_MONEY", "ECONOMY_ERROR", "SUCCESS_BYPASS")
SONUCLAR = UCRET_SONUCLARI + UCRETSIZ_SONUCLAR

# AuditLog.write + SpawnerService.log (PR #1). Kimlik, konum, mob ve
# hata metni yakalanmaz/raporlanmaz. BlockKey dünya adı boşluk içerebilir;
# ECONOMY_ERROR ayrıntısı da " | " içerebilir.
SATIR = re.compile(
    r"(?P<zaman>[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}) \| "
    r"[0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12} \| "
    r"[^|\r\n]+ \| .+? -?[0-9]+ -?[0-9]+ -?[0-9]+ \| [A-Z0-9_]+ \| "
    r"cost=(?P<cost>[0-9]{1,18}\.[0-9]{2}) \| "
    r"chance=[0-9]{1,3}\.[0-9]{2} \| roll=(?P<roll>-|[0-9]{1,3}\.[0-9]{4}) \| (?P<sonuc>.+)"
)


def _akce(kurus):
    return Decimal("%d.%02d" % divmod(kurus, 100))


def _haftalik_kurus(kurus, gun):
    # 7/gun ile ölçekle; en yakın kuruşa, yarım yukarı yuvarla.
    return (2 * kurus * 7 + gun) // (2 * gun)


def _sonuc(t):
    if t in SONUCLAR:
        return t
    if t.startswith("ECONOMY_ERROR(") and t.endswith(")"):
        return "ECONOMY_ERROR"
    return None


def sans_spawner_oku(plugins, simdi, gun=7):
    """(toplu veri | None, sabit/kimliksiz durum notu) döndürür.

    cost, yalnızca ücret aşamasını geçen sonuçların harcamasıdır. Normal
    sonuçta cost=0 ise ücretli işlem sayılmaz. NO_MONEY/ECONOMY_ERROR
    satırındaki cost ise teklif bedeli olup harcama değildir.
    """
    if isinstance(gun, bool) or not isinstance(gun, int) or gun < 1:
        raise ValueError("gun pozitif tam sayı olmalı")
    if simdi.utcoffset() is not None:
        raise ValueError("simdi, sunucunun saat dilimsiz yerel zamanı olmalı")
    bas = simdi - dt.timedelta(days=gun)
    yol = os.path.join(plugins, "SansSpawner", "logs", "spawner-transactions.log")
    adet = dict.fromkeys(SONUCLAR, 0)
    tutar = dict.fromkeys(SONUCLAR, 0)
    ucretli = dict.fromkeys(UCRET_SONUCLARI, 0)
    bozuk = bilinmeyen = disarida = 0
    try:
        with open(yol, encoding="utf-8", errors="replace") as f:
            for ham in f:
                if not ham.strip():
                    continue
                # AuditLog sonlandırıcı yazar; canlı dosyada yarım kalan
                # son satır bir sonraki ölçümde tamamlanabilir.
                m = SATIR.fullmatch(ham.rstrip("\r\n")) if ham.endswith("\n") and "\ufffd" not in ham else None
                if not m:
                    bozuk += 1
                    continue
                try:
                    zaman = dt.datetime.strptime(m.group("zaman"), "%Y-%m-%d %H:%M:%S")
                    kurus = int(m.group("cost").replace(".", ""))
                except ValueError:
                    bozuk += 1
                    continue
                if not bas < zaman <= simdi:
                    disarida += 1
                    continue
                sonuc = _sonuc(m.group("sonuc"))
                if sonuc is None:
                    bilinmeyen += 1
                    continue
                # Ödeme hatalarında zar atılmaz. Yarım/çelişkili kayıtları dışla.
                if (m.group("roll") == "-") != (sonuc in ("NO_MONEY", "ECONOMY_ERROR")):
                    bozuk += 1
                    continue
                adet[sonuc] += 1
                if sonuc in UCRET_SONUCLARI:
                    tutar[sonuc] += kurus
                    if kurus > 0:
                        ucretli[sonuc] += 1
    except FileNotFoundError:
        return None, "SansSpawner işlem günlüğü yok"
    except OSError:
        return None, "SansSpawner işlem günlüğü okunamadı"

    toplam = sum(tutar.values())
    odeme_sayisi = sum(ucretli.values())
    odeme_girisimi = odeme_sayisi + adet["NO_MONEY"] + adet["ECONOMY_ERROR"]
    taninan = sum(adet.values())
    not_ = ("%d tanınan pencere içi kayıt; %d pencere dışı, "
            "%d bozuk/yarım satır (dosya geneli), %d bilinmeyen sonuç (pencere içi)"
            % (taninan, disarida, bozuk, bilinmeyen))
    if not taninan and (bozuk or bilinmeyen):
        return None, not_ + "; geçerli pencere içi ölçüm yok"
    return {
        "gun": gun,
        "sonuclar": {s: {"adet": adet[s], "harcama": _akce(tutar[s])}
                     for s in SONUCLAR},
        "ucretli_islem": odeme_sayisi,
        "ucretli_basari": ucretli["SUCCESS"],
        "basari_yuzde": 100 * ucretli["SUCCESS"] / odeme_sayisi if odeme_sayisi else None,
        "yetersiz_bakiye_yuzde": 100 * adet["NO_MONEY"] / odeme_girisimi if odeme_girisimi else None,
        "basarisiz_harcama": _akce(tutar["FAIL_DESTROY"] + tutar["FAIL_COOLDOWN"]),
        "sifir_bedelli_islem": sum(adet[s] - ucretli[s] for s in UCRET_SONUCLARI),
        "harcama": _akce(toplam),
        "harcama7": _akce(_haftalik_kurus(toplam, gun)),
        "bozuk_satir": bozuk,
        "bilinmeyen_sonuc": bilinmeyen,
        "pencere_disi": disarida,
    }, not_
