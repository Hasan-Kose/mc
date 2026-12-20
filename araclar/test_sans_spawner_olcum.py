# -*- coding: utf-8 -*-
"""PR #1 biçimine uygun sentetik kayıtlarla birim ve CLI regresyon testleri."""
import csv
import datetime as dt
from decimal import Decimal
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

if __package__:
    from .sans_spawner_olcum import SONUCLAR, UCRET_SONUCLARI, sans_spawner_oku
else:
    from sans_spawner_olcum import SONUCLAR, UCRET_SONUCLARI, sans_spawner_oku

SIMDI = dt.datetime(2026, 12, 20, 12)
UUID = "12345678-1111-2222-3333-abcdef012345"
AD = "SentetikOyuncu"
DUNYA = "GizliDunya -12 64 41"
HATA = "GizliHata | " + AD


def kayit(sonuc, cost="12.34", zaman=None, dunya=DUNYA):
    zaman = zaman or SIMDI
    roll = "-" if sonuc == "NO_MONEY" or sonuc.startswith("ECONOMY_ERROR") else "6.1234"
    return ("%s | %s | %s | %s | ZOMBIE | cost=%s | chance=25.00 | roll=%s | %s\n"
            % (zaman.strftime("%Y-%m-%d %H:%M:%S"), UUID, AD, dunya, cost, roll, sonuc))


class GunlukTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.plugins = Path(self.tmp.name) / "plugins"
        self.log = self.plugins / "SansSpawner" / "logs" / "spawner-transactions.log"
        self.log.parent.mkdir(parents=True)

    def yaz(self, *satirlar):
        self.log.write_bytes("".join(satirlar).encode("utf-8"))

    def oku(self, gun=7):
        return sans_spawner_oku(self.plugins, SIMDI, gun)

    def test_ucretli_ve_ucretsiz_sonuclar(self):
        self.yaz(kayit("SUCCESS", "100.10"),
                 kayit("FAIL_DESTROY", "70.25"),
                 kayit("FAIL_COOLDOWN", "30.05"),
                 kayit("NO_MONEY", "1000.00"),
                 kayit("ECONOMY_ERROR(" + HATA + ")", "2000.00"),
                 kayit("SUCCESS_BYPASS", "0.00"))
        veri, not_ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("200.40"))
        self.assertEqual(veri["harcama7"], Decimal("200.40"))
        self.assertEqual(veri["ucretli_islem"], 3)
        for sonuc, beklenen in zip(SONUCLAR, ("100.10", "70.25", "30.05", "0", "0", "0")):
            self.assertEqual(veri["sonuclar"][sonuc]["adet"], 1)
            self.assertEqual(veri["sonuclar"][sonuc]["harcama"], Decimal(beklenen))
        for gizli in (UUID, AD, DUNYA, HATA):
            self.assertNotIn(gizli, repr((veri, not_)))

    def test_sifir_bedel_normal_sonuclar_ve_bypass(self):
        self.yaz(*(kayit(s, "0.00") for s in UCRET_SONUCLARI),
                 # Bypass için pozitif bedel tutarsız bir kayıt olsa da
                 # statü her durumda harcama dışında kalmalıdır.
                 kayit("SUCCESS_BYPASS", "123.45"))
        veri, _ = self.oku()
        self.assertEqual(veri["ucretli_islem"], 0)
        self.assertEqual(veri["sifir_bedelli_islem"], 3)
        self.assertEqual(veri["harcama"], Decimal("0.00"))
        self.assertEqual(veri["sonuclar"]["SUCCESS_BYPASS"]["adet"], 1)

    def test_pencere_sinirlari_ve_gelecek(self):
        bas = SIMDI - dt.timedelta(days=7)
        saniye = dt.timedelta(seconds=1)
        self.yaz(kayit("SUCCESS", "99.00", bas - saniye),
                 kayit("SUCCESS", "1.20", bas),
                 kayit("FAIL_COOLDOWN", "2.30", SIMDI),
                 kayit("FAIL_DESTROY", "99.00", SIMDI + saniye))
        veri, _ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("2.30"))
        self.assertEqual(veri["pencere_disi"], 3)

    def test_ardisik_iki_haftada_sinir_bir_kez_sayilir(self):
        sinir = SIMDI - dt.timedelta(days=7)
        self.yaz(kayit("SUCCESS", "1.20", sinir),
                 kayit("FAIL_COOLDOWN", "0.25", sinir + dt.timedelta(seconds=1)))
        onceki, _ = sans_spawner_oku(self.plugins, sinir)
        bu_hafta, _ = self.oku()
        self.assertEqual(onceki["harcama"], Decimal("1.20"))
        self.assertEqual(bu_hafta["harcama"], Decimal("0.25"))

    def test_oranlarin_paydalari(self):
        self.yaz(kayit("SUCCESS", "5.00"), kayit("SUCCESS", "0.00"),
                 kayit("SUCCESS_BYPASS", "0.00"), kayit("FAIL_DESTROY", "2.10"),
                 kayit("FAIL_COOLDOWN", "3.20"), kayit("FAIL_COOLDOWN", "0.00"),
                 kayit("ECONOMY_ERROR", "5.00"), kayit("NO_MONEY", "5.00"))
        veri, _ = self.oku()
        self.assertEqual(veri["ucretli_basari"], 1)
        self.assertAlmostEqual(veri["basari_yuzde"], 100 / 3)
        self.assertEqual(veri["yetersiz_bakiye_yuzde"], 20)
        self.assertEqual(veri["basarisiz_harcama"], Decimal("5.30"))

    def test_sifir_payda_veri_yok(self):
        self.yaz(kayit("SUCCESS_BYPASS", "0.00"))
        veri, _ = self.oku()
        self.assertIsNone(veri["basari_yuzde"])
        self.assertIsNone(veri["yetersiz_bakiye_yuzde"])

    def test_hatali_zar_ve_sans(self):
        self.yaz(kayit("SUCCESS").replace("6.1234", "-"),
                 kayit("SUCCESS").replace("25.00", "bozuk"),
                 kayit("SUCCESS").replace("6.1234", "abc"),
                 kayit("NO_MONEY").replace("roll=-", "roll=6.1234"),
                 kayit("SUCCESS", "1.50"))
        veri, _ = self.oku()
        self.assertEqual(veri["bozuk_satir"], 4)
        self.assertEqual(veri["harcama"], Decimal("1.50"))


    def test_haftalik_olcekleme_yuvarlama(self):
        self.yaz(kayit("SUCCESS", "0.03", SIMDI - dt.timedelta(days=10)))
        veri, _ = self.oku(14)
        self.assertEqual(veri["harcama"], Decimal("0.03"))
        self.assertEqual(veri["harcama7"], Decimal("0.02"))
        veri7, _ = self.oku(7)
        self.assertEqual(veri7["harcama"], Decimal("0.00"))

    def test_kesin_ondalik_toplam(self):
        self.yaz(kayit("SUCCESS", "0.10"), kayit("FAIL_DESTROY", "0.20"))
        veri, _ = self.oku()
        self.assertEqual(str(veri["harcama"]), "0.30")

    def test_bozuk_yarim_bilinmeyen_kayitlar(self):
        self.yaz("bozuk " + AD + "\n",
                 kayit("SUCCESS", "-3.00"),
                 kayit("SUCCESS", "NaN"),
                 kayit("SUCCESS", "Infinity"),
                 kayit("SUCCESS", "1,20"),
                 kayit("SUCCESS", "1.2"),
                 kayit("SUCCESS", "1.00").replace("2026-12-20", "2026-12-99"),
                 kayit("SUCCESS_extra", "90.00"),
                 kayit("SUCCESS", "2.50"),
                 kayit("SUCCESS", "99.99").rstrip("\n"))
        veri, not_ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("2.50"))
        self.assertEqual(veri["bozuk_satir"], 8)
        self.assertEqual(veri["bilinmeyen_sonuc"], 1)
        self.assertNotIn(AD, not_)

    def test_sadece_bozuk_kayit_veri_yok(self):
        self.yaz("bozuk " + AD + "\n", kayit("UNKNOWN", "2.00"))
        veri, not_ = self.oku()
        self.assertIsNone(veri)
        self.assertIn("geçerli pencere içi ölçüm yok", not_)
        self.assertNotIn(AD, not_)

    def test_yok_ve_bos_gunluk_farkli(self):
        veri, not_ = self.oku()
        self.assertIsNone(veri)
        self.assertIn("yok", not_)
        self.yaz()
        veri, _ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("0.00"))
        self.assertEqual(veri["ucretli_islem"], 0)

    def test_okunamayan_gunluk(self):
        with patch(sans_spawner_oku.__module__ + ".open", side_effect=PermissionError(AD)):
            veri, not_ = self.oku()
        self.assertIsNone(veri)
        self.assertIn("okunamadı", not_)
        self.assertNotIn(AD, not_)

    def test_utf8_crlf_ve_dunya_adi(self):
        self.yaz(kayit("SUCCESS", "8.50", dunya="Dünya | test -12 64 41").replace("\n", "\r\n"),
                 kayit("ECONOMY_ERROR(Yetersiz yetki | Türkçe ayrıntı)", "500.00"))
        veri, _ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("8.50"))
        self.assertEqual(veri["sonuclar"]["ECONOMY_ERROR"]["adet"], 1)

    def test_bozuk_utf8(self):
        self.log.write_bytes(kayit("SUCCESS", "9.00").encode("utf-8").replace(AD.encode(), b"\xff") +
                             kayit("SUCCESS", "1.00").encode("utf-8"))
        veri, _ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("1.00"))
        self.assertEqual(veri["bozuk_satir"], 1)

    def test_ayni_satir_otomatik_tekillestirilmez(self):
        # AuditLog işlem kimliği içermez. Aynı saniyedeki aynı veriler
        # ayrı işlemler olabilir; tek günlükte her tamamlanmış satır bir kayıt.
        satir = kayit("FAIL_COOLDOWN", "10.00")
        self.yaz(satir, satir)
        veri, _ = self.oku()
        self.assertEqual(veri["harcama"], Decimal("20.00"))

    def test_gecersiz_pencere_ve_saat_dilimi(self):
        for gun in (0, -1, 1.5, True):
            with self.subTest(gun=gun), self.assertRaises(ValueError):
                self.oku(gun)
        with self.assertRaises(ValueError):
            sans_spawner_oku(self.plugins, SIMDI.replace(tzinfo=dt.timezone.utc), 7)

    def test_ekonomi_cli_cift_sayim_gecmis_ve_gizlilik(self):
        root = self.plugins.parent
        userdata = self.plugins / "Essentials" / "userdata"
        userdata.mkdir(parents=True)
        (userdata / (UUID + ".yml")).write_text("money: 1100.00\n", encoding="utf-8")
        csv_path = root / "gecmis.csv"
        rapor_path = root / "rapor.md"
        # Eski sürümün CSV biçimi, aynı 7 günlük arz değişimi.
        csv_path.write_text("surum,tarih,zaman,arz_toplam,yutak_kaynak\n"
                            "1,2026-12-13,2026-12-13T12:00:00,1000.00,0.80\n", encoding="utf-8")
        cmd = [sys.executable, str(Path(__file__).with_name("ekonomi_olcum.py")),
               "--sunucu", str(root), "--simdi", SIMDI.isoformat(),
               "--kaynak-elle", "500", "--csv", str(csv_path), "--cikti", str(rapor_path)]

        def calistir():
            sonuc = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
            with csv_path.open(encoding="utf-8", newline="") as f:
                satirlar = list(csv.DictReader(f))
            return satirlar, rapor_path.read_text(encoding="utf-8")

        onceki, rapor = calistir()  # günlük yok
        self.assertEqual(onceki[-1]["sans_spawner_harcama_haftalik"], "")
        self.assertEqual(onceki[-1]["kaynak_haftalik"], "500.00")
        self.assertEqual(onceki[-1]["yutak_kaynak"], "0.80")
        self.assertIn("| Yutak = kaynak − arz değişimi | 400 ⛃ |", rapor)

        self.yaz(kayit("SUCCESS", "25.75"),
                 kayit("NO_MONEY", "400.00"),
                 kayit("ECONOMY_ERROR(" + HATA + ")", "900.00"),
                 kayit("SUCCESS_BYPASS", "0.00"))
        sonra, rapor = calistir()
        self.assertEqual(len(sonra), 2)  # aynı tarih, yeni bir geçmiş satırı değil
        self.assertEqual(sonra[0]["arz_toplam"], "1000.00")
        self.assertEqual(sonra[0]["sans_spawner_harcama_haftalik"], "")
        self.assertEqual(sonra[-1]["sans_spawner_harcama_haftalik"], "25.75")
        self.assertEqual(sonra[-1]["sans_spawner_yutak_payi_yuzde"], "6.44")
        self.assertEqual(sonra[-1]["sans_spawner_basari_yuzde"], "100.00")
        self.assertEqual(sonra[-1]["sans_spawner_yetersiz_bakiye_yuzde"], "33.33")
        self.assertEqual(sonra[-1]["sans_spawner_success_adet"], "1")
        self.assertEqual(sonra[-1]["sans_spawner_no_money_adet"], "1")
        self.assertEqual(sonra[-1]["sans_spawner_economy_error_adet"], "1")
        self.assertEqual(sonra[-1]["sans_spawner_success_bypass_adet"], "1")
        for alan in ("kaynak_haftalik", "yutak_kaynak", "arz_toplam"):
            self.assertEqual(sonra[-1][alan], onceki[-1][alan])
        self.assertIn("| Yutak = kaynak − arz değişimi | 400 ⛃ |", rapor)
        self.assertIn("25,75 ⛃/hafta", rapor)
        for gizli in (UUID, AD, DUNYA, HATA):
            self.assertNotIn(gizli, rapor)
            self.assertNotIn(gizli, csv_path.read_text(encoding="utf-8"))

    def test_izole_cli_farkli_klasorden(self):
        self.yaz(kayit("SUCCESS", "9.99"))
        root = self.plugins.parent
        (root / "sans_spawner_olcum.py").write_text("raise AssertionError()", encoding="utf-8")
        komut = [sys.executable, "-I", str(Path(__file__).resolve().with_name("ekonomi_olcum.py")),
                 "--sunucu", str(root), "--simdi", SIMDI.isoformat()]
        sonuc = subprocess.run(komut, cwd=root, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
        self.assertIn("9,99 ⛃/hafta", sonuc.stdout)

    def test_karsilastirilamayan_yutak_payi_bos_kalir(self):
        root = self.plugins.parent
        userdata = self.plugins / "Essentials" / "userdata"
        userdata.mkdir(parents=True)
        (userdata / (UUID + ".yml")).write_text("money: 1100.00\n", encoding="utf-8")
        csv_path = root / "gecmis.csv"
        for gun, kaynak, ek in [(6, 500, ""), (7, 100, ""), (7, 50, ""),
                                (7, 0, ""), (7, 500, "bozuk\n"), (7, 500, kayit("YENI"))]:
            with self.subTest(gun=gun, kaynak=kaynak, ek_var=bool(ek)):
                self.yaz(kayit("FAIL_DESTROY", "9.00"), ek)
                csv_path.write_text("tarih,zaman,arz_toplam\n"
                                    "2026-12-13,2026-12-13T12:00:00,1000\n", encoding="utf-8")
                cmd = [sys.executable, str(Path(__file__).with_name("ekonomi_olcum.py")),
                       "--sunucu", str(root), "--simdi", SIMDI.isoformat(), "--gun", str(gun),
                       "--kaynak-elle", str(kaynak), "--csv", str(csv_path)]
                sonuc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
                self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
                with csv_path.open(encoding="utf-8", newline="") as f:
                    son = list(csv.DictReader(f))[-1]
                self.assertEqual(son["sans_spawner_yutak_payi_yuzde"], "")
                self.assertEqual(son["sans_spawner_harcama"], "9.00")

    def test_cli_gecmis_ve_kaynak_yokken_bagimsiz_olcum(self):
        self.yaz(kayit("FAIL_DESTROY", "60.00"))
        sonuc = subprocess.run(
            [sys.executable, str(Path(__file__).with_name("ekonomi_olcum.py")),
             "--sunucu", str(self.plugins), "--simdi", SIMDI.isoformat(), "--gun", "14"],
            capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(sonuc.returncode, 0, sonuc.stderr)
        self.assertIn("30,00 ⛃/hafta", sonuc.stdout)
        self.assertIn("veri yok: kaynak ölçülemedi", sonuc.stdout)


if __name__ == "__main__":
    unittest.main()
